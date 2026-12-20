# The MCP connector

How an AI assistant uses hybrasil instead of drawing its own map: a read-only MCP server at
`/mcp` on the hosted site, the facts files it answers from, the link to every system, and the
viewer as a panel in the conversation. Goal and routes: `TODO.md`, "ai-agent-accessibility".

## What the design rests on (looked up 15 Dec 2026)

Nothing here was taken from memory: the protocol changed under it in 2026. Re-check before
changing the server.

### The protocol

- **Current revision: `2026-07-28`**
  ([versioning](https://modelcontextprotocol.io/specification/versioning),
  [schema](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/schema/2026-07-28/schema.ts)).
  It is stateless: no `initialize`, no sessions, no `ping`, no GET stream. Every request carries
  its version in `params._meta["io.modelcontextprotocol/protocolVersion"]` and in the
  `MCP-Protocol-Version` header; `server/discover` is mandatory and replaces `initialize`.
- **Older clients still open with `initialize`** (2025-11-25 and earlier), so the server is
  *dual-era*: a request with the modern `_meta` is answered the modern way, an `initialize`
  selects the legacy answers. Legacy versions accepted: `2025-11-25`, `2025-06-18`. Not
  `2025-03-26`, which would oblige it to take JSON-RPC batches.
- **Transport** ([Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)):
  one endpoint, POST of one JSON-RPC request or notification, answered as plain
  `application/json`. A notification gets `202` with no body. GET and DELETE get `405`.
  `Mcp-Session-Id` is ignored and never sent.
- **Modern-only rules:** every result has `resultType: "complete"`; `server/discover`, the list
  methods and `resources/read` also have `ttlMs` and `cacheScope`; `serverInfo` is in
  `result._meta["io.modelcontextprotocol/serverInfo"]`. Headers `Mcp-Method` and (for
  `tools/call`, `resources/read`) `Mcp-Name` must match the body, else HTTP 400 and `-32020`.
  Unknown method: HTTP 404 and `-32601`. Unsupported version: HTTP 400 and `-32022` with
  `data.supported`. Resource not found: `-32602` (legacy: `-32002`).
- **Errors:** an unknown tool is a protocol error (`-32602`); bad arguments are a result with
  `isError: true`.
- **No sign-in is allowed:** authorization is optional in the spec, and Claude and ChatGPT both
  offer "no authentication" for a custom connector
  ([Claude](https://claude.com/docs/connectors/building/authentication),
  [ChatGPT](https://developers.openai.com/apps-sdk/deploy/connect-chatgpt)).
- **Limits on a result:** about 150,000 characters in Claude and Claude Desktop, 25,000 tokens
  in Claude Code; server instructions are cut at 4,096 characters in Claude Code. The server keeps
  to them itself, whatever a facts file holds ("The server", "One answer").
- **For a directory listing later:** every tool needs a `title` and `readOnlyHint`; OpenAI also
  wants `destructiveHint` and `openWorldHint` stated.

### The panel (MCP Apps)

- Specification: [SEP-1865, stable 2026-01-26](https://github.com/modelcontextprotocol/ext-apps).
  Claude (web, desktop, mobile) and ChatGPT both render it
  ([ChatGPT](https://developers.openai.com/plugins/build/chatgpt-ui)); Claude Code does not,
  and shows the tool's text.
- A UI resource is `ui://...`, MIME type `text/html;profile=mcp-app`. A tool points at it with
  `_meta.ui.resourceUri`. A client says it renders panels with the extension
  `io.modelcontextprotocol/ui` in its capabilities.
- The panel runs in a sandboxed iframe on the host's own origin, with everything external
  blocked unless the resource declares it: `_meta.ui.csp.resourceDomains` (scripts, images)
  and `connectDomains` (fetch). Every URL in the panel must be absolute.
- **Framing hybrasil.app inside the panel is not an option**: Claude blocks `frameDomains` for
  custom and community connectors
  ([embedded sites](https://claude.com/docs/connectors/building/mcp-apps/embedded-sites.md)).
  So the panel is the viewer itself, loading its scripts and scenes from declared domains.
- The panel talks to its host by `postMessage` JSON-RPC: it sends `ui/initialize`, then
  `ui/notifications/initialized`, and receives `ui/notifications/tool-input` and
  `ui/notifications/tool-result`. It must be initialised within 15 seconds in Claude, so it
  says so before it loads a scene. `ui/open-link` opens a link; `window.open` does nothing.
- Importmaps are documented by neither host, so the panel imports three.js by absolute URL.
- A scene cannot ride in the tool result (the 150,000 characters above): `show_system` passes
  the slug, and the panel fetches the scene from the site.
- Inline height is capped by the host; full screen needs a click in the panel.
- Local test host: `examples/basic-host` in the ext-apps repository
  (`SERVERS='["http://localhost:8788/mcp"]' npm start`). Its sandbox is looser than Claude's,
  so a pass there is not a pass in Claude.

### Cloudflare Pages

- `functions/mcp.js` answers `/mcp` for every method through `onRequest`
  ([routing](https://developers.cloudflare.com/pages/functions/routing/)).
- A function reads the site's own files with `env.ASSETS.fetch(new URL(path, request.url))`
  ([API](https://developers.cloudflare.com/pages/functions/api-reference/)). A missing file can
  come back as the front page with status 200, so the content type is checked.
- `_headers` does **not** apply to a function's own response: the function sets its headers.
- **Free plan: 10 ms of CPU per request** ([limits](https://developers.cloudflare.com/workers/platform/limits/)).
  Waiting on a fetch does not count, parsing does. So the function never parses a scene or a
  whole view: a view's objects are one small file each.
- 20,000 files a site and 25 MiB a file on the free plan
  ([limits](https://developers.cloudflare.com/pages/platform/limits/)).

## What is built

```
an assistant  --POST /mcp-->  functions/mcp.js  -->  hybrasil/web/mcp_core.js
                                                       reads, from the site's own files:
                                                         api/systems.json          the index (each entry has a slug)
                                                         api/facts/<slug>.json     one system, or one view's summary
                                                         api/facts/<slug>/<n>.json one object of a view
                                                         api/mcp.json              title, site, credit, the panel's URI
                                                         api/mcp-panel.json        the panel's page
```

| File | What it is |
|---|---|
| `hybrasil/web/links.py` | `slug()`, `slugs()`, `system_url()`: the one place an id becomes a slug or a link |
| `hybrasil/web/facts.py` | `system_facts()`, `view_facts()`, `credit()`: the facts files |
| `hybrasil/web/mcp_core.js` | the whole server: protocol, tools, resources. No Cloudflare in it |
| `functions/mcp.js` | the Cloudflare Pages Function: hands `mcp_core.handle()` the request and a reader of the site's files |
| `hybrasil/web/mcp_panel.py`, `mcp_panel.js` | the panel's page and its half of the conversation with its host |
| `hybrasil/web/static_site.py` | writes all of the files above into the site (`write_mcp_files()`, and the facts beside each scene) |

Nothing is deployed separately: the function ships with the site, as
`functions/api/suggestions.js` does. It has no binding but the site's assets, no
secret, no database and no sign-in, and it cannot write anything.

## A link to every system

`https://hybrasil.app/?system=<slug>` opens the map on one system or view, with no
intro and no random pick; `&body=<name>` frames one body and `&bands=1` switches
the bands on. The slug is the scene file's name (`catalog:tau Cet` is
`catalog-tau-cet`), and the viewer also takes an id, a name or an alias. See
`web-app.md`, "Links". Every answer the server gives carries such a link.

## Facts files

A scene is what the viewer draws from, 0.4 to 3.4 MB a system. A facts file is
what the system *is*, a few kilobytes:

- **A star system** (`system_facts()`): `bodies`, each with its type, status,
  what it orbits, mass, radius, luminosity, its orbit (AU, days, degrees), its
  sources and its estimates; `solvent_bands`, each the two orbital distances round one star, or
  `liquid: false` where the solvent has no liquid phase at the pressure the bands
  were built at, which the note states; the description; the link; the credit.
  `orbits` and `star` give the name the file itself lists. A barycentre is not a
  body: they are in `barycentres`, because other bodies' `orbits` name them. A body
  with info-panel rows of its own (the Sgr A* Cluster's) brings them as `rows`, and
  its type from them. It is read from the same
  `StarSystem` the scene was drawn from (`SystemLibrary._system()`), so the two
  cannot disagree.
- **A view** (`view_facts()`): a summary with the name of every object, and one
  file an object, holding what the info panel says about it as `[label, value,
  note]` rows. One file each because of the 10 ms above: Nearby Stellar Motion's
  objects are a megabyte together.
- **Rules:** a missing value is left out, never written as null or 0. That includes
  what the drawing had to make up: a loader names those elements in
  `KeplerianElements.assumed`, the facts file leaves them out and lists them in the
  orbit's `not_measured`. A pair with no orbit has `projected_separation_au` in place
  of a semi-major axis (`KeplerianElements.projected`). An angle to a companion's
  orbit is `mutual_inclination_deg`, and the info panel's notes on a mass, period or
  tilt ("minimum mass") come along. **A new loader or built-in
  that fills in an element must mark it.** Not caught: an eccentricity of 0 that
  `data/four_plus_stars/infer.py` gave a close pair with a published orbit. Every file
  carries `credit` (author, ORCID, licence, citation, notice); the data is CC BY-SA
  4.0, which requires it.
- **A source is where a value was found; an estimate is not one** (19 Dec 2026). The
  info panel's list holds both, the second kind marked by a third item and drawn as
  a footnote (`sources.md`, "Wikipedia values and estimates"). A reader of JSON has no
  footnote, and over a third of the entries are the second kind (10,971 of 28,950), so
  `_sources()` gives them apart: `sources` is `[label, url]` pairs and nothing else, `estimates` is
  `{values, method, url}` for each value that was worked out. A file that holds any
  says what they are in `estimates_note`, and so do the two tools' descriptions.
- **A facts file is not capped.** It is the site's data, read by other programs as well
  as by the server, and the largest (the Sgr A* Cluster, 56 bodies) is 145,000
  characters, 92,000 of them sources and estimates. What is bounded is what the
  server says.

`--serve` serves the same at `/api/facts/<slug>.json` and
`/api/facts/<slug>/<n>.json`, and both indexes carry `slug` and `facts_url`.

## The server

- **Dual-era.** `handle()` takes a request with
  `params._meta["io.modelcontextprotocol/protocolVersion"]` as modern (stateless,
  headers checked against the body, `resultType` and cache fields on the result)
  and anything else as legacy (`initialize`, `ping`). `server/discover` is modern
  only, `initialize` and `ping` legacy only.
- **Tools**, all read-only, each with a `title` and the four annotation hints:

  | Tool | Answers |
  |---|---|
  | `find_system(query, kind?, limit?)` | ranked systems and views, by star, planet or nickname |
  | `list_systems(kind?, cursor?)` | the index, 50 a page |
  | `system_facts(system, body?)` | the facts file, by slug or name; one body of it; a long one in brief |
  | `find_object(query, view?, limit?)` | one object of a view, in full; other matches by name |
  | `show_system(system, body?, bands?)` | the link, and the panel |

- **Every result** is `structuredContent` plus the same JSON as text, and ends
  with the link and `credit`.
- **A bad argument** is a result with `isError: true`, which the model can read
  and correct; an unknown tool is a protocol error.
- **Resources:** `hybrasil://about`, `hybrasil://index`, the template
  `hybrasil://system/{slug}`, and the panel.
- **One answer** (`inOneAnswer()`, 19 Dec 2026). A system of more than 40 bodies
  (`MANY`), or whose facts are longer than 60,000 characters (`LONG`), is answered in
  brief: each body's name, type, status, what it orbits and three orbital elements,
  and a `bodies_note` that says how to read one in full (`system_facts` with `body`)
  and where the whole file is. The tool and the `hybrasil://system/{slug}` resource
  give the same answer, so neither can pass a limit the other keeps. 60,000 because a
  tool's result says everything twice, as text and as `structuredContent`. The count
  alone was the rule until the sources grew: it bounded the Sgr A* Cluster and nothing
  else, and a resource read of that file was 141,000 characters.
- **A search hit is not an answer.** `resolve()` takes a slug, an id, a name, alias
  or planet (in either spelling), or whole words of just one entry's own name.
  Anything looser is an `isError` result that offers the nearest names: "Altair" used
  to come back as Capella. A `body` is held to the same rule (`bodyOf()`).
  `find_system` and `find_object` mark a match `approximate` unless it is exact or
  whole words of the name: "S2" is also letters of "Aquarius 2".
- **Search** is `system_search.js`'s ranking, the More Modeled Systems box's. Its
  typo tier is most of its cost (8 to 46 ms over the views' 1,438 names), so
  `search()` asks for it only when nothing matched as typed, and then only over
  names with a word starting as the query does. Measured under node, 15 Dec 2026:
  2 to 7 ms a search, 10 to 15 ms when the typo tier runs. **That last figure is
  over the free plan's 10 ms.** Watch the function's CPU errors (1102) once it is
  live; the fix, if it is needed, is a prefix index written at build time. Measured
  again on 19 Dec 2026 over the whole site (589 systems, 1,437 objects), a whole call
  by the clock, files read and parsed: `find_system` and `find_object` 4 to 8 ms,
  12 ms at worst; `list_systems`, `system_facts` and `show_system` under 2 ms.
- **Origins:** any web origin may call it. It is public and read-only, with no
  cookie and no sign-in, and a panel's origin is its host's.

## The panel

`show_system` carries `_meta.ui.resourceUri`, a `ui://hybrasil/viewer-<hash>.html`
resource: the web app's own viewer page in its embedded layout
(`mcp_panel.panel_html()`), every URL absolute, with `mcp_panel.js` ahead of the
viewer. The hash is of the page, because a host caches a panel by its URI. The server
answers any `viewer-<hash>` with today's page, for a client whose tool list is older
than the last deploy.

- **Embedded layout** (`EMBED` in `three_viewer.js`; `?embed=1` on the site is the
  same): the phone's layout at any size, no intro, no opening picture, no featured
  row, no More Modeled Systems, no Suggest Changes (the info panel's button included),
  and no music or control for it: an embedded page is a figure in someone else's, and
  a click on it must not start a sound there (`MUSIC` is null under `EMBED`; the panel's
  page is built without the tracks as well). A star system opens playing, as it does on
  the site (`three-renderer.md`, rule 0c). The credit becomes "Hybrasil ·
  created by … · open the full map", which in a panel asks the host to open the
  link (`ui/open-link`). Every other web link in a panel goes the same way, the info
  panel's sources among them.
- **Which system:** the panel waits for `ui/notifications/tool-result` and opens
  `structuredContent.slug` (`PANEL.wanted()`, then `linkedSystem()` and
  `applyLink()`, the link's own path). After eight seconds without one it uses
  the tool's arguments. A result that came before the viewer was listening is used at
  once.
- **When it cannot:** a failed call, a name that is not on the map or a scene that
  will not load puts up a notice (`openPanelTarget()`) and opens nothing. It never
  falls back to another system, as the site does.
- **What it may load:** `ui.csp` declares the site (`connectDomains`, and
  `resourceDomains` for the sky) and `cdn.jsdelivr.net` (three.js). `_headers`
  sends `Access-Control-Allow-Origin: *` on `api/` and `sky/` for it.
- **`ui.domain` is not set.** Claude and ChatGPT want different values, and it is
  needed only for storage that lasts between conversations, which the panel does
  not use. A ChatGPT directory submission requires it: decide then.

## Testing

- `tests/test_facts.py`: slugs, links, facts files, the server's routes, the site's files.
- `tests/test_mcp.py`: the server under node (both eras, every tool, resources,
  the hosted function over a stand-in for Cloudflare's assets), and the panel in
  Chromium inside a frame served with the specification's content policy, talking
  to a stand-in host.
- `tests/test_browser.py`: `test_app_a_link_*`, the address following a switch,
  the embedded layout. A band switched on by a link is checked flat.
- **By hand, before a release that touches the server:**

  ```bash
  HYBRASIL_DATA_SOURCE=snapshot python -m hybrasil.cli --build-site site
  npx wrangler pages dev site                 # http://127.0.0.1:8788/mcp, the real runtime
  npx @modelcontextprotocol/inspector --cli http://127.0.0.1:8788/mcp --transport http --method tools/list
  ```

  Done on 15 Dec 2026 with wrangler 4.142.0 and the Inspector: `tools/list`,
  `tools/call` and `resources/list` all answered. Done again on 19 Dec 2026 with
  wrangler 4.176.0, after the rebase onto the music and the autoplay: the same three
  and `resources/read`, then `system_facts` and `hybrasil://system/<slug>` for each of
  the 589 systems. None failed; the largest answer was 57,645 characters (1 Hya, as a
  tool's result) and only the Sgr A* Cluster came in brief.
- **Not yet verified anywhere:** the panel inside Claude or ChatGPT themselves.
  The stand-in host proves the page loads under the documented policy; it cannot
  prove a host does what its documentation says. First thing to check after a
  deploy: add the connector, ask for a map, and look. The import map is the
  likeliest thing to fail (neither host documents it); the fallback is to import
  three.js by absolute URL from a build of it that has no bare imports.

## Adding the connector

- **Claude** (web, desktop, mobile): Settings, Connectors, Add custom connector,
  `https://hybrasil.app/mcp`, no sign-in.
- **Claude Code:** `claude mcp add --transport http hybrasil https://hybrasil.app/mcp`.
  It shows the tools' text and links, not the panel.
- **ChatGPT:** its plugins page, Add custom MCP server, the same URL, no
  authentication.
- **A directory listing** (one click instead of a URL) is not done: `TODO.md`,
  "ai-agent-accessibility", route 3.
