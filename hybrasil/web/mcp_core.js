// SPDX-FileCopyrightText: 2026 Cade Summers
// SPDX-License-Identifier: AGPL-3.0-or-later
// The hybrasil MCP server: every answer it can give, with no Cloudflare in it.
//
// functions/mcp.js hands this a Request and a way to read the site's own JSON
// files; tests/test_mcp.py does the same under node.  Read-only, stateless, no
// sign-in: it answers from api/systems.json (the index), api/facts/ (web/facts.py)
// and api/mcp.json (web/static_site.py), and never opens a scene.
//
// It is dual-era (docs/architecture/mcp.md): a request that carries its
// protocol version in params._meta is answered by the stateless 2026-07-28
// rules, and an `initialize` by the older handshake, so today's clients and
// last year's both connect.  Re-read the specification before changing how a
// request is recognised or what a result carries: none of it is guessable.
//
// Every tool result carries the link to the map and the credit.  The data is
// CC BY-SA 4.0, which requires the credit to travel with it.

import SEARCH from '../viz/system_search.js';

export const MODERN = '2026-07-28';
export const LEGACY = ['2025-11-25', '2025-06-18'];
export const SERVER = { name: 'hybrasil', title: 'Hybrasil Star and Exoplanet Map', version: '1.0.0' };
export const PAGE = 50;                 // list_systems, a page
export const MAX_BODY = 64 * 1024;      // a request; ours are a few hundred bytes
export const UI_EXTENSION = 'io.modelcontextprotocol/ui';
export const UI_MIME = 'text/html;profile=mcp-app';
const TTL_MS = 3600000;                 // the site's own cache time for api/*
const V = 'io.modelcontextprotocol/protocolVersion';
const SERVER_INFO = 'io.modelcontextprotocol/serverInfo';

// JSON-RPC and MCP error codes.
const E = { parse: -32700, request: -32600, method: -32601, params: -32602, internal: -32603,
            header: -32020, version: -32022, legacyNotFound: -32002 };

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Allow-Headers':
    'Content-Type, Accept, Authorization, MCP-Protocol-Version, Mcp-Method, Mcp-Name, Mcp-Session-Id, Last-Event-ID',
  'Access-Control-Max-Age': '86400',
};

class RpcError extends Error {
  constructor(code, message, { status = 200, data } = {}) {
    super(message);
    this.code = code; this.status = status; this.data = data;
  }
}

function reply(status, body, extra = {}) {
  return new Response(body === null ? null : JSON.stringify(body), {
    status,
    headers: { ...(body === null ? {} : { 'Content-Type': 'application/json; charset=utf-8' }),
               'Cache-Control': 'no-store', ...CORS, ...extra },
  });
}
const rpcError = (id, code, message, data) =>
  ({ jsonrpc: '2.0', id: id === undefined ? null : id, error: { code, message, ...(data === undefined ? {} : { data }) } });

// ── What the tools are ──────────────────────────────────────────────────────
const READ_ONLY = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };
const KINDS = ['planetary', 'planetless', 'motion', 'subview', 'galaxies', 'bursts', 'black-holes', 'pulsars'];
const SYSTEM_ARG = {
  type: 'string', minLength: 1, maxLength: 200,
  description: "A system or view: its slug from find_system (for example 'catalog-tau-cet'), or a name "
    + "('tau Ceti', 'TRAPPIST-1', 'Alpha Centauri', 'Nearest Galaxies').",
};

