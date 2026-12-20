// SPDX-FileCopyrightText: 2026 Cade Summers
// SPDX-License-Identifier: AGPL-3.0-or-later
// /mcp on the hosted site: the hybrasil MCP server, as a Cloudflare Pages Function.
//
// A read-only connector for AI assistants: find a system, get its facts with
// their sources, show the map.  No sign-in, no secrets, no database; it reads
// the site's own JSON files (api/systems.json, api/facts/, api/mcp.json) and
// nothing else.  Everything it can say is in hybrasil/web/mcp_core.js, which
// tests/test_mcp.py runs under node.  docs/architecture/mcp.md.

import { handle } from '../hybrasil/web/mcp_core.js';

// One of the site's own files.  Cloudflare answers a missing file with the
// front page and status 200, so anything that is not JSON is a miss.
export function siteFiles(request, env) {
  return {
    async json(path) {
      if (!env || !env.ASSETS) return null;
      const r = await env.ASSETS.fetch(new URL(`/${path}`, request.url));
      if (!r.ok || !/json/i.test(r.headers.get('Content-Type') || '')) return null;
      return r.json();
    },
  };
}

export const onRequest = ({ request, env }) => handle(request, siteFiles(request, env));
