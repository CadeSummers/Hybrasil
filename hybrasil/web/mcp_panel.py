# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The map as a panel in an AI assistant's conversation (MCP Apps).

The MCP server's `show_system` tool points at a `ui://` resource; a host that
renders MCP Apps (Claude, ChatGPT) reads it and draws it in a sandboxed frame.
That resource is this page: the web app's own viewer in its embedded layout,
with three things changed because it does not live on the site --

  - every URL is absolute, to the site it was built for;
  - `mcp_panel.js` goes in ahead of the viewer, to speak to the host;
  - there is no intro, no opening picture and no Suggest Changes.

The frame may load nothing its resource does not declare, so `ui.csp` names the
site (scenes, the sky) and the CDN three.js comes from.  The page cannot simply
frame hybrasil.app: Claude does not allow that for a connector added by URL.
docs/architecture/mcp.md, "The panel".
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional

from ..viz.export import build_solvent_table_js
from ..viz.three_viewer import SKY_FILE, _THREE_CDN, build_app_html
from . import discovery

PANEL_JS_PATH = Path(__file__).with_name("mcp_panel.js")
UI_MIME = "text/html;profile=mcp-app"
CDN_ORIGIN = "https://cdn.jsdelivr.net"
assert _THREE_CDN.startswith(CDN_ORIGIN)


def panel_html(bands, initial: str, site: Optional[str] = None) -> str:
    """The panel's page, for the site at `site` (about.json's by default)."""
    site = (site or discovery.about()["site"]).rstrip("/")
    bridge = PANEL_JS_PATH.read_text(encoding="utf-8")
    extra_js = (build_solvent_table_js(bands) + "\nwindow._SA_BODY_INFO = {};\n"
                + f"window.SA3_EMBED = true;\nwindow.SA3_BASE = {json.dumps(site + '/')};\n" + bridge)
    return build_app_html(initial, extra_js=extra_js, api_base=f"{site}/api",
                          index_url=f"{site}/api/systems.json", sky=f"{site}/sky/{SKY_FILE}",
                          suggest_url=None, intro=None, openings=None)


def panel(bands, initial: str, site: Optional[str] = None) -> dict:
    """{uri, html, ui}: the resource the MCP server serves.

    The URI carries a hash of the page: a host caches a panel by its URI, so a
    changed page must have a new one.
    """
    site = (site or discovery.about()["site"]).rstrip("/")
    html = panel_html(bands, initial, site)
    digest = hashlib.sha1(html.encode("utf-8")).hexdigest()[:10]
    return {
        "uri": f"ui://hybrasil/viewer-{digest}.html",
        "html": html,
        "ui": {"csp": {"connectDomains": [site], "resourceDomains": [site, CDN_ORIGIN]},
               "prefersBorder": False},
    }