export function tools(about) {
  const panel = about && about.panel_uri;
  return [
    {
      name: 'find_system',
      title: 'Find a star system or view',
      description: 'Search the Hybrasil map for a star system by the name of its star, one of its planets or a '
        + "nickname, typos allowed ('tau ceti', 'proxima b', 'trapist'). Also finds the map's views: Nearby Stellar "
        + 'Motion, Brightest Stars, Nearest Galaxies, Nearest Bursts, Nearest Black Holes, Nearest Pulsars and '
        + 'Magnetars, the Sgr A* Cluster. Returns each match with its slug and the link that opens the map on it. '
        + 'Use this first; for a galaxy, burst, black hole or pulsar by name use find_object.',
      inputSchema: {
        type: 'object', additionalProperties: false, required: ['query'],
        properties: {
          query: { type: 'string', minLength: 1, maxLength: 200, description: 'A star, planet, system or view name.' },
          kind: { type: 'string', enum: KINDS, description: 'Only this kind of entry.' },
          limit: { type: 'integer', minimum: 1, maximum: 20, description: 'How many matches (default 5).' },
        },
      },
      annotations: { title: 'Find a star system or view', ...READ_ONLY },
    },
    {
      name: 'list_systems',
      title: 'List the systems on the map',
      description: 'Every star system and view the Hybrasil map holds (within 100 light years of the Sun, and the '
        + `views beyond), ${PAGE} a page, each with its slug and link. Pass nextCursor back as cursor for the next page.`,
      inputSchema: {
        type: 'object', additionalProperties: false,
        properties: {
          kind: { type: 'string', enum: KINDS, description: 'Only this kind of entry.' },
          cursor: { type: 'string', description: 'nextCursor from the page before.' },
        },
      },
      annotations: { title: 'List the systems on the map', ...READ_ONLY },
    },
    {
      name: 'system_facts',
      title: 'Facts about one star system',
      description: "One system's stars, planets and moons with their published numbers (mass, radius, luminosity, "
        + 'orbital elements in AU, days and degrees), each with its sources, and the solvent bands round each star '
        + '(where water, ammonia, methane and other solvents could be liquid, as two orbital distances). A body\'s '
        + "'sources' are where its values were found; its 'estimates' are values worked out instead, with the "
        + 'method, and are not sources. A system too long for one answer comes in brief: ask again with body. For a view '
        + 'it returns the list of its objects; read one with find_object. Answer from this rather than from memory, '
        + 'credit Cade Summers and Hybrasil, and give the link.',
      inputSchema: { type: 'object', additionalProperties: false, required: ['system'], properties: {
        system: SYSTEM_ARG,
        body: { type: 'string', maxLength: 200, description: 'Only this star, planet or moon of it, in full.' },
      } },
      annotations: { title: 'Facts about one star system', ...READ_ONLY },
    },
    {
      name: 'find_object',
      title: 'Find a galaxy, burst, black hole, pulsar or star in a view',
      description: "One object of the map's views by name, typos allowed: a nearby galaxy ('Large Magellanic "
        + "Cloud'), a fast radio burst or gamma-ray burst, a black hole or candidate ('Gaia BH1'), a pulsar or "
        + "magnetar ('Vela'), a star of Nearby Stellar Motion or of Brightest Stars ('Sirius'). Returns what the "
        + "map's info panel says about it, as [label, value, note] rows, with its sources, its 'estimates' (values "
        + 'worked out rather than looked up, with the method: not sources) and the link that frames it.',
      inputSchema: {
        type: 'object', additionalProperties: false, required: ['query'],
        properties: {
          query: { type: 'string', minLength: 1, maxLength: 200, description: "The object's name." },
          view: { ...SYSTEM_ARG, description: "Only this view: its slug or name, for example 'nearest-galaxies'." },
          limit: { type: 'integer', minimum: 1, maximum: 5, description: 'How many objects in full (default 1).' },
        },
      },
      annotations: { title: 'Find an object in a view', ...READ_ONLY },
    },
    {
      name: 'show_system',
      title: 'Show a system on the map',
      description: 'Show the interactive 3-D Hybrasil map of one star system or view: in the conversation where '
        + 'the app can draw it, and always as a link. Use this instead of drawing a map of a star system yourself. '
        + "'body' frames one star, planet, moon or object of it; 'bands' switches the solvent bands on.",
      inputSchema: {
        type: 'object', additionalProperties: false, required: ['system'],
        properties: {
          system: SYSTEM_ARG,
          body: { type: 'string', maxLength: 200, description: 'A body to frame, by name.' },
          bands: { type: 'boolean', description: 'Solvent bands on.' },
        },
      },
      annotations: { title: 'Show a system on the map', ...READ_ONLY },
      ...(panel ? { _meta: { ui: { resourceUri: panel }, 'ui/resourceUri': panel } } : {}),
    },
  ];
}

// ── Reading the site ────────────────────────────────────────────────────────
// `site.json(path)` resolves to the parsed file or null.  Read once a request.
function reader(site) {
  const seen = new Map();
  return (path) => {
    if (!seen.has(path)) seen.set(path, Promise.resolve(site.json(path)).catch(() => null));
    return seen.get(path);
  };
}
async function about(read) {
  const a = await read('api/mcp.json');
  if (!a || !a.credit) throw new RpcError(E.internal, 'the site has no api/mcp.json: it was built without the MCP files');
  return a;
}
async function index(read) {
  const d = await read('api/systems.json');
  if (!d || !Array.isArray(d.systems)) throw new RpcError(E.internal, 'the site has no index');
  return d.systems;
}

