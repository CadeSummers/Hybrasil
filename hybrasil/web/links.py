# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""A system's slug, and the link that opens the map on it.

    https://hybrasil.app/?system=catalog-tau-cet

A slug is the system id made safe for a URL and a file name: the scene file,
the facts file and the link all use the same one, so nothing but this module
turns an id (``catalog:tau Cet``) into either.  The viewer reads ``?system=``
(three_viewer.js, linkedSystem); the server and the static site put `slug` on
every index entry.  docs/architecture/mcp.md.
"""

from __future__ import annotations

import hashlib
import re
from typing import Optional
from urllib.parse import quote

SYSTEM_PARAM = "system"
BODY_PARAM = "body"


class SlugClash(RuntimeError):
    """Two systems came out with the same slug."""


def slug(system_id: str) -> str:
    """A URL and file name for a system id: lower case, letters and digits, hyphens between.

    ``catalog:tau Cet`` -> ``catalog-tau-cet``.  An id with nothing usable in
    it falls back to a hash, so the result is never empty.
    """
    s = re.sub(r"[^a-z0-9]+", "-", system_id.lower()).strip("-")
    return s or hashlib.sha1(system_id.encode("utf-8")).hexdigest()[:10]


def slugs(ids: list[str]) -> dict[str, str]:
    """{id: slug}, unique even where two ids slug alike.

    A clash takes a short hash of its id, so ``catalog:HD 1`` and
    ``catalog:hd-1`` do not overwrite each other -- including on the
    case-insensitive file systems of Windows and macOS.
    """
    counts: dict[str, int] = {}
    for i in ids:
        counts[slug(i)] = counts.get(slug(i), 0) + 1
    out = {}
    for i in ids:
        s = slug(i)
        if counts[s] > 1:
            s = f"{s}-{hashlib.sha1(i.encode('utf-8')).hexdigest()[:8]}"
        out[i] = s
    if len(set(out.values())) != len(out):
        raise SlugClash("two systems map to the same slug")
    return out


def system_url(site: str, system_slug: str, body: Optional[str] = None) -> str:
    """The link that opens the map on one system, and on one body of it."""
    url = f"{site.rstrip('/')}/?{SYSTEM_PARAM}={quote(system_slug, safe='')}"
    if body:
        url += f"&{BODY_PARAM}={quote(body, safe='')}"
    return url