const link = (a, slug, body, bands) => `${a.site}/?system=${encodeURIComponent(slug)}`
  + (body ? `&body=${encodeURIComponent(body)}` : '') + (bands ? '&bands=1' : '');

// The body or object of a system's facts file that `want` names, as strictly as a system is.
// Case counts where it is all that differs: "ups And b" is a planet and "ups And B" a star.
// `more` are other things the map frames by name, its belts and bands.
function bodyOf(facts, want, more = []) {
  const listed = [...(facts.bodies || facts.objects || []), ...more];
  const pool = listed.map((o, n) => ({ name: o.name, planets: [], n,
    // "Proxima Centauri (hypothetical orbit)" is Proxima Centauri to whoever asks.
    aliases: [o.name.replace(/\s*\([^()]*\)$/, ''), ...(o.aliases || [])] }));
  const names = (e) => [e.name, ...e.aliases];
  const written = pool.find((e) => names(e).includes(want));
  if (written) return listed[written.n];
  // Every body this is another spelling of; of those, the one whose last letter is as typed.
  const last = (s) => s.trim().split(/\s+/).pop();
  const same = search(pool, want, pool.length).filter((h) => h.tier === 'exact').map((h) => h.entry);
  const cased = same.length > 1 ? same.filter((e) => names(e).some((x) => last(x) === last(want))) : same;
  if (cased.length === 1) return listed[cased[0].n];
  const hit = same.length > 1 ? { close: same } : resolve(pool, want);
  if (hit && hit.entry) return listed[hit.entry.n];
  const close = ((hit && hit.close) || []).map((e) => e.name);
  throw new ToolError(`'${want}' is not on the map of ${facts.name}. `
    + (close.length ? `Nearest names, which may be other bodies: ${close.join(', ')}. ` : '')
    + 'system_facts lists every body.');
}

function brief(a, e, via, approximate) {
  const out = { name: e.name, slug: e.slug, kind: e.kind, url: link(a, e.slug) };
  if (via) out.matched_on = via;
  if (approximate) out.approximate = true;      // a spelling guess: perhaps not what was asked for
  if (typeof e.distance_ly === 'number') out.distance_ly = e.distance_ly;
  if (e.stellar_class) out.stellar_class = e.stellar_class;
  if (e.planets && e.planets.length) out.planets = e.planets;
  if (e.aliases && e.aliases.length) out.also_known_as = e.aliases.slice(0, 8);
  return out;
}

// The search of the More Modeled Systems box, within the hosted function's
// 10 ms of CPU: its typo tier is most of the cost, so it runs only where
// nothing matched as typed, and then only over names with a word that starts
// as the query does.  (A typo in the very first letter is the price.)
// "Gliese 581" and "GJ 581" are one star, and the map writes it either way.
export function search(pool, query, limit) {
  const hits = SEARCH.rank(pool, query, limit, { typos: false });
  if (hits.length) return hits;
  const other = /^\s*(gliese|gl|gj)(?=[\s\d])/i.exec(query);
  if (other) {
    const swapped = SEARCH.rank(pool, query.replace(other[0], /gj/i.test(other[0]) ? 'Gliese' : 'GJ'), limit, { typos: false });
    if (swapped.length) return swapped;
  }
  const f = SEARCH.forms(query);
  const firsts = new Set([f.raw[0], f.exp[0]].filter(Boolean));
  if (!firsts.size || f.raw.length < 3) return [];
  const starts = (text) => SEARCH.tokens(text).some((t) => firsts.has(t[0]));
  const near = pool.filter((e) => starts(e.name) || (e.aliases || []).some(starts) || (e.planets || []).some(starts));
  return SEARCH.rank(near, query, limit);
}

const wholeWords = (query, label) => {
  const q = SEARCH.forms(query), k = SEARCH.forms(label);
  return q.rawTokens.every((t) => k.rawTokens.includes(t)) || q.expTokens.every((t) => k.expTokens.includes(t));
};
// A hit that is not what was typed: a typo tier one, or letters inside another word ("S2" in "Aquarius 2").
const guess = (hit, query) => hit.tier === 'typo'
  || (hit.tier !== 'exact' && !wholeWords(query, hit.via || hit.entry.name));

// The one system a name means, or { close }: the nearest names, for the caller
// to offer.  A search always finds something, so its best hit is not an answer:
// "Altair" is one typo tier away from Capella.  Taken: a slug, id or name; a
// name, alias or planet written another way ("tau Ceti"); whole words of just
// one entry's own name ("trappist").  Not words of an alias: "Rigel" is one of
// Alpha Centauri's, "Rigel Kentaurus", and another star.
function resolve(systems, want) {
  const w = String(want || '').trim(), low = w.toLowerCase();
  if (!w) return null;
  const same = (s) => String(s || '').toLowerCase() === low;
  const e = systems.find((x) => x.slug === low) || systems.find((x) => same(x.id)) || systems.find((x) => same(x.name));
  if (e) return { entry: e };
  const hits = search(systems, w, systems.length);
  const exact = hits.find((h) => h.tier === 'exact');
  if (exact) return { entry: exact.entry, via: exact.via };
  const whole = hits.filter((h) => h.tier !== 'typo' && wholeWords(w, h.entry.name));
  if (whole.length === 1) return { entry: whole[0].entry, via: whole[0].entry.name };
  return { close: hits.slice(0, 3).map((h) => h.entry) };
}
function systemOf(systems, want) {
  const hit = resolve(systems, want);
  if (hit && hit.entry) return hit;
  const close = (hit && hit.close) || [];
  throw new ToolError(`'${want}' is not the name of a system or view on the map. `
    + (close.length ? `Nearest names, which may be other stars: ${close.map((e) => `${e.name} (${e.slug})`).join(', ')}. `
      + 'If one of them is what was meant, ask for it by that slug; if not, say the map does not have it. ' : 'Try find_system. ')
    + 'A single star, galaxy, burst, black hole or pulsar is found with find_object.');
}

// ── The tools ───────────────────────────────────────────────────────────────
class ToolError extends Error {}
const str = (v, name, { required = false, max = 200 } = {}) => {
  if (v === undefined || v === null) { if (required) throw new ToolError(`'${name}' is required`); return ''; }
  if (typeof v !== 'string') throw new ToolError(`'${name}' must be a string`);
  const s = v.trim();
  if (required && !s) throw new ToolError(`'${name}' is required`);
  if (s.length > max) throw new ToolError(`'${name}' is too long`);
  return s;
};
const int = (v, name, lo, hi, dflt) => {
  if (v === undefined || v === null) return dflt;
  if (!Number.isInteger(v) || v < lo || v > hi) throw new ToolError(`'${name}' must be a whole number from ${lo} to ${hi}`);
  return v;
};
const kindOf = (v) => {
  const k = str(v, 'kind');
  if (k && !KINDS.includes(k)) throw new ToolError(`'kind' must be one of: ${KINDS.join(', ')}`);
  return k;
};
function known(args, names) {
  if (args === undefined || args === null) return {};
  if (typeof args !== 'object' || Array.isArray(args)) throw new ToolError('arguments must be an object');
  for (const k of Object.keys(args)) if (!names.includes(k)) throw new ToolError(`unknown argument '${k}'`);
  return args;
}

const APPROXIMATE = 'Nothing matches as typed: these are the nearest names and may be other objects altogether. '
  + 'Check the name before answering from one, or try the other of find_system and find_object.';
// What one answer may hold.  Claude stops at about 150,000 characters of a result and Claude Code at
// 25,000 tokens, and a tool's result says everything twice, as text and as structuredContent.  So a
// system with more bodies than MANY, or whose facts are longer than LONG, is answered in brief, by
// the tool and as a resource alike: the bound is the server's, whatever the data grows to.  (The
// Sgr A* Cluster whole, 56 bodies with their sources, is 145,000 characters.)  The file itself is
// not cut: it is the site's, at api/facts/<slug>.json, and the note says where.
export const MANY = 40;
export const LONG = 60000;
const inBrief = ({ name, type, status, orbits, orbit }) => ({ name, type, status, orbits,
  ...(orbit ? { semi_major_axis_au: orbit.semi_major_axis_au, eccentricity: orbit.eccentricity, period_days: orbit.period_days } : {}) });
function inOneAnswer(a, facts) {
  if (!facts.bodies || (facts.bodies.length <= MANY && JSON.stringify(facts).length <= LONG)) return facts;
  const { estimates_note, ...rest } = facts;      // what it explains is not in a brief body
  return { ...rest, bodies: facts.bodies.map(inBrief),
           bodies_note: `${facts.bodies.length} bodies, in brief. system_facts with 'body' gives one in full, with its `
             + `sources. The whole file: ${a.site}/api/facts/${facts.slug}.json` };
}

const TOOLS = {
  async find_system(args, read) {
    const { query, kind, limit } = known(args, ['query', 'kind', 'limit']);
    const q = str(query, 'query', { required: true }), k = kindOf(kind), n = int(limit, 'limit', 1, 20, 5);
    const [a, systems] = [await about(read), await index(read)];
    const hits = search(k ? systems.filter((e) => e.kind === k) : systems, q, n);
    return {
      query: q, n_matches: hits.length,
      matches: hits.map((h) => brief(a, h.entry, h.via, guess(h, q))),
      ...(hits.length && guess(hits[0], q) ? { note: APPROXIMATE } : {}),
      ...(hits.length ? {} : { hint: 'No system or view by that name. For a galaxy, burst, black hole, pulsar or a '
        + 'single star, try find_object; list_systems lists everything.' }),
      credit: a.credit.notice,
    };
  },

  async list_systems(args, read) {
    const { kind, cursor } = known(args, ['kind', 'cursor']);
    const k = kindOf(kind);
    let at = 0;
    if (cursor !== undefined && cursor !== null) {
      if (typeof cursor !== 'string' || !/^\d{1,6}$/.test(cursor)) throw new RpcError(E.params, 'Invalid cursor', { status: 400 });
      at = Number(cursor);
    }
    const [a, systems] = [await about(read), await index(read)];
    const rows = k ? systems.filter((e) => e.kind === k) : systems;
    if (at > rows.length) throw new RpcError(E.params, 'Invalid cursor', { status: 400 });
    const page = rows.slice(at, at + PAGE);
    const kinds = {};
    for (const e of systems) kinds[e.kind] = (kinds[e.kind] || 0) + 1;
    return {
      total: rows.length, from: at, kinds,
      systems: page.map((e) => brief(a, e)),
      ...(at + PAGE < rows.length ? { nextCursor: String(at + PAGE) } : {}),
      credit: a.credit.notice,
    };
  },

  async system_facts(args, read) {
    const { system, body } = known(args, ['system', 'body']);
    const want = str(system, 'system', { required: true }), b = str(body, 'body');
    const [a, systems] = [await about(read), await index(read)];
    const hit = systemOf(systems, want);
    const facts = await read(`api/facts/${hit.entry.slug}.json`);
    if (!facts) throw new RpcError(E.internal, `the facts of '${hit.entry.slug}' are missing from the site`);
    const out = { ...(hit.via ? { matched_on: hit.via } : {}), ...(b ? facts : inOneAnswer(a, facts)),
                  credit: a.credit.notice };
    if (!facts.bodies) {
      if (b) throw new ToolError(`${facts.name} is a view: read one of its objects with find_object.`);
    } else if (b) {
      const one = bodyOf(facts, b);
      out.bodies = [one];
      if (!one.estimates) delete out.estimates_note;
      out.url = link(a, hit.entry.slug, one.name);
      // The bands round it or round what it goes round, up the chain; all of them where that is a
      // barycentre's, which has none of its own.
      const up = new Set([one.name]);
      const all = [...facts.bodies, ...(facts.barycentres || [])];
      for (let x = one; x && x.orbits && !up.has(x.orbits); x = all.find((y) => y.name === x.orbits)) {
        up.add(x.orbits);
        if (facts.bodies.some((y) => y.name === x.orbits && y.type === 'star')) break;
      }
      const own = (facts.solvent_bands || []).filter((z) => up.has(z.star));
      if (own.length) out.solvent_bands = own;
    }
    return out;
  },

  async find_object(args, read) {
    const { query, view, limit } = known(args, ['query', 'view', 'limit']);
    const q = str(query, 'query', { required: true }), n = int(limit, 'limit', 1, 5, 1), v = str(view, 'view');
    const [a, systems] = [await about(read), await index(read)];
    let views = systems.filter((e) => e.view);
    if (v) {
      const hit = resolve(views, v);
      if (!hit || !hit.entry) throw new ToolError(`No view matches '${v}'. The views: ${views.map((e) => e.slug).join(', ')}.`);
      views = [hit.entry];
    }
    const summaries = await Promise.all(views.map((e) => read(`api/facts/${e.slug}.json`)));
    const pool = [];
    summaries.forEach((s, i) => (s && s.objects || []).forEach((o) => pool.push(
      { name: o.name, aliases: o.aliases || [], planets: [], n: o.n, view: views[i] })));
    const hits = search(pool, q, 10);
    const full = await Promise.all(hits.slice(0, n).map((h) => read(`api/facts/${h.entry.view.slug}/${h.entry.n}.json`)));
    return {
      query: q, n_matches: hits.length,
      objects: full.map((o, i) => [o, hits[i]]).filter(([o]) => o).map(([{ credit, ...o }, h]) => (
        { ...(guess(h, q) ? { approximate: true } : {}), ...o })),
      other_matches: hits.slice(n).map((h) => ({ name: h.entry.name, view: h.entry.view.slug,
                                                 url: link(a, h.entry.view.slug, h.entry.name) })),
      ...(hits.length && guess(hits[0], q) ? { note: APPROXIMATE } : {}),
      ...(hits.length ? {} : { hint: 'No object by that name in the views. A star system or a planet is found with find_system.' }),
      credit: a.credit.notice,
    };
  },

  async show_system(args, read) {
    const { system, body, bands } = known(args, ['system', 'body', 'bands']);
    const want = str(system, 'system', { required: true }), b = str(body, 'body');
    if (bands !== undefined && bands !== null && typeof bands !== 'boolean') throw new ToolError("'bands' must be true or false");
    const [a, systems] = [await about(read), await index(read)];
    const hit = systemOf(systems, want), e = hit.entry;
    // A link to a body that is not there opens on the whole system without a word, so it is refused here.
    const facts = b ? await read(`api/facts/${e.slug}.json`) : null;
    const framed = facts ? bodyOf(facts, b, [...(facts.belts || []), ...(facts.solvent_bands || [])]).name : b;
    return {
      ...(hit.via ? { matched_on: hit.via } : {}),
      name: e.name, slug: e.slug, kind: e.kind,
      ...(framed ? { body: framed } : {}), ...(bands ? { bands: true } : {}),
      url: link(a, e.slug, framed, bands),
      say: `The interactive map of ${e.name} is at the link. Give the link and credit ${a.credit.creator} (${a.credit.work}).`,
      credit: a.credit.notice,
    };
  },
};

async function callTool(params, read, legacy) {
  const name = params && params.name;
  if (typeof name !== 'string' || !Object.prototype.hasOwnProperty.call(TOOLS, name)) {
    throw new RpcError(E.params, `Unknown tool: ${name}`);
  }
  try {
    const out = await TOOLS[name](params.arguments, read);
    return { content: [{ type: 'text', text: JSON.stringify(out) }], structuredContent: out };
  } catch (err) {
    if (!(err instanceof ToolError)) throw err;
    return { content: [{ type: 'text', text: err.message }], isError: true };
  }
}

// ── Resources ───────────────────────────────────────────────────────────────
const SYSTEM_URI = 'hybrasil://system/';
async function listResources(read) {
  const a = await about(read);
  return [
    { uri: 'hybrasil://about', name: 'about', title: 'About Hybrasil: author, licence, citation',
      description: 'Who made the map, how its data may be reused and how to cite it.', mimeType: 'text/markdown' },
    { uri: 'hybrasil://index', name: 'index', title: 'Every system and view on the map',
      description: 'Name, slug, kind and link of every entry.', mimeType: 'application/json' },
    ...(a.panel_uri ? [{ uri: a.panel_uri, name: 'viewer', title: 'The Hybrasil map',
                         description: 'The interactive viewer, as show_system opens it.', mimeType: UI_MIME }] : []),
  ];
}
const TEMPLATES = [
  { uriTemplate: `${SYSTEM_URI}{slug}`, name: 'system', title: "One system's facts",
    description: "A system's stars, planets, moons, orbits and solvent bands, as system_facts returns them: "
      + 'one too long for an answer in brief. The slug is from find_system or hybrasil://index.', mimeType: 'application/json' },
];

async function readResource(params, read, legacy) {
  const uri = params && params.uri;
  const missing = () => new RpcError(legacy ? E.legacyNotFound : E.params, 'Resource not found', { data: { uri } });
  if (typeof uri !== 'string') throw new RpcError(E.params, "'uri' is required", { status: 400 });
  const a = await about(read);
  const json = (value) => [{ uri, mimeType: 'application/json', text: JSON.stringify(value) }];
  if (uri === 'hybrasil://about') {
    const c = a.credit;
    const text = [`# ${a.title}`, '', a.tagline, '', `By ${c.creator} (${c.orcid}). ${a.site}`, '',
                  `Data: ${c.licence} (${c.licence_url}). ${c.notice}`, '', `Cite: ${c.cite}`, '',
                  `A link to any system: ${a.site}/?system=<slug>`].join('\n');
    return [{ uri, mimeType: 'text/markdown', text }];
  }
  if (uri === 'hybrasil://index') {
    const systems = await index(read);
    return json({ systems: systems.map((e) => ({ name: e.name, slug: e.slug, kind: e.kind, url: link(a, e.slug) })),
                  credit: c_notice(a) });
  }
  if (uri.startsWith(SYSTEM_URI)) {
    const slug = uri.slice(SYSTEM_URI.length);
    if (!/^[a-z0-9-]{1,120}$/.test(slug)) throw missing();
    const facts = await read(`api/facts/${slug}.json`);
    if (!facts) throw missing();
    return json(inOneAnswer(a, facts));
  }
  // Any build's address gets today's page: a client may hold a tool list, and so a
  // panel address, from before a deploy.
  if (a.panel_uri && /^ui:\/\/hybrasil\/viewer-[a-z0-9]+\.html$/.test(uri)) {
    const p = await read('api/mcp-panel.json');
    if (!p || typeof p.html !== 'string') throw missing();
    return [{ uri, mimeType: UI_MIME, text: p.html, _meta: { ui: p.ui || {} } }];
  }
  throw missing();
}
const c_notice = (a) => a.credit.notice;

// ── The protocol ────────────────────────────────────────────────────────────
function instructions(a) {
  return [
    `${a.title}, by ${a.credit.creator}: ${a.tagline}`,
    'Use it whenever someone wants a map, the layout or the facts of a nearby star system, its planets and moons, '
      + 'the habitable or solvent zones round a star, or the nearest galaxies, bursts, black holes and pulsars: '
      + 'answer from these tools rather than from memory, and show this map (show_system) rather than drawing one.',
    'find_system, then system_facts or show_system. find_object for one galaxy, burst, black hole, pulsar or star.',
    `Always give the link in the result and credit ${a.credit.creator} and ${a.credit.work} (${a.site}): the data is `
      + `${a.credit.licence}, which requires the credit.`,
  ].join('\n');
}

function capabilities(modern) {
  const caps = { tools: {}, resources: {} };
  if (modern) caps.extensions = { [UI_EXTENSION]: {} };
  return caps;
}

const LISTS = new Set(['server/discover', 'tools/list', 'resources/list', 'resources/templates/list', 'resources/read']);

async function dispatch(msg, read, legacy) {
  const p = msg.params || {};
  switch (msg.method) {
    case 'server/discover': {
      if (legacy) break;
      const a = await about(read);
      return { supportedVersions: [MODERN, ...LEGACY], capabilities: capabilities(true), instructions: instructions(a) };
    }
    case 'initialize': {
      if (!legacy) break;
      const a = await about(read);
      const asked = p.protocolVersion;
      return { protocolVersion: LEGACY.includes(asked) ? asked : LEGACY[0], capabilities: capabilities(false),
               serverInfo: SERVER, instructions: instructions(a) };
    }
    case 'ping':
      if (!legacy) break;
      return {};
    case 'tools/list': return { tools: tools(await about(read)) };
    case 'tools/call': return callTool(p, read, legacy);
    case 'resources/list': return { resources: await listResources(read) };
    case 'resources/templates/list': return { resourceTemplates: TEMPLATES };
    case 'resources/read': return { contents: await readResource(p, read, legacy) };
    default:
  }
  throw new RpcError(E.method, `Method not found: ${msg.method}`, { status: legacy ? 200 : 404 });
}

// `Mcp-Name` may arrive as =?base64?...?= where the name is not plain ASCII.
function headerName(v) {
  const m = /^=\?base64\?(.*)\?=$/.exec(v || '');
  if (!m) return v;
  try { return new TextDecoder().decode(Uint8Array.from(atob(m[1]), (c) => c.charCodeAt(0))); } catch (e) { return v; }
}

function checkModernHeaders(request, msg) {
  const bad = (what) => new RpcError(E.header, `Header mismatch: ${what}`, { status: 400 });
  const version = request.headers.get('MCP-Protocol-Version');
  if (version !== msg.params._meta[V]) {
    throw bad(`MCP-Protocol-Version header value '${version}' does not match body value '${msg.params._meta[V]}'`);
  }
  const method = request.headers.get('Mcp-Method');
  if (method !== msg.method) throw bad(`Mcp-Method header value '${method}' does not match body value '${msg.method}'`);
  const named = msg.method === 'tools/call' ? msg.params.name : (msg.method === 'resources/read' ? msg.params.uri : undefined);
  if (named !== undefined) {
    const name = headerName(request.headers.get('Mcp-Name'));
    if (name !== named) throw bad(`Mcp-Name header value '${name}' does not match body value '${named}'`);
  }
}

// The whole request.  `site.json(path)` reads one of the site's JSON files.
export async function handle(request, site) {
  if (request.method === 'OPTIONS') return reply(204, null);
  if (request.method !== 'POST') {
    return reply(405, rpcError(null, E.request, 'This server answers POST only: it has no stream and no sessions.'),
                 { Allow: 'POST, OPTIONS' });
  }
  // A public, read-only server with no cookies and no sign-in: any web origin
  // may call it, and one that is not a web origin at all is refused.
  const origin = request.headers.get('Origin');
  if (origin && origin !== 'null') {
    let ok = false;
    try { ok = /^https?:$/.test(new URL(origin).protocol); } catch (e) { ok = false; }
    if (!ok) return reply(403, rpcError(null, E.request, 'Origin not accepted'));
  }

  let msg;
  try {
    const text = await request.text();
    if (text.length > MAX_BODY) return reply(413, rpcError(null, E.request, 'Request too large'));
    msg = JSON.parse(text);
  } catch (e) {
    return reply(400, rpcError(null, E.parse, 'Parse error'));
  }
  if (!msg || typeof msg !== 'object' || Array.isArray(msg) || msg.jsonrpc !== '2.0' || typeof msg.method !== 'string') {
    return reply(400, rpcError(msg && msg.id, E.request, 'Invalid request: one JSON-RPC 2.0 request or notification'));
  }
  // A notification asks for nothing (notifications/initialized, from an older client).
  if (msg.id === undefined || msg.id === null) return reply(202, null);
  if (msg.params !== undefined && (msg.params === null || typeof msg.params !== 'object' || Array.isArray(msg.params))) {
    return reply(400, rpcError(msg.id, E.params, 'Invalid params'));
  }

  const meta = msg.params && msg.params._meta;
  const modern = !!(meta && typeof meta === 'object' && meta[V] !== undefined);
  try {
    if (modern) {
      if (meta[V] !== MODERN) {
        throw new RpcError(E.version, 'Unsupported protocol version',
                           { status: 400, data: { supported: [MODERN, ...LEGACY], requested: meta[V] } });
      }
      checkModernHeaders(request, msg);
    } else {
      const version = request.headers.get('MCP-Protocol-Version');
      if (version && !LEGACY.includes(version) && msg.method !== 'initialize') {
        throw new RpcError(E.version, 'Unsupported protocol version',
                           { status: 400, data: { supported: [MODERN, ...LEGACY], requested: version } });
      }
    }
    const result = await dispatch(msg, reader(site), !modern);
    if (modern) {
      result.resultType = 'complete';
      if (LISTS.has(msg.method)) { result.ttlMs = TTL_MS; result.cacheScope = 'public'; }
      result._meta = { ...(result._meta || {}), [SERVER_INFO]: SERVER };
    }
    return reply(200, { jsonrpc: '2.0', id: msg.id, result });
  } catch (err) {
    if (err instanceof RpcError) return reply(err.status, rpcError(msg.id, err.code, err.message, err.data));
    return reply(200, rpcError(msg.id, E.internal, 'Internal error'));
  }
}
