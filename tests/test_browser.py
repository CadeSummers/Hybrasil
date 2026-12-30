# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The viewer, driven in a real browser: what Python-side tests cannot see.

The rest of the suite checks the figure Python builds and runs pieces of the
viewer's JavaScript under node.  Neither can see what WebGL is handed after a
system switch, a wheel gesture or a slider drag -- and the one real failure of
the flat-disc rule so far was invisible to Python entirely: Alpha Centauri's
bands were retyped from mesh3d to scatter3d by a stale frame and drawn as tori
of beads, with the geometry exactly planar the whole time.

So this opens the multi-system page in headless Chromium (software WebGL, so it
needs no GPU and no visible window) and, for every built-in system:

* zooms out of its outermost body with real wheel events and checks the scene
  ends on the whole system -- the 55 Cnc B cutoff;
* switches the bands on from the Bands button and from a band's own legend
  entry, moves the pressure slider, and checks every band is still a planar
  mesh3d after arriving from another system.

Needs `pip install pytest-playwright` and `python -m playwright install
chromium`; skipped otherwise.  `pytest tests/test_browser.py --headed` shows
the browser while it runs.
"""

import json
import math
import re
import shutil

import pytest

pytest.importorskip("playwright")
pytest.importorskip("pytest_playwright")

# About two minutes for the lot; `pytest -m "not browser"` leaves them out.
pytestmark = pytest.mark.browser

from hybrasil import cli  # noqa: E402
from hybrasil.data.builtin_systems import BUILTIN_NAMES, LISTED_BUILTINS  # noqa: E402
from hybrasil.views import FEATURED_VIEWS  # noqa: E402
from hybrasil.viz import export  # noqa: E402

# Wheel events before a zoom-out from the outermost body must have restored
# the full scene.  55 Cnc B, the worst case, takes about 56.
MAX_WHEEL_EVENTS = 250
# A frame this long is a stall, not software rendering being slow: SwiftShader
# measured a 97 ms worst frame on the whole 55 Cnc B zoom-out.
STALL_MS = 1500


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    # Software WebGL, so the suite runs on a machine with no GPU and no window.
    args = list(browser_type_launch_args.get("args", []))
    args += ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    return {**browser_type_launch_args, "args": args}


@pytest.fixture(scope="session")
def viewer_url(tmp_path_factory):
    """The multi-system page exactly as `python -m hybrasil.cli` writes it."""
    out = tmp_path_factory.mktemp("viewer") / "viewer.html"
    real_open = export._open_in_browser
    export._open_in_browser = lambda p: shutil.copy(p, out)
    try:
        cli.main(["--system", "solar", "--renderer", "plotly"])
    finally:
        export._open_in_browser = real_open
    return out.as_uri()


# Page-side helpers.  Coordinates can arrive base64-encoded (Plotly 3.x), so
# everything reads them through decode().
_HELPERS = r"""
window.__t = {
  gd() { return [...document.querySelectorAll('.js-plotly-plot')].pop(); },
  decode(v) {
    if (!v) return [];
    if (v.bdata) {
      const C = {f8: Float64Array, f4: Float32Array, i4: Int32Array, i2: Int16Array,
                 u4: Uint32Array, u2: Uint16Array, i1: Int8Array, u1: Uint8Array};
      const bin = atob(v.bdata), buf = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
      return Array.from(new C[v.dtype](buf.buffer));
    }
    return Array.from(v);
  },
  async switchTo(key) {
    window._saSwitch(key);
    await new Promise(r => setTimeout(r, 1500));
  },
  bands() {
    const gd = this.gd();
    return gd.data.map((t, i) => ({t, i}))
      .filter(o => o.t.meta && o.t.meta.solvent !== undefined || /band/i.test(o.t.name || ''));
  },
  // Largest deviation of a trace's vertices from the plane through three of
  // them, relative to the trace's own size.
  planarity(t) {
    const X = this.decode(t.x), Y = this.decode(t.y), Z = this.decode(t.z);
    const n = X.length; if (n < 3) return {n, dev: 0};
    const p = i => [X[i], Y[i], Z[i]];
    const sub = (a, b) => [a[0]-b[0], a[1]-b[1], a[2]-b[2]];
    const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
    const len = a => Math.hypot(a[0], a[1], a[2]);
    const p0 = p(0); let far = 1, fd = 0;
    for (let i = 1; i < n; i++) { const d = len(sub(p(i), p0)); if (d > fd) { fd = d; far = i; } }
    let best = null, bl = 0;
    for (let i = 1; i < n; i++) {
      const c = cross(sub(p(far), p0), sub(p(i), p0)); const l = len(c);
      if (l > bl) { bl = l; best = c; }
    }
    const nrm = best.map(v => v / bl); let dev = 0;
    for (let i = 0; i < n; i++) {
      const d = sub(p(i), p0); dev = Math.max(dev, Math.abs(d[0]*nrm[0]+d[1]*nrm[1]+d[2]*nrm[2]));
    }
    return {n, dev: dev / (fd || 1)};
  },
  bandReport() {
    return this.bands().map(({t, i}) => ({
      i, name: t.name, type: t.type, visible: t.visible, ...this.planarity(t)}));
  },
  outermostBody() {
    let best = null, bd = -1;
    for (const t of this.gd().data) {
      if (!t.mode || !t.mode.includes('markers') || !t.x || t.x.length !== 1) continue;
      const d = Math.hypot(+t.x[0], +t.y[0], +t.z[0]);
      if (d > bd) { bd = d; best = t.name; }
    }
    return best;
  },
  async search(q) {
    const inp = [...document.querySelectorAll('input')]
      .find(i => /search/i.test(i.placeholder || ''));
    inp.value = q;
    inp.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', bubbles: true}));
    await new Promise(r => setTimeout(r, 900));
  },
  isFull() {
    const s = this.gd().layout.scene, o = window._SA_SCENE_RANGES_ORIG;
    const tol = (o.xr[1] - o.xr[0]) * 1e-9;
    return ['x', 'y', 'z'].every(a => {
      const r = s[a + 'axis'].range, w = o[a + 'r'];
      return Math.abs(r[0] - w[0]) <= tol && Math.abs(r[1] - w[1]) <= tol;
    });
  },
  async zoomOut(maxEvents) {
    const gd = this.gd(), r = gd.getBoundingClientRect();
    const frames = []; let last = performance.now(), run = true;
    const tick = () => { const t = performance.now(); frames.push(t - last); last = t;
                         if (run) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
    let n = 0;
    while (n < maxEvents && !this.isFull()) {
      gd.dispatchEvent(new WheelEvent('wheel', {deltaY: 100, bubbles: true, cancelable: true,
        clientX: r.left + r.width / 2, clientY: r.top + r.height / 2}));
      n++;
      await new Promise(res => setTimeout(res, 60));
    }
    await new Promise(res => setTimeout(res, 500));   // let the easing finish
    // A starved page (a hosted runner's software WebGL) may not have drawn
    // twice yet: wait, bounded, for frames to time, and count the one still
    // open, so a real stall reports as a long frame rather than as nothing.
    for (let i = 0; i < 50 && frames.length < 3; i++) await new Promise(res => setTimeout(res, 100));
    run = false;
    frames.push(performance.now() - last);
    const f = frames.slice(1).sort((a, b) => a - b);
    return {events: n, full: this.isFull(), p50: f[Math.floor(f.length / 2)],
            p95: f[Math.floor(f.length * 0.95)], max: f[f.length - 1]};
  },
};
"""


@pytest.fixture
def viewer(page, viewer_url):
    return _load_plotly(page, viewer_url)


def _load_plotly(page, url):
    page.set_viewport_size({"width": 1400, "height": 850})
    page.goto(url)
    page.wait_for_function("!!(document.querySelector('.js-plotly-plot')"
                           " && window._saSwitch)", timeout=60_000)
    page.evaluate(_HELPERS)
    return page


def _open(page, key):
    page.evaluate("k => window.__t.switchTo(k)", key)
    # The original full-system box, before any zoom: what Orient restores.
    page.evaluate("() => { const r = window._SA_SCENE_RANGES;"
                  " window._SA_SCENE_RANGES_ORIG = {xr: r.xr.slice(),"
                  " yr: r.yr.slice(), zr: r.zr.slice()}; }")


@pytest.mark.parametrize("key", BUILTIN_NAMES)
def test_zooming_out_of_the_outermost_body_restores_the_system(viewer, key):
    _open(viewer, key)
    body = viewer.evaluate("() => window.__t.outermostBody()")
    viewer.evaluate("q => window.__t.search(q)", body)
    assert not viewer.evaluate("() => window.__t.isFull()"), (
        f"searching for {body} did not zoom in, so this proves nothing")
    result = viewer.evaluate("n => window.__t.zoomOut(n)", MAX_WHEEL_EVENTS)
    # Software rendering, so only a stall fails; `pytest -s` shows the timings.
    print(f"\n{key}: out of {body} in {result['events']} wheel events, frames "
          f"p50 {result['p50']:.0f} ms, p95 {result['p95']:.0f} ms, "
          f"max {result['max']:.0f} ms")
    assert result["full"], f"{key}: zooming out of {body} never restored the " \
                           f"full scene ({result})"
    assert result["max"] < STALL_MS, f"{key}: a {result['max']:.0f} ms frame"


@pytest.mark.parametrize("key", BUILTIN_NAMES)
def test_every_band_is_a_flat_disc_after_a_switch(viewer, key):
    # Arrive from a different system, which is what retyped Alpha Centauri's
    # bands; the Solar System has the most traces to collide with.
    _plotly_band_clickthrough(viewer, key,
                              "alpha-centauri" if key == "solar" else "solar")


def _plotly_band_clickthrough(viewer, key, arrive_from):
    """Bands button, pressure slider, a band's own legend entry: all flat."""
    _open(viewer, arrive_from)
    _open(viewer, key)

    # From the Bands button.
    viewer.get_by_text("Bands:", exact=False).first.click()
    viewer.wait_for_timeout(600)
    _assert_flat(viewer, key, "Bands button", expect_all_visible=True)

    # Through the pressure slider, which rebuilds every band in the browser.
    viewer.evaluate("""() => {
      const s = document.querySelectorAll('input[type=range]')[0];
      s.value = s.max * 0.75;
      s.dispatchEvent(new Event('input', {bubbles: true}));
      s.dispatchEvent(new Event('change', {bubbles: true}));
    }""")
    viewer.wait_for_timeout(900)
    _assert_flat(viewer, key, "pressure slider", expect_all_visible=True)

    # Off again, then one band from its own legend entry.
    viewer.get_by_text("Bands:", exact=False).first.click()
    viewer.wait_for_timeout(600)
    # A band with no liquid phase at this pressure has no ring and stays
    # hidden by design (methane at 17.8 bar with a 33 K greenhouse), so pick
    # one that has a ring to show.
    name = viewer.evaluate("() => window.__t.bands()"
                           ".find(o => window.__t.decode(o.t.x).length).t.name")
    # Plotly lays a transparent rect over each legend row to catch the click.
    viewer.locator("g.legend g.traces", has_text=name).first \
          .locator("rect.legendtoggle").click()
    viewer.wait_for_timeout(600)
    report = _assert_flat(viewer, key, "legend entry")
    shown = [r["name"] for r in report if r["visible"] is True]
    assert name in shown, f"{key}: clicking {name!r} in the legend did not show it"


def _assert_flat(page, key, via, expect_all_visible=False):
    report = page.evaluate("() => window.__t.bandReport()")
    assert report, f"{key}: no solvent bands in the figure"
    wrong = [(r["name"], r["type"]) for r in report if r["type"] != "mesh3d"]
    assert not wrong, f"{key} via {via}: bands no longer mesh3d: {wrong}"
    bent = [(r["name"], r["dev"]) for r in report if r["dev"] > 1e-9]
    assert not bent, f"{key} via {via}: bands not planar: {bent}"
    if expect_all_visible:
        hidden = [r["name"] for r in report if r["visible"] is not True]
        # The box may clip a band it cannot show, never one it can.
        assert len(hidden) < len(report), f"{key} via {via}: no band visible"
    return report


# ── The three.js renderer (--renderer three) ─────────────────────────────────

@pytest.fixture(scope="session")
def three_file_url(tmp_path_factory):
    """The multi-system page as `--renderer three` writes it."""
    from hybrasil.viz import three_viewer

    out = tmp_path_factory.mktemp("three") / "three.html"
    real_open = three_viewer._open_in_browser
    three_viewer._open_in_browser = lambda p: shutil.copy(p, out)
    try:
        cli.main(["--system", "solar"])          # three.js is the default
    finally:
        three_viewer._open_in_browser = real_open
    return out.as_uri()


@pytest.fixture(scope="session")
def three_url(three_file_url):
    """That page as every test but Autoplay's opens it: ?intro=0, so no system starts playing by itself."""
    return three_file_url + "?intro=0"


_THREE_HELPERS = r"""
window.__t3 = {
  // The viewer's hook with the special objects left out: a view's own bodies and lines.  What the
  // overlay adds (viz/special_objects.py) is pinned by the tests that switch it on.
  get own() {
    const special = k => String(k || '').startsWith('special-');
    return new Proxy(window.__SA3, { get: (t, p) =>
      p === 'bodies' ? () => t.bodies().filter(b => !special(b.data.optional))
      : p === 'lines' ? () => t.lines().filter(l => !special(l.userData.optional)) : t[p] });
  },
  // Largest deviation of a band's vertices from their best plane, relative to
  // the band's size -- on the geometry actually uploaded to the GPU.
  planarity(mesh) {
    // A band with no liquid phase at this pressure has an empty geometry.
    const pos = mesh.geometry.attributes.position;
    if (!pos) return 0;
    const a = pos.array, n = a.length / 3;
    const p = i => [a[3*i], a[3*i+1], a[3*i+2]];
    const sub = (u, v) => [u[0]-v[0], u[1]-v[1], u[2]-v[2]];
    const cross = (u, v) => [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]];
    const len = u => Math.hypot(u[0], u[1], u[2]);
    const p0 = p(0); let far = 1, fd = 0;
    for (let i = 1; i < n; i++) { const d = len(sub(p(i), p0)); if (d > fd) { fd = d; far = i; } }
    let best = null, bl = 0;
    for (let i = 1; i < n; i++) {
      const c = cross(sub(p(far), p0), sub(p(i), p0)), l = len(c);
      if (l > bl) { bl = l; best = c; }
    }
    const nrm = best.map(v => v / bl); let dev = 0;
    for (let i = 0; i < n; i++) {
      const d = sub(p(i), p0); dev = Math.max(dev, Math.abs(d[0]*nrm[0]+d[1]*nrm[1]+d[2]*nrm[2]));
    }
    return dev / (fd || 1);
  },
  report() {
    return window.__SA3.bands().map(m => ({
      name: m.userData.name, solvent: m.userData.solvent, visible: m.visible,
      kind: (m.userData.meta && m.userData.meta.solvent) || null,
      hasRing: !!m.userData.hasRing,
      isMesh: !!m.isMesh, isPoints: !!m.isPoints, isLine: !!m.isLine,
      triangles: m.geometry.index ? m.geometry.index.count / 3 : 0,
      dev: this.planarity(m)}));
  },
  // Fraction of bodies whose position projects inside the viewport.
  inView() {
    const S = window.__SA3, out = [];
    for (const b of S.bodies()) {
      // In front of the camera (view space; projected depth is ~1 for
      // everything at this near/far ratio) and inside the viewport.
      const w = b.obj.position.clone().applyMatrix4(S.camera.matrixWorldInverse);
      const v = b.obj.position.clone().project(S.camera);
      if (!(w.z < 0 && Math.abs(v.x) <= 1 && Math.abs(v.y) <= 1)) out.push(b.data.name);
    }
    return out;
  },
  async zoomOut(maxEvents) {
    const el = window.__SA3.renderer.domElement, r = el.getBoundingClientRect();
    const frames = []; let last = performance.now(), run = true;
    const tick = () => { const t = performance.now(); frames.push(t - last); last = t;
                         if (run) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
    let n = 0;
    while (n < maxEvents && this.inView().length) {
      el.dispatchEvent(new WheelEvent('wheel', {deltaY: 100, bubbles: true, cancelable: true,
        clientX: r.left + r.width / 2, clientY: r.top + r.height / 2}));
      n++;
      await new Promise(res => setTimeout(res, 60));
    }
    await new Promise(res => setTimeout(res, 800));   // let the damping settle
    // A starved page (a hosted runner's software WebGL) may not have drawn
    // twice yet: wait, bounded, for frames to time, and count the one still
    // open, so a real stall reports as a long frame rather than as nothing.
    for (let i = 0; i < 50 && frames.length < 3; i++) await new Promise(res => setTimeout(res, 100));
    run = false;
    frames.push(performance.now() - last);
    const f = frames.slice(1).sort((a, b) => a - b);
    return {events: n, outside: this.inView(), p50: f[Math.floor(f.length / 2)],
            p95: f[Math.floor(f.length * 0.95)], max: f[f.length - 1]};
  },
};
"""


@pytest.fixture
def three(page, three_url):
    yield from _load_three(page, three_url)


def _load_three(page, url):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": 1400, "height": 850})
    page.goto(url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.evaluate(_THREE_HELPERS)
    yield page
    assert not errors, f"page errors: {errors}"


_POS = """names => { const S = window.__SA3, out = {};
  for (const n of names) out[n] = S.bodies().find(b => b.data.name === n).obj.position.toArray();
  return out; }"""


def _gap(a, b):
    return math.dist(a, b)


def test_three_play_runs_one_cycle_of_the_shortest_or_longest_orbit(three):
    three.evaluate("k => window.__SA3.switchTo(k)", "trappist-1")
    S = "window.__SA3"
    names = ["TRAPPIST-1b", "TRAPPIST-1h"]
    last = three.evaluate(f"() => {S}.nFrames() - 1")
    readout = lambda: three.locator("body").inner_text()                       # noqa: E731
    start = three.evaluate(_POS, names)
    # As it opens: the figure's own 30 days, with dates, b having gone round 19 times and stopped elsewhere.
    assert three.evaluate(f"() => {S}.timeSpan()") == "default"
    three.evaluate(f"f => {S}.setFrame(f)", last)
    default_end = three.evaluate(_POS, names)
    assert re.search(r"\d{4}-\d\d-\d\d", readout()) and "+30" not in readout()
    # Only every sixth frame carries a date from Python; the viewer works out the rest, and the two agree.
    dates = three.evaluate(f"""() => {{ const out = [];
      for (const f of [0, 6, 7, 60]) {{ {S}.setFrame(f);
        out.push(document.querySelector('input[type=range][step=any]').nextElementSibling.textContent); }}
      {S}.setFrame({S}.nFrames() - 1); return out; }}""")
    assert all(re.fullmatch(r"\d{4}-\d\d-\d\d", d) for d in dates) and dates == sorted(dates), dates

    # The arrow beside Play: a heading saying whose orbits these are, then the spans.  b's is chosen from the menu.
    arrow = three.get_by_role("button", name="Time range")
    arrow.click()
    assert three.get_by_text("Run time, by orbits around a star").is_visible()
    rows = three.get_by_role("menuitemradio")
    assert rows.all_inner_texts() == [
        "\u25c9 Default: 30.0 d (as drawn)", "\u25cb Shortest planet orbit: TRAPPIST-1b (1.51 d) \u00b7 plays in 6 s",
        "\u25cb One Earth year (365 d) \u00b7 plays in 1 min 30 s",
        "\u25cb Longest planet orbit: TRAPPIST-1h (18.8 d) \u00b7 plays in 21 s"]
    rows.nth(1).click()
    assert three.evaluate(f"() => {S}.timeSpan()") == "shortest"
    assert three.evaluate(f"() => [{S}.anim().frame, {S}.anim().playing]") == [0, False]
    assert three.evaluate(_POS, names) == start and "+0.00 d" in readout()
    # One cycle of b: at the last frame b is back where it began, and h has moved only a twelfth of its way round.
    three.evaluate(f"f => {S}.setFrame(f)", last)
    end = three.evaluate(_POS, names)
    r_b, r_h = math.hypot(*start["TRAPPIST-1b"]), math.hypot(*start["TRAPPIST-1h"])
    assert _gap(end["TRAPPIST-1b"], start["TRAPPIST-1b"]) < 1e-3 * r_b
    assert 0.3 * r_h < _gap(end["TRAPPIST-1h"], start["TRAPPIST-1h"]) < 0.7 * r_h
    assert "+1.51 d" in readout()
    # Halfway, b is on the far side of its star.
    three.evaluate(f"f => {S}.setFrame(f)", last / 2)
    half = three.evaluate(_POS, names)
    assert _gap(half["TRAPPIST-1b"], start["TRAPPIST-1b"]) > 1.9 * r_b and "+0.76 d" in readout()

    # One cycle of h: h closes, and b, 12.4 times round, does not.
    three.evaluate(f"() => {S}.setTimeSpan('longest')")
    three.evaluate(f"f => {S}.setFrame(f)", last)
    end = three.evaluate(_POS, names)
    assert _gap(end["TRAPPIST-1h"], start["TRAPPIST-1h"]) < 1e-3 * r_h
    assert _gap(end["TRAPPIST-1b"], start["TRAPPIST-1b"]) > 0.5 * r_b and "+18.8 d" in readout()
    # A year: h has gone round 19.4 times.
    three.evaluate(f"() => {S}.setTimeSpan('year')")
    three.evaluate(f"f => {S}.setFrame(f)", last)
    assert "+365 d" in readout()
    # The default again is the figure's window, to the frame.
    three.evaluate(f"() => {S}.setTimeSpan('default')")
    three.evaluate(f"f => {S}.setFrame(f)", last)
    assert three.evaluate(_POS, names) == default_end

    # The span belongs to its system: another opens on its own default, and so does this one again.
    three.evaluate(f"() => {S}.setTimeSpan('shortest')")
    three.evaluate("k => window.__SA3.switchTo(k)", "solar")
    assert three.evaluate(f"() => {S}.timeSpan()") == "default"
    assert "Mercury" in three.evaluate(f"() => {S}.timeSpans().find(s => s.key === 'shortest').label")
    three.evaluate("k => window.__SA3.switchTo(k)", "trappist-1")
    assert three.evaluate(f"() => {S}.timeSpan()") == "default"


_COILS = """() => { const S = window.__SA3;
  return S.lines().filter(l => l.userData.coil).map(l => { const g = l.geometry;
    const a = g.attributes.position ? g.attributes.position.array : g.attributes.instanceStart.array;
    const n = a.length, q = l.position;
    return {body: l.userData.coil, out: !!l.userData.coilLeftOut, home: g === l.userData.coilHome.geometry,
            points: g.attributes.position ? n / 3 : null,
            first: [a[0] + q.x, a[1] + q.y, a[2] + q.z], last: [a[n - 3] + q.x, a[n - 2] + q.y, a[n - 1] + q.z]}; }); }"""


# ── Autoplay (docs/architecture/three-renderer.md, rule 0c) ─────────────────

_AUTOPLAY = """() => { const S = window.__SA3, a = S.anim();
  return {key: S.key, auto: S.autoplay(), span: S.timeSpan(), playing: a.playing}; }"""


def _open_bare(page, url):
    """A viewer page as a visitor opens it: no ?intro=0, so whatever starts by itself does."""
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": 1400, "height": 850})
    page.goto(url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    return errors


def test_three_a_star_system_opens_playing_one_cycle_of_its_quickest_orbit(page, three_file_url):
    errors = _open_bare(page, three_file_url)
    S = "window.__SA3"
    # The Solar System, nothing clicked: Mercury's orbit is the span, and Play is running.
    assert page.evaluate(_AUTOPLAY) == {"key": "solar", "auto": "shortest", "span": "shortest", "playing": True}
    at = page.evaluate(_POS, ["Mercury"])
    page.wait_for_function(f"p => {S}.bodies().find(b => b.data.name === 'Mercury').obj.position.x !== p",
                           arg=at["Mercury"][0], timeout=10_000)
    play = page.locator("#sa3-dock button").first
    assert play.inner_text() == "\u275a\u275a Pause" and "+" in page.locator("#sa3-dock").inner_text()
    # The menu marks it, and the arrow is not lit: this is what the system opened on, not a choice.
    arrow = page.get_by_role("button", name="Time range")
    assert arrow.evaluate("b => getComputedStyle(b).backgroundColor") == "rgb(17, 17, 48)"
    arrow.click()
    rows = page.get_by_role("menuitemradio")
    assert rows.nth(1).inner_text() == "\u25c9 Shortest planet orbit: Mercury (88.0 d) \u00b7 plays in 6 s"
    assert rows.nth(1).get_attribute("aria-checked") == "true"
    # Another span is the visitor's choice: it pauses, as choosing one always has, and lights the arrow.
    rows.nth(0).click()
    assert page.evaluate(_AUTOPLAY) == {"key": "solar", "auto": "shortest", "span": "default", "playing": False}
    assert arrow.evaluate("b => getComputedStyle(b).backgroundColor") == "rgb(42, 42, 112)"

    # Every star system opened after starts the same way, on its own quickest orbit round a star:
    # TRAPPIST-1b's, and for Castor its closest pair of stars, not its one planet's 54 years.
    for key, auto in [("trappist-1", "shortest"), ("castor", "shortest-star"), ("alpha-centauri", "shortest")]:
        assert page.evaluate(f"k => {S}.open(k)", key)
        assert page.evaluate(_AUTOPLAY) == {"key": key, "auto": auto, "span": auto, "playing": True}
    # Pause holds: nothing starts it again.
    play.click()
    page.wait_for_timeout(300)
    assert page.evaluate(_AUTOPLAY)["playing"] is False and play.inner_text() == "\u25b6 Play"
    # A view opens as it always has: its own range, paused.
    assert page.evaluate(f"k => {S}.open(k)", "nearby-star-motion")
    assert page.evaluate(_AUTOPLAY) == {"key": "nearby-star-motion", "auto": None, "span": "default", "playing": False}
    assert not errors, errors


def test_three_a_coil_is_drawn_for_the_span_a_system_opens_on(page, three_file_url):
    # Alpha Centauri's planets ride stars that are in orbit themselves: their coils are the span's, not the figure's window's.
    errors = _open_bare(page, three_file_url)
    assert page.evaluate("k => window.__SA3.open(k)", "alpha-centauri")
    r = page.evaluate("""() => { const S = window.__SA3;
      const coils = S.lines().filter(o => o.userData.coil);
      return {span: S.timeSpan(), n: coils.length,
              home: coils.filter(o => o.geometry === o.userData.coilHome.geometry).length}; }""")
    assert r["span"] == "shortest" and r["n"] > 0 and r["home"] == 0, r
    assert not errors, errors


def test_three_nothing_plays_by_itself_with_the_intro_off_or_reduced_motion(page, three_file_url):
    paused = {"key": "solar", "auto": None, "span": "default", "playing": False}
    # ?intro=0, every other test's page: the figure's own window, paused, as every system once opened.
    errors = _open_bare(page, three_file_url + "?intro=0")
    assert page.evaluate(_AUTOPLAY) == paused
    assert page.evaluate("k => window.__SA3.open(k)", "trappist-1")
    assert page.evaluate(_AUTOPLAY) == {**paused, "key": "trappist-1"}
    # A visitor who asks for reduced motion: the same, and Play is theirs to press.
    page.emulate_media(reduced_motion="reduce")
    page.goto(three_file_url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    assert page.evaluate(_AUTOPLAY) == paused
    page.locator("#sa3-dock button").first.click()
    assert page.evaluate(_AUTOPLAY) == {**paused, "playing": True}
    assert not errors, errors


def test_three_a_coil_is_drawn_for_the_span_that_is_playing(three):
    # A coil is the path its body walks over the window (coils.md), so another span needs another coil: the
    # marker must start on its first point and end on its last.  Alpha Centauri has three, round Proxima.
    three.evaluate("k => window.__SA3.switchTo(k)", "alpha-centauri")
    S = "window.__SA3"
    last = three.evaluate(f"() => {S}.nFrames() - 1")
    assert [s["key"] for s in three.evaluate(f"() => {S}.timeSpans()")] == [
        "default", "shortest", "year", "longest", "longest-star"]
    home = three.evaluate(_COILS)
    assert len(home) == 3 and all(c["home"] and not c["out"] for c in home)
    names = [c["body"] for c in home]

    def ends_meet():
        coils = [c for c in three.evaluate(_COILS) if not c["out"]]
        three.evaluate(f"() => {S}.setFrame(0)")
        at0 = three.evaluate(_POS, names)
        three.evaluate(f"f => {S}.setFrame(f)", last)
        at1 = three.evaluate(_POS, names)
        for c in coils:
            assert _gap(c["first"], at0[c["body"]]) < 1e-4 and _gap(c["last"], at1[c["body"]]) < 1e-4, c
        return coils

    # A year: each coil is re-sampled, sixteen points a loop and never fewer than 360.
    three.evaluate(f"() => {S}.setTimeSpan('year')")
    year = ends_meet()
    assert len(year) == 3 and not any(c["home"] for c in year)
    by = {c["body"]: c for c in year}
    d_days = three.evaluate(f"() => {S}.timeSpans().find(s => s.key === 'shortest').days")
    assert by["Proxima Centauri d"]["points"] == math.ceil(365 / d_days * 16) > 1000
    assert by["Proxima Centauri c (candidate)"]["points"] == 360
    # Alpha Centauri B's 80 years is 5,700 loops of Proxima d: too many to draw, so that coil is left out.
    three.evaluate(f"() => {S}.setTimeSpan('longest-star')")
    star = {c["body"]: c for c in three.evaluate(_COILS)}
    assert star["Proxima Centauri d"]["out"] and star["Proxima Centauri b"]["out"]
    assert not star["Proxima Centauri c (candidate)"]["out"]
    ends_meet()
    # Bands stay flat discs on any span, the stars having moved under them.
    three.get_by_text("Bands:", exact=False).first.click()
    three.wait_for_timeout(200)
    for r in three.evaluate("() => window.__t3.report()"):
        assert r["isMesh"] and r["dev"] < 1e-6, r
    three.get_by_text("Bands:", exact=False).first.click()
    # The default puts the coils back as Python built them.
    three.evaluate(f"() => {S}.setTimeSpan('default')")
    assert three.evaluate(_COILS) == home
    ends_meet()


def test_three_between_frames_a_planet_stays_on_its_orbit(three):
    # Proxima d goes round about four times in one 19-day frame step. The viewer
    # used to slide it along the chord between two frames, through the inside
    # of its ring; it now solves Kepler's equation at the moment shown
    # (tests/test_kepler_js.py checks the solver; this checks setFrame uses it).
    three.evaluate("k => window.__SA3.switchTo(k)", "proxima-centauri")
    worst = three.evaluate("""() => {
      const S = window.__SA3, out = {};
      for (const name of ['Proxima Centauri b', 'Proxima Centauri d']) {
        const B = S.bodies().find(b => b.data.name === name);
        const L = S.lines().find(o => o.userData.name === name + ' orbit');
        const a = L.geometry.attributes.position.array, q = L.position;
        let worst = 0, size = 0;
        for (let k = 0; k < a.length; k += 3) size = Math.max(size, Math.hypot(a[k], a[k + 1], a[k + 2]));
        for (let f = 0; f < S.nFrames() - 1; f += 2) {
          S.setFrame(f + 0.5);
          const p = B.obj.position;
          let best = Infinity;
          for (let k = 0; k + 6 <= a.length; k += 3) {
            const ax = a[k] + q.x, ay = a[k + 1] + q.y, az = a[k + 2] + q.z;
            const ux = a[k + 3] - a[k], uy = a[k + 4] - a[k + 1], uz = a[k + 5] - a[k + 2];
            const s = Math.max(0, Math.min(1, ((p.x - ax) * ux + (p.y - ay) * uy + (p.z - az) * uz)
                                             / (ux * ux + uy * uy + uz * uz)));
            best = Math.min(best, Math.hypot(ax + s * ux - p.x, ay + s * uy - p.y, az + s * uz - p.z));
          }
          worst = Math.max(worst, best / size);
        }
        out[name] = worst;
      }
      return out;
    }""")
    for name, w in worst.items():
        assert w < 1e-3, f"{name} is {w:.1%} of its orbit off its ring between frames"


def test_three_a_rotation_axis_rides_its_body(three):
    # The axis is drawn through the body where it is at frame 0; Plotly's frames
    # redraw it, but the three.js viewer read only the markers from them, so
    # the axis stayed behind as the planet orbited (9 Oct 2026). Its midpoint
    # must be the body's position at every moment, between frames included.
    three.evaluate("k => window.__SA3.switchTo(k)", "solar")
    worst = three.evaluate("""() => {
      const S = window.__SA3, out = {};
      for (const L of S.lines().filter(o => o.userData.name.endsWith(' axis'))) {
        const name = L.userData.name.slice(0, -5);
        const B = S.bodies().find(b => b.data.name === name);
        // A 2-px line is a Line2, whose segment ends live in instanceStart.
        const g = L.geometry.attributes, q = L.position;
        const a = (g.instanceStart ? g.instanceStart.data : g.position).array;
        let worst = 0;
        for (let f = 0; f < S.nFrames() - 1; f += 3) {
          S.setFrame(f + 0.37);
          const p = B.obj.position;
          const mx = (a[0] + a[3]) / 2 + q.x, my = (a[1] + a[4]) / 2 + q.y, mz = (a[2] + a[5]) / 2 + q.z;
          worst = Math.max(worst, Math.hypot(mx - p.x, my - p.y, mz - p.z) / Math.hypot(a[3] - a[0], a[4] - a[1], a[5] - a[2]));
        }
        out[name] = worst;
      }
      return out;
    }""")
    assert len(worst) >= 9, worst
    for name, w in worst.items():
        assert w < 1e-6, f"{name}'s axis is {w:.2%} of its own length off the body"


# A camera part-way along a reference arrow, looking at its tip: the arrow's star end is behind it,
# which is where anyone zoomed in on a planet stands.  Moved a little each frame, as a drag does.
_ARROW_PIXELS = r"""async ([key, steps]) => {
  const S = window.__SA3;
  S.switchTo(key);
  await new Promise(r => setTimeout(r, 500));
  S.controls.enableDamping = false;
  const gl = S.renderer.getContext(), out = {};
  for (const a of S.lines().filter(l => /^(Galactic Center|Solar System:)/.test(l.userData.name))) {
    const V = S.camera.position.constructor;
    const s = a.geometry.attributes.instanceStart.data.array;
    const p0 = new V(s[0], s[1], s[2]).add(a.position), p1 = new V(s[3], s[4], s[5]).add(a.position);
    const len = p0.distanceTo(p1), dir = p1.clone().sub(p0).normalize();
    const side = new V(0, 0, 1).cross(dir);
    if (side.length() < 1e-6) side.set(1, 0, 0).cross(dir);
    side.normalize();
    const up = dir.clone().cross(side);
    const hex = parseInt(a.userData.color.slice(1), 16);
    const rgb = [hex >> 16, (hex >> 8) & 255, hex & 255], counts = [];
    for (let i = 0; i < steps; i++) {
      S.camera.position.copy(p0).addScaledVector(dir, len * (0.3 + 0.0005 * i))
        .addScaledVector(side, len * 0.02).addScaledVector(up, len * 0.01);
      S.controls.target.copy(p1);
      S.controls.update();
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      S.renderer.render(S.scene, S.camera);
      const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4);
      gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
      let n = 0;
      for (let k = 0; k < px.length; k += 4) {
        if (Math.abs(px[k] - rgb[0]) < 40 && Math.abs(px[k + 1] - rgb[1]) < 40
            && Math.abs(px[k + 2] - rgb[2]) < 40) n++;
      }
      counts.push(n);
    }
    out[a.userData.name] = counts;
  }
  return { counts: out, trim: S.lineTrim() };
}"""


@pytest.mark.parametrize("key", ["solar", "alpha-centauri", "trappist-1"])
def test_three_a_reference_arrow_does_not_flicker_with_its_star_behind_the_camera(three, key):
    """Before the trim, the Solar System's arrow was drawn on 2 frames of 40 from here."""
    got = three.evaluate(_ARROW_PIXELS, [key, 24])
    # The shader line `trimAheadOfCamera()` rewrites is three.js's: a new version may reword it.
    assert got["trim"] is True, "the fat-line shader no longer holds the near-plane trim this patches"
    assert got["counts"], "no reference arrow"
    for name, counts in got["counts"].items():
        assert min(counts) > 200, f"{name} vanished on a frame: {counts}"
        assert max(counts) - min(counts) < 0.1 * max(counts), f"{name} flickers: {counts}"


@pytest.mark.parametrize("key", BUILTIN_NAMES)
def test_three_every_band_is_a_flat_disc(three, key):
    # Arrive from another system first, as the Plotly test does.
    _three_band_clickthrough(three, key,
                             "alpha-centauri" if key == "solar" else "solar")


def _three_band_clickthrough(three, key, arrive_from):
    """Bands button, then a band's own legend entry: every band a flat mesh."""
    three.evaluate("k => window.__SA3.switchTo(k)", arrive_from)
    three.evaluate("k => window.__SA3.switchTo(k)", key)

    # From the Bands button.
    three.get_by_text("Bands:", exact=False).first.click()
    three.wait_for_timeout(200)
    report = three.evaluate("() => window.__t3.report()")
    solvent = [r for r in report if r["solvent"]]
    assert solvent, f"{key}: no solvent bands"
    for r in report:
        assert r["isMesh"] and not r["isPoints"] and not r["isLine"], r
        # A band with no liquid phase at this pressure (carbon dioxide at
        # 1 bar) is an empty mesh, and must never be drawn.
        assert (r["triangles"] > 0) == r["hasRing"], r
        assert r["hasRing"] or not r["visible"], r
        assert r["dev"] < 1e-6, f"{key}: {r['name']} is not planar ({r['dev']:.2e})"
    assert all(r["visible"] for r in solvent if r["hasRing"]), (
        f"{key}: Bands button left some off")

    # Off, then one band from its own legend entry.
    three.get_by_text("Bands:", exact=False).first.click()
    first = next(r["name"] for r in solvent if r["hasRing"])
    per_body = three.get_by_label("Enable per-body solvents")
    if three.evaluate("() => window.__SA3.bandsCondense()"):
        # More than one star: the legend lists a solvent once, and its row moves that band round every star.
        kind = next(r["kind"] for r in solvent if r["name"] == first)
        rows = three.locator("input[data-kind=bandsolvent]")
        assert rows.count() == len({r["kind"] for r in solvent}) < len(solvent)
        assert three.locator("input[data-kind=band]").count() == len(report) - len(solvent)   # belts only
        row = three.locator(f"input[data-kind=bandsolvent][data-key='{kind}']")
        label = row.locator("xpath=..").inner_text()
        assert label and all(r["name"] != label for r in solvent) and label.split(" (")[0] in first
        row.check()
        three.wait_for_timeout(200)
        now = three.evaluate("() => window.__t3.report()")
        assert {r["name"] for r in now if r["visible"]} == {
            r["name"] for r in solvent if r["kind"] == kind and r["hasRing"]}
        for r in now:
            assert r["isMesh"] and r["dev"] < 1e-6, r
        row.uncheck()
        # "Enable per-body solvents" brings back a row for every star's band.
        per_body.check()
        assert three.locator("input[data-kind=bandsolvent]").count() == 0
        assert three.locator("input[data-kind=band]").count() == len(report)
    else:
        assert per_body.count() == 0 and three.locator("input[data-kind=bandsolvent]").count() == 0
    three.locator("label", has_text=first).first.locator("input").check()
    three.wait_for_timeout(200)
    shown = [r["name"] for r in three.evaluate("() => window.__t3.report()")
             if r["solvent"] and r["visible"]]
    assert shown == [first], f"{key}: the legend entry did not show only {first!r}"
    if per_body.count():
        # Back to one row per solvent: the solvent's row is half-ticked while one star's band is on alone.
        per_body.uncheck()
        row = three.locator(f"input[data-kind=bandsolvent][data-key='{kind}']")
        assert row.is_checked() and row.evaluate("b => b.indeterminate")
        assert three.locator("input[data-kind=band]").count() == len(report) - len(solvent)


@pytest.mark.parametrize("key", BUILTIN_NAMES)
def test_three_zooming_out_brings_the_whole_system_into_view(three, key):
    three.evaluate("k => window.__SA3.switchTo(k)", key)
    three.evaluate("""() => {
      const S = window.__SA3; let best = null, bd = -1;
      for (const b of S.bodies()) { const d = b.obj.position.length();
                                    if (d > bd) { bd = d; best = b; } }
      S.frameBody(best);
    }""")
    three.wait_for_function("() => !window.__SA3.flying()", timeout=10_000)  # the 700 ms flight
    # Then further in, until something is out of view: Proxima c's own
    # framing still holds the whole Proxima system.
    three.evaluate("""async () => {
      const el = window.__SA3.renderer.domElement, r = el.getBoundingClientRect();
      for (let i = 0; i < 40 && !window.__t3.inView().length; i++) {
        el.dispatchEvent(new WheelEvent('wheel', {deltaY: -100, bubbles: true,
          cancelable: true, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2}));
        await new Promise(res => setTimeout(res, 60));
      }
      await new Promise(res => setTimeout(res, 800));
    }""")
    assert three.evaluate("() => window.__t3.inView().length"), (
        f"{key}: framing the outermost body left everything in view, so this "
        "proves nothing")
    result = three.evaluate("n => window.__t3.zoomOut(n)", MAX_WHEEL_EVENTS)
    print(f"\n{key} (three.js): whole system in view after {result['events']} "
          f"wheel events, frames p50 {result['p50']:.0f} ms, "
          f"p95 {result['p95']:.0f} ms, max {result['max']:.0f} ms")
    assert not result["outside"], f"{key}: still out of view: {result['outside']}"
    assert result["max"] < STALL_MS, f"{key}: a {result['max']:.0f} ms frame"


_THREE_BAND_CHECK = r"""
(key) => {
  // Every solvent band's drawn vertices (local + mesh position, i.e. world)
  // against the ring Python built into the figure, band for band.
  const S = window.__SA3, want = window.SA3_SYSTEMS[key].bands, out = [];
  S.bands().forEach((m, k) => {
    if (!m.userData.solvent || !want[k].pos.length) return;
    const a = m.geometry.attributes.position.array, p = m.position, w = want[k].pos;
    let size = 0, err = 0;
    for (let i = 0; i < w.length; i += 3) {
      size = Math.max(size, Math.hypot(w[i] - p.x, w[i+1] - p.y, w[i+2] - p.z));
    }
    for (let i = 0; i < w.length; i++) {
      err = Math.max(err, Math.abs(a[i] + [p.x, p.y, p.z][i % 3] - w[i]));
    }
    out.push({name: m.userData.name, n: a.length, want: w.length, rel: err / (size || 1)});
  });
  return out;
}
"""


@pytest.mark.parametrize("key", BUILTIN_NAMES)
def test_three_sliders_rebuild_the_bands_python_builds(three, key):
    three.evaluate("k => window.__SA3.switchTo(k)", key)
    # On load the viewer has already rebuilt every band through band_kit.js
    # at the panel's pressure -- the figure's own -- so it must have landed
    # on Python's ring, to float32.
    report = three.evaluate(_THREE_BAND_CHECK, key)
    assert report, f"{key}: no solvent band with a ring"
    for r in report:
        assert r["n"] == r["want"], r
        assert r["rel"] < 1e-6, f"{key}: {r['name']} differs from Python ({r['rel']:.1e})"

    # Type a pressure: every name follows, and every band is still a planar
    # mesh.  A band with no liquid phase is hidden but stays asked-for.
    three.get_by_text("Bands:", exact=False).first.click()
    box = three.get_by_label("Pressure")
    box.fill("17.8")
    box.press("Enter")
    three.wait_for_timeout(400)
    bands = three.evaluate("() => window.__t3.report()")
    for r in (b for b in bands if b["solvent"]):
        assert "17.8 bar" in r["name"], r["name"]
        assert r["isMesh"] and not r["isPoints"], r
        assert r["triangles"] == 0 or r["dev"] < 1e-6, r
    states = three.evaluate("""() => window.__SA3.bands().filter(m => m.userData.solvent)
        .map(m => ({on: m.userData.on, ring: m.userData.hasRing, visible: m.visible}))""")
    assert all(s["on"] for s in states)
    assert all(s["visible"] == s["ring"] for s in states)

    # Back to 1 bar: exactly the rings Python built.
    box.fill("1")
    box.press("Enter")
    three.wait_for_timeout(400)
    for r in three.evaluate(_THREE_BAND_CHECK, key):
        assert r["rel"] < 1e-6, f"{key}: {r['name']} did not come back ({r['rel']:.1e})"


def test_three_the_sliders_carry_across_a_system_switch(three):
    box = three.get_by_label("Pressure")
    box.fill("17.8")
    box.press("Enter")
    three.wait_for_timeout(300)
    three.evaluate("() => window.__SA3.switchTo('trappist-1')")
    names = three.evaluate("""() => window.__SA3.bands()
        .filter(m => m.userData.solvent).map(m => m.userData.name)""")
    assert names and all("17.8 bar" in n for n in names), names


def test_three_a_typed_value_past_the_end_clamps_and_says_so(three):
    box = three.get_by_label("Pressure")
    box.fill("500")
    box.press("Enter")
    three.wait_for_timeout(300)
    assert three.evaluate("() => window.__SA3.bandValues().P") == 100
    assert three.get_by_text("Range is", exact=False).first.is_visible()


def test_three_search_frames_a_body_and_opens_its_info_panel(three):
    three.evaluate("() => window.__SA3.switchTo('solar')")
    search = three.get_by_placeholder("Find in system…")
    search.fill("earth")
    search.press("Enter")
    # The flight is FLY_MS of animation frames, which a hosted CI runner's
    # software WebGL can stretch well past a fixed wait: poll for arrival.
    off_js = """() => { const S = window.__SA3;
        const e = S.bodies().find(b => b.data.name === 'Earth').obj.position;
        return S.controls.target.distanceTo(e); }"""
    try:
        three.wait_for_function(f"() => ({off_js})() < 1e-6", timeout=10_000)
    except Exception:
        pass  # the assertion below reports how far off it stopped
    off = three.evaluate(off_js)
    assert off < 1e-6, f"the camera is not on Earth ({off} AU off)"
    panel = three.locator("#_sa_info_panel")
    assert panel.is_visible() and "Earth" in panel.inner_text()


_MARKER_SIZES = """() => { const S = window.__SA3, ratio = S.renderer.getPixelRatio();
  return Object.fromEntries(S.bodies().map(b => [b.data.name,
    [b.obj.material.size / ratio, b.data.size]])); }"""


_FIRST_DRAWN = """f => { const S = window.__SA3, b = S.bodies()[0];
  return Math.abs(b.obj.material.size / S.renderer.getPixelRatio() - b.data.size * f) < 1e-6; }"""


def test_three_markers_are_smaller_on_a_phone(page, three_url):
    # Every body is drawn at 55% on a phone, and the change follows the
    # layout live: a phone turned, a window narrowed.  0.9 is the Plotly match.
    # (Neither system is crowded, and no marker here is small enough to meet the 2 px floor.)
    page.set_viewport_size({"width": 1400, "height": 850})
    page.goto(three_url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    wide = page.evaluate(_MARKER_SIZES)
    assert all(drawn == pytest.approx(size * 0.9) for drawn, size in wide.values())
    page.set_viewport_size({"width": 390, "height": 844})
    # The media query's change event lands on the next rendering step, after
    # matchMedia() already says so: wait for the markers, not the query.
    page.wait_for_function(_FIRST_DRAWN, arg=0.9 * 0.55, timeout=5_000)
    phone = page.evaluate(_MARKER_SIZES)
    assert all(drawn == pytest.approx(max(size * 0.9 * 0.55, min(size * 0.9, 2))) for drawn, size in phone.values())
    assert phone["Sun"][0] == pytest.approx(wide["Sun"][0] * 0.55)
    # A system opened on the phone is built small, not just resized.
    page.evaluate("() => window.__SA3.switchTo('trappist-1')")
    built = page.evaluate(_MARKER_SIZES)
    assert all(drawn == pytest.approx(max(size * 0.9 * 0.55, min(size * 0.9, 2))) for drawn, size in built.values())
    page.set_viewport_size({"width": 1400, "height": 850})
    page.wait_for_function(_FIRST_DRAWN, arg=0.9, timeout=5_000)
    back = page.evaluate(_MARKER_SIZES)
    assert all(drawn == pytest.approx(size * 0.9) for drawn, size in back.values())


def test_three_a_phone_folds_featured_bands_and_legend(page, three_url):
    # At iPhone size the featured buttons, band panel and legend are folded
    # dropdowns, closed until tapped (docs/architecture/three-renderer.md,
    # "On a phone").  Every other browser test runs wide, where none of this shows.
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(three_url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.evaluate(_THREE_HELPERS)
    trappist = page.get_by_role("button", name="TRAPPIST-1", exact=True)
    pressure = page.get_by_label("Pressure")
    a_row = page.locator("input[data-kind=body]").first
    assert not trappist.is_visible() and not pressure.is_visible() and not a_row.is_visible()

    # The toolbar is one row of icons plus a ⋯ menu holding the rest.
    about = page.get_by_role("button", name="About", exact=False)
    menu = page.get_by_role("button", name="More controls")
    assert not about.is_visible()
    bar = page.get_by_role("button", name="Orient").bounding_box()
    assert abs(menu.bounding_box()["y"] - bar["y"]) < 4, "the ⋯ button left the first row"
    menu.click()
    assert about.is_visible() and page.get_by_label("Search bodies, bands and orbits").is_visible()
    menu.click()
    assert not about.is_visible()

    # Featured: the toggle names the open system; a pick opens it and folds up.
    toggle = page.locator("button[aria-haspopup=menu]", has_text="★")
    assert "Solar System" in toggle.inner_text()
    toggle.click()
    trappist.click()
    page.wait_for_function("window.__SA3.key === 'trappist-1'", timeout=30_000)
    assert "TRAPPIST-1" in toggle.inner_text() and not trappist.is_visible()

    # The band header carries the values, and opening it shows the sliders.
    head = page.get_by_role("button", name="Band inputs", exact=False)
    assert "1 bar" in head.inner_text()
    head.click()
    assert pressure.is_visible()
    # The legend: opening it folds the band panel away again.
    page.get_by_role("button", name="Legend", exact=False).click()
    assert a_row.is_visible() and not pressure.is_visible()

    # The bands still come on, flat, from the Bands button.
    page.get_by_role("button", name="Bands", exact=False).click()
    page.wait_for_timeout(300)
    assert page.get_by_role("button", name="Bands: On").is_visible()
    for r in page.evaluate("() => window.__t3.report()"):
        if r["solvent"]:
            assert r["isMesh"] and not r["isPoints"] and r["dev"] < 1e-6, r

    # Wide again (a phone turned into a tablet, a window dragged): unfolded.
    page.set_viewport_size({"width": 1400, "height": 850})
    page.wait_for_timeout(300)
    assert trappist.is_visible() and pressure.is_visible() and a_row.is_visible()
    assert not toggle.is_visible() and not menu.is_visible() and about.is_visible()
    assert page.get_by_text("Orient").is_visible()           # labelled again
    assert not errors, errors


# ── Playback dock, and a system that fits the window (three-renderer.md, "The dock") ──

_PHONES = [(390, 844), (360, 740), (844, 390)]

# Play, as the page holds it: where it is, and whether it is what a tap at its centre reaches.
_PLAY = """() => {
  const b = document.querySelector('#sa3-dock button'), r = b.getBoundingClientRect();
  const hit = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
  const d = document.getElementById('sa3-dock').getBoundingClientRect();
  return { inDock: !!b, onTop: hit === b, left: r.left, right: r.right, top: r.top, bottom: r.bottom,
           dock: { top: d.top, bottom: d.bottom, height: d.height },
           slider: document.querySelector('#sa3-dock input[type=range]').getBoundingClientRect().width,
           W: innerWidth, H: innerHeight, scrollW: document.documentElement.scrollWidth }; }"""

# How much of the window the drawn orbits take: the largest |x| and |y| of any orbit point, in
# normalised device coordinates (1 is the window's edge).
_ORBIT_SPAN = """() => { const S = window.__SA3, cam = S.camera, v = cam.position.clone();
  cam.updateMatrixWorld(); let x = 0, y = 0;
  for (const o of S.lines()) {
    if (!/ orbit$/.test(o.userData.name) || !o.visible) continue;
    const a = o.geometry.attributes.instanceStart || o.geometry.attributes.position;
    for (let i = 0; i < a.count; i++) {
      v.set(a.getX(i), a.getY(i), a.getZ(i)).applyMatrix4(o.matrixWorld).project(cam);
      x = Math.max(x, Math.abs(v.x)); y = Math.max(y, Math.abs(v.y));
    } }
  return { x, y, d: cam.position.distanceTo(S.controls.target) }; }"""


def _phone(page, url, width, height):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": width, "height": height})
    page.goto(url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.evaluate(_THREE_HELPERS)
    return errors


@pytest.mark.parametrize("width,height", [(1400, 850)] + _PHONES)
def test_three_play_is_in_a_dock_along_the_bottom_and_nothing_covers_it(page, three_url, width, height):
    # Playback has the bottom edge on every screen.  Play is what a tap on it reaches whatever
    # else is open: the info panel (which once drew over the toolbar), the legend, the band panel.
    errors = _phone(page, three_url, width, height)
    compact = width <= 700 or height <= 500

    def play():
        p = page.evaluate(_PLAY)
        assert p["inDock"] and p["onTop"], p
        assert 0 <= p["left"] and p["right"] <= p["W"] and p["bottom"] <= p["H"], p
        assert p["dock"]["bottom"] == pytest.approx(p["H"], abs=1) and p["top"] > p["H"] / 2, p
        assert p["scrollW"] <= p["W"], "the page scrolls sideways"
        return p

    first = play()
    # The scrubber has the width Play and the date leave: the best part of the window.
    assert first["slider"] > 0.45 * width
    page.evaluate("() => window.__SA3.showInfo('Jupiter')")
    page.wait_for_timeout(400)
    panel = page.locator("#_sa_info_panel")
    assert panel.is_visible()
    box = panel.bounding_box()
    assert box["y"] >= 0 and box["y"] + box["height"] <= first["dock"]["top"] + 1, "the panel is under the dock"
    assert box["x"] + box["width"] <= width
    play()
    if compact:
        legend = page.get_by_role("button", name="Legend", exact=False)
        legend.click()
        play()
        legend.click()          # open, it is drawn over the band panel's header
        page.get_by_role("button", name="Band inputs", exact=False).click()
        play()
    # The time range opens upward, inside the window.
    page.get_by_role("button", name="Time range").click()
    rows = page.get_by_role("menuitemradio")
    assert rows.count() >= 3
    for i in range(rows.count()):
        r = rows.nth(i).bounding_box()
        assert r["y"] >= 0 and r["y"] + r["height"] <= first["top"] and r["x"] >= 0 \
            and r["x"] + r["width"] <= width, r
    page.get_by_role("button", name="Time range").click()
    # It plays from there, and the dock does not change height as the date runs.
    page.get_by_role("button", name="Play").click()
    page.wait_for_function("window.__SA3.anim().frame > 3", timeout=10_000)
    assert page.evaluate(_PLAY)["dock"]["height"] == first["dock"]["height"]
    page.get_by_role("button", name="Pause").click()
    assert not page.evaluate("window.__SA3.anim().playing")
    assert not errors, errors


def test_three_the_info_panel_closes_from_its_button_and_from_a_tap_on_nothing(page, three_url):
    errors = _phone(page, three_url, 390, 844)
    panel = page.locator("#_sa_info_panel")
    page.evaluate("() => window.__SA3.showInfo('Jupiter')")
    page.wait_for_timeout(400)
    assert panel.is_visible()
    page.get_by_role("button", name="Close").click()
    page.wait_for_timeout(500)
    assert not panel.is_visible()
    # A tap on empty sky: no body under it, so the panel goes.
    page.evaluate("() => window.__SA3.showInfo('Jupiter')")
    page.wait_for_timeout(600)
    spot = page.evaluate("""() => { const S = window.__SA3;
        for (const [x, y] of [[40, 400], [350, 420], [60, 600], [330, 250]]) if (!S.pick(x, y)) return [x, y];
        return null; }""")
    assert spot, "nowhere empty to tap"
    page.mouse.click(*spot)
    page.wait_for_timeout(500)
    assert not panel.is_visible()
    assert not errors, errors


@pytest.mark.parametrize("key", ["solar", "alpha-centauri"])
def test_three_a_system_is_framed_inside_a_phones_window(page, three_url, key):
    # Upright, the window's width is what limits the view: every orbit is inside it on arrival and
    # after Orient, and the system is not left small in the middle either.
    errors = _phone(page, three_url, 390, 844)
    page.evaluate("k => window.__SA3.switchTo(k)", key)
    opened = page.evaluate(_ORBIT_SPAN)
    assert opened["x"] <= 1 and opened["y"] <= 1, opened
    assert opened["x"] > 0.5, opened
    page.evaluate("() => window.__SA3.orient(false, 'above')")
    above = page.evaluate(_ORBIT_SPAN)
    assert above["x"] <= 1 and above["y"] <= 1, above
    assert not errors, errors


def test_three_a_wide_window_is_framed_as_it_always_was(three):
    # The fit only ever moves the camera back, and a wide window needs none of it.
    r = three.evaluate("""() => { const S = window.__SA3; S.switchTo('solar');
        return { d: S.camera.position.length(), max: S.controls.maxDistance }; }""")
    half = r["max"] / 60
    assert r["d"] == pytest.approx(1.25 * 3 ** 0.5 * 1.3 * half, rel=1e-6)
    three.evaluate("() => window.__SA3.orient(false, 'above')")
    assert three.evaluate("() => window.__SA3.camera.position.length()") == pytest.approx(2.4 * half, rel=1e-5)


def test_three_a_turned_phone_is_framed_again_unless_the_view_was_moved(page, three_url):
    errors = _phone(page, three_url, 390, 844)
    upright = page.evaluate(_ORBIT_SPAN)
    page.set_viewport_size({"width": 844, "height": 390})
    page.wait_for_function("d => Math.abs(window.__SA3.camera.position.length() - d) > d * 0.05",
                           arg=upright["d"], timeout=5_000)
    side = page.evaluate(_ORBIT_SPAN)
    assert side["d"] < upright["d"] and side["x"] <= 1 and side["y"] <= 1, (upright, side)
    # The user's own view is theirs: a drag, and the next turn leaves the camera where it is.
    page.mouse.move(400, 200)
    page.mouse.down()
    page.mouse.move(460, 230, steps=4)
    page.mouse.up()
    page.evaluate("() => window.__SA3.settle()")
    mine = page.evaluate(_ORBIT_SPAN)["d"]
    page.set_viewport_size({"width": 390, "height": 844})
    page.wait_for_timeout(400)
    assert page.evaluate(_ORBIT_SPAN)["d"] == pytest.approx(mine)
    assert not errors, errors


def test_app_play_is_in_reach_in_a_view_with_long_dates_on_a_phone(page, app_url):
    # Nearest Bursts' date is a sentence.  On a phone it has a line of its own over the scrubber,
    # which keeps its width; Play is still the first thing in the dock.
    errors = _phone(page, app_url + "?intro=0", 360, 740)
    _open_bursts(page)
    p = page.evaluate(_PLAY)
    assert p["inDock"] and p["onTop"] and p["bottom"] <= p["H"] and p["scrollW"] <= p["W"], p
    assert p["slider"] > 0.5 * 360
    date = page.locator("#sa3-dock span").last.bounding_box()
    assert date["y"] + date["height"] <= p["top"] + 1, "the date is not on its own line over Play"
    assert not errors, errors



def test_three_a_long_span_plays_for_longer_and_the_menu_says_so(three):
    # The frames are the figure's; a span that declares its seconds spreads them over that.
    r = three.evaluate("""() => { const S = window.__SA3; S.switchTo('solar');
        const out = { base: S.frameMs(), n: S.nFrames() };
        S.setTimeSpan('longest'); out.long = S.frameMs();
        S.setTimeSpan('shortest'); out.short = S.frameMs();
        S.setTimeSpan('default'); out.back = S.frameMs();
        return out; }""")
    assert r["base"] == r["back"] == 50
    assert r["long"] * r["n"] == pytest.approx(90_000) and r["short"] * r["n"] == pytest.approx(6_000)
    three.get_by_role("button", name="Time range").click()
    assert three.get_by_role("menuitemradio", name="plays in 1 min 30 s", exact=False).count() == 1
    assert "plays in" not in three.get_by_role("menuitemradio", name="Default", exact=False).inner_text()
    three.get_by_role("button", name="Time range").click()


def test_three_a_framed_body_is_followed_as_time_moves_and_orient_lets_go(three):
    # Double-click, search and the info panel's button frame a body (frameBody).  From then on the
    # camera moves with it, so it stays where it was on the screen through Play and the scrubber.
    where = """() => { const S = window.__SA3, b = S.bodies().find(x => x.data.name === 'Mars');
        S.camera.updateMatrixWorld(); const v = b.obj.position.clone().project(S.camera);
        return { x: v.x, y: v.y, off: b.obj.position.distanceTo(S.controls.target), name: S.following() }; }"""
    three.evaluate("""() => { const S = window.__SA3; S.switchTo('solar');
        S.frameBody(S.bodies().find(b => b.data.name === 'Mars')); }""")
    three.wait_for_function("() => !window.__SA3.flying()", timeout=10_000)
    start = three.evaluate(where)
    assert start["name"] == "Mars" and abs(start["x"]) < 1e-3 and abs(start["y"]) < 1e-3
    three.evaluate("() => window.__SA3.setFrame(40)")
    # The follow is a step of the render loop: wait for frames, not for a time.  200 ms was not
    # always one frame on a slow runner, and the camera had then not moved at all.
    three.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    moved = three.evaluate(where)
    assert abs(moved["x"]) < 1e-3 and abs(moved["y"]) < 1e-3 and moved["off"] < 1e-6 * 1.5, moved
    # Turning the view keeps following; Orient lets go.
    three.mouse.move(700, 450)
    three.mouse.down()
    three.mouse.move(740, 470, steps=4)
    three.mouse.up()
    assert three.evaluate("() => window.__SA3.following()") == "Mars"
    three.evaluate("() => window.__SA3.orient(false, 'above')")
    assert three.evaluate("() => window.__SA3.following()") is None
    three.evaluate("() => window.__SA3.setFrame(0)")


def test_three_searching_a_band_switches_on_that_band_only(three):
    three.evaluate("() => window.__SA3.switchTo('solar')")
    search = three.get_by_placeholder("Find in system…")
    search.fill("water band")
    search.press("Enter")
    three.wait_for_timeout(300)
    on = three.evaluate("""() => window.__SA3.bands()
        .filter(m => m.userData.solvent && m.userData.on).map(m => m.userData.name)""")
    assert on and all(n.lower().startswith("water band") for n in on), on
    assert three.evaluate("() => window.__SA3.bandState()") == "Some"


def test_three_a_search_with_no_match_says_so(three):
    search = three.get_by_placeholder("Find in system…")
    search.fill("no such body")
    search.press("Enter")
    assert three.get_by_text("No match for", exact=False).first.is_visible()


def test_plotly_search_still_finds_a_body_and_opens_its_info_panel(viewer):
    # searchTrace now ranks through band_kit.js's _nameMatches, and the info
    # panel lives in the kit; the Plotly viewer must behave exactly as before.
    _open(viewer, "solar")
    viewer.evaluate("q => window.__t.search(q)", "jupiter")
    panel = viewer.locator("#_sa_info_panel")
    assert panel.is_visible() and "Jupiter" in panel.inner_text()
    x = viewer.evaluate("() => window.__t.gd().layout.scene.xaxis.range")
    assert x[1] - x[0] < 10, f"search did not zoom to Jupiter's system: {x}"


def test_plotly_typed_pressure_renames_every_band(viewer):
    _open(viewer, "solar")
    box = viewer.get_by_label("Pressure")
    box.fill("17.8")
    box.press("Enter")
    viewer.wait_for_timeout(600)
    names = [r["name"] for r in viewer.evaluate("() => window.__t.bandReport()")
             if "band" in r["name"] and "Belt" not in r["name"]]
    assert names and all("17.8 bar" in n for n in names), names


def _target_is(page, name):
    return page.evaluate("""n => { const S = window.__SA3;
        const b = S.bodies().find(x => x.data.name === n);
        return S.controls.target.distanceTo(b.obj.position) < 1e-6; }""", name)


def _landed(page):
    # A flight is 700 ms of wall clock, but a software-GPU stall can hold a
    # frame for ~350 ms (the sky's first composite, about a second after
    # load), so wait for the flight to end rather than for a fixed time.
    page.wait_for_function("() => !window.__SA3.flying()", timeout=5_000)


def test_three_a_moons_orbit_rides_with_its_planet(three):
    # Drawn round Earth where Earth is at frame 0; without the carry, Earth
    # and the Moon leave the ellipse within a few frames.
    three.evaluate("() => window.__SA3.switchTo('solar')")
    offsets = three.evaluate("""() => {
      const A = window.__SA3, n = A.nFrames();
      const earth = A.bodies().find(b => b.data.name === 'Earth').obj;
      const orbit = A.lines().find(o => o.userData.name === 'Moon orbit');
      return [0, Math.floor(n / 3), Math.floor(2 * n / 3) + 0.5].map(f => {
        A.setFrame(f);
        return [earth.position.toArray(), orbit.position.clone().sub(earth.position).toArray()];
      });
    }""")
    # The whole position, not x alone: on some opening dates Earth's x a third
    # of a year on is back within 1e-3 AU of frame 0's (7 Oct 2026: 0.0003).
    (p0, first), *rest = offsets
    for p, off in rest:
        assert math.dist(p, p0) > 1e-3, "Earth did not move"
        assert off == pytest.approx(first, abs=1e-9), "the Moon's orbit left Earth behind"


@pytest.mark.parametrize("key", ["castor", "alpha-centauri"])
def test_three_a_band_rides_with_its_star(three, key):
    # Each band is built round its star where the star is at frame 0.  A star
    # in orbit must carry its bands with it, through a slider rebuild too;
    # the primary at the origin keeps its own still.
    three.evaluate("k => window.__SA3.switchTo(k)", key)
    three.get_by_text("Bands:", exact=False).first.click()
    report = three.evaluate("""() => {
      const A = window.__SA3, n = A.nFrames(), out = [];
      const frames = [0, Math.floor(n / 3), Math.floor(2 * n / 3) + 0.5];
      const run = () => frames.map(f => {
        A.setFrame(f);
        return A.bands().filter(m => m.userData.solvent && m.userData.hasRing).map(m => {
          const star = A.bodies().find(b => b.data.name === m.userData.follows).obj;
          return [m.userData.follows, star.position.toArray(),
                  m.position.clone().sub(star.position).toArray()];
        });
      });
      out.push(run());
      A.recomputeBands(3, 0.3, 33);
      out.push(run());
      return out;
    }""")
    for runs in report:
        first, *rest = runs
        moved = set()
        for later in rest:
            for (star, p0, off0), (_, p, off) in zip(first, later):
                if math.dist(p, p0) > 1e-6:
                    moved.add(star)
                assert off == pytest.approx(off0, abs=1e-7), f"{key}: {star}'s band left it behind"
        assert moved, f"{key}: no band-bearing star moved, so this proves nothing"


def test_three_back_returns_through_each_jump(three):
    three.evaluate("() => window.__SA3.switchTo('solar')")
    start = three.evaluate("() => window.__SA3.controls.target.toArray()")
    search = three.get_by_placeholder("Find in system…")
    for q in ("earth", "jupiter"):
        search.fill(q)
        search.press("Enter")
        _landed(three)
    assert _target_is(three, "Jupiter")
    back = three.get_by_role("button", name="Back")
    back.click()
    _landed(three)
    assert _target_is(three, "Earth"), "Back did not return to Earth"
    back.click()
    _landed(three)
    now = three.evaluate("() => window.__SA3.controls.target.toArray()")
    assert now == pytest.approx(start, abs=1e-9), "Back did not return to the opening view"
    back.click()
    assert three.get_by_text("Already at the widest view").first.is_visible()


def test_three_a_jump_made_mid_flight_goes_back_to_where_that_flight_was_going(three):
    # Searching again before the first flight lands must not store the point
    # the camera had reached, or Back stops short of Earth.
    three.evaluate("() => window.__SA3.switchTo('solar')")
    three.evaluate("() => { window.__SA3.search('earth'); window.__SA3.search('jupiter'); }")
    _landed(three)
    assert _target_is(three, "Jupiter")
    three.evaluate("() => window.__SA3.goBack()")
    _landed(three)
    assert _target_is(three, "Earth"), "Back stopped where the first flight had got to"


def test_three_scroll_zoom_is_not_a_jump(three):
    # Only double-clicks and searches go in the history, as in Plotly.
    three.evaluate("() => window.__SA3.switchTo('solar')")
    three.evaluate("""async () => {
      const el = window.__SA3.renderer.domElement, r = el.getBoundingClientRect();
      for (let i = 0; i < 10; i++) {
        el.dispatchEvent(new WheelEvent('wheel', {deltaY: -100, bubbles: true,
          cancelable: true, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2}));
        await new Promise(res => setTimeout(res, 30));
      }
    }""")
    assert three.evaluate("() => window.__SA3.viewHistory()") == 0


# ── Free rotation (docs/architecture/three-renderer.md, rule 7) ───────────────
# OrbitControls was a turntable round world +Y, read once at construction, so
# a drag stopped dead with the Solar System edge-on.  A drag eases in and
# coasts out over frames, and CI's software GPU draws few of them, so each
# check applies what is left at once (__SA3.settle) and measures the result.

_VIEW = """() => { const S = window.__SA3, off = S.camera.position.clone().sub(S.controls.target);
  return { dir: off.clone().normalize().toArray(), dist: off.length(),
           up: S.camera.up.toArray(), pos: S.camera.position.toArray() }; }"""


def _solar(page):
    page.evaluate("() => window.__SA3.switchTo('solar')")
    _landed(page)
    return page.evaluate(_VIEW)


def _settled(page):
    page.evaluate("() => window.__SA3.settle()")
    assert not page.evaluate("() => window.__SA3.spinning()")
    return page.evaluate(_VIEW)


def _deg(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b))))))


def _drag(page, deg, axis, shift=False):
    """One drag across the canvas centre worth `deg` of turn (at most ~half a screen)."""
    left, top, w, h = page.evaluate("""() => { const r = window.__SA3.renderer.domElement
      .getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }""")
    px = deg / (360 / h * 0.6)                   # controls.rotateSpeed
    cx, cy = left + w / 2, top + h / 2
    at = lambda f: (cx + px * f, cy) if axis == "x" else (cx, cy + px * f)
    if shift:
        page.keyboard.down("Shift")
    page.mouse.move(*at(-0.5))
    page.mouse.down()
    for i in range(1, 21):
        page.mouse.move(*at(i / 20 - 0.5))
    page.mouse.up()
    if shift:
        page.keyboard.up("Shift")


def test_three_a_drag_carries_the_camera_over_the_pole(three):
    # Three downward drags of 90 deg turn the camera up, over the top, down the
    # far side and under the system.  A turntable stops at the first pole.
    v0 = _solar(three)
    n = v0["up"]                                  # the band plane's normal
    e0 = sum(a * b for a, b in zip(v0["dir"], n))
    for _ in range(3):
        _drag(three, 90, "y")
        v = _settled(three)
    e = sum(a * b for a, b in zip(v["dir"], n))
    assert e == pytest.approx(-math.sqrt(1 - e0 * e0), abs=0.02), (
        f"elevation {e:.3f} after 270 deg; the old turntable stalled edge-on, near 0")
    assert v["dist"] == pytest.approx(v0["dist"], rel=1e-9), "a rotation zoomed"


def test_three_dragging_sideways_never_stops(three):
    v = _solar(three)
    turned = 0.0
    for _ in range(8):
        before = v["dir"]
        _drag(three, 90, "x")
        v = _settled(three)
        turned += _deg(before, v["dir"])
    assert turned == pytest.approx(720, abs=10), f"eight 90 deg drags turned {turned:.0f} deg"


def test_three_shift_drag_rolls_the_view(three):
    v0 = _solar(three)
    _drag(three, 90, "x", shift=True)
    v = _settled(three)
    assert v["pos"] == pytest.approx(v0["pos"], rel=1e-9, abs=1e-12), "a roll moved the camera"
    assert _deg(v0["up"], v["up"]) == pytest.approx(90, abs=3)


def test_three_a_two_finger_twist_rolls_the_view(three):
    # Real touches through the DevTools protocol, so the pointer ids are live
    # and OrbitControls' pinch runs on the same gesture.  A twist about a fixed
    # midpoint at a fixed spread is no pinch and no pan: only the roll.
    v0 = _solar(three)
    cdp = three.context.new_cdp_session(three)
    cdp.send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})
    cx, cy = three.evaluate("""() => { const r = window.__SA3.renderer.domElement
      .getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }""")

    def points(deg):
        a = math.radians(deg)
        return [{"x": cx + s * 120 * math.cos(a), "y": cy + s * 120 * math.sin(a), "id": i}
                for i, s in enumerate((-1, 1))]

    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": points(0)})
    for deg in range(3, 61, 3):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": points(deg)})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    v = _settled(three)
    assert _deg(v0["up"], v["up"]) == pytest.approx(60, abs=6)
    assert v["dir"] == pytest.approx(v0["dir"], abs=1e-6), "a twist turned the view direction"
    assert v["dist"] == pytest.approx(v0["dist"], rel=1e-6), "a twist zoomed"


def test_three_orient_levels_a_rolled_view(three):
    n = _solar(three)["up"]
    _drag(three, 90, "x", shift=True)
    _settled(three)
    three.get_by_role("button", name="Orient").click()
    _landed(three)
    assert three.evaluate("() => window.__SA3.camera.up.toArray()") == pytest.approx(n, abs=1e-9)


# ── Nearby Stellar Motion: the featured view ───────────────────────────────────
# Every Systems-tab star in galactic light years (docs/architecture/star-motion.md).
# tests/conftest.py points it at the committed snapshot.

VIEW = "nearby-star-motion"

_SCREEN_OF = """n => { const S = window.__SA3, b = S.bodies().find(x => x.data.name === n);
  const v = b.obj.position.clone().project(S.camera), r = S.renderer.domElement.getBoundingClientRect();
  return [r.left + (v.x + 1) / 2 * r.width, r.top + (1 - v.y) / 2 * r.height]; }"""


def _open_view(page):
    page.get_by_role("button", name="Nearby Stellar Motion").click()
    page.wait_for_function("k => window.__SA3.key === k", arg=VIEW)


def _systems_modeled(page):
    """Open the view's Systems Modeled dropdown (if it is not open already) and return its button."""
    btn = page.get_by_role("button", name="Systems Modeled")
    if btn.get_attribute("aria-expanded") != "true":
        btn.click()
    return btn


def _ticked(page, key):
    return page.locator(f"button[data-optional='{key}']").get_attribute("aria-checked") == "true"


def test_three_the_view_has_a_featured_button_and_opens_in_light_years(three):
    _open_view(three)
    assert three.evaluate("() => window.__SA3.units()") == "ly"
    assert three.evaluate("() => window.__SA3.bodies().length") > 300
    owned = three.evaluate("() => window.__SA3.lines().filter(l => l.userData.owner).length")
    assert owned > 300
    assert "Stars by spectral class" in three.locator("body").inner_text()


def test_three_clicking_a_star_shows_its_details(three):
    _open_view(three)
    three.evaluate("""() => { const S = window.__SA3;
      S.frameBody(S.bodies().find(b => b.data.name === 'tau Cet')); }""")
    three.wait_for_function("() => !window.__SA3.flying()", timeout=5_000)
    three.evaluate("() => window.SABandKit.hideInfoPanel()")
    three.wait_for_timeout(350)
    x, y = three.evaluate(_SCREEN_OF, "tau Cet")
    three.mouse.move(x, y)
    assert "ly from the Sun" in three.locator("body").inner_text()
    three.mouse.click(x, y)
    panel = three.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    text = panel.inner_text()
    for field in ("tau Cet", "Spectral type", "Age", "Mass", "Metallicity", "Stellar partners",
                  "Planets", "Luminosity", "Speed", "Direction of motion", "km/s"):
        assert field in text, field
    # Its Sources, behind their heading: a catalog that lists it, and where its motion came from, each a link.
    assert "Sources" in text and "Exists: SIMBAD" not in text
    panel.locator("#_sa_info_sources summary").click()
    text = panel.inner_text()
    assert "Exists: SIMBAD" in text and "Exists: NASA Exoplanet Archive" in text
    links = panel.locator("a").evaluate_all("as => as.map(a => [a.textContent, a.href])")
    assert links and all(href.startswith("https://") for _, href in links)
    assert any("simbad.cds.unistra.fr" in href for _, href in links)


def test_three_hiding_a_class_hides_its_stars_and_their_arrows(three):
    _open_view(three)
    three.locator("label", has_text="M-type").locator("input").uncheck()
    counts = three.evaluate("""() => { const S = window.__SA3;
      const m = S.bodies().filter(b => b.data.group === 'M-type');
      const names = new Set(m.map(b => b.data.name));
      // The planetless systems' arrows are off with their button, whatever a class row does.
      const optional = new Set(S.bodies().filter(b => b.data.optional).map(b => b.data.name));
      const own = S.lines().filter(l => names.has(l.userData.owner));
      const other = S.lines().filter(l => l.userData.owner && !names.has(l.userData.owner)
        && !optional.has(l.userData.owner) && l.userData.frame === S.motionFrame());
      return {m: m.length, mShown: m.filter(b => b.obj.visible).length,
              arrows: own.length, arrowsShown: own.filter(l => l.visible).length,
              otherShown: other.filter(l => l.visible).length, other: other.length}; }""")
    assert counts["m"] > 100 and counts["mShown"] == 0
    assert counts["arrows"] > 100 and counts["arrowsShown"] == 0
    assert counts["otherShown"] == counts["other"] > 0
    # ...and the motion row switches every arrow, leaving the stars.
    three.locator("label", has_text="Motion (").locator("input").uncheck()
    assert three.evaluate("() => window.__SA3.lines().filter(l => l.userData.owner && l.visible).length") == 0
    assert three.evaluate("() => window.__SA3.bodies().filter(b => b.data.group === 'G-type' && b.obj.visible).length") > 0


def test_three_the_known_objects_are_a_purple_layer_behind_their_button(three):
    # The Known within 100ly tab's unplotted objects: one cloud, off until its button turns it on.
    _open_view(three)
    cloud = """() => { const c = window.__SA3.clouds()[0];
      return {n: c.data.info.length, pts: c.pts.visible,
              arrows: Object.fromEntries(Object.entries(c.arrows).map(([k, l]) => [k, l.visible]))}; }"""
    off = three.evaluate(cloud)
    assert off["n"] > 9000 and not off["pts"] and not any(off["arrows"].values())
    assert "Unclassified (All Known Systems within 100 ly)" not in three.locator("body").inner_text()
    _systems_modeled(three)
    assert "All Known Systems within 100 ly" in three.locator("button[data-optional=known]").inner_text()
    three.locator("button[data-optional=known]").click()
    on = three.evaluate(cloud)
    assert on["pts"] and on["arrows"] == {"sun": True, "lsr": False}
    # Its arrows follow the Galaxy Motion Type button...
    three.evaluate("() => window.__SA3.setMotionFrame('lsr')")
    assert three.evaluate(cloud)["arrows"] == {"sun": False, "lsr": True}
    three.evaluate("() => window.__SA3.setMotionFrame('sun')")
    # ...search finds one of its objects and opens its panel...
    assert three.evaluate("() => window.__SA3.search('GJ 244 A')")
    three.wait_for_function("() => !window.__SA3.flying()", timeout=8_000)
    panel = three.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    assert "not yet classified" in panel.inner_text() and "Speed" in panel.inner_text()
    # ...and its legend row hides the points and the arrows together.
    three.locator("label", has_text="Unclassified (All Known Systems within 100 ly)").locator("input").uncheck()
    hidden = three.evaluate(cloud)
    assert not hidden["pts"] and not any(hidden["arrows"].values())


_DRIFT = """() => { const S = window.__SA3;
  const b = S.bodies().find(x => x.data.drift && x.data.drift.sun && x.data.name !== 'Solar System');
  const sun = S.bodies().find(x => x.data.name === 'Solar System');
  const c = S.clouds()[0], a = c.pts.geometry.attributes.position.array;
  return {name: b.data.name, pos: b.obj.position.toArray(), start: b.data.pos, drift: b.data.drift,
          sun: sun.obj.position.toArray(), cloud: [a[0], a[1], a[2]], cloudStart: c.data.pos.slice(0, 3),
          cloudDrift: c.data.drift.sun.slice(0, 3)}; }"""


def test_three_play_moves_every_star_along_its_arrow(three):
    _open_view(three)
    play = three.get_by_role("button", name="▶ Play")
    assert play.is_visible() and three.evaluate("() => window.__SA3.nFrames()") == 201
    assert three.get_by_text("Now", exact=True).first.is_visible()
    # The last frame: every moving star at its arrow's tip, 50,000 years on; the Sun, relative to itself, stays.
    three.evaluate("() => window.__SA3.setFrame(200)")
    d = three.evaluate(_DRIFT)
    assert d["pos"] == pytest.approx([p + v for p, v in zip(d["start"], d["drift"]["sun"])], abs=1e-3)
    assert d["sun"] == [0, 0, 0]
    assert d["cloud"] == pytest.approx([p + v for p, v in zip(d["cloudStart"], d["cloudDrift"])], abs=1e-3)
    assert "+50,000 yr" in three.locator("body").inner_text()
    # Relative to the local standard of rest the Sun moves too, along its green arrow.
    three.evaluate("() => window.__SA3.setMotionFrame('lsr')")
    d = three.evaluate(_DRIFT)
    assert d["pos"] == pytest.approx([p + v for p, v in zip(d["start"], d["drift"]["lsr"])], abs=1e-3)
    assert d["sun"] != [0, 0, 0]
    three.evaluate("() => window.__SA3.setMotionFrame('sun')")
    # Play runs the frames on; Pause stops them.
    three.evaluate("() => window.__SA3.setFrame(0)")
    play.click()
    three.wait_for_function("() => window.__SA3.anim().frame > 5", timeout=5_000)
    three.get_by_role("button", name="❚❚ Pause").click()
    f = three.evaluate("() => window.__SA3.anim().frame")
    three.wait_for_timeout(300)
    assert three.evaluate("() => window.__SA3.anim().frame") == f


_TRAILS = """() => { const S = window.__SA3, name = %s;
  const own = S.trails().filter(o => o.userData.owner === name);
  const c = S.clouds()[0];
  return {n: own.length,
          shown: own.filter(o => o.visible).map(o => o.userData.frame),
          ends: own.filter(o => o.userData.frame === 'sun').map(o => Array.from(o.geometry.attributes.position.array))[0],
          cloud: Object.fromEntries(Object.entries(c.trails).map(([k, l]) => [k, l.visible]))}; }"""


def test_three_play_can_run_the_past_and_both(three):
    _open_view(three)
    body = lambda: three.locator("body").inner_text()                          # noqa: E731
    frames = lambda: three.evaluate("() => window.__SA3.nFrames()")           # noqa: E731
    d = three.evaluate(_DRIFT)
    trails = lambda: three.evaluate(_TRAILS % json.dumps(d["name"]))          # noqa: E731
    back = [p - v for p, v in zip(d["start"], d["drift"]["sun"])]
    ahead = [p + v for p, v in zip(d["start"], d["drift"]["sun"])]
    # As it opens: the future, and no past trail drawn.
    assert three.evaluate("() => window.__SA3.driftRange()") == "future"
    t = trails()
    assert t["n"] == 2 and t["shown"] == [] and not any(t["cloud"].values())

    # The arrow beside Play opens the three ranges; the past is chosen from the menu itself.
    arrow = three.get_by_role("button", name="Time range")
    arrow.click()
    rows = three.get_by_role("menuitemradio")
    assert rows.count() == 3 and rows.nth(0).get_attribute("aria-checked") == "true"
    three.get_by_role("menuitemradio", name="\u221250,000 yr \u2192 Now").click()
    assert three.evaluate("() => window.__SA3.driftRange()") == "past"
    assert not three.get_by_role("menuitemradio").first.is_visible()
    # It opens on today, the range's last frame; its first is 50,000 years back, behind every star.
    assert frames() == 201 and three.evaluate("() => window.__SA3.anim().frame") == 200
    assert three.evaluate(_DRIFT)["pos"] == pytest.approx(d["start"], abs=1e-3)
    three.evaluate("() => window.__SA3.setFrame(0)")
    p = three.evaluate(_DRIFT)
    assert p["pos"] == pytest.approx(back, abs=1e-3) and p["sun"] == [0, 0, 0]
    assert p["cloud"] == pytest.approx([a - b for a, b in zip(p["cloudStart"], p["cloudDrift"])], abs=1e-3)
    assert "\u221250,000 yr" in body()
    # The trail: from there to where the star is now, in the chosen motion frame only.
    t = trails()
    assert t["shown"] == ["sun"] and t["ends"] == pytest.approx(back + d["start"], abs=1e-3)
    three.evaluate("() => window.__SA3.setMotionFrame('lsr')")
    assert trails()["shown"] == ["lsr"]
    assert three.evaluate(_DRIFT)["pos"] == pytest.approx(
        [p - v for p, v in zip(d["start"], d["drift"]["lsr"])], abs=1e-3)
    three.evaluate("() => window.__SA3.setMotionFrame('sun')")
    # The Motion row hides trails with the arrows, and a cloud's trails show with its set.
    three.locator("label", has_text="Motion (").locator("input").uncheck()
    assert trails()["shown"] == []
    three.locator("label", has_text="Motion (").locator("input").check()
    assert not any(trails()["cloud"].values())
    three.evaluate("() => window.__SA3.setOptional('known', true)")
    assert trails()["cloud"] == {"sun": True, "lsr": False}
    three.evaluate("() => window.__SA3.setOptional('known', false)")

    # Both: twice the frames at the same pace, today in the middle.
    three.evaluate("() => window.__SA3.setDriftRange('both')")
    assert frames() == 401 and three.evaluate("() => window.__SA3.anim().frame") == 0     # the moment is kept
    assert "\u221250,000 yr" in body()
    three.evaluate("() => window.__SA3.setFrame(200)")
    assert three.evaluate(_DRIFT)["pos"] == pytest.approx(d["start"], abs=1e-3) and "Now" in body()
    three.evaluate("() => window.__SA3.setFrame(400)")
    assert three.evaluate(_DRIFT)["pos"] == pytest.approx(ahead, abs=1e-3) and "+50,000 yr" in body()
    assert trails()["shown"] == ["sun"]

    # A system's arrow offers its own spans, not these ranges; back in the view the choice is as it was left.
    three.evaluate("k => window.__SA3.switchTo(k)", "solar")
    arrow.click()
    assert "Now" not in " ".join(three.get_by_role("menuitemradio").all_inner_texts())
    assert three.get_by_role("menuitemradio", name="One Earth year (365 d)").is_visible()
    arrow.click()
    _open_view(three)
    assert arrow.is_visible() and three.evaluate("() => window.__SA3.driftRange()") == "both"
    assert "Now" in body() and trails()["shown"] == ["sun"]
    # The future again, from a moment it does not hold: it falls back to today.
    three.evaluate("() => window.__SA3.setFrame(0)")
    three.evaluate("() => window.__SA3.setDriftRange('future')")
    assert frames() == 201 and three.evaluate("() => window.__SA3.anim().frame") == 0
    assert three.evaluate(_DRIFT)["pos"] == pytest.approx(d["start"], abs=1e-3)
    assert trails()["shown"] == []


_REFUTED = """() => { const S = window.__SA3, r = S.bodies().filter(b => b.data.optional === 'refuted');
  const names = new Set(r.map(b => b.data.name));
  const arrows = S.lines().filter(l => names.has(l.userData.owner) && l.userData.frame === S.motionFrame());
  const rest = S.bodies().filter(b => !b.data.optional);
  return {n: r.length, shown: r.filter(b => b.obj.visible).length, arrows: arrows.filter(l => l.visible).length,
          nArrows: arrows.length, rest: rest.length, restShown: rest.filter(b => b.obj.visible).length,
          clouds: S.clouds().filter(c => c.pts.visible).length,
          mode: document.querySelector('button[data-optional=refuted]').dataset.mode,
          kapteyn: r.find(b => b.data.name === 'Kapteyn').data}; }"""


def test_three_a_refuted_system_shows_only_when_its_box_is_ticked(three):
    # Thirteen Systems-tab stars had every planet rejected and have no companion star to open (a candidate
    # tiered unlikely refutes nothing: the owner, 15 Dec 2026).  They stay in the view, ringed in red, but hidden
    # until Systems Modeled's Refuted Systems box is ticked; the panel greys out "Go to system" and says why in red.
    _open_view(three)
    _systems_modeled(three)
    btn = three.locator("button[data-optional=refuted]")
    legend = three.locator("label", has_text="Exoplanet system refuted")
    r = three.evaluate(_REFUTED)
    assert r["n"] == 14 and r["shown"] == 0 and r["arrows"] == 0 and legend.count() == 0
    assert r["kapteyn"]["edge"] == "#FF4444" and r["kapteyn"]["fill"] == "#FF4A3A"       # an M dwarf, ringed red
    # No other box shows them.
    for key in ("planetless", "known", "known-unconfirmed"):
        three.locator(f"button[data-optional='{key}']").click()
        r = three.evaluate(_REFUTED)
        assert r["shown"] == 0 and r["arrows"] == 0 and legend.count() == 0, key
        three.locator(f"button[data-optional='{key}']").click()
    # Ticked: the thirteen and their arrows, no cloud, every ordinary star still there.
    btn.click()
    r = three.evaluate(_REFUTED)
    assert btn.inner_text().endswith("Refuted Systems") and r["mode"] == "on" and _ticked(three, "refuted")
    assert r["shown"] == 14 and r["arrows"] == r["nArrows"] > 5 and r["clouds"] == 0
    assert r["restShown"] == r["rest"] > 300
    assert legend.count() == 1 and "(14)" in legend.inner_text()
    # Its legend row hides them and their arrows, as a class row does.
    legend.locator("input").uncheck()
    r = three.evaluate(_REFUTED)
    assert r["shown"] == 0 and r["arrows"] == 0
    legend.locator("input").check()
    # Play carries one along its arrow like any star.
    three.evaluate("() => window.__SA3.setFrame(window.__SA3.nFrames() - 1)")
    moved = three.evaluate("""() => { const b = window.__SA3.bodies().find(b => b.data.name === 'Kapteyn');
      return [b.obj.position.toArray(), b.data.pos, b.data.drift.sun]; }""")
    assert moved[0] == pytest.approx([p + d for p, d in zip(moved[1], moved[2])], abs=1e-3)
    three.evaluate("() => window.__SA3.setFrame(0)")

    # The panel: a dead, greyed-out button, the note in red, and what was rejected.
    three.evaluate("() => window.SABandKit.showInfoPanel('Kapteyn')")
    panel = three.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    goto = panel.get_by_role("button", name="Go to system")
    assert goto.count() == 1 and goto.is_disabled() and goto.get_attribute("aria-disabled") == "true"
    note = panel.locator("#_sa_info_goto_note")
    assert note.inner_text() == "Exoplanet system recently refuted"
    assert note.evaluate("e => getComputedStyle(e).color") == "rgb(255, 85, 85)"
    assert "Rejected candidates" in panel.inner_text() and "Kapteyn c (ROTATION)" in panel.inner_text()
    key = three.evaluate("() => window.__SA3.key")
    goto.click(force=True)
    three.wait_for_timeout(200)
    assert three.evaluate("() => window.__SA3.key") == key
    # A note holding markup is shown as text.
    three.evaluate("""() => { window._SA_BODY_INFO['Kapteyn'].goto_note = '<img src=x onerror=alert(1)>';
      window.SABandKit.showInfoPanel('Kapteyn'); }""")
    assert panel.locator("#_sa_info_goto_note").inner_text() == "<img src=x onerror=alert(1)>"
    assert panel.locator("#_sa_info_goto_note img").count() == 0
    # An ordinary star's panel has neither.
    three.evaluate("() => window.SABandKit.showInfoPanel('tau Cet')")
    assert panel.locator("#_sa_info_goto_note").count() == 0
    assert panel.locator("button[disabled]").count() == 0

    # Unticked hides them; a search for one ticks the box again.
    _systems_modeled(three)
    btn.click()
    assert not _ticked(three, "refuted") and three.evaluate(_REFUTED)["shown"] == 0
    assert three.evaluate("() => window.__SA3.search('Kapteyn')")
    r = three.evaluate(_REFUTED)
    assert _ticked(three, "refuted") and r["shown"] == 14


def test_three_systems_modeled_is_a_dropdown_of_tick_boxes(three):
    # What used to be two cycling buttons: one dropdown, a tick box per set, all off to begin with, under a
    # fixed first row for what is always drawn, and an All row that ticks every box.
    _open_view(three)
    keys = ["planetless", "known", "known-unconfirmed", "refuted"]
    state = "ks => Object.fromEntries(ks.map(k => [k, window.__SA3.optional(k)]))"
    shown = """() => Object.fromEntries(window.__SA3.clouds().map(c => [c.data.key, c.pts.visible]))"""
    rows = lambda: (three.locator("label", has_text="Unclassified (All Known Systems").count(),   # noqa: E731
                    three.locator("label", has_text="Existence unconfirmed (Gaia DR3 only)").count())
    row = lambda key: three.locator(f"button[data-optional='{key}']")                            # noqa: E731
    menu = three.get_by_role("button", name="Systems Modeled")
    assert menu.is_visible() and menu.get_attribute("aria-expanded") == "false"
    assert not row("known").is_visible()
    # Only the dropdown: no bar button of its own for any set.
    assert three.locator("[data-menu=systems] button[data-optional]").count() == 4
    assert three.locator("button[data-optional]:not([role=menuitemcheckbox])").count() == 0
    menu.click()
    box = three.locator("[data-menu=systems] [role=menu]")
    assert [t.split(None, 1)[1] for t in box.locator("button").all_inner_texts()] == [
        "Systems with exoplanets or candidates", "High Star Count Systems", "All Known Systems within 100 ly",
        "Unconfirmed Systems (Gaia DR3 only)", "Refuted Systems", "All"]
    base, every = box.locator("button[data-row=base]"), box.locator("button[data-row=all]")
    assert base.is_disabled() and base.get_attribute("aria-checked") == "true" and base.inner_text().startswith("☑")
    assert three.evaluate(state, keys) == dict.fromkeys(keys, False) and every.get_attribute("aria-checked") == "false"
    default = three.evaluate("() => window.__SA3.bodies().filter(b => b.obj.visible).length")
    assert default == 507                       # the 506 systems with a planet or a candidate, and the Sun

    # Each box is its own: the two clouds no longer share a button.
    row("known").click()
    assert three.evaluate(shown) == {"known": True, "known-unconfirmed": False} and rows() == (1, 0)
    assert row("known").inner_text().startswith("☑") and menu.get_attribute("aria-expanded") == "true"
    row("known-unconfirmed").click()
    assert three.evaluate(shown) == {"known": True, "known-unconfirmed": True} and rows() == (1, 1)
    row("known").click()
    assert three.evaluate(shown) == {"known": False, "known-unconfirmed": True} and rows() == (0, 1)
    assert three.evaluate("() => window.__SA3.bodies().filter(b => b.obj.visible).length") == default

    # All ticks every box; with one unticked it is no longer ticked; clicked while all are on, it clears them.
    every.click()
    assert three.evaluate(state, keys) == dict.fromkeys(keys, True)
    assert every.get_attribute("aria-checked") == "true" and all(_ticked(three, k) for k in keys)
    assert three.evaluate("() => window.__SA3.bodies().filter(b => b.obj.visible).length") == default + 86 + 14
    row("refuted").click()
    assert every.get_attribute("aria-checked") == "false" and not _ticked(three, "refuted")
    every.click()
    assert three.evaluate(state, keys) == dict.fromkeys(keys, True)
    every.click()
    assert three.evaluate(state, keys) == dict.fromkeys(keys, False)
    assert three.evaluate(shown) == {"known": False, "known-unconfirmed": False} and rows() == (0, 0)

    # Searching for a hidden object ticks its own box, and no other.
    name = three.evaluate("() => window.__SA3.clouds().find(c => c.data.key === 'known-unconfirmed').data.info[0][0]")
    assert three.evaluate(f"() => window.__SA3.search({name!r})")
    want = dict.fromkeys(keys, False) | {"known-unconfirmed": True}
    assert three.evaluate(state, keys) == want

    # A click elsewhere closes it; a star system has no such dropdown; coming back keeps the choice.
    three.mouse.click(700, 600)
    assert menu.get_attribute("aria-expanded") == "false" and not row("known").is_visible()
    three.get_by_role("button", name="Alpha Centauri").click()
    three.wait_for_function("() => window.__SA3.key === 'alpha-centauri'")
    assert not menu.is_visible()
    assert three.get_by_role("button", name="Even more features").is_visible()
    _open_view(three)
    assert menu.is_visible() and three.evaluate(state, keys) == want


def test_three_an_object_only_gaia_lists_is_aquamarine_and_says_so(three):
    # The Known layer's objects that no curated catalog lists: their own cloud and legend row, behind the same
    # button, and a panel that opens with the verdict and links the one Gaia DR3 row that cites them.
    _open_view(three)
    _systems_modeled(three)
    three.locator("button[data-optional='known-unconfirmed']").click()
    doubt = three.evaluate("""() => { const c = window.__SA3.clouds().find(c => c.data.key === 'known-unconfirmed');
      return {n: c.data.info.length, shown: c.pts.visible, color: c.data.color, name: c.data.info[0][0],
              gaia: c.data.info[0][11]}; }""")
    assert doubt["n"] == 756 and doubt["shown"] and doubt["color"] == "#7FFFD4"
    assert "Existence unconfirmed (Gaia DR3 only)" in three.locator("body").inner_text()
    assert three.evaluate(f"() => window.__SA3.search({doubt['name']!r})")
    three.wait_for_function("() => !window.__SA3.flying()", timeout=8_000)
    panel = three.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    text = panel.inner_text()
    assert "Existence unconfirmed" in text and "Rests on Gaia DR3 alone" in text and "fidelity_v2" in text
    hrefs = panel.locator("a").evaluate_all("as => as.map(a => a.href)")
    assert any(f"gaiadr3&Source={doubt['gaia']}" in h for h in hrefs)


def test_three_a_source_label_from_the_sheet_is_text_not_markup(three):
    _open_view(three)
    three.evaluate("""() => { window._SA_BODY_INFO['Test <b>star</b>'] = {rows: [['Name', 'x', '']],
        sources: [['Exists: <b>bold</b> & co', 'https://example.org/?a=1&b="2"']]};
      window.SABandKit.showInfoPanel('Test <b>star</b>'); }""")
    panel = three.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    panel.locator("#_sa_info_sources summary").click()
    assert panel.locator("b").count() == 0
    a = panel.locator("a")
    assert a.inner_text() == "Exists: <b>bold</b> & co"
    assert a.get_attribute("href") == 'https://example.org/?a=1&b="2"'


# Thirty-one sources, one of them an estimate, and a second body with two: what a planet's panel
# holds since December 2026, which is why the list waits behind its heading.
_FOLDED_ENTRIES = """() => { const many = [];
  for (let i = 0; i < 30; i++) many.push(['Exists: catalogue ' + i, 'https://example.org/' + i]);
  many.push(['Mass: from the radius', 'https://example.org/estimate', 'estimate']);
  window._SA_BODY_INFO['Folded one'] = {rows: [['Name', 'x', '']], sources: many};
  window._SA_BODY_INFO['Folded two'] = {rows: [['Name', 'y', '']], sources: many.slice(0, 2)}; }"""
_FOLD = """() => { const d = document.getElementById('_sa_info_sources');
  return d && { open: d.open, heading: d.querySelector('summary').innerText.trim() }; }"""


def test_three_the_sources_wait_behind_their_heading(three):
    three.evaluate(_FOLDED_ENTRIES)
    show = lambda name: (three.evaluate("n => window.SABandKit.showInfoPanel(n)", name), three.wait_for_timeout(150))
    show("Folded one")
    panel = three.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    last = panel.locator("a").last
    # Folded: the heading says how many there are (and, by its asterisk, that one is an estimate).
    assert three.evaluate(_FOLD) == {"open": False, "heading": "Sources* (31)"}
    assert not last.is_visible() and "catalogue" not in panel.inner_text()
    folded = panel.bounding_box()["height"]
    # One click opens all of it, the estimates and their footnote included: no second fold inside.
    panel.locator("#_sa_info_sources summary").click()
    three.wait_for_timeout(150)
    assert three.evaluate(_FOLD)["open"] and panel.locator("details").count() == 1
    text = panel.inner_text()
    assert "Exists: catalogue 0" in text and "Exists: catalogue 29" in text
    assert "What was estimated" in text and "from the radius" in text
    assert panel.locator("a").count() == 31
    box = panel.bounding_box()
    assert box["height"] > folded and box["y"] >= 0 and box["y"] + box["height"] <= 850
    # The same body drawn again (a click, then a double-click) keeps what the reader chose.
    show("Folded one")
    assert three.evaluate(_FOLD)["open"]
    # Another body starts folded, and so does the first on the way back.
    show("Folded two")
    assert three.evaluate(_FOLD) == {"open": False, "heading": "Sources (2)"}
    show("Folded one")
    assert not three.evaluate(_FOLD)["open"]
    # Clicked shut, it stays shut; and a panel that was put away comes back folded.
    panel.locator("#_sa_info_sources summary").click()
    panel.locator("#_sa_info_sources summary").click()
    three.wait_for_timeout(150)
    show("Folded one")
    assert not three.evaluate(_FOLD)["open"]
    panel.locator("#_sa_info_sources summary").click()
    three.evaluate("() => window.SABandKit.hideInfoPanel()")
    three.wait_for_timeout(350)
    show("Folded one")
    assert not three.evaluate(_FOLD)["open"]


@pytest.mark.parametrize("width,height", _PHONES)
def test_three_the_sources_open_on_a_phone_with_their_heading_in_view(page, three_url, width, height):
    errors = _phone(page, three_url, width, height)
    page.evaluate(_FOLDED_ENTRIES)
    page.evaluate("() => window.SABandKit.showInfoPanel('Folded one')")
    panel = page.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    page.wait_for_timeout(300)
    heading = panel.locator("#_sa_info_sources summary")
    assert page.evaluate(_FOLD) == {"open": False, "heading": "Sources* (31)"}
    assert heading.bounding_box()["height"] >= 28, "too small to tap"
    heading.click()
    page.wait_for_timeout(300)
    assert page.evaluate(_FOLD)["open"]
    # Thirty-one lines are more than a phone has room for: the panel keeps to the window, over the
    # dock, and scrolls, with the heading brought up and the list under it.
    box, dock = panel.bounding_box(), page.evaluate(_PLAY)["dock"]
    assert box["y"] >= 0 and box["y"] + box["height"] <= dock["top"] + 1 and box["x"] + box["width"] <= width
    assert page.evaluate("() => { const e = document.getElementById('_sa_info_panel');"
                         " return e.scrollHeight > e.clientHeight && e.scrollTop > 0; }")
    top, first = heading.bounding_box(), panel.locator("a").first.bounding_box()
    assert box["y"] <= top["y"] < first["y"] < box["y"] + box["height"], "the heading or its list is out of view"
    assert not errors, errors


def test_plotly_the_sources_wait_behind_their_heading_too(viewer):
    # One panel for both viewers (band_kit.js): the Plotly viewer folds its Sources the same way.
    _open(viewer, "solar")
    viewer.evaluate("""() => { window._SA_BODY_INFO['Jupiter'].sources =
        [['Exists: catalogue A', 'https://example.org/a'], ['Exists: catalogue B', 'https://example.org/b']]; }""")
    viewer.evaluate("q => window.__t.search(q)", "jupiter")
    panel = viewer.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    assert viewer.evaluate(_FOLD) == {"open": False, "heading": "Sources (2)"}
    assert not panel.locator("a").first.is_visible()
    panel.locator("#_sa_info_sources summary").click()
    viewer.wait_for_timeout(150)
    assert viewer.evaluate(_FOLD)["open"] and panel.is_visible()
    assert "Exists: catalogue B" in panel.inner_text() and panel.locator("a").count() == 2


_SHOWN_BY_FRAME = """() => { const S = window.__SA3, out = {};
  for (const l of S.lines()) if (l.userData.owner && l.visible)
    out[l.userData.frame] = (out[l.userData.frame] || 0) + 1;
  return out; }"""


def test_three_galaxy_motion_type_switches_the_arrows_between_frames(three):
    _open_view(three)
    # It takes the Bands button's place: the view has no bands.
    frame_btn = three.get_by_role("button", name="Galaxy Motion Type")
    assert frame_btn.inner_text().endswith("Solar Reference")
    assert not three.get_by_role("button", name="Bands").is_visible()
    shown = three.evaluate(_SHOWN_BY_FRAME)
    assert list(shown) == ["sun"] and shown["sun"] > 300

    frame_btn.click()
    assert frame_btn.inner_text().endswith("Local Standard of Rest (LSR)")
    lsr = three.evaluate(_SHOWN_BY_FRAME)
    assert list(lsr) == ["lsr"] and lsr["lsr"] == shown["sun"] + 1    # ...plus the Sun's own
    sun_arrow = """() => window.__SA3.lines().find(l => l.userData.owner === 'Solar System').visible"""
    assert three.evaluate(sun_arrow)
    # The Solar System's legend row hides its arrow with it; the Motion row hides every arrow.
    three.locator("label", has_text="Solar System").locator("input").uncheck()
    assert not three.evaluate(sun_arrow)
    three.locator("label", has_text="Motion (").locator("input").uncheck()
    assert three.evaluate(_SHOWN_BY_FRAME) == {}
    three.locator("label", has_text="Motion (").locator("input").check()
    three.locator("label", has_text="Solar System").locator("input").check()
    assert three.evaluate(_SHOWN_BY_FRAME) == lsr

    # A star system gets its Bands button back; returning keeps the frame chosen.
    three.get_by_role("button", name="Alpha Centauri").click()
    three.wait_for_function("() => window.__SA3.key === 'alpha-centauri'")
    assert three.get_by_role("button", name="Bands").is_visible() and not frame_btn.is_visible()
    _open_view(three)
    assert frame_btn.inner_text().endswith("(LSR)") and three.evaluate(_SHOWN_BY_FRAME) == lsr
    frame_btn.click()
    assert three.evaluate(_SHOWN_BY_FRAME) == shown


_PLANETLESS = """() => { const S = window.__SA3;
  const p = S.bodies().filter(b => b.data.optional === 'planetless');
  const names = new Set(p.map(b => b.data.name));
  const own = S.lines().filter(l => names.has(l.userData.owner) && l.userData.frame === S.motionFrame());
  return {n: p.length, shown: p.filter(b => b.obj.visible).length,
          arrows: own.length, arrowsShown: own.filter(l => l.visible).length, on: S.optional('planetless')}; }"""


def test_three_planetless_systems_are_a_tick_box_off_by_default(three):
    # The Planetless 4+ Stars tab's 80 hierarchies and the Systems tab's 5 star pairs with no planet.
    _open_view(three)
    _systems_modeled(three)
    btn = three.locator("button[data-optional=planetless]")
    legend_row = three.locator("label", has_text="High star count systems (no known planet)")
    assert btn.inner_text().endswith("High Star Count Systems") and not _ticked(three, "planetless")
    off = three.evaluate(_PLANETLESS)
    assert off["n"] == 86 and off["shown"] == 0 and off["arrowsShown"] == 0 and not off["on"]
    assert 80 <= off["arrows"] <= 85
    assert legend_row.count() == 0
    before = three.evaluate(_SHOWN_BY_FRAME)["sun"]

    btn.click()
    assert _ticked(three, "planetless")
    assert three.evaluate(_PLANETLESS) == dict(off, shown=86, arrowsShown=off["arrows"], on=True)
    assert three.evaluate(_SHOWN_BY_FRAME) == {"sun": before + off["arrows"]}
    assert "High star count systems (no known planet) (86)" in legend_row.inner_text()
    # Its legend row hides them and their arrows, as a class row does.
    legend_row.locator("input").uncheck()
    assert three.evaluate(_PLANETLESS)["shown"] == 0 and three.evaluate(_PLANETLESS)["arrowsShown"] == 0
    legend_row.locator("input").check()

    # A star system has no such box; coming back keeps the choice.
    three.get_by_role("button", name="Alpha Centauri").click()
    three.wait_for_function("() => window.__SA3.key === 'alpha-centauri'")
    assert not btn.is_visible() and not three.get_by_role("button", name="Systems Modeled").is_visible()
    _open_view(three)
    assert _ticked(three, "planetless") and three.evaluate(_PLANETLESS)["shown"] == 86

    _systems_modeled(three)
    btn.click()
    assert three.evaluate(_PLANETLESS)["shown"] == 0 and legend_row.count() == 0
    # Searching for one of them turns the set back on: framing a hidden star answers nothing.
    search = three.get_by_placeholder("Find in system…")
    search.fill("nu Sco")
    search.press("Enter")
    three.wait_for_timeout(300)
    assert three.evaluate(_PLANETLESS)["on"] and _ticked(three, "planetless")


_RINGS = """() => { const S = window.__SA3;
  const r = S.lines().filter((l) => l.userData.optional === 'photosynthesis');
  return {n: r.length, shown: r.filter((l) => l.visible).length, on: S.optional('photosynthesis')}; }"""


def test_three_photosynthesis_rings_are_a_menu_feature_off_by_default(three):
    from hybrasil.data.photosynthesis_limits import drawn_limits
    n = len(drawn_limits())
    three.evaluate("() => window.__SA3.switchTo('alpha-centauri')")
    feat = three.get_by_role("button", name="Even more features")
    item = three.get_by_role("menuitemcheckbox", name="Photosynthesis limits")
    legend_row = three.locator("label[data-kind=lgroup]", has_text="Mosses")
    # Off by default: no ring drawn, no legend row, the menu closed.
    assert three.evaluate(_RINGS) == {"n": 3 * n, "shown": 0, "on": False}
    assert legend_row.count() == 0 and not item.is_visible()
    feat.click()
    assert item.get_attribute("aria-checked") == "false"
    item.click()
    # One ring per organism around each of the three stars.
    assert three.evaluate(_RINGS) == {"n": 3 * n, "shown": 3 * n, "on": True}
    assert item.get_attribute("aria-checked") == "true"
    # An organism's legend row hides its ring around every star.
    legend_row.locator("input").uncheck()
    assert three.evaluate(_RINGS)["shown"] == 3 * (n - 1)
    legend_row.locator("input").check()
    # Kept across a switch, as an optional set is; a view has no feature menu.
    three.evaluate("() => window.__SA3.switchTo('solar')")
    assert three.evaluate(_RINGS) == {"n": n, "shown": n, "on": True}
    _open_view(three)
    # A view's menu holds the special objects' switches (viz/special_objects.py) and no rings.
    feat.click()
    assert not item.is_visible()
    feat.click()
    three.evaluate("() => window.__SA3.switchTo('solar')")
    feat.click()
    item.click()
    assert three.evaluate(_RINGS)["shown"] == 0


def test_three_bands_are_still_flat_with_the_rings_on(three):
    # CLAUDE.md's standing rule: the rings share a star, a plane and a scene
    # with the bands, and must leave every band a flat disc.
    three.evaluate("() => window.__SA3.setOptional('photosynthesis', true)")
    _three_band_clickthrough(three, "alpha-centauri", "solar")


_SPECIAL = """k => { const S = window.__SA3;
  const b = S.bodies().filter((x) => x.data.optional === k), l = S.lines().filter((x) => x.userData.optional === k);
  return {n: b.length, shown: b.filter((x) => x.obj.visible).length, on: S.optional(k),
          lines: l.length, linesShown: l.filter((x) => x.visible).length}; }"""


def test_three_special_objects_are_a_menu_feature_off_by_default(three):
    # docs/architecture/special-objects.md: an optional set per kind, in Even more features, off.
    three.evaluate("() => window.__SA3.switchTo('solar')")
    off = three.evaluate(_SPECIAL, "special-craft")
    assert off["n"] == 22 and off["shown"] == 0 and off["on"] is False
    assert off["lines"] > 0 and off["linesShown"] == 0
    three.evaluate("() => window.__SA3.setOptional('special-craft', true)")
    on = three.evaluate(_SPECIAL, "special-craft")
    assert on["shown"] == 22 and on["on"] is True and on["linesShown"] == on["lines"]
    # A tracked body follows its sampled path: in the Space age span Voyager 1 meets Saturn
    # on 13 November 1980 (JD 2444556.5).
    three.evaluate("() => window.__SA3.setTimeSpan('space-age')")
    gap = three.evaluate("""jd => { const S = window.__SA3, s = S.timeSpans().find((x) => x.key === 'space-age');
        S.setFrame((jd - s.start) / s.days * (S.nFrames() - 1));
        const at = (n) => S.bodies().find((b) => b.data.name === n).obj.position;
        return at('Voyager 1').distanceTo(at('Saturn')); }""", 2444556.5)
    assert gap < 0.05
    three.evaluate("() => { window.__SA3.setTimeSpan('default'); window.__SA3.setOptional('special-craft', false); }")
    assert three.evaluate(_SPECIAL, "special-craft")["shown"] == 0


def test_three_bands_are_still_flat_with_the_special_objects_on(three):
    # CLAUDE.md's standing rule: the special objects share a scene with the bands.
    three.evaluate("() => { for (const k of ['special-craft', 'special-interstellar', 'special-frontier'])"
                   " window.__SA3.setOptional(k, true); }")
    _three_band_clickthrough(three, "alpha-centauri", "solar")


_REF = """k => { const S = window.__SA3;
  const r = S.lines().filter((l) => l.userData.optional === k);
  return {n: r.length, shown: r.filter((l) => l.visible).length, on: S.optional(k),
          owners: [...new Set(r.filter((l) => l.visible).map((l) => l.userData.owner))].sort()}; }"""


def test_three_reference_orbits_ring_every_star_from_the_features_menu(three):
    three.evaluate("() => window.__SA3.switchTo('alpha-centauri')")
    feat = three.get_by_role("button", name="Even more features")
    feat.click()
    items = [three.get_by_role("menuitemcheckbox", name=f"{p} reference orbit") for p in ("Neptune", "Earth",
                                                                                            "Mercury")]
    assert all(i.get_attribute("aria-checked") == "false" for i in items)
    stars = ["Alpha Centauri A", "Alpha Centauri B", "Proxima Centauri"]
    assert three.evaluate(_REF, "reference-earth") == {"n": 3, "shown": 0, "on": False, "owners": []}
    items[1].click()
    # Earth's orbit round all three stars; the other two stay off.
    assert three.evaluate(_REF, "reference-earth") == {"n": 3, "shown": 3, "on": True, "owners": stars}
    assert three.evaluate(_REF, "reference-neptune")["shown"] == 0
    assert three.locator("label[data-kind=lgroup]", has_text="Earth's orbit (1.00 AU)").count() == 1
    # Neptune's 30 AU round TRAPPIST-1, a tenth of an AU across: the camera may now go out far enough to see it.
    three.evaluate("() => window.__SA3.switchTo('trappist-1')")
    before = three.evaluate("() => window.__SA3.controls.maxDistance")
    three.evaluate("() => window.__SA3.setOptional('reference-neptune', true)")
    assert three.evaluate("() => window.__SA3.controls.maxDistance") >= 6 * 30 > before
    three.evaluate("() => window.__SA3.setOptional('reference-neptune', false)")
    assert three.evaluate("() => window.__SA3.controls.maxDistance") == before


def test_three_bands_are_still_flat_with_the_reference_orbits_on(three):
    # CLAUDE.md's standing rule: the rings share stars and planes with the bands, and must leave every band flat.
    for p in ("neptune", "earth", "mercury"):
        three.evaluate(f"() => window.__SA3.setOptional('reference-{p}', true)")
    _three_band_clickthrough(three, "alpha-centauri", "solar")


def test_three_bands_are_still_flat_after_the_view(three):
    # CLAUDE.md's standing rule: arriving from anywhere must leave every band a
    # flat disc.  The view has no bands, and a system after it must not care.
    _open_view(three)
    _three_band_clickthrough(three, "alpha-centauri", VIEW)


_SHELLS = """() => window.__SA3.bands().filter(m => m.userData.solvent && m.userData.hasRing).map(m => {
  const a = m.geometry.attributes.position.array, n = a.length / 3, r = [];
  for (let i = 0; i < n; i++) r.push(Math.hypot(a[3*i], a[3*i+1], a[3*i+2]));
  const v = window.__SA3.bandValues();
  return {name: m.userData.name, verts: n, dev: window.__t3.planarity(m), visible: m.visible,
          want: window.SABandKit.bandRadiiAU(m.userData.meta, v.P, v.A, v.G),
          opacity: m.material.opacity, inner: [Math.min(...r.slice(0, n / 2)), Math.max(...r.slice(0, n / 2))],
          outer: [Math.min(...r.slice(n / 2)), Math.max(...r.slice(n / 2))]}; })"""


def test_three_the_3d_heatmap_turns_bands_into_shells_and_back(three):
    # Off by default, in the Even more features menu.  On, a lone star's band is two concentric spheres at the
    # flat band's own two radii; off again, CLAUDE.md's standing rule holds: every band a flat disc.
    three.evaluate("() => window.__SA3.switchTo('solar')")
    three.get_by_text("Bands:", exact=False).first.click()
    flat = three.evaluate(_SHELLS)
    assert flat and all(b["dev"] < 1e-6 and b["verts"] == 360 for b in flat)
    three.get_by_role("button", name="Even more features").click()
    item = three.get_by_role("menuitemcheckbox", name="Enable 3D Heatmap")
    assert item.get_attribute("aria-checked") == "false"
    item.click()
    assert three.evaluate("() => window.__SA3.optional('heatmap3d')") is True
    shells = three.evaluate(_SHELLS)
    assert [b["name"] for b in shells] == [b["name"] for b in flat]
    for was, b in zip(flat, shells):
        assert b["visible"] and b["verts"] > 360 and b["dev"] > 0.1, b      # a closed surface, not a disc
        # Each surface is a sphere, at the radius of the flat ring's edge.
        assert b["inner"] == pytest.approx([b["want"][0]] * 2, rel=1e-5)
        assert b["outer"] == pytest.approx([b["want"][1]] * 2, rel=1e-5)
        assert b["opacity"] < was["opacity"]
    # The sliders move the shells as they move the discs.
    three.evaluate("() => window.__SA3.recomputeBands(1, 0.6, 33)")
    assert all(b["dev"] > 0.1 for b in three.evaluate(_SHELLS))
    # It rides across a system switch, and switching it off leaves flat discs behind.
    three.evaluate("() => window.__SA3.switchTo('alpha-centauri')")
    three.evaluate("() => window.__SA3.setBands(true)")
    assert all(b["dev"] > 0.01 for b in three.evaluate(_SHELLS))
    three.evaluate("() => window.__SA3.setOptional('heatmap3d', false)")
    back = three.evaluate(_SHELLS)
    assert back and all(b["dev"] < 1e-6 and b["verts"] == 360 for b in back)
    assert all(b["opacity"] == pytest.approx(0.18) for b in back)


def test_three_bands_are_still_flat_after_the_3d_heatmap(three):
    # CLAUDE.md's standing rule, after the one thing allowed to break it has been on and off again.
    three.evaluate("() => window.__SA3.setOptional('heatmap3d', true)")
    three.evaluate("() => window.__SA3.setOptional('heatmap3d', false)")
    _three_band_clickthrough(three, "alpha-centauri", "solar")


# ── A double tap frames a body ────────────────────────────────────────────────────
# On a phone a double tap must do what a double-click does: frame the body, as a search for it
# would.  The browser's dblclick is not enough: the first tap opens the info panel, which lies
# along the bottom of a phone and can cover the body, so the second tap lands on the panel; and
# not every phone browser sends dblclick to an element that takes its own touches.  These pages
# have a touch screen, which the `page` fixture's does not.

_TOUCH_STATE = """() => { const S = window.__SA3; const p = document.getElementById('_sa_info_panel');
  return {history: S.viewHistory(), following: S.following(),
          panel: !!p && p.style.display !== 'none' && p.style.opacity !== '0'}; }"""


@pytest.fixture
def touch(browser, three_url):
    context = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(three_url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.evaluate(_THREE_HELPERS)
    yield page
    context.close()
    assert not errors, f"page errors: {errors}"


def _double_tap(page, x, y, gap_ms=120):
    page.touchscreen.tap(x, y)
    page.wait_for_timeout(gap_ms)
    page.touchscreen.tap(x, y)


def _flight_over(page):
    page.wait_for_function("() => !window.__SA3.flying()", timeout=10_000)


def test_three_a_double_tap_frames_the_body_as_a_search_does(touch):
    x, y = touch.evaluate(_SCREEN_OF, "Eris")
    _double_tap(touch, x, y)
    touch.wait_for_function("() => window.__SA3.following() === 'Eris'", timeout=5_000)
    _flight_over(touch)
    tapped = touch.evaluate("""() => { const S = window.__SA3;
      return {eye: S.camera.position.toArray(), at: S.controls.target.toArray()}; }""")
    # Framed once: the browser's own dblclick, where it sends one, does not frame it again.
    assert touch.evaluate(_TOUCH_STATE) == {"history": 1, "following": "Eris", "panel": True}
    # The same view a search for it gives, from the same place.
    touch.evaluate("() => { window.__SA3.orient(false, 'initial'); }")
    assert touch.evaluate("() => window.__SA3.search('Eris')")
    _flight_over(touch)
    searched = touch.evaluate("""() => { const S = window.__SA3;
      return {eye: S.camera.position.toArray(), at: S.controls.target.toArray()}; }""")
    assert tapped["at"] == pytest.approx(searched["at"], rel=1e-6, abs=1e-9)
    assert tapped["eye"] == pytest.approx(searched["eye"], rel=1e-6, abs=1e-9)


def test_three_a_double_tap_frames_a_body_the_info_panel_has_covered(touch):
    # Planet Nine is low on a phone's screen, where the panel the first tap opens covers it: the
    # second tap lands on the panel.  This is the case that did nothing before.
    name = "Planet Nine (hypothetical)"
    x, y = touch.evaluate(_SCREEN_OF, name)
    touch.touchscreen.tap(x, y)
    touch.locator("#_sa_info_panel").wait_for(state="visible")
    over = touch.evaluate("([x, y]) => !!document.elementFromPoint(x, y).closest('#_sa_info_panel')", [x, y])
    assert over, "the panel does not cover the body here: this test pins nothing"
    assert touch.evaluate(_TOUCH_STATE)["history"] == 0
    touch.evaluate("() => window.SABandKit.hideInfoPanel()")
    touch.wait_for_timeout(500)
    _double_tap(touch, x, y)
    touch.wait_for_function("n => window.__SA3.following() === n", arg=name, timeout=5_000)
    assert touch.evaluate(_TOUCH_STATE)["history"] == 1


def test_three_a_double_tap_needs_no_dblclick_from_the_browser(touch):
    # A phone browser that sends no dblclick: the two taps are counted from the pointer events.
    touch.evaluate("() => window.addEventListener('dblclick', e => e.stopImmediatePropagation(), true)")
    x, y = touch.evaluate(_SCREEN_OF, "Eris")
    _double_tap(touch, x, y)
    touch.wait_for_function("() => window.__SA3.following() === 'Eris'", timeout=5_000)
    assert touch.evaluate(_TOUCH_STATE)["history"] == 1


def test_three_only_two_quick_taps_in_one_place_are_a_double_tap(touch):
    x, y = touch.evaluate(_SCREEN_OF, "Eris")
    nothing = {"history": 0, "following": None}

    def state():
        s = touch.evaluate(_TOUCH_STATE)
        return {"history": s["history"], "following": s["following"]}

    # The browser's own dblclick is out of the way: this is about what the viewer counts.
    touch.evaluate("() => window.addEventListener('dblclick', e => e.stopImmediatePropagation(), true)")
    # One tap opens the panel and moves nothing.
    touch.touchscreen.tap(x, y)
    touch.wait_for_timeout(600)
    assert state() == nothing and touch.evaluate(_TOUCH_STATE)["panel"]
    # Two taps too far apart in time.
    _double_tap(touch, x, y, gap_ms=700)
    touch.wait_for_timeout(300)
    assert state() == nothing
    touch.wait_for_timeout(600)
    # Two taps in two places: the body, then empty space.
    touch.touchscreen.tap(x, y)
    touch.wait_for_timeout(100)
    touch.touchscreen.tap(x + 120, y - 200)
    touch.wait_for_timeout(300)
    assert state() == nothing
    touch.wait_for_timeout(600)
    # Two taps on empty space frame nothing.
    _double_tap(touch, x + 120, y - 200)
    touch.wait_for_timeout(300)
    assert state() == nothing
    # A tap, then the panel's close button.
    touch.wait_for_timeout(600)
    touch.touchscreen.tap(x, y)
    close = touch.locator("#_sa_info_panel button").first
    close.wait_for(state="visible")
    close.tap()
    touch.wait_for_timeout(300)
    assert state() == nothing


# ── Switches answer while Play runs ──────────────────────────────────────────────
# The render loop calls the toolbar's sync() on every played frame.  It used to put every row of
# a tick-box dropdown (Even more features, a view's Systems Modeled) back into its box each time,
# and a row that leaves the document between a press and its release gets no click: for as long
# as Play ran, no switch in those menus answered.  A star system opens playing, so that was the
# first thing a visitor met.  Every click here is a real press, held, then released.

_PLAYING = "() => { const S = window.__SA3; return {playing: S.anim().playing, frame: S.anim().frame}; }"
_FEATURE_ROWS = "[role=menu] button[data-optional]:visible"
_WANTED_ROWS = """() => window.SA3_SYSTEMS[window.__SA3.key].optionalSets
  .filter(o => o.menu === 'features').map(o => o.key)"""
_SHOWN_ROWS = """sel => [...document.querySelectorAll(sel)].filter(b => b.offsetParent)
  .map(b => b.dataset.optional)"""


def _press_play(page):
    page.locator("#sa3-dock button").first.click()
    before = page.evaluate(_PLAYING)
    assert before["playing"]
    page.wait_for_function("f => window.__SA3.anim().frame !== f", arg=before["frame"])


def _held_click(page, target, held_ms=90):
    box = target.bounding_box()
    page.mouse.move(box["x"] + min(20, box["width"] / 2), box["y"] + box["height"] / 2)
    page.mouse.down()
    page.wait_for_timeout(held_ms)          # several frames pass under the finger
    page.mouse.up()


def test_three_every_feature_switches_on_and_off_while_play_runs(three):
    three.evaluate("() => window.__SA3.switchTo('solar')")
    _press_play(three)
    three.get_by_role("button", name="Even more features").click()
    rows = three.locator(_FEATURE_ROWS)
    keys = three.evaluate(_WANTED_ROWS)
    assert rows.count() == len(keys) >= 5, "the Solar System's features: rings, reference orbits, the heatmap…"
    for key in keys:
        row = three.locator(f"[role=menu] button[data-optional='{key}']")
        for want in (True, False):
            _held_click(three, row)
            three.wait_for_function("([k, on]) => window.__SA3.optional(k) === on", arg=[key, want], timeout=5_000)
            assert row.get_attribute("aria-checked") == str(want).lower()
        assert three.evaluate(_PLAYING)["playing"], f"{key}: switching it stopped Play"
    # Still running, and still moving.
    at = three.evaluate(_PLAYING)["frame"]
    three.wait_for_function("f => window.__SA3.anim().frame !== f", arg=at)


def test_three_a_views_dropdown_answers_while_the_view_plays(three):
    _open_view(three)
    _press_play(three)
    _systems_modeled(three)
    rows = three.locator("[data-menu] " + _FEATURE_ROWS)
    assert rows.count() >= 1
    row = rows.first
    was = row.get_attribute("data-mode")
    _held_click(three, row)
    three.wait_for_function("([el, was]) => el.dataset.mode !== was", arg=[row.element_handle(), was], timeout=5_000)
    # The row that ticks them all, too.
    every = three.locator("[data-menu] [role=menu] button[data-row=all]:visible")
    if every.count():
        was = every.get_attribute("aria-checked")
        _held_click(three, every)
        three.wait_for_function("([el, was]) => el.getAttribute('aria-checked') !== was",
                                arg=[every.element_handle(), was], timeout=5_000)
    assert three.evaluate(_PLAYING)["playing"]


def test_three_a_played_frame_leaves_the_menus_rows_alone(three):
    # The cause, pinned: nothing in an open menu is moved, removed or rewritten by a frame of Play.
    # A quick enough click passed before the fix too; this cannot.
    three.evaluate("() => window.__SA3.switchTo('solar')")
    _press_play(three)
    three.get_by_role("button", name="Even more features").click()
    changes = three.evaluate("""async () => {
      const box = document.querySelector('[role=menu] button[data-optional]').parentNode;
      let n = 0;
      const seen = new MutationObserver(list => { n += list.length; });
      seen.observe(box, {childList: true, subtree: true, characterData: true});
      const from = window.__SA3.anim().frame;
      for (let i = 0; i < 20; i++) await new Promise(requestAnimationFrame);
      seen.disconnect();
      return {n, moved: window.__SA3.anim().frame !== from};
    }""")
    assert changes == {"n": 0, "moved": True}


def test_three_the_feature_rows_follow_the_scene_across_a_switch(three):
    # A row is moved only when the order is wrong, so the order has to be right after a switch:
    # this scene's rows, in its order, and no other scene's showing.
    seen = {}
    for key in ("solar", "trappist-1", "alpha-centauri", "solar", "trappist-1"):
        three.evaluate("k => window.__SA3.switchTo(k)", key)
        feat = three.get_by_role("button", name="Even more features")
        if feat.get_attribute("aria-expanded") != "true":
            feat.click()
        want = three.evaluate(_WANTED_ROWS)
        assert three.evaluate(_SHOWN_ROWS, "[role=menu] button[data-optional]") == want, key
        seen[key] = want
    assert seen["solar"] != seen["trappist-1"], "two scenes with different rows, or this pins nothing"


def test_three_the_heatmap_switched_on_and_off_mid_play_leaves_flat_discs(three):
    # CLAUDE.md's standing rule, with the stars moving: Alpha Centauri's bands are re-solved as it
    # plays, as shells while the heatmap is on, and are flat discs again once it is off.
    three.evaluate("() => window.__SA3.switchTo('alpha-centauri')")
    three.evaluate("() => window.__SA3.setBands(true)")
    _press_play(three)
    three.get_by_role("button", name="Even more features").click()
    item = three.get_by_role("menuitemcheckbox", name="Enable 3D Heatmap")
    _held_click(three, item)
    three.wait_for_function("() => window.__SA3.optional('heatmap3d') === true", timeout=5_000)
    three.wait_for_timeout(600)                 # Play goes on, and the shells are re-solved under it
    assert all(b["dev"] > 0.01 for b in three.evaluate(_SHELLS))
    _held_click(three, item)
    three.wait_for_function("() => window.__SA3.optional('heatmap3d') === false", timeout=5_000)
    three.wait_for_timeout(600)
    assert three.evaluate(_PLAYING)["playing"]
    back = three.evaluate(_SHELLS)
    assert back and all(b["dev"] < 1e-6 and b["visible"] for b in back), back
    assert all(b["opacity"] == pytest.approx(0.18) for b in back)


def test_three_a_companions_light_bends_a_band_and_playback_keeps_it_current(three):
    # Castor Aa and Ab are 0.12 AU apart with bands AU across: each ring is bent by the other's light, and as
    # the pair turns the outline turns with it -- still flat, and still round the same star.
    three.evaluate("() => window.__SA3.switchTo('castor')")
    three.get_by_text("Bands:", exact=False).first.click()
    got = three.evaluate("""() => {
      const A = window.__SA3, v = A.bandValues(), n = A.nFrames();
      const m = A.bands().find(b => b.userData.solvent && b.userData.hasRing && b.userData.follows === 'Castor Aa');
      const star = A.bodies().find(b => b.data.name === 'Castor Aa').obj;
      const snap = () => ({pos: Array.from(m.geometry.attributes.position.array), dev: window.__t3.planarity(m),
                           off: m.position.clone().sub(star.position).toArray()});
      const out = [];
      for (const f of [0, Math.floor(n / 7), Math.floor(n / 3)]) {
        A.setFrame(f); A.recomputeBands(v.P, v.A, v.G, true); out.push(snap());
      }
      A.setFrame(0); A.recomputeBands(v.P, v.A, v.G, true); out.push(snap());
      return {name: m.userData.name, round: m.userData.round, out};
    }""")
    first, a, b, again = got["out"]
    assert got["round"] is False, f"{got['name']} was not bent by its companion"
    radii = [math.hypot(*first["pos"][i:i + 3]) for i in range(0, 180 * 3, 3)]
    assert max(radii) > min(radii) * 1.0005, "the ring is still a circle"
    for later in (a, b):
        assert later["dev"] < 1e-6, "the re-solved band is not flat"
        assert later["off"] == pytest.approx(first["off"], abs=1e-7), "the band left its star"
        assert max(abs(x - y) for x, y in zip(later["pos"], first["pos"])) > 1e-5 * max(radii), (
            "the outline did not change as the stars moved")
    # Back at frame 0 it is the outline it started as.
    assert again["pos"] == pytest.approx(first["pos"], abs=1e-6 * max(radii))


def test_three_a_hidden_band_is_solved_when_it_is_switched_on(three):
    # Playback only keeps the bands that are on current; one switched on later must not show a stale outline.
    three.evaluate("() => window.__SA3.switchTo('castor')")
    got = three.evaluate("""() => {
      const A = window.__SA3, v = A.bandValues(), f = Math.floor(A.nFrames() / 3);
      const m = A.bands().find(b => b.userData.solvent && b.userData.hasRing && b.userData.follows === 'Castor Aa');
      const read = () => Array.from(m.geometry.attributes.position.array);
      A.setFrame(f); A.recomputeBands(v.P, v.A, v.G, true);
      const stale = read();
      A.setGroup(m.userData.group, true);
      const fresh = read();
      A.setBands(true); A.recomputeBands(v.P, v.A, v.G);
      return {stale, fresh, full: read(), on: m.visible};
    }""")
    assert got["on"]
    assert got["fresh"] != got["stale"], "the band was switched on with the outline it had at frame 0"
    assert got["fresh"] == pytest.approx(got["full"], abs=1e-9)


def test_three_orient_clears_the_history(three):
    three.evaluate("() => window.__SA3.switchTo('solar')")
    search = three.get_by_placeholder("Find in system…")
    search.fill("mars")
    search.press("Enter")
    three.wait_for_timeout(300)
    assert three.evaluate("() => window.__SA3.viewHistory()") == 1
    three.get_by_role("button", name="Orient").click()
    assert three.evaluate("() => window.__SA3.viewHistory()") == 0


def test_three_legend_hides_a_body_and_keeps_its_orbit(three):
    three.evaluate("() => window.__SA3.switchTo('solar')")
    row = three.locator("label[data-kind=body]", has_text="Saturn").first
    row.locator("input").uncheck()
    state = three.evaluate("""() => { const S = window.__SA3;
        const b = S.bodies().find(x => x.data.name === 'Saturn');
        const orbit = S.scene.getObjectByProperty('name', undefined);
        const line = b.obj.parent.children.find(o => o.userData && o.userData.name === 'Saturn orbit');
        return {marker: b.obj.visible,
                label: b.obj.children.every(c => !c.isCSS2DObject || !c.visible),
                orbit: !!(line && line.visible)}; }""")
    assert state == {"marker": False, "label": True, "orbit": True}, state
    # A hidden body cannot be double-clicked...
    hit = three.evaluate("""() => { const S = window.__SA3;
        const b = S.bodies().find(x => x.data.name === 'Saturn');
        const v = b.obj.position.clone().project(S.camera), r = S.renderer.domElement.getBoundingClientRect();
        const p = S.pick((v.x + 1) / 2 * r.width + r.left, (1 - v.y) / 2 * r.height + r.top);
        return p && p.data.name; }""")
    assert hit != "Saturn"
    # ...but a search for it shows it again and ticks its row.
    search = three.get_by_placeholder("Find in system…")
    search.fill("saturn")
    search.press("Enter")
    three.wait_for_timeout(200)
    assert row.locator("input").is_checked()


def test_three_legend_hides_a_reference_arrow(three):
    three.evaluate("() => window.__SA3.switchTo('proxima-centauri')")
    row = three.locator("label[data-kind=line]", has_text="Galactic Center").first
    row.locator("input").uncheck()
    visible = three.evaluate("""() => window.__SA3.scene.children.flatMap(g => g.children)
        .filter(o => o.userData && /^Galactic Center/.test(o.userData.name || ''))
        .map(o => o.visible)""")
    assert visible == [False]


# ── The background sky ───────────────────────────────────────────────────────

def _sky_ready(page):
    page.wait_for_function("window.__SA3.sky().loaded", timeout=30_000)


@pytest.mark.parametrize("key", BUILTIN_NAMES)
def test_three_the_galactic_centre_arrow_points_at_the_centre_of_the_sky(three, key):
    three.evaluate(f"() => window.__SA3.switchTo({key!r})")
    _sky_ready(three)
    assert three.evaluate("() => window.__SA3.sky().have")
    # The arrow as drawn, through the shader's own lookup (skyUV): the map's
    # centre is l = b = 0, the galactic centre.
    u, v = three.evaluate("""(key) => {
        const L = window.SA3_SYSTEMS[key].lines.find(l => /^Galactic Center/.test(l.name || ''));
        const p = L.pts;
        return window.__SA3.skyUV([p[3] - p[0], p[4] - p[1], p[5] - p[2]]); }""", key)
    # Sgr A* is 0.07 deg from l = b = 0, and the arrow starts at the star, not
    # the Sun: 0.2 deg is 0.0006 in u and 0.001 in v.
    assert u == pytest.approx(0.5, abs=0.002)
    assert v == pytest.approx(0.5, abs=0.002)


def _the_sky_is_behind_it_for_looks(app):
    """A view that reaches beyond the Milky Way: the sky is on, as everywhere, and marked as for looks."""
    r = app.evaluate("() => window.__SA3.sky()")
    assert r["have"] and r["optional"] and r["on"] is True
    assert app.get_by_role("button", name="Sky: On").is_visible()


@pytest.mark.parametrize("view", ["nearest-galaxies", "nearest-bursts", "nearest-black-holes"])
def test_app_a_far_view_draws_the_sky_and_the_button_turns_it_off(app, view):
    app.evaluate("k => window.__SA3.openSystem(k)", view)
    app.wait_for_function("k => window.__SA3.key === k", arg=view, timeout=60_000)
    _the_sky_is_behind_it_for_looks(app)
    _sky_ready(app)
    credit = app.get_by_text("Deep Star Maps 2020", exact=False)
    assert credit.is_visible()
    assert "For looks" in app.get_by_role("button", name="Sky: On").get_attribute("title")
    clip = {"x": 360, "y": 560, "width": 300, "height": 200}
    app.wait_for_timeout(200)
    on = app.screenshot(clip=clip)
    app.get_by_role("button", name="Sky: On").click()
    assert app.evaluate("() => window.__SA3.sky().on") is False and not credit.is_visible()
    app.wait_for_timeout(200)
    assert app.screenshot(clip=clip) != on          # the sky was what was there
    # One setting for every scene: off here is off in a system, and the button brings it back.
    app.evaluate("() => window.__SA3.openSystem('solar')")
    app.wait_for_function("window.__SA3.key === 'solar'", timeout=60_000)
    r = app.evaluate("() => window.__SA3.sky()")
    assert r["on"] is False and r["optional"] is False
    app.get_by_role("button", name="Sky: Off").click()
    assert app.evaluate("() => window.__SA3.sky().on") is True


def test_three_the_sky_is_drawn_and_the_button_turns_it_off(three):
    _sky_ready(three)
    # A patch of canvas clear of the panels, the legend and the credit line.
    clip = {"x": 360, "y": 560, "width": 300, "height": 200}
    on = three.screenshot(clip=clip)
    credit = three.get_by_text("Deep Star Maps 2020", exact=False)
    assert credit.is_visible()
    three.get_by_role("button", name="Sky: On").click()
    assert three.evaluate("() => window.__SA3.sky().on") is False
    assert not credit.is_visible()
    three.wait_for_timeout(200)
    assert three.screenshot(clip=clip) != on        # the sky was what was there
    # Off stays off across a system switch; the button brings it back.
    three.evaluate("() => window.__SA3.switchTo('trappist-1')")
    assert three.get_by_role("button", name="Sky: Off").is_visible()
    three.get_by_role("button", name="Sky: Off").click()
    assert three.evaluate("() => window.__SA3.sky().on") is True
    assert credit.is_visible()


@pytest.mark.parametrize("size", [(1400, 850), (390, 844)], ids=["desktop", "phone"])
def test_three_the_author_is_credited_bottom_right(page, three_url, size):
    # In the sky credit's type, from about.json, and never under the sky
    # credit, which on a phone wraps beside it.
    from hybrasil.viz.three_viewer import about

    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.goto(three_url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    _sky_ready(page)
    author = page.locator("#sa3-author-credit")
    assert author.is_visible()
    assert author.inner_text() == f"Created by {about()['author']['name']}"
    sky = page.get_by_text("Deep Star Maps 2020", exact=False)
    a, s = author.bounding_box(), sky.bounding_box()
    assert a["x"] + a["width"] == pytest.approx(size[0] - 8, abs=1)
    # It stands on the playback dock, which has the bottom edge.
    dock = page.locator("#sa3-dock").bounding_box()
    assert dock["y"] + dock["height"] == pytest.approx(size[1], abs=1)
    assert a["y"] + a["height"] == pytest.approx(dock["y"] - 6, abs=1)
    assert a["x"] >= s["x"] + s["width"], "the author credit overlaps the sky credit"
    style = "el => { const c = getComputedStyle(el); return [c.fontFamily, c.fontSize, c.color]; }"
    assert author.evaluate(style) == sky.evaluate(style)


def test_three_go_to_system_opens_a_stars_featured_system(three):
    _open_view(three)
    panel = three.locator("#_sa_info_panel")
    goto = three.get_by_role("button", name="Go to system")
    # A file page holds only the featured systems: tau Cet's is not in it.
    three.evaluate("() => window.SABandKit.showInfoPanel('tau Cet')")
    panel.wait_for(state="visible")
    assert goto.count() == 0
    three.evaluate("() => window.SABandKit.showInfoPanel('alf Cen A')")
    goto.click()
    three.wait_for_function("() => window.__SA3.key === 'alpha-centauri'", timeout=10_000)
    panel.wait_for(state="hidden")
    assert three.evaluate("() => window.__SA3.units()") == "AU"
    for r in three.evaluate("() => window.__t3.report()"):
        assert r["isMesh"] and r["dev"] < 1e-6, r


# ── The web app (--serve): Featured / More Modeled Systems ───────────────────────────

@pytest.fixture(scope="module")
def app_url():
    import threading
    from hybrasil.web.app import make_server
    from tests.test_web_app import _library

    # Three catalog systems: Test A has four planets, Cand X and Bin Sys one
    # each at 10 and 20 ly.
    srv = make_server(_library(), "solar", port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/"
    srv.shutdown()
    srv.server_close()


@pytest.fixture
def app(page, app_url):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": 1400, "height": 850})
    page.goto(app_url + "?intro=0")     # the intro has tests of its own
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.evaluate(_THREE_HELPERS)
    yield page
    assert not errors, f"page errors: {errors}"


# ── Links: ?system=<slug> (docs/architecture/web-app.md, "Links") ───────────

def _follow(page, url, width=1400, height=850):
    """Arrive by a link, as a visitor does: no ?intro=0."""
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": width, "height": height})
    page.goto(url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.evaluate(_THREE_HELPERS)
    return errors


def test_app_a_link_opens_its_system_with_no_intro_and_no_random_pick(page, app_url):
    errors = _follow(page, app_url + "?system=catalog-test-a")
    # No intro, though this is an arrival; the slug, not a random body of a random system.
    state = page.evaluate("() => ({key: window.__SA3.key, linked: window.__SA3.linked(), "
                          "intro: window.__SA3.intro(), el: !!document.getElementById('sa3-intro')})")
    assert state["key"] == state["linked"] == "catalog:Test A"
    assert state["intro"]["arrived"] is False and state["intro"]["state"] == "off" and not state["el"]
    assert page.evaluate("location.search") == "?system=catalog-test-a"
    assert not errors, errors


def test_app_a_link_takes_an_id_a_name_or_an_alias_and_an_unknown_one_is_let_go(page, app_url):
    for query, key in (("?system=catalog%3ATest+A", "catalog:Test A"), ("?system=test+a", "catalog:Test A"),
                       ("?system=Toliman", "alpha-centauri"), ("?system=TRAPPIST-1", "trappist-1")):
        errors = _follow(page, app_url + query)
        assert page.evaluate("window.__SA3.key") == key, query
        # The address is rewritten to the slug: what is copied from it is the canonical link.
        slug = page.evaluate("k => window.__SA3.index().find((e) => e.id === k).slug", key)
        assert page.evaluate("new URLSearchParams(location.search).get('system')") == slug
        assert not errors, errors
    # A link to nothing opens what the page would have opened anyway (here, what the tab was last on).
    errors = _follow(page, app_url + "?system=no-such-system&intro=0")
    assert page.evaluate("window.__SA3.linked()") is None and page.evaluate("window.__SA3.key") == "trappist-1"
    assert not errors, errors


def test_app_the_address_follows_the_reader_from_system_to_system(app):
    assert app.evaluate("location.search") == "?intro=0&system=solar"
    app.evaluate("() => window.__SA3.open('catalog:Test A')")
    app.wait_for_function("window.__SA3.key === 'catalog:Test A'")
    assert app.evaluate("location.search") == "?intro=0&system=catalog-test-a"
    app.get_by_role("button", name="TRAPPIST-1", exact=True).click()
    app.wait_for_function("window.__SA3.key === 'trappist-1'")
    assert app.evaluate("new URLSearchParams(location.search).get('system')") == "trappist-1"


def test_app_a_link_frames_a_body_and_switches_the_bands_on(page, app_url):
    errors = _follow(page, app_url + "?system=alpha-centauri&body=Alpha+Centauri+B&bands=1")
    page.wait_for_function("!window.__SA3.flying()")
    assert page.evaluate("window.__SA3.bandState()") == "On"
    # The band rule: a band switched on by a link is the flat disc the Bands button draws.
    report = page.evaluate("() => window.__t3.report()")
    shown = [r for r in report if r["solvent"] and r["visible"]]
    assert len(shown) > 12 and all(r["visible"] for r in report if r["solvent"] and r["hasRing"])
    for r in report:
        assert r["isMesh"] and not r["isPoints"] and not r["isLine"] and r["dev"] < 1e-6, r
        assert r["hasRing"] or not r["visible"], r
    # Framed, as a search for it would: the camera's target is the star.
    assert page.evaluate("""() => { const b = window.__SA3.bodies().find((x) => x.data.name === 'Alpha Centauri B');
        return b.obj.getWorldPosition(new b.obj.position.constructor()).distanceTo(window.__SA3.controls.target); }""") < 1e-6
    # Leaving drops what applied only to that system; the bands stay as the reader left them.
    page.evaluate("() => window.__SA3.open('trappist-1')")
    page.wait_for_function("window.__SA3.key === 'trappist-1'")
    assert page.evaluate("location.search") == "?system=trappist-1"
    assert not errors, errors


def test_app_a_link_tells_a_star_from_the_planet_its_capital_makes_it(page, app_url):
    errors = _follow(page, app_url + "?system=upsilon-andromedae&body=ups%20And%20B")
    page.wait_for_function("!window.__SA3.flying()")
    title = page.locator("#_sa_info_panel").inner_text()
    assert "ups And B" in title and "ups And b" not in title
    assert not errors, errors


def test_app_embedded_it_is_one_system_in_the_phones_layout(page, app_url):
    errors = _follow(page, app_url + "?system=trappist-1&embed=1")
    state = page.evaluate("""() => ({key: window.__SA3.key, arrived: window.__SA3.intro().arrived,
        others: [...document.querySelectorAll('button')].filter((b) => b.offsetParent
                 && /Featured|More Modeled|Suggest Changes/.test(b.textContent)).length,
        out: document.getElementById('sa3-open-full').href,
        credit: document.getElementById('sa3-open-full').textContent})""")
    assert state["key"] == "trappist-1" and state["arrived"] is False and state["others"] == 0
    assert "Cade Summers" in state["credit"]
    page.click("#sa3-open-full", modifiers=["Alt"], no_wait_after=True, trial=True)   # it is there to be clicked
    # Nor does a body's panel offer Suggest Changes, as it does on the site.
    page.evaluate("() => window.SABandKit.showInfo ? window.SABandKit.showInfo('TRAPPIST-1e') : window.__SA3.search('TRAPPIST-1e')")
    panel = page.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    assert "TRAPPIST-1e" in panel.inner_text()
    assert panel.get_by_role("button", name="Suggest Changes").count() == 0
    # Nor is there music, or a control for it: the page is a figure in someone else's, and by now it has been
    # clicked, which is when the site's own page starts to play.
    page.mouse.click(700, 500)
    assert page.evaluate("() => [window.__SA3.music(), window.__SA3.musicElement()]") == [None, None]
    assert not page.locator("#sa3-music").is_visible()
    assert not errors, errors


# ── The intro (docs/architecture/web-app.md, "Intro") ───────────────────────

def _arrive(page, url, width=1400, height=850):
    """Arrive at the app as a visitor does: no ?intro=0, so the map plays."""
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": width, "height": height})
    page.goto(url)
    page.wait_for_function("!!(window.__SA3 && window.__SA3.intro)", timeout=60_000)
    return errors


def test_intro_plays_on_arrival_and_reveals_a_random_body(page, app_url):
    errors = _arrive(page, app_url)
    first = page.evaluate("() => window.__SA3.intro()")
    assert first["arrived"] and first["slide"] == "standard"
    assert first["state"] in ("map", "fading")
    # The map fades, all of it at once, and goes for good.
    page.wait_for_function("['fading', 'done'].includes(window.__SA3.intro().state)",
                           timeout=60_000)
    assert page.evaluate("() => document.querySelectorAll('#sa3-intro *').length") == 0
    page.wait_for_function("window.__SA3.intro().state === 'done'", timeout=10_000)
    assert page.evaluate("() => document.getElementById('sa3-intro')") is None
    page.wait_for_function("!window.__SA3.flying()", timeout=10_000)
    r = page.evaluate("""() => {
        const S = window.__SA3, i = S.intro();
        const entry = S.index().find(e => e.id === S.key);
        const b = S.bodies().find(b => b.data.name === i.body);
        const info = window._SA_BODY_INFO[i.body] || {};
        return { kind: entry.kind, view: !!entry.view, found: !!b, type: info.type,
                 visible: !!(b && b.obj.visible),
                 off: b ? S.controls.target.distanceTo(b.obj.position)
                          / Math.max(b.obj.position.length(), 1e-9) : null };
    }""")
    assert r["kind"] != "motion" and not r["view"], r
    assert r["found"] and r["visible"] and r["type"] != "barycentre", r
    assert r["off"] < 1e-6, r                    # centred on it once the map is gone
    assert not errors, errors


def test_intro_body_is_where_the_island_is(page, app_url):
    # Framed under the map, the body is drawn where the island is.
    _arrive(page, app_url)
    page.wait_for_function("(i => !!i.body && i.state === 'map')(window.__SA3.intro())",
                           timeout=60_000)
    r = page.evaluate("""() => {
        const S = window.__SA3, slide = window.SA3_INTRO_PLAY;
        const b = S.bodies().find(b => b.data.name === S.intro().body);
        const v = b.obj.position.clone().project(S.camera);
        const W = innerWidth, H = innerHeight;
        const k = Math.max(W / slide.width, H / slide.height);
        return { state: S.intro().state,
                 px: (v.x + 1) / 2 * W, py: (1 - v.y) / 2 * H,
                 hx: (W - slide.width * k) / 2 + slide.island.x * slide.width * k,
                 hy: (H - slide.height * k) / 2 + slide.island.y * slide.height * k };
    }""")
    assert r["state"] == "map", r     # not yet flying out
    assert abs(r["px"] - r["hx"]) < 2 and abs(r["py"] - r["hy"]) < 2, r


@pytest.mark.parametrize("size, slide", [((390, 844), "mobile"), ((1400, 850), "standard"),
                                         ((2560, 1080), "ultrawide")])
def test_intro_slide_follows_the_screen_shape(page, app_url, size, slide):
    _arrive(page, app_url, *size)
    assert page.evaluate("() => window.SA3_INTRO_PLAY.name") == slide
    page.wait_for_function("window.__SA3.intro().state === 'done'", timeout=60_000)


def test_a_reload_skips_the_intro_and_keeps_the_system(page, app_url):
    errors = _arrive(page, app_url)
    page.wait_for_function("window.__SA3.intro().state === 'done'", timeout=60_000)
    page.get_by_role("button", name="Alpha Centauri", exact=True).click()
    page.wait_for_function("window.__SA3.key === 'alpha-centauri'", timeout=60_000)
    page.reload()
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    r = page.evaluate("""() => ({ key: window.__SA3.key, state: window.__SA3.intro().state,
                                   arrived: window.__SA3.intro().arrived,
                                   overlay: !!document.getElementById('sa3-intro') })""")
    assert r == {"key": "alpha-centauri", "state": "off", "arrived": False, "overlay": False}
    assert not errors, errors


def test_the_arrival_holds_play_under_the_map_and_starts_it_as_the_map_lifts(page, app_url):
    # Under the map the body is framed where it stands, so nothing moves; as the map lifts the system
    # plays, on the span Python named for it, and the camera goes with the body it shows.
    errors = _arrive(page, app_url)
    page.wait_for_function("(i => !!i.body && i.state === 'map')(window.__SA3.intro())", timeout=60_000)
    held = page.evaluate(_AUTOPLAY)
    assert held["auto"] and held["span"] == held["auto"] and held["playing"] is False, held
    page.wait_for_function("window.__SA3.intro().state === 'done'", timeout=60_000)
    page.wait_for_function("!window.__SA3.flying()", timeout=10_000)
    r = page.evaluate("""() => { const S = window.__SA3, i = S.intro();
        const b = S.bodies().find(b => b.data.name === i.body);
        return { playing: S.anim().playing, span: S.timeSpan(), auto: S.autoplay(),
                 following: S.following(), body: i.body,
                 off: S.controls.target.distanceTo(b.obj.position) / Math.max(b.obj.position.length(), 1e-9) }; }""")
    assert r["playing"] and r["span"] == r["auto"] == held["auto"] and r["following"] == r["body"], r
    assert r["off"] < 1e-6, r                    # still centred on it, wherever it has got to
    # A reload has no map to wait for: the system it reopens is playing as soon as it is up.
    page.reload()
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    again = page.evaluate(_AUTOPLAY)
    assert again["playing"] and again["span"] == again["auto"] == held["auto"] and again["key"] == held["key"], again
    assert not errors, errors


def test_a_click_lifts_the_map_early(page, app_url):
    _arrive(page, app_url)
    page.wait_for_function("!!window.__SA3.intro().body", timeout=60_000)
    if page.evaluate("() => window.__SA3.intro().state") == "map":
        page.mouse.click(700, 700)
    page.wait_for_function("window.__SA3.intro().state === 'done'", timeout=5_000)


# ── The opening (docs/architecture/web-app.md, "Opening") ───────────────────

# Where the picture's two marked points are on screen, and where the scene's two points are drawn.
_OPENING_AT = """ruler => { const S = window.__SA3, c = S.camera;
  const cfg = window.SA3_OPENINGS[S.opening().image].slides.find(s => s.name === S.opening().slide);
  // Where the picture lies once it has zoomed in to its box: the box covers the window, the mark centred.
  const k = Math.max(innerWidth / (cfg.box.w * cfg.width), innerHeight / (cfg.box.h * cfg.height));
  const on = p => [innerWidth / 2 + (p.x - cfg.mark.x) * cfg.width * k,
                   innerHeight / 2 + (p.y - cfg.mark.y) * cfg.height * k];
  c.updateMatrixWorld(); c.updateProjectionMatrix();
  const at = v => { const q = c.position.clone().set(v[0], v[1], v[2]).project(c);
                    return [(q.x + 1) / 2 * innerWidth, (1 - q.y) / 2 * innerHeight]; };
  return { mark: on(cfg.mark), end: on(cfg.ruler), sun: at([0, 0, 0]), centre: at(ruler) }; }"""
_MAP_SET = """k => { const S = window.__SA3;
  const b = S.bodies().filter(x => x.data.optional === k), l = S.lines().filter(x => x.userData.optional === k);
  return { on: S.optional(k), bodies: b.filter(x => x.obj.visible).length, lines: l.filter(x => x.visible).length }; }"""


_OPENING_UP = "['picture', 'zoom'].includes(window.__SA3.opening().state)"
# The opening's picture on screen: its side in px and where its mark is.
_PICTURE_AT = """() => { const S = window.__SA3, r = document.getElementById('sa3-opening-picture').getBoundingClientRect();
  const cfg = window.SA3_OPENINGS[S.opening().image].slides.find(s => s.name === S.opening().slide);
  return { side: r.width, left: r.left, top: r.top, right: r.right, bottom: r.bottom,
           mark: [r.left + cfg.mark.x * r.width, r.top + cfg.mark.y * r.height] }; }"""


def _arrived_and_settled(page, url, width=1400, height=850):
    """The app as a visitor has it, the arrival's map gone: an opening plays only without ?intro=0."""
    errors = _arrive(page, url, width, height)
    page.wait_for_function("window.__SA3.ready && ['done', 'off'].includes(window.__SA3.intro().state)",
                           timeout=60_000)
    return errors


def _pick_pulsars(page):
    page.get_by_role("button", name="More Modeled Systems").click()
    _system_type(page, "Other").click()
    page.get_by_role("option", name="Nearest Pulsars and Magnetars").click()
    page.wait_for_function("k => window.__SA3.key === k", arg=PULSARS, timeout=60_000)


def test_picking_the_pulsar_view_opens_on_the_golden_record(page, app_url):
    from hybrasil.viz import pulsars as ps
    errors = _arrived_and_settled(page, app_url)
    assert page.evaluate("() => window.__SA3.opening().state") == "off"
    _pick_pulsars(page)
    page.wait_for_function(_OPENING_UP, timeout=10_000)
    got = page.evaluate("() => window.__SA3.opening()")
    assert (got["image"], got["slide"]) == ("golden-record", "standard")
    assert page.locator("#sa3-opening").count() == 1
    # Its note is up from the start, bottom right, over the picture, in the view's own words.
    note = page.locator("#sa3-opening-note")
    assert note.is_visible() and ps.OPENING_NOTE["paragraphs"][1] in note.inner_text()
    nb = note.bounding_box()
    assert nb["x"] + nb["width"] > 1400 - 20 and nb["y"] + nb["height"] > 850 - 40 and nb["x"] > 700, nb
    # The scene lies under the picture: the Sun under the pulsar map's centre, the Galaxy's centre under
    # the end of the map's long line, seen from the north galactic pole.
    r = page.evaluate(_OPENING_AT, list(ps.GALACTIC_CENTRE_KLY))
    assert math.dist(r["sun"], r["mark"]) < 2 and math.dist(r["centre"], r["end"]) < 2, r
    assert r["end"][0] > r["mark"][0] + 200                  # the Galaxy's centre to the right
    # The map's centre, and the Sun under it, are in the middle of the window, where the camera looks.
    assert math.dist(r["mark"], [700, 425]) < 2, r
    assert page.evaluate("() => window.__SA3.controls.target.length()") < 1e-6
    near = page.evaluate("() => window.__SA3.camera.position.toArray()")
    # The picture starts whole and zooms in to the map: once in, its mark is the window's centre and
    # the record is larger than the window.
    page.wait_for_function("window.__SA3.opening().state === 'zoom'", timeout=15_000)
    # The zoom is a CSS transition, which a busy machine starts late: wait for the mark to arrive,
    # not for a fixed time.  (A fixed 900 ms failed once on main's own run, the mark 4 px short.)
    page.wait_for_function(f"() => {{ const b = ({_PICTURE_AT})();"
                           " return Math.hypot(b.mark[0] - 700, b.mark[1] - 425) < 2; }", timeout=5_000)
    assert page.evaluate("() => window.__SA3.opening().view") == "box"
    box = page.evaluate(_PICTURE_AT)
    assert math.dist(box["mark"], [700, 425]) < 2 and box["side"] > 1400, box
    up = page.evaluate("""() => { const S = window.__SA3, c = S.camera, q = c.position.clone().set(0, 5, 0).project(c),
        o = c.position.clone().set(0, 0, 0).project(c); return q.y - o.y; }""")
    assert up > 0                                            # l = 90 is up: not mirrored
    # The map is on: its eleven pulsars beyond the nearest hundred and all fifteen lines.
    assert page.evaluate(_MAP_SET, ps.MAP_SET) == {"on": True, "bodies": 11, "lines": 15}
    page.wait_for_function("window.__SA3.opening().state === 'done'", timeout=15_000)
    assert page.locator("#sa3-opening").count() == 0
    # The camera stays on the map: no easing out to the view's usual framing.
    page.wait_for_timeout(2_500)
    assert not page.evaluate("() => window.__SA3.flying()")
    assert page.evaluate("() => window.__SA3.camera.position.toArray()") == pytest.approx(near)
    assert page.evaluate(_MAP_SET, ps.MAP_SET)["on"] is True
    # The note outlasts the picture by seven seconds, then fades away.
    assert note.is_visible() and page.evaluate("() => getComputedStyle(document.getElementById('sa3-opening-note')).opacity") == "1"
    page.wait_for_timeout(2_500)                            # 5 s after the picture went
    assert note.count() == 1
    page.wait_for_function("() => !document.getElementById('sa3-opening-note')", timeout=6_000)
    # Orient is what leaves it.
    page.get_by_role("button", name="Orient").click()
    page.wait_for_function("d => !window.__SA3.flying() && window.__SA3.camera.position.length() > 1.5 * d",
                           arg=math.hypot(*near), timeout=20_000)
    assert page.evaluate("() => window.__SA3.controls.target.length()") < 1e-6
    assert not errors, errors


def test_a_click_lifts_the_golden_record_early(page, app_url):
    _arrived_and_settled(page, app_url)
    _pick_pulsars(page)
    page.wait_for_function(_OPENING_UP, timeout=10_000)
    page.mouse.click(700, 700)
    page.wait_for_function("window.__SA3.opening().state === 'done'", timeout=2_500)


def test_the_opening_is_a_switch_that_stays_off_and_never_plays_on_a_reload(page, app_url):
    from hybrasil.viz import pulsars as ps
    _arrived_and_settled(page, app_url)
    _pick_pulsars(page)
    page.wait_for_function("window.__SA3.opening().state === 'done'", timeout=20_000)
    # A reload reopens the view the tab was on, with no picture: the page was not picked.
    page.reload()
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    assert page.evaluate("() => [window.__SA3.key, window.__SA3.opening().state]") == [PULSARS, "off"]
    assert page.evaluate(_MAP_SET, ps.MAP_SET) == {"on": False, "bodies": 0, "lines": 0}
    # Its row in Even more features turns it off, and that is remembered.
    page.get_by_role("button", name="Even more features").click()
    item = page.get_by_role("menuitemcheckbox", name="Golden Record opening")
    assert item.get_attribute("aria-checked") == "true"
    item.click()
    assert page.evaluate("() => localStorage.getItem('sa3.set.opening')") == "off"
    page.reload()
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.evaluate("() => window.__SA3.open('solar')")
    page.wait_for_function("window.__SA3.key === 'solar'", timeout=60_000)
    _pick_pulsars(page)
    page.wait_for_timeout(500)
    assert page.evaluate("() => window.__SA3.opening().state") == "off" and page.locator("#sa3-opening").count() == 0
    assert page.evaluate(_MAP_SET, ps.MAP_SET)["on"] is False


def test_the_opening_slide_follows_the_screen_shape(page, app_url):
    _arrived_and_settled(page, app_url, 420, 900)
    # The picture's request is left unanswered, which holds the opening on the whole record: all of
    # it is inside the window.
    page.route("**/opening/**", lambda route: None)
    page.evaluate("k => { window.__SA3.open(k); }", PULSARS)
    page.wait_for_function("window.__SA3.opening().state === 'picture'", timeout=60_000)
    assert page.evaluate("() => window.__SA3.opening()") == {"state": "picture", "image": "golden-record",
                                                               "slide": "mobile", "view": "full"}
    # A phone gets no note: it would cover half the picture it is about.
    assert page.locator("#sa3-opening-note").count() == 0
    whole = page.evaluate(_PICTURE_AT)
    assert whole["left"] > 0 and whole["top"] > 0 and whole["right"] < 420 and whole["bottom"] < 900, whole
    assert whole["side"] == pytest.approx(0.9 * 420, abs=1)
    from hybrasil.viz import pulsars as ps
    r = page.evaluate(_OPENING_AT, list(ps.GALACTIC_CENTRE_KLY))
    assert math.dist(r["sun"], r["mark"]) < 2 and math.dist(r["centre"], r["end"]) < 2, r
    assert math.dist(r["mark"], [210, 450]) < 2, r           # the middle of the window here too


def test_app_opens_on_a_featured_system_with_a_button_for_each(app):
    assert app.evaluate("() => window.__SA3.key") == "solar"
    featured = app.evaluate("() => window.__SA3.index().filter(e => e.featured).length")
    assert featured == len(BUILTIN_NAMES) - len(LISTED_BUILTINS) + len(FEATURED_VIEWS)
    for name in ("Solar System", "TRAPPIST-1", "55 Cancri", "Castor",
                 "Nearby Stellar Motion"):
        assert app.get_by_role("button", name=name, exact=True).is_visible()
    # Proxima Centauri has no button: it is a subview of Alpha Centauri, listed under Other.
    assert app.get_by_role("button", name="Proxima Centauri", exact=False).count() == 0


# ── Music (docs/architecture/web-app.md, "Music") ───────────────────────────

_MUSIC = "() => window.__SA3.music()"
_MUSIC_ICON = "#sa3-music [data-music=toggle]"
_MUSIC_TRACKS = ("apoapsis", "apoapsis-extra-piano")
_SETTLED = "window.__SA3 && window.__SA3.ready && ['done', 'off'].includes(window.__SA3.intro().state)"
# A visitor's browser holds a page's sound until the page has been clicked or a key pressed.
# Playwright's own evaluate() counts as that touch, so the test browser never holds anything: the
# hold is put on here instead, play() refused until a real pointer or key event has arrived.
_HOLD_SOUND = """
(() => {
  let touched = false;
  for (const ev of ['pointerdown', 'keydown']) {
    window.addEventListener(ev, (e) => { if (e.isTrusted) touched = true; }, true);
  }
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () {
    return touched ? play.call(this) : Promise.reject(new DOMException('held', 'NotAllowedError'));
  };
})();
"""


def _music_playing(page):
    page.wait_for_function("() => { const m = window.__SA3.music(); return m.playing && m.time > 0; }",
                           timeout=30_000)
    return page.evaluate(_MUSIC)


def test_the_music_starts_as_the_map_goes_loops_at_7_42_and_plays_on_through_other_models(page, app_url):
    errors = _arrive(page, app_url)
    # Under the map: not a note, and nothing fetched.
    state, m = page.evaluate("() => [window.__SA3.intro().state, window.__SA3.music()]")
    if state == "map":
        assert (m["on"], m["due"], m["playing"], m["src"]) == (True, False, False, ""), m
    page.wait_for_function("window.__SA3.intro().state === 'done'", timeout=60_000)
    m = _music_playing(page)
    assert m["on"] and m["track"] in _MUSIC_TRACKS and m["src"] == f"{app_url}music/{m['track']}.mp3"
    assert page.locator(_MUSIC_ICON).get_attribute("data-state") == "on"
    # It loops at 7:42: the file ends there, and the element starts it again.
    assert m["loop"] is True
    page.wait_for_function("() => window.__SA3.music().duration > 0", timeout=20_000)
    assert abs(page.evaluate(_MUSIC)["duration"] - 462) < 0.1
    page.evaluate("() => { window.__SA3.musicElement().currentTime = 460; }")
    page.wait_for_function("() => window.__SA3.music().time >= 460", timeout=20_000)
    page.wait_for_function("() => { const m = window.__SA3.music(); return m.playing && m.time < 30; }",
                           timeout=20_000)
    # Another model, and the same music carries on: one element, never restarted.
    page.evaluate("() => { window.__m0 = window.__SA3.musicElement(); }")
    page.get_by_role("button", name="Alpha Centauri", exact=True).click()
    page.wait_for_function("window.__SA3.key === 'alpha-centauri'", timeout=60_000)
    at = page.evaluate(_MUSIC)
    assert at["playing"] and at["src"] == m["src"]
    assert page.evaluate("() => window.__SA3.musicElement() === window.__m0")
    # Nor does the Golden Record opening start it again.
    _pick_pulsars(page)
    page.wait_for_function("window.__SA3.opening().state === 'done'", timeout=30_000)
    after = page.evaluate(_MUSIC)
    assert after["playing"] and after["src"] == m["src"] and at["time"] < after["time"] < 60
    assert not errors, errors


def test_the_audio_icon_turns_the_music_off_crossed_out_and_a_reload_leaves_it_off(page, app_url):
    errors = _arrived_and_settled(page, app_url)
    _music_playing(page)
    icon = page.locator(_MUSIC_ICON)
    assert icon.get_attribute("data-state") == "on" and icon.get_attribute("aria-pressed") == "true"
    assert icon.locator(".sa3-cross").count() == 0
    # Right of the search button.
    r = page.evaluate("""() => { const q = (s) => document.querySelector(s).getBoundingClientRect();
        const s = q('#sa3-bar button[title="Search"]'), m = q('#sa3-music');
        return { gap: m.left - s.right, level: Math.abs(m.top - s.top) }; }""")
    assert 0 < r["gap"] < 12 and r["level"] < 2, r
    icon.click()
    page.wait_for_function("() => !window.__SA3.music().playing")
    m = page.evaluate(_MUSIC)
    assert m["on"] is False and m["remembered"] == "off"
    assert icon.get_attribute("data-state") == "off" and icon.get_attribute("aria-pressed") == "false"
    assert icon.locator(".sa3-cross").count() == 1            # crossed out
    assert page.get_by_role("button", name="Music", exact=True, pressed=False).count() == 1
    # A reload, then a new arrival with its map: still off, and no track fetched.
    for come in (page.reload, lambda: page.goto(app_url)):
        come()
        page.wait_for_function(_SETTLED, timeout=60_000)
        page.wait_for_timeout(700)
        m = page.evaluate(_MUSIC)
        assert (m["on"], m["playing"], m["held"], m["src"]) == (False, False, False, ""), m
        assert page.locator(_MUSIC_ICON).get_attribute("data-state") == "off"
    # Until the visitor switches it on: then it plays, and a reload starts it again.
    page.locator(_MUSIC_ICON).click()
    assert _music_playing(page)["remembered"] == "on"
    page.reload()
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    assert _music_playing(page)["on"] is True
    assert page.evaluate("() => window.__SA3.intro().state") == "off"       # no map: it starts with the scene
    assert not errors, errors


def test_the_track_dropdown_picks_a_track_and_it_is_remembered(page, app_url):
    errors = _arrived_and_settled(page, app_url)
    first = _music_playing(page)
    # No track picked yet: this visit drew one of the two (Math.random; which one is not pinned here).
    assert first["picked"] is False and first["track"] in _MUSIC_TRACKS
    page.get_by_role("button", name="Music track").click()
    menu = page.locator("#sa3-music [role=menu]")
    assert "Apoapsis, by Jake Summers" in menu.inner_text()
    rows = menu.get_by_role("menuitemradio")
    assert [t.split(maxsplit=1)[1] for t in rows.all_inner_texts()] == ["Apoapsis", "Apoapsis (extra piano)"]
    assert [r.get_attribute("data-track") for r in rows.all()
            if r.get_attribute("aria-checked") == "true"] == [first["track"]]
    # The other one carries on where this had got to: the two are one piece, bar for bar.
    other = next(k for k in _MUSIC_TRACKS if k != first["track"])
    page.evaluate("() => { window.__SA3.musicElement().currentTime = 200; }")
    page.wait_for_function("() => window.__SA3.music().time >= 200", timeout=20_000)
    menu.locator(f"[data-track={other}]").click()
    assert not menu.is_visible()
    page.wait_for_function(
        """k => { const m = window.__SA3.music();
                  return m.playing && m.track === k && m.src.endsWith(k + '.mp3') && m.time >= 200 && m.time < 260; }""",
        arg=other, timeout=30_000)
    m = page.evaluate(_MUSIC)
    assert m["picked"] is True and m["remembered"] == "on"
    assert page.evaluate("() => localStorage.getItem('sa3.music.track')") == other
    # And it is the one a later visit plays.
    page.reload()
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    m = _music_playing(page)
    assert m["track"] == other and m["picked"] is True
    page.get_by_role("button", name="Music track").click()
    assert menu.locator(f"[data-track={other}]").get_attribute("aria-checked") == "true"
    assert not errors, errors


def test_a_browser_that_holds_sound_gets_the_music_at_the_first_click(page, app_url):
    page.add_init_script(_HOLD_SOUND)
    errors = _arrived_and_settled(page, app_url)
    page.wait_for_function("() => window.__SA3.music().held", timeout=10_000)
    m = page.evaluate(_MUSIC)
    assert (m["on"], m["playing"]) == (True, False), m
    icon = page.locator(_MUSIC_ICON)
    assert icon.get_attribute("data-state") == "on"                          # on, and waiting to be let
    assert "starts at your first click or key press" in icon.get_attribute("title")
    page.mouse.click(700, 500)                                               # anywhere at all
    assert _music_playing(page)["held"] is False
    title = icon.get_attribute("title")
    assert title.startswith("Music on: ") and "by Jake Summers" in title and "first click" not in title
    assert not errors, errors


def test_switching_the_music_off_before_a_note_keeps_it_silent(page, app_url):
    page.add_init_script(_HOLD_SOUND)
    fetched = []
    page.on("request", lambda r: fetched.append(r.url) if "/music/" in r.url else None)
    errors = _arrived_and_settled(page, app_url)
    page.wait_for_function("() => window.__SA3.music().held", timeout=10_000)
    # The first touch is the icon itself: that is a wish for silence, not the click that starts it.
    page.locator(_MUSIC_ICON).click()
    page.mouse.click(700, 500)
    page.wait_for_timeout(500)
    m = page.evaluate(_MUSIC)
    assert (m["on"], m["playing"], m["held"], m["time"], m["remembered"]) == (False, False, False, 0, "off"), m
    assert fetched == []            # and no track was ever asked for
    assert not errors, errors


def test_app_with_the_intro_off_the_music_waits_for_its_icon(app):
    # ?intro=0 (every other test's page): nothing starts by itself, and nothing is remembered.
    m = app.evaluate(_MUSIC)
    assert (m["on"], m["playing"], m["src"], m["remembered"]) == (False, False, "", None), m
    icon = app.locator(_MUSIC_ICON)
    assert icon.get_attribute("data-state") == "off"
    icon.click()
    assert _music_playing(app)["remembered"] == "on"
    # Paused from outside (a media key, a headset): the icon says so, the setting is not rewritten.
    app.evaluate("() => window.__SA3.musicElement().pause()")
    app.wait_for_function("() => !window.__SA3.music().on")
    assert icon.get_attribute("data-state") == "off" and app.evaluate(_MUSIC)["remembered"] == "on"
    app.evaluate("() => window.__SA3.musicElement().play()")
    app.wait_for_function("() => window.__SA3.music().on")
    assert icon.get_attribute("data-state") == "on"


def test_app_the_audio_icon_stays_on_a_phones_bar(page, app_url):
    errors = _phone(page, app_url + "?intro=0", 360, 740)
    r = page.evaluate("""() => { const q = (s) => document.querySelector(s).getBoundingClientRect();
        const more = q('#sa3-bar button[aria-label="More controls"]'), m = q('#sa3-music');
        return { parent: document.querySelector('#sa3-music').parentElement.id,
                 gap: m.left - more.right, level: Math.abs(m.top - more.top), right: m.right }; }""")
    # On the bar, right of ⋯ (where the search is on a phone): one touch from silence.
    assert r["parent"] == "sa3-bar" and 0 < r["gap"] < 12 and r["level"] < 2 and r["right"] <= 360, r
    page.get_by_role("button", name="Music track").click()
    box = page.locator("#sa3-music [role=menu]").bounding_box()
    assert box["x"] >= 0 and box["x"] + box["width"] <= 360, box
    page.locator("#sa3-music [data-track=apoapsis-extra-piano]").click()
    assert _music_playing(page)["track"] == "apoapsis-extra-piano"
    assert not errors, errors


def test_three_a_file_page_has_no_music(three):
    assert three.evaluate("() => [window.SA3_MUSIC, window.__SA3.music()]") == [None, None]
    assert not three.locator("#sa3-music").is_visible()


def test_static_site_plays_the_music_from_its_own_files(page, static_site_url):
    errors = _arrived_and_settled(page, static_site_url)
    m = _music_playing(page)
    assert m["src"] == f"{static_site_url}music/{m['track']}.mp3"
    assert not errors, errors


def test_about_credits_the_music_to_its_composer(app):
    dialog = _about(app)
    text = dialog.inner_text()
    assert "Music: Apoapsis, by Jake Summers" in text
    assert dialog.get_by_role("link", name="Apoapsis, by Jake Summers").count() == 0     # no page to link to
    # Under Licences: the music's own licence, and the credit it asks for, naming him and Hybrasil.
    assert dialog.get_by_role("link", name="CC BY 4.0", exact=True).get_attribute("href") == \
        "https://creativecommons.org/licenses/by/4.0/"
    assert dialog.locator("#sa3-ab-music-credit").inner_text() == \
        'Music: "Apoapsis" by Jake Summers, from Hybrasil, CC BY 4.0, https://hybrasil.app'
    assert "Data and music from the sources below" not in text
    assert "whether the music plays and which track" in text


# ── Nearest Pulsars and Magnetars, under the Other System Type ───────────────

PULSARS = "nearest-pulsars"


def _open_pulsars(page):
    page.evaluate("k => window.__SA3.openSystem(k)", PULSARS)
    page.wait_for_function("k => window.__SA3.key === k", arg=PULSARS, timeout=60_000)


def test_app_nearest_pulsars_is_picked_from_the_other_system_type(app):
    from hybrasil.viz import pulsars as ps
    app.get_by_role("button", name="More Modeled Systems").click()
    _system_type(app, "Other").click()
    app.get_by_role("option", name="Nearest Pulsars and Magnetars").click()
    app.wait_for_function("k => window.__SA3.key === k", arg=PULSARS, timeout=60_000)
    state = """() => { const S = window.__t3.own; const opt = k => S.lines().filter(l => l.userData.optional === k);
        return { units: S.units(), n: S.bodies().length, shown: S.bodies().filter(b => b.obj.visible).length,
                 hollow: S.bodies().filter(b => b.obj.visible && !b.data.fill).length, frames: S.nFrames(),
                 compressed: S.compressed(),
                 sight: opt('sun-lines').filter(l => l.visible).length,
                 range: opt('model-range').filter(l => l.visible).length,
                 arrows: opt('sky-motion').filter(l => l.visible).length,
                 shells: S.lines().filter(l => l.userData.compressOnly).map(l => l.visible) }; }"""
    r = app.evaluate(state)
    # 100 pulsars, 35 magnetars and the Sun; the seven magnetars at an assumed distance are not drawn.
    # The fixture's ?intro=0 turns the Golden Record opening off, and with it nothing switches the map on:
    # its eleven pulsars are counted (149 bodies) and hidden.
    assert app.evaluate("() => window.__SA3.opening().state") == "off"
    assert r["units"] == "kly" and r["n"] == 136 + 11 and r["shown"] == 129
    # Hollow: the 77 pulsars at a model distance and the two magnetar candidates.
    assert r["hollow"] == 77
    # True distances, and every switch off: no line from the Sun, no model range, no arrow, no far shell.
    assert r["compressed"] is False and r["shells"] == [False]
    assert (r["sight"], r["range"], r["arrows"]) == (0, 0, 0)
    _the_sky_is_behind_it_for_looks(app)
    assert not app.get_by_role("button", name="Bands").is_visible()
    assert r["frames"] == 0 and not app.get_by_role("button", name="▶ Play").is_visible()
    groups = _legend_groups(app)
    assert groups[0] == "Pulsars: measured distance" and ps.ASSUMED_TITLE not in groups
    assert "Magnetar candidates (hollow)" in groups
    # A disc filled and a disc hollow; a magnetar is a diamond, a magnetar-like pulsar a square.
    solid, ring, magnetar, like, maybe = (app.evaluate(_MARKER, n) for n in (
        "PSR J0437-4715", "PSR J1015-5359", "SGR 1806-20", "PSR J1846-0258", "AX J1845.0-0258"))
    assert (solid["shape"], ring["shape"], magnetar["shape"], like["shape"], maybe["shape"]) == \
        ("disc", "disc", "diamond", "square", "diamond")
    assert solid["centre"] and not ring["centre"] and ring["edge"]
    assert magnetar["centre"] and like["centre"] and like["corner"] and not maybe["centre"]
    # Assumed distances: seven more markers, all hollow, in a group of their own; off, they go.
    app.evaluate("() => window.__SA3.setOptional('assumed-distances', true)")
    r = app.evaluate(state)
    assert r["shown"] == 136 and r["hollow"] == 84 and ps.ASSUMED_TITLE in _legend_groups(app)
    assert app.evaluate(_MARKER, "SGR 1801-23")["shown"]
    app.evaluate("() => window.__SA3.setOptional('assumed-distances', false)")
    assert app.evaluate(state)["shown"] == 129 and not app.evaluate(_MARKER, "SGR 1801-23")["shown"]
    # The other switches: a line to each drawn star, a range for each model pulsar, an arrow per proper motion.
    app.evaluate("() => { for (const k of ['sun-lines', 'model-range', 'sky-motion']) window.__SA3.setOptional(k, true); }")
    r = app.evaluate(state)
    assert (r["sight"], r["range"], r["arrows"]) == (128, 74, 45)
    app.evaluate("() => { for (const k of ['sun-lines', 'model-range', 'sky-motion']) window.__SA3.setOptional(k, false); }")
    r = app.evaluate(state)
    assert (r["sight"], r["range"], r["arrows"]) == (0, 0, 0)


def test_app_nearest_pulsars_panel_compression_and_size_by_field(app):
    _open_pulsars(app)
    app.evaluate("n => window.__SA3.search(n)", "PSR J0437-4715")
    app.wait_for_function("() => !window.__SA3.flying()", timeout=20_000)
    panel = app.locator("#_sa_info_panel").inner_text()
    assert "Millisecond pulsar" in panel and "511 light years" in panel and "105 km/s" in panel
    assert "measured" in panel and "proxy" in panel
    # Compressed, a pulsar 511 light years away is drawn clear of the Sun in its true direction, and
    # the 100,000 light year shell appears; switched off, it goes back to where it is.
    app.evaluate("() => window.__SA3.setOptional('compress-distances', true)")
    was = app.evaluate(_MARKER, "PSR J0437-4715")
    assert math.hypot(*was["drawn"]) > 2 * math.hypot(*was["at"])
    unit = lambda v: [x / math.hypot(*v) for x in v]
    assert unit(was["drawn"]) == pytest.approx(unit(was["at"]), abs=1e-4)
    assert app.evaluate("() => window.__SA3.lines().filter(l => l.userData.compressOnly).map(l => l.visible)") == [True]
    app.evaluate("() => window.__SA3.setOptional('compress-distances', false)")
    now = app.evaluate(_MARKER, "PSR J0437-4715")
    assert now["drawn"] == pytest.approx(now["at"]) and now["at"] == pytest.approx(was["at"])
    # Size by magnetic field: a magnetar grows far more than a millisecond pulsar, and both go back.
    size = "n => { const S = window.__SA3; return S.markerSize(S.bodies().find(b => b.data.name === n)); }"
    big, small = app.evaluate(size, "SGR 1806-20"), app.evaluate(size, "PSR J0437-4715")
    app.evaluate("() => window.__SA3.setOptional('size-by-field', true)")
    assert app.evaluate(size, "SGR 1806-20") > 2 * big and app.evaluate(size, "PSR J0437-4715") < 1.2 * small
    app.evaluate("() => window.__SA3.setOptional('size-by-field', false)")
    assert (app.evaluate(size, "SGR 1806-20"), app.evaluate(size, "PSR J0437-4715")) == (big, small)
    # A magnetar at an assumed distance is found by name only while its switch is on.
    app.evaluate("() => window.__SA3.setOptional('assumed-distances', true)")
    app.evaluate("n => window.__SA3.search(n)", "SGR 1801-23")
    app.wait_for_function("() => !window.__SA3.flying()", timeout=20_000)
    panel = app.locator("#_sa_info_panel").inner_text()
    assert "(assumed)" in panel and "median" in panel
    app.evaluate("() => window.__SA3.setOptional('assumed-distances', false)")


def test_app_a_star_system_after_the_pulsars_still_draws_flat_bands(app):
    _open_pulsars(app)
    app.get_by_role("button", name="Alpha Centauri", exact=True).click()
    app.wait_for_function("() => window.__SA3.key === 'alpha-centauri'", timeout=30_000)
    app.evaluate("() => window.__SA3.setBands(true)")
    r = app.evaluate("""() => { const S = window.__SA3; const on = S.bands().filter(m => m.visible);
        return { flat: on.map(m => window.__t3.planarity(m)), units: S.units(), n: on.length,
                 compressed: S.compressed(), shapes: S.bodies().filter(b => b.data.shape).length }; }""")
    assert r["units"] == "AU" and r["shapes"] == 0 and r["n"] >= 8 and max(r["flat"]) < 1e-5
    assert r["compressed"] is False


def test_app_proxima_centauri_is_listed_under_other_as_a_subview(app):
    app.get_by_role("button", name="More Modeled Systems").click()
    _system_type(app, "Other").click()
    option = app.get_by_role("option", name="Proxima Centauri, subview of Alpha Centauri")
    assert option.is_visible()
    option.click()
    app.wait_for_function("window.__SA3.key === 'proxima-centauri'", timeout=60_000)
    # The dropdown names it, lit, like any pick with no button of its own.
    assert app.get_by_role("button", name="Proxima Centauri, subview of Alpha Centauri", exact=False).is_visible()


def test_three_a_file_page_lists_proxima_centauri_under_other(three):
    assert three.get_by_role("button", name="Alpha Centauri", exact=True).is_visible()
    assert three.get_by_role("button", name="Proxima Centauri", exact=False).count() == 0
    three.get_by_role("button", name="More Modeled Systems").click()
    _system_type(three, "Other").click()
    three.get_by_role("option", name="Proxima Centauri, subview of Alpha Centauri").click()
    three.wait_for_function("window.__SA3.key === 'proxima-centauri'", timeout=30_000)


def test_app_the_sky_arrives_as_a_file_and_is_drawn(app):
    _sky_ready(app)
    assert app.evaluate("() => window.SA3_SKY") == "/sky/milky_way_4k.jpg"
    assert app.evaluate("() => window.__SA3.sky().have")


def test_app_featured_button_opens_its_system(app):
    app.get_by_role("button", name="TRAPPIST-1", exact=True).click()
    app.wait_for_function("window.__SA3.key === 'trappist-1'", timeout=30_000)


def test_app_more_systems_is_a_dropdown_of_every_system_by_planets_then_distance(app):
    more = app.get_by_role("button", name="More Modeled Systems")
    assert more.get_attribute("aria-expanded") == "false"
    assert not app.locator("[role=listbox]").is_visible()
    more.click()
    listbox = app.locator("[role=listbox]")
    listbox.wait_for(state="visible")
    assert more.get_attribute("aria-expanded") == "true"
    ids = app.evaluate("""() => [...document.querySelectorAll('[role=option]')]
        .map(o => o.dataset.id)""")
    # Every catalog system -- the featured ones keep their buttons -- most
    # planets first (Test A has four), then nearest (Cand X 10 ly, Bin Sys 20);
    # with them the eleven Planetless 4+ Stars systems whose brown dwarfs are
    # planets (7 Oct 2026; GJ 310.1's since 9 Oct), each placed by its planets and stars too.
    assert [i for i in ids if i.startswith("catalog:")] == ["catalog:Test A", "catalog:Cand X", "catalog:Bin Sys"]
    assert ids[0] == "catalog:Test A" and len(ids) == 16
    assert "16 systems" in app.evaluate("() => document.querySelector('[role=listbox]')"
                                        ".previousElementSibling.textContent")
    # The featured buttons stay in the bar while it is open.
    assert app.get_by_role("button", name="TRAPPIST-1", exact=True).is_visible()
    # A second click puts it away; so does Escape, and a click elsewhere.
    more.click()
    assert more.get_attribute("aria-expanded") == "false"
    assert not listbox.is_visible()
    more.click()
    app.get_by_label("Search all systems").press("Escape")
    assert not listbox.is_visible()
    more.click()
    app.mouse.click(150, 600)   # left of the dropdown panel, which is right-aligned
    assert not listbox.is_visible()
    # An entry opens its system, closes the list, and names it on the button.
    more.click()
    app.locator("[role=option][data-id='catalog:Cand X']").click()
    app.wait_for_function("window.__SA3.key === 'catalog:Cand X'", timeout=30_000)
    assert not listbox.is_visible()
    assert "Cand X" in more.inner_text()


_OPTION_IDS = "() => [...document.querySelectorAll('[role=option]')].map(o => o.dataset.id)"


def _system_type(page, text):
    """The System Type button `text` in the open dropdown."""
    return page.get_by_role("button", name=text, exact=True)


def test_app_the_dropdown_asks_for_a_system_type_planetary_first(app):
    more = app.get_by_role("button", name="More Modeled Systems")
    more.click()
    app.locator("[role=listbox]").wait_for(state="visible")
    assert app.get_by_text("System Type:", exact=True).is_visible()
    planetary, planetless, motion, other = (_system_type(app, t) for t in
                                            ("Planetary", "High Star Count (Planetless)", "Stellar Motion", "Other"))
    for b in (planetary, planetless, motion, other):
        assert b.is_visible()
    # Galaxies, Bursts and Black Holes share Other, having one view each (the owner, 5 Dec 2026).
    for gone in ("Galaxies", "Bursts", "Black Holes"):
        assert _system_type(app, gone).count() == 0
    # The Sgr A* Cluster is listed under Stellar Motion, not a type of its own (10 Oct 2026).
    assert _system_type(app, "Galactic Center").count() == 0
    assert planetary.get_attribute("aria-pressed") == "true"
    assert planetless.get_attribute("aria-pressed") == "false"
    # Planetary: the catalog systems, and the Planetless 4+ Stars systems whose brown dwarfs are planets
    # (7 Oct 2026, docs/hybrasil-instructions.md section 6).
    ids = app.evaluate(_OPTION_IDS)
    assert [i for i in ids if i.startswith("catalog:")] == ["catalog:Test A", "catalog:Cand X", "catalog:Bin Sys"]
    assert {i[len("planetless:"):] for i in ids if i.startswith("planetless:")} == {"GJ 570", "ksi UMa", "GJ 867", "GJ 569", "tau Cyg", "pi1 Cnc", "GJ 9829", "BD+37 1091", "BD+39 496", "GJ 3347", "GJ 310.1", "sig CrB", "GJ 3376"}
    # High Star Count (Planetless): every hierarchy on the tab with no planet, and searching stays within the type.
    # Castor is planetary since its brown dwarf Cc became a planet.
    planetless.click()
    assert planetless.get_attribute("aria-pressed") == "true"
    ids = app.evaluate(_OPTION_IDS)
    assert len(ids) == 66 and all(i.startswith("planetless:") for i in ids) and "castor" not in ids
    # Most stars first, then nearest, as the Planetary list goes by planets.
    stars = app.evaluate("() => [...document.querySelectorAll('[role=option]')]"
                         ".map(o => window.__SA3.index().find(e => e.id === o.dataset.id).n_stars)")
    assert stars == sorted(stars, reverse=True) and stars[0] > stars[-1]
    assert "most stars first" in app.locator("[role=listbox]").evaluate("l => l.previousElementSibling.textContent")
    box = app.get_by_label("Search all systems")
    box.type("trappist", delay=20)
    # A typed name is looked for in every type (26 Nov 2026), and a hit of another type says which it is.
    assert app.evaluate(_OPTION_IDS)[0] == "trappist-1"
    assert "Planetary" in app.locator("[role=option]").first.inner_text()
    box.fill("")
    box.type("1 Hya", delay=20)
    assert app.evaluate(_OPTION_IDS)[0] == "planetless:1 Hya"
    box.fill("")
    # Stellar Motion: the Nearby Stellar Motion view, then the Sgr A* Cluster.
    motion.click()
    assert app.evaluate(_OPTION_IDS) == ["nearby-star-motion", "brightest-star-motion", "galactic:sgr-a"]
    # The type is kept between opens.
    more.click()
    more.click()
    assert motion.get_attribute("aria-pressed") == "true"
    assert app.evaluate(_OPTION_IDS) == ["nearby-star-motion", "brightest-star-motion", "galactic:sgr-a"]
    app.locator("[role=option][data-id='nearby-star-motion']").click()
    app.wait_for_function("window.__SA3.key === 'nearby-star-motion'", timeout=60_000)
    # And back to High Star Count (Planetless), to open one from the list: the dropdown names it.
    more.click()
    planetless.click()
    app.locator("[role=option][data-id='planetless:1 Hya']").click()
    app.wait_for_function("window.__SA3.key === 'planetless:1 Hya'", timeout=60_000)
    assert "1 Hya" in more.inner_text()
    # A featured system is named by its own button, not the dropdown's.
    app.get_by_role("button", name="Castor", exact=True).click()
    app.wait_for_function("window.__SA3.key === 'castor'", timeout=60_000)
    assert "Castor" not in more.inner_text()


def test_app_the_sgr_a_cluster_opens_from_stellar_motion(app):
    app.get_by_role("button", name="More Modeled Systems").click()
    _system_type(app, "Stellar Motion").click()
    assert app.evaluate(_OPTION_IDS) == ["nearby-star-motion", "brightest-star-motion", "galactic:sgr-a"]
    assert "Sgr A* Cluster (Galactic Center)" in app.locator("[role=option][data-id='galactic:sgr-a']").inner_text()
    app.locator("[role=option][data-id='galactic:sgr-a']").click()
    app.wait_for_function("window.__SA3.key === 'galactic:sgr-a'", timeout=60_000)
    bodies = dict(app.evaluate("() => window.__SA3.bodies().map(b => [b.data.name, b.data.fill])"))
    assert "Sgr A* (supermassive black hole)" in bodies and "S2" in bodies
    assert bodies["S4716 (disputed)"] is None          # disputed: a ring, no fill
    assert "S301" in bodies and bodies["G2 (dusty object)"] is not None     # dusty, but its orbit is not disputed
    panel = app.locator("#_sa_info_panel")
    app.evaluate("() => window.SABandKit.showInfoPanel('S2')")
    panel.wait_for(state="visible")
    assert "B0-2.5 V" in panel.inner_text() and "Sources" in panel.inner_text()
    panel.locator("#_sa_info_sources summary").click()
    assert "Exists: SIMBAD [EG97] S2" in panel.inner_text()
    hrefs = panel.locator("a").evaluate_all("as => as.map(a => decodeURIComponent(a.href))")
    assert any("abs/2022A&A...657L..12G" in h for h in hrefs)
    app.evaluate("() => window.SABandKit.showInfoPanel('Sgr A* (supermassive black hole)')")
    assert "Supermassive black hole" in panel.inner_text()
    app.evaluate("() => window.SABandKit.showInfoPanel('S4716 (disputed)')")
    assert "Disputed" in panel.inner_text()
    app.evaluate("() => window.SABandKit.showInfoPanel('G2 (dusty object)')")
    assert "Nature disputed" in panel.inner_text()
    app.evaluate("() => window.SABandKit.showInfoPanel('S301')")
    text = panel.inner_text()
    assert "F1.5" in text and "8.68 yr" in text and "F1.5 (inferred)" not in text
    assert "Sgr A* Cluster (Galactic Center)" in app.get_by_role("button", name="More Modeled Systems").inner_text()


def test_app_a_planetless_system_opens_with_flat_bands_and_a_hollow_candidate(app):
    # GJ 3347's candidate brown dwarf Aa2 is a planet since 7 Oct 2026, so the system is Planetary.
    app.get_by_role("button", name="More Modeled Systems").click()
    _system_type(app, "Planetary").click()
    app.get_by_label("Search all systems").type("GJ 3347", delay=20)
    app.get_by_label("Search all systems").press("Enter")
    app.wait_for_function("window.__SA3.key === 'planetless:GJ 3347'", timeout=60_000)
    bodies = app.evaluate("() => window.__SA3.bodies().map(b => [b.data.name, b.data.fill])")
    hypo = [b for b in bodies if b[0].startswith("GJ 3347 Aa2")]
    assert hypo and hypo[0][1] is None, hypo          # a ring, no fill
    for r in app.evaluate("() => window.__t3.report()"):
        assert r["isMesh"] and r["dev"] < 1e-6, r
    # The dropdown names it, lit, like any non-featured pick.
    assert "GJ 3347" in app.get_by_role("button", name="More Modeled Systems").inner_text()


def test_three_the_file_page_lists_each_system_type(three):
    three.get_by_role("button", name="More Modeled Systems").click()
    three.locator("[role=listbox]").wait_for(state="visible")
    # No catalog in a file page: Planetary has nothing beyond the buttons.
    assert three.evaluate(_OPTION_IDS) == []
    # Castor is planetary since 7 Oct 2026 (its brown dwarf is a planet), so it is a button, not a list entry.
    _system_type(three, "High Star Count (Planetless)").click()
    assert three.evaluate(_OPTION_IDS) == []
    _system_type(three, "Stellar Motion").click()
    assert three.evaluate(_OPTION_IDS) == ["nearby-star-motion"]
    assert three.get_by_role("button", name="Castor", exact=True).is_visible()


@pytest.fixture(scope="module")
def padded_app_url():
    """The test catalog plus twenty listing-only systems, to fill the list."""
    import threading
    from hybrasil.web.app import CATALOG_PREFIX, make_server
    from tests.test_web_app import _library

    lib = _library()
    lib._index = lib.index() + [
        {"id": f"{CATALOG_PREFIX}Pad {i:02d}", "slug": f"catalog-pad-{i:02d}", "name": f"Pad {i:02d}", "featured": False,
         "aliases": [], "planets": [], "n_planets": 2 + i % 5,
         "distance_ly": 30.0 + i, "stellar_class": "K0 V"}
        for i in range(20)
    ]
    srv = make_server(lib, "solar", port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/"
    srv.shutdown()
    srv.server_close()


def test_app_more_systems_shows_twelve_and_scrolls_to_the_rest(page, padded_app_url):
    page.set_viewport_size({"width": 1400, "height": 1000})
    page.goto(padded_app_url + "?intro=0")
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.get_by_role("button", name="More Modeled Systems").click()
    page.locator("[role=listbox]").wait_for(state="visible")
    geom = page.evaluate("""() => {
        const l = document.querySelector('[role=listbox]');
        const box = l.getBoundingClientRect();
        const rows = [...l.querySelectorAll('[role=option]')];
        const inView = rows.map(r => { const b = r.getBoundingClientRect();
            return b.top >= box.top - 0.5 && b.bottom <= box.bottom + 0.5; });
        return {n: rows.length, inView, scrolls: l.scrollHeight > l.clientHeight,
                planets: rows.map(r => parseInt(r.children[1].textContent, 10) || 0)};
    }""")
    assert geom["n"] == 36                      # every system, none held back: 3 + 20 + 13 planetless
    assert geom["inView"][:12] == [True] * 12   # twelve rows tall...
    assert not any(geom["inView"][12:])         # ...and the rest below the fold
    assert geom["scrolls"]
    assert geom["planets"] == sorted(geom["planets"], reverse=True)
    # Scene labels stay under the list. They ignore the pointer, so a hit
    # test cannot see them; what keeps them down is their layer's own
    # stacking context, which CSS2DRenderer's per-label z-index cannot leave.
    assert page.evaluate("""() => { const l = [...document.querySelectorAll('div')]
        .find(d => d.style.pointerEvents === 'none' && d.style.inset === '0px');
        return l && getComputedStyle(l).zIndex; }""") == "0"
    # The arrow keys walk past the fold and the list follows.
    box = page.get_by_label("Search all systems")
    for _ in range(15):
        box.press("ArrowDown")
    assert page.evaluate("""() => {
        const l = document.querySelector('[role=listbox]');
        const r = l.querySelector('[aria-selected=true]').getBoundingClientRect();
        const b = l.getBoundingClientRect();
        return r.top >= b.top - 0.5 && r.bottom <= b.bottom + 0.5; }""")
    # The last system is reachable by scrolling, and opens like any other.
    page.evaluate("() => { const l = document.querySelector('[role=listbox]'); "
                  "l.scrollTop = l.scrollHeight; }")
    last = page.locator("[role=option]").last
    assert last.is_visible()
    page.locator("[role=option][data-id='catalog:Cand X']").scroll_into_view_if_needed()
    page.locator("[role=option][data-id='catalog:Cand X']").click()
    page.wait_for_function("window.__SA3.key === 'catalog:Cand X'", timeout=30_000)


@pytest.fixture(scope="module")
def snapshot_app_url():
    """The web app on the committed snapshot: every catalog system, as served."""
    import threading
    from hybrasil.data.catalog_loader import parse_workbook
    from hybrasil.data.snapshot import load_snapshot_workbook
    from hybrasil.web.app import make_server
    from tests.test_web_app import _library

    cat = parse_workbook(load_snapshot_workbook())
    srv = make_server(_library(catalog_loader=lambda: cat), "solar", port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/"
    srv.shutdown()
    srv.server_close()


def test_app_go_to_system_opens_a_stars_catalog_system(page, snapshot_app_url):
    for p in _load_three(page, snapshot_app_url + "?intro=0"):
        _open_view(p)
        panel = p.locator("#_sa_info_panel")
        goto = p.get_by_role("button", name="Go to system")
        # GJ 682's planets were all rejected: there is no system to open, and the button is dead.
        p.evaluate("() => window.__SA3.showInfo('GJ 682')")
        panel.wait_for(state="visible")
        assert goto.is_disabled() and "Exoplanet system recently refuted" in panel.inner_text()
        p.evaluate("() => window.__SA3.showInfo('tau Cet')")
        goto.click()
        p.wait_for_function("() => window.__SA3.key === 'catalog:tau Cet'", timeout=30_000)
        names = p.evaluate("() => window.__SA3.bodies().map(b => b.data.name)")
        assert any(n.startswith("tau Cet ") for n in names)
        assert "tau Cet" in p.get_by_role("button", name="More Modeled Systems").inner_text()
        for r in p.evaluate("() => window.__t3.report()"):
            assert r["isMesh"] and r["dev"] < 1e-6, r
        # GJ 680's "planet" was a companion star: it opens as its two stars (Catalog.star_systems()), with
        # flat bands, and its panel still names the candidate it lost.
        _open_view(p)
        p.evaluate("() => window.__SA3.showInfo('GJ 680')")
        assert "GJ 680 b" in panel.inner_text() and "recently refuted" not in panel.inner_text()
        goto.click()
        p.wait_for_function("() => window.__SA3.key === 'catalog:GJ 680'", timeout=30_000)
        assert p.evaluate("() => window.__SA3.bodies().map(b => b.data.name)") == ["GJ 680", "GJ 680 B"]
        p.get_by_text("Bands:", exact=False).first.click()
        p.wait_for_timeout(200)
        report = p.evaluate("() => window.__t3.report()")
        assert report and any(r["visible"] for r in report)
        for r in report:
            assert r["isMesh"] and r["dev"] < 1e-6, r


def test_app_more_systems_finds_and_loads_a_catalog_system(app):
    app.get_by_role("button", name="More Modeled Systems").click()
    box = app.get_by_label("Search all systems")
    box.type("testia", delay=20)                 # Test A's IAU nickname
    first = app.locator("[role=option]").first
    assert "Test A" in first.inner_text() and "Testia" in first.inner_text()
    # A name is searched for in every System Type: Capella is a High Star Count system, found from Planetary.
    box.fill("")
    box.type("capella", delay=20)
    first = app.locator("[role=option]").first
    assert first.get_attribute("data-id") == "planetless:alf Aur"
    assert "High Star Count" in first.inner_text() and "Capella" in first.inner_text()
    box.fill("")
    box.type("testia", delay=20)
    first = app.locator("[role=option]").first
    # The list drops over the legend rather than under it.
    hit = app.evaluate("""() => { const o = document.querySelector('[role=option]');
        const r = o.getBoundingClientRect();
        return o.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)); }""")
    assert hit, "the suggestion list is covered by something"
    box.press("Enter")
    app.wait_for_function("window.__SA3.key === 'catalog:Test A'", timeout=30_000)
    names = app.evaluate("() => window.__SA3.bodies().map(b => b.data.name)")
    assert any(n.startswith("Test A b") for n in names)
    assert "Test A" in app.get_by_role("button", name="More Modeled Systems").inner_text()
    # Its bands are flat meshes like any other system's.
    for r in app.evaluate("() => window.__t3.report()"):
        assert r["isMesh"] and r["dev"] < 1e-6, r


def test_app_more_systems_corrects_a_typo(app):
    app.get_by_role("button", name="More Modeled Systems").click()
    box = app.get_by_label("Search all systems")
    box.type("trapist", delay=20)
    listing = app.locator("[role=listbox]").inner_text()
    assert "Did you mean TRAPPIST-1?" in listing
    box.press("Enter")
    app.wait_for_function("window.__SA3.key === 'trappist-1'", timeout=30_000)
    # A pick closes the dropdown; a featured system is named by its own button.
    more = app.get_by_role("button", name="More Modeled Systems")
    assert more.get_attribute("aria-expanded") == "false"
    assert "TRAPPIST" not in more.inner_text()


def test_app_a_featured_systems_catalog_name_opens_the_featured_one(app):
    app.get_by_role("button", name="More Modeled Systems").click()
    box = app.get_by_label("Search all systems")
    box.type("55 cnc a", delay=20)
    box.press("Enter")
    app.wait_for_function("window.__SA3.key === '55-cancri'", timeout=30_000)


def test_app_tab_completes_without_opening(app):
    app.get_by_role("button", name="More Modeled Systems").click()
    box = app.get_by_label("Search all systems")
    box.type("upsil", delay=20)
    box.press("Tab")
    assert box.input_value() == "Upsilon Andromedae"
    assert app.evaluate("() => window.__SA3.key") == "solar"


def test_app_sliders_carry_to_a_system_fetched_later(app):
    box = app.get_by_label("Pressure")
    box.fill("17.8")
    box.press("Enter")
    app.evaluate("() => window.__SA3.openSystem('catalog:Test A')")
    app.wait_for_function("window.__SA3.key === 'catalog:Test A'", timeout=30_000)
    names = app.evaluate("""() => window.__SA3.bands()
        .filter(m => m.userData.solvent).map(m => m.userData.name)""")
    assert names and all("17.8 bar" in n for n in names), names


# ── A catalog system beside the featured ones ───────────────────────────────
#
# Every browser launch now carries the six featured systems, so a catalog
# system is a seventh button -- with its own trace indices, and one band stack
# per star.  That is the ground the torus bug stood on, so it gets the same
# click-through, arriving from a featured system and leaving to one.  The
# catalog is the synthetic test workbook: Bin Sys is a binary whose companion
# has a planet and a band stack of its own.  No credential, no network.

CATALOG_KEY = "Bin Sys"
_AROUND_THE_CATALOG_SYSTEM = [(CATALOG_KEY, "alpha-centauri"),
                              ("alpha-centauri", CATALOG_KEY),
                              ("55-cancri", CATALOG_KEY)]


def _catalog_page(tmp_path_factory, module, extra_args):
    from hybrasil.data import catalog_loader
    from tests.test_catalog_loader import make_workbook

    out = tmp_path_factory.mktemp("catalog") / "viewer.html"
    real_open, real_get = module._open_in_browser, catalog_loader.get_catalog
    module._open_in_browser = lambda p: shutil.copy(p, out)
    catalog_loader.get_catalog = (
        lambda *a, **k: catalog_loader.parse_workbook(make_workbook()))
    try:
        cli.main(["--source", "catalog", "--system", CATALOG_KEY] + extra_args)
    finally:
        module._open_in_browser = real_open
        catalog_loader.get_catalog = real_get
    return out.as_uri()


@pytest.fixture(scope="session")
def catalog_viewer_url(tmp_path_factory):
    return _catalog_page(tmp_path_factory, export, ["--renderer", "plotly"])


@pytest.fixture(scope="session")
def catalog_three_url(tmp_path_factory):
    from hybrasil.viz import three_viewer
    return _catalog_page(tmp_path_factory, three_viewer, []) + "?intro=0"     # paused, as `three_url`


@pytest.fixture
def catalog_viewer(page, catalog_viewer_url):
    return _load_plotly(page, catalog_viewer_url)


@pytest.fixture
def catalog_three(page, catalog_three_url):
    yield from _load_three(page, catalog_three_url)


def test_three_a_catalog_launch_carries_every_featured_system(catalog_three):
    keys = catalog_three.evaluate("() => Object.keys(window.SA3_SYSTEMS)")
    assert keys == list(BUILTIN_NAMES) + list(FEATURED_VIEWS) + [CATALOG_KEY]
    assert catalog_three.evaluate("() => window.__SA3.key") == CATALOG_KEY


@pytest.mark.parametrize("key,arrive_from", _AROUND_THE_CATALOG_SYSTEM)
def test_bands_stay_flat_around_a_catalog_system(catalog_viewer, key, arrive_from):
    _plotly_band_clickthrough(catalog_viewer, key, arrive_from)


@pytest.mark.parametrize("key,arrive_from", _AROUND_THE_CATALOG_SYSTEM)
def test_three_bands_stay_flat_around_a_catalog_system(catalog_three, key,
                                                       arrive_from):
    _three_band_clickthrough(catalog_three, key, arrive_from)


def test_three_a_catalog_binary_has_a_band_stack_per_star(catalog_three):
    catalog_three.evaluate("k => window.__SA3.switchTo(k)", CATALOG_KEY)
    names = [r["name"] for r in catalog_three.evaluate("() => window.__t3.report()")
             if r["solvent"]]
    assert any("Bin Sys B" in n for n in names), names
    assert any("Bin Sys B" not in n for n in names), names


# ── The static site (--build-site): the web app as files, under a path prefix ─

@pytest.fixture(scope="module")
def static_site_url(tmp_path_factory):
    """The static site, served as plain files from /hybrasil/ -- no API server."""
    import threading
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    from hybrasil.web.static_site import build_site
    from tests.test_static_site import small_library

    root = tmp_path_factory.mktemp("static")
    build_site(small_library(), root / "hybrasil", "solar")

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/hybrasil/"
    srv.shutdown()
    srv.server_close()


@pytest.fixture
def static_app(page, static_site_url):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_viewport_size({"width": 1400, "height": 850})
    page.goto(static_site_url + "?intro=0")
    page.wait_for_function("!!(window.__SA3 && window.__SA3.ready)", timeout=60_000)
    page.evaluate(_THREE_HELPERS)
    yield page
    assert not errors, f"page errors: {errors}"


def test_static_site_plays_the_intro_from_its_own_files(page, static_site_url):
    errors = _arrive(page, static_site_url)
    assert page.evaluate("() => window.SA3_INTRO_PLAY.image") == "intro/standard.webp"
    page.wait_for_function("window.__SA3.intro().state === 'done'", timeout=60_000)
    assert page.evaluate("() => window.__SA3.intro().body")
    assert not errors, errors


def test_static_site_opens_with_every_featured_system_and_the_sky(static_app):
    assert static_app.evaluate("() => window.__SA3.key") == "solar"
    featured = static_app.evaluate("() => window.__SA3.index().filter(e => e.featured).length")
    assert featured == len(BUILTIN_NAMES) - len(LISTED_BUILTINS) + len(FEATURED_VIEWS)
    _sky_ready(static_app)
    assert static_app.evaluate("() => window.__SA3.sky().have")


def test_static_site_loads_a_catalog_system_from_its_file(static_app):
    static_app.get_by_role("button", name="More Modeled Systems").click()
    box = static_app.get_by_label("Search all systems")
    box.type("testia", delay=20)
    box.press("Enter")
    static_app.wait_for_function("window.__SA3.key === 'catalog:Test A'", timeout=30_000)
    names = static_app.evaluate("() => window.__SA3.bodies().map(b => b.data.name)")
    assert any(n.startswith("Test A b") for n in names)
    for r in static_app.evaluate("() => window.__t3.report()"):
        assert r["isMesh"] and r["dev"] < 1e-6, r


@pytest.mark.parametrize("key", BUILTIN_NAMES)
def test_static_site_bands_stay_flat_after_a_switch(static_app, key):
    arrive_from = "alpha-centauri" if key == "solar" else "solar"
    for k in (arrive_from, key):          # fetch both scene files first
        assert static_app.evaluate("k => window.__SA3.openSystem(k)", k), k
    _three_band_clickthrough(static_app, key, arrive_from)


# ── Suggest Changes ─────────────────────────────────────────────────────────

def _suggest_dialog(page):
    page.get_by_role("button", name="Suggest Changes").first.click()
    dialog = page.get_by_role("dialog", name="Suggest Changes")
    dialog.wait_for(state="visible")
    return dialog


def test_suggest_changes_opens_on_the_current_system_and_keeps_keys_to_itself(app):
    opener = app.get_by_role("button", name="Suggest Changes").first
    dialog = _suggest_dialog(app)
    assert app.locator("#sa3-sg-system").input_value() == "Solar System"
    # Every system the map has is offered, Sgr A* and Nearby Stellar Motion included,
    # but the field is free text.
    offered = app.evaluate("() => [...document.querySelectorAll('#sa3-sg-systems option')].map(o => o.value)")
    assert "Nearby Stellar Motion" in offered and any("Sgr A*" in o for o in offered)
    before = app.evaluate("() => window.__SA3.camera.position.toArray()")
    app.locator("#sa3-sg-description").press_sequentially("wasd", delay=10)
    app.locator("#sa3-sg-description").press("ArrowUp")
    assert app.evaluate("() => window.__SA3.camera.position.toArray()") == before
    app.keyboard.press("Escape")
    dialog.wait_for(state="hidden")
    assert app.evaluate("() => document.activeElement.textContent").endswith("Suggest Changes")
    assert opener.is_visible()


def test_suggest_changes_checks_the_form_before_sending(app, tmp_path, monkeypatch):
    store = tmp_path / "s.jsonl"
    monkeypatch.setenv("HYBRASIL_SUGGESTIONS_FILE", str(store))
    _suggest_dialog(app)
    app.locator("#sa3-sg-description").fill("")
    app.get_by_role("button", name="Send suggestion").click()
    err = app.locator("#sa3-sg-error")
    assert "What should change is required" in err.inner_text()
    assert "Source(s) needs at least 1" in err.inner_text()
    assert not store.exists()


def test_suggest_changes_from_an_info_panel_records_a_new_system(app, tmp_path, monkeypatch):
    import json as _json
    store = tmp_path / "s.jsonl"
    monkeypatch.setenv("HYBRASIL_SUGGESTIONS_FILE", str(store))
    app.evaluate("() => window.SABandKit.showInfoPanel('Earth')")
    app.locator("#_sa_info_panel").get_by_role("button", name="Suggest Changes").click()
    dialog = app.get_by_role("dialog", name="Suggest Changes")
    dialog.wait_for(state="visible")
    assert app.locator("#sa3-sg-objects").input_value() == "Earth"
    # A system the map does not have: accepted as written.
    app.locator("#sa3-sg-system").fill("Kepler-452")
    app.locator("#sa3-sg-objects").fill("Kepler-452 b")
    app.locator("#sa3-sg-description").fill("Add this planet; its radius and period are published.")
    app.locator("#sa3-sg-sources").fill("Jenkins et al. 2015, AJ 150, 56\nhttps://doi.org/10.1088/0004-6256/150/2/56")
    app.locator("#sa3-sg-email").fill("someone@example.org")
    app.get_by_role("button", name="Send suggestion").click()
    dialog.wait_for(state="hidden")
    [rec] = [_json.loads(line) for line in store.read_text(encoding="utf-8").splitlines()]
    assert rec["system"] == "Kepler-452" and rec["system_id"] == ""
    assert rec["objects"] == ["Kepler-452 b"] and len(rec["sources"]) == 2
    assert rec["email"] == "someone@example.org" and rec["status"] == "new"


def test_suggest_changes_names_a_known_system_by_its_id(app, tmp_path, monkeypatch):
    import json as _json
    store = tmp_path / "s.jsonl"
    monkeypatch.setenv("HYBRASIL_SUGGESTIONS_FILE", str(store))
    _suggest_dialog(app)
    app.locator("#sa3-sg-system").fill("nearby stellar motion")
    app.locator("#sa3-sg-objects").fill("")
    app.locator("#sa3-sg-description").fill("Barnard's Star's arrow looks too short.")
    app.locator("#sa3-sg-sources").fill("Gaia DR3")
    app.get_by_role("button", name="Send suggestion").click()
    app.get_by_role("dialog", name="Suggest Changes").wait_for(state="hidden")
    [rec] = [_json.loads(line) for line in store.read_text(encoding="utf-8").splitlines()]
    assert rec["system_id"] == "nearby-star-motion"


def test_suggest_changes_on_the_static_site_posts_to_the_relative_endpoint(static_app):
    assert static_app.evaluate("() => window.SA3_SUGGEST_URL") == "api/suggestions"
    _suggest_dialog(static_app)
    static_app.locator("#sa3-sg-description").fill("A change worth checking against its source.")
    static_app.locator("#sa3-sg-sources").fill("A source")
    with static_app.expect_request(lambda r: r.method == "POST") as req:
        static_app.get_by_role("button", name="Send suggestion").click()
    assert req.value.url.endswith("/hybrasil/api/suggestions")
    # A plain file server has no function behind that path: the form says so
    # and keeps what was written.
    static_app.wait_for_function("document.querySelector('#sa3-sg-error').textContent.length > 0")
    assert static_app.locator("#sa3-sg-description").input_value().startswith("A change")


def test_a_file_page_offers_no_suggest_changes(three):
    assert three.evaluate("() => window.SA3_SUGGEST_URL") is None
    assert not three.get_by_role("button", name="Suggest Changes").is_visible()
    three.evaluate("() => window.SABandKit.showInfoPanel('Earth')")
    assert three.locator("#_sa_info_panel").get_by_role("button", name="Suggest Changes").count() == 0


# ── About ───────────────────────────────────────────────────────────────────

def _about(page):
    page.get_by_role("button", name="About").click()
    dialog = page.get_by_role("dialog", name="Hybrasil Star and Exoplanet Map")
    dialog.wait_for(state="visible")
    return dialog


def test_about_credits_the_author_and_cites_the_data_at_its_version(app):
    dialog = _about(app)
    text = dialog.inner_text()
    assert "Cade Summers" in text and "AGPL-3.0-or-later" in text and "CC BY-SA 4.0" in text
    assert dialog.get_by_role("link", name="0009-0007-0361-4779").get_attribute("href") == \
        "https://orcid.org/0009-0007-0361-4779"
    assert "Summers, C. (2026). Hybrasil Star and Exoplanet Map [Computer software]. https://hybrasil.app" in text
    title = app.evaluate("() => fetch('/api/systems').then(r => r.json()).then(d => d.catalog.title)")
    assert f"(Version {title}) [Data set]" in text
    assert "@software{summers2026hybrasil," in text
    assert "Scientific Visualization Studio" in text
    # No support links until about.json has the handles.
    assert "Ko-fi" not in text and "Patreon" not in text
    assert "Suggest Changes stores what you send" in text
    app.keyboard.press("Escape")
    dialog.wait_for(state="hidden")
    assert app.evaluate("() => document.activeElement.textContent").endswith("About")


def test_about_shows_a_doi_once_about_json_has_one(app):
    app.evaluate("() => { window.SA3_ABOUT.dois.software = '10.5281/zenodo.1234';"
                 " window.SA3_ABOUT.support.ko_fi = 'hybrasil'; }")
    text = _about(app).inner_text()
    assert "[Computer software]. https://doi.org/10.5281/zenodo.1234" in text
    assert "doi = {10.5281/zenodo.1234}" in text
    assert "Ko-fi" in text


def test_a_file_page_has_about_too_but_no_suggestion_privacy_line(three):
    text = _about(three).inner_text()
    assert "Cade Summers" in text and "[Data set]" in text and "(Version" not in text
    assert "Suggest Changes stores" not in text


# ── Brightest Stars in the Night Sky (docs/architecture/star-motion.md) ──────

BRIGHTEST = "brightest-star-motion"

_BRIGHT_STATE = """() => { const S = window.__SA3;
  return { bodies: S.bodies().map(b => b.obj.position.toArray()),
           lines: S.lines().map(l => [l.userData.name, l.visible, l.position.toArray(),
                                      Array.from(l.isLine2 ? l.geometry.attributes.instanceStart.data.array
                                                           : l.geometry.attributes.position.array)]),
           trails: S.trails().map(l => Array.from(l.geometry.attributes.position.array)) }; }"""


def _open_brightest(page):
    page.evaluate("k => window.__SA3.openSystem(k)", BRIGHTEST)
    page.wait_for_function("k => window.__SA3.key === k", arg=BRIGHTEST, timeout=60_000)


def test_app_brightest_stars_is_picked_from_stellar_motion_and_has_no_button(app):
    assert app.get_by_role("button", name="Brightest Stars in the Night Sky").count() == 0
    app.get_by_role("button", name="More Modeled Systems").click()
    _system_type(app, "Stellar Motion").click()
    app.get_by_role("option", name="Brightest Stars in the Night Sky").click()
    app.wait_for_function("k => window.__SA3.key === k", arg=BRIGHTEST, timeout=60_000)
    r = app.evaluate("""() => { const S = window.__t3.own;
        return { units: S.units(), n: S.bodies().length, title: document.title,
                 far: Math.max(...S.bodies().map(b => b.obj.position.length())),
                 shells: S.lines().filter(l => l.userData.compressOnly).map(l => l.visible) }; }""")
    assert r["units"] == "ly" and r["n"] == 101
    assert "out to 2,616 ly (Deneb)" in r["title"] and r["far"] == pytest.approx(2616, abs=1)
    assert r["shells"] == [False, False]
    assert "Brightest Stars in the Night Sky" in app.get_by_role("button", name="More Modeled Systems").inner_text()
    # No bands and no clouds: Galaxy Motion Type takes the Bands button's place, as in the nearby view.
    assert app.get_by_role("button", name="Galaxy Motion Type").is_visible()


def test_app_brightest_stars_switches_are_rows_of_even_more_features(app):
    _open_brightest(app)
    app.get_by_role("button", name="Even more features").click()
    size = app.locator("button[data-optional='size-luminosity']")
    ranks = app.locator("button[data-optional='rank-labels']")
    px = "n => { const S = window.__SA3; return S.markerSize(S.bodies().find(b => b.data.name === n)); }"
    drawn = ("n => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === n);"
             " return b.obj.material.size / S.markerPx(1); }")
    # Sirius looks brightest and is drawn largest; by luminosity Deneb dwarfs it.
    assert app.evaluate(px, "alf CMa") > app.evaluate(px, "alf Cyg")
    size.click()
    assert size.get_attribute("aria-checked") == "true"
    assert app.evaluate(px, "alf CMa") < app.evaluate(px, "alf Cyg")
    assert app.evaluate(drawn, "alf Cyg") == pytest.approx(app.evaluate(px, "alf Cyg"))
    size.click()
    assert app.evaluate(px, "alf CMa") == pytest.approx(13.0)

    tag = "n => window.__SA3.bodies().find(b => b.data.name === n).tag"
    shown = f"n => {{ const t = ({tag})(n); return t.visible ? t.element.textContent : null; }}"
    assert app.evaluate(shown, "alf CMa") is None
    for mode, label, sirius in (("apparent", "Apparent brightness", "#1"),
                                ("bolometric", "Luminosity (all light)", "#93"),
                                ("visual", "Luminosity (visible light)", "#94")):
        ranks.click()
        assert ranks.get_attribute("data-mode") == mode and label in ranks.inner_text()
        assert app.evaluate(shown, "alf CMa") == sirius
    # A class hidden from the legend takes its stars' labels with it, and brings them back.
    row = app.locator("label[data-kind=bgroup]", has_text="A-type").locator("input")
    row.uncheck()
    assert app.evaluate(shown, "alf CMa") is None
    row.check()
    assert app.evaluate(shown, "alf CMa") == "#94"
    app.get_by_role("button", name="Even more features").click()       # the legend click closed the menu
    ranks.click()
    assert ranks.get_attribute("data-mode") == "off" and app.evaluate(shown, "alf CMa") is None


def test_app_brightest_stars_compress_distances_and_back_is_exact(app):
    _open_brightest(app)
    app.evaluate("() => window.__SA3.setDriftRange('both')")       # so the trails are drawn too
    before = app.evaluate(_BRIGHT_STATE)
    assert before["trails"]
    app.get_by_role("button", name="Even more features").click()
    app.locator("button[data-optional='compress-distances']").click()
    r = app.evaluate("""() => { const S = window.__SA3, at = n => S.bodies().find(b => b.data.name === n);
        const half = 2616 * 1.1, f = r => half * Math.log10(1 + r / 10) / Math.log10(1 + half / 10);
        const deneb = at('alf Cyg'), sirius = at('alf CMa');
        return { on: S.compressed(),
                 deneb: deneb.obj.position.length(), denebWant: f(deneb.at.length()),
                 sirius: sirius.obj.position.length(), siriusWant: f(sirius.at.length()),
                 // the direction is the true one
                 turn: deneb.obj.position.clone().normalize().dot(deneb.at.clone().normalize()),
                 trueDeneb: deneb.at.length(),
                 shells: S.lines().filter(l => l.userData.compressOnly).map(l => l.visible) }; }""")
    assert r["on"] and r["shells"] == [True, True]
    assert r["deneb"] == pytest.approx(r["denebWant"]) and r["sirius"] == pytest.approx(r["siriusWant"])
    assert r["turn"] == pytest.approx(1.0) and r["trueDeneb"] == pytest.approx(2616, abs=1)
    # Sirius is 300 times nearer than Deneb and now drawn a tenth as far out, not a three-hundredth.
    assert r["sirius"] / r["deneb"] > 0.1
    # The tooltip still gives the true distance.
    xy = app.evaluate("""() => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === 'alf Cyg');
        const v = b.obj.position.clone().project(S.camera), r = S.renderer.domElement.getBoundingClientRect();
        return [(v.x + 1) / 2 * r.width + r.left, (1 - v.y) / 2 * r.height + r.top]; }""")
    app.keyboard.press("Escape")
    app.mouse.click(5, 400)                      # close the menu, which may cover the star
    app.mouse.move(*xy)
    picked = app.evaluate("xy => { const b = window.__SA3.pick(xy[0], xy[1]); return b && b.data.name; }", xy)
    if picked == "alf Cyg":
        assert "2616.00 ly from the Sun" in app.locator("body").inner_text()
    # Play moves a star along its arrow, compressed as the arrow is.
    app.evaluate("() => window.__SA3.setFrame(window.__SA3.nFrames() - 1)")
    off = app.evaluate("""() => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === 'alf CMa');
        const l = S.lines().find(l => l.userData.owner === 'alf CMa' && l.visible && l.userData.frame);
        // A fat line: [start, end] per segment.  The shaft is cut in eight, so its tip ends the eighth.
        const a = l.geometry.attributes.instanceStart.data.array, n = 7 * 6 + 3;
        const tip = new S.camera.position.constructor(a[n], a[n + 1], a[n + 2]).add(l.position);
        return tip.distanceTo(b.obj.position) / b.obj.position.length(); }""")
    assert off < 1e-3
    app.evaluate("k => window.__SA3.setOptional(k, false)", "compress-distances")
    app.evaluate("() => { const S = window.__SA3; S.setFrame((S.nFrames() - 1) / 2); }")     # today
    assert app.evaluate(_BRIGHT_STATE) == before


def test_app_brightest_stars_compression_survives_a_switch_away_and_back(app):
    _open_brightest(app)
    app.evaluate("k => window.__SA3.setOptional(k, true)", "compress-distances")
    far = app.evaluate("() => Math.max(...window.__SA3.bodies().map(b => b.obj.position.length()))")
    app.evaluate("() => window.__SA3.openSystem('alpha-centauri')")
    app.wait_for_function("() => window.__SA3.key === 'alpha-centauri'")
    assert not app.evaluate("() => window.__SA3.compressed()")
    app.evaluate("() => window.__SA3.setBands(true)")
    report = app.evaluate("() => window.__SA3.bands().filter(m => m.visible).map(m => window.__t3.planarity(m))")
    assert len(report) > 20 and max(report) < 1e-5, "Alpha Centauri's bands are flat discs after the view"
    _open_brightest(app)
    again = app.evaluate("""() => { const S = window.__SA3;
        return { on: S.compressed(), far: Math.max(...S.bodies().map(b => b.obj.position.length())),
                 shells: S.lines().filter(l => l.userData.compressOnly).map(l => l.visible) }; }""")
    assert again["on"] and again["far"] == pytest.approx(far) and again["shells"] == [True, True]
    app.evaluate("k => window.__SA3.setOptional(k, false)", "compress-distances")


def test_app_a_star_in_both_motion_views_has_the_right_panel_in_each(page, snapshot_app_url):
    for p in _load_three(page, snapshot_app_url + "?intro=0"):
        panel = p.locator("#_sa_info_panel")

        def show(name):
            p.evaluate("n => window.__SA3.search(n)", name)
            panel.wait_for(state="visible")
            return panel.inner_text()

        # Aldebaran is a Systems-tab star (it has a planet) and one of the hundred: 'alf Tau' in both.
        _open_view(p)
        nearby = show("alf Tau")
        assert "Planets" in nearby and "Apparent brightness rank" not in nearby
        _open_brightest(p)
        bright = show("Aldebaran")
        assert "alf Tau" in bright and "Apparent brightness rank" in bright and "Planets" not in bright
        assert "Also on tabs" in bright
        # Its "Go to system" opens the catalog system, whose star is 'alf Tau' too.
        p.get_by_role("button", name="Go to system").click()
        p.wait_for_function("() => window.__SA3.key === 'catalog:alf Tau'", timeout=30_000)
        p.evaluate("() => window.__SA3.setBands(true)")
        flat = p.evaluate("() => window.__SA3.bands().filter(m => m.visible).map(m => window.__t3.planarity(m))")
        assert flat and max(flat) < 1e-5
        # Back in each view the panel is that view's own, whichever was opened last.
        _open_brightest(p)
        assert "Apparent brightness rank" in show("alf Tau")
        _open_view(p)
        back = show("alf Tau")
        assert "Planets" in back and "Apparent brightness rank" not in back
        # A star with no system on any tab offers no "Go to system".
        _open_brightest(p)
        show("Sirius")
        assert p.get_by_role("button", name="Go to system").count() == 0


def test_app_a_long_panel_scrolls_inside_the_window(app):
    _open_brightest(app)
    app.set_viewport_size({"width": 1400, "height": 500})
    app.evaluate("() => window.__SA3.search('Sirius')")
    panel = app.locator("#_sa_info_panel")
    panel.wait_for(state="visible")
    box = panel.bounding_box()
    assert box["y"] >= 0 and box["y"] + box["height"] <= 500
    assert app.evaluate("() => { const e = document.getElementById('_sa_info_panel');"
                        " return e.scrollHeight > e.clientHeight; }")


# ── Nearest Galaxies, under the Other System Type ──────────────────────────────

GALAXIES = "nearest-galaxies"
M31 = "Andromeda Galaxy (M31)"

# A galaxy's marker, and its outline's centre vertex and widest reach from it, as drawn.
_GALAXY = """n => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === n);
  const m = S.bands().find(m => m.userData.owner === n), a = m.geometry.attributes.position.array;
  const c = [a[0] + m.position.x, a[1] + m.position.y, a[2] + m.position.z];
  let reach = 0;
  for (let i = 0; i < a.length; i += 3) reach = Math.max(reach, Math.hypot(a[i] - a[0], a[i + 1] - a[1], a[i + 2] - a[2]));
  return { at: b.at.toArray(), drawn: b.obj.position.toArray(), centre: c, reach, shown: b.obj.visible,
           outline: m.visible, colour: '#' + m.material.color.getHexString(), n: a.length }; }"""


def _open_galaxies(page):
    page.evaluate("k => window.__SA3.openSystem(k)", GALAXIES)
    page.wait_for_function("k => window.__SA3.key === k", arg=GALAXIES, timeout=60_000)


def _legend_groups(page):
    return [t.strip().rsplit(" (", 1)[0] for t in page.locator("label[data-kind=bgroup]").all_inner_texts()]


def test_app_nearest_galaxies_is_picked_from_the_other_system_type(app):
    from hybrasil.viz import galaxies as gx
    assert app.get_by_role("button", name="Nearest Galaxies").count() == 0
    app.get_by_role("button", name="More Modeled Systems").click()
    _system_type(app, "Other").click()
    # Other lists every view with no System Type of its own, by name.
    # Proxima Centauri first: the one entry with planets.
    assert app.evaluate(_OPTION_IDS) == ["proxima-centauri", "nearest-black-holes", "nearest-bursts",
                                         "nearest-galaxies", "nearest-pulsars"]
    app.get_by_role("option", name="Nearest Galaxies").click()
    app.wait_for_function("k => window.__SA3.key === k", arg=GALAXIES, timeout=60_000)
    r = app.evaluate("""() => { const S = window.__t3.own;
        return { units: S.units(), n: S.bodies().length, title: document.title, sky: S.sky().have,
                 frame: S.motionFrame(), frames: S.nFrames(),
                 hollow: S.bodies().filter(b => !b.data.fill && !b.data.optional).map(b => b.data.name),
                 overlay: S.bodies().filter(b => b.data.optional === 'bursts' && b.obj.visible).length,
                 outlines: S.bands().filter(m => m.userData.owner && m.visible).length,
                 shells: S.lines().filter(l => l.userData.compressOnly).map(l => l.visible),
                 planes: S.lines().filter(l => l.userData.optional).map(l => l.visible) }; }""")
    # 106 galaxies, the Sun, and five bursts that stay hidden until their switch is on.
    assert r["units"] == "kly" and r["n"] == 112 and r["overlay"] == 0 and r["outlines"] == 106
    assert "106 galaxies out to 2,532 kly" in r["title"]
    assert {"Draco II", "Balbinot 1", "Eridanus III"} <= set(r["hollow"]) and len(r["hollow"]) == 15
    assert r["shells"] == [False, False] and len(r["planes"]) == 12 and not any(r["planes"])
    # No bands.  Play opens on today.  The Milky Way is not seen from outside it: its sky is for looks.
    _the_sky_is_behind_it_for_looks(app)
    assert r["frame"] == "mw" and app.get_by_role("button", name="Velocity Frame").is_visible()
    assert not app.get_by_role("button", name="Bands").is_visible()
    assert r["frames"] == 201 and app.get_by_role("button", name="▶ Play").is_visible()
    assert app.get_by_text("Now", exact=True).first.is_visible()
    assert _legend_groups(app) == [t for t, _ in gx.PARENT_GROUPS.values()]
    assert [t.strip() for t in app.locator("label[data-kind=band]").all_inner_texts()] == [
        "Galaxy outlines (true size) (106)"]
    assert "Nearest Galaxies" in app.get_by_role("button", name="More Modeled Systems").inner_text()
    # A star system opened afterwards has its sky and its Bands button back.
    app.get_by_role("button", name="Solar System", exact=True).click()
    app.wait_for_function("() => window.__SA3.key === 'solar'", timeout=30_000)
    assert app.get_by_role("button", name="Sky:").is_visible() and app.get_by_role("button", name="Bands").is_visible()


def test_app_nearest_galaxies_hover_reads_in_kly_and_a_double_click_frames_the_outline(app):
    _open_galaxies(app)
    xy = app.evaluate("""n => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === n);
        const v = b.obj.position.clone().project(S.camera), r = S.renderer.domElement.getBoundingClientRect();
        return [(v.x + 1) / 2 * r.width + r.left, (1 - v.y) / 2 * r.height + r.top]; }""", "Leo T")
    app.mouse.move(*xy)
    app.wait_for_timeout(200)
    assert "1,347 kly from the Sun" in app.locator("body").inner_text()
    app.evaluate("n => window.__SA3.search(n)", "M31")              # found by another of its names
    app.wait_for_function("() => !window.__SA3.flying()", timeout=20_000)
    panel = app.locator("#_sa_info_panel").inner_text()
    assert "spiral (SA)" in panel and "blueshifted" in panel and "a disc tilted 74°" in panel
    g = app.evaluate(_GALAXY, M31)
    span = app.evaluate("() => window.__SA3.camera.position.distanceTo(window.__SA3.controls.target)")
    assert g["reach"] == pytest.approx(68.5, rel=1e-3) and g["reach"] < span < 10 * g["reach"]
    assert app.get_by_role("button", name="Go to system").count() == 0


def test_app_nearest_galaxies_arrows_follow_the_velocity_frame(app):
    _open_galaxies(app)
    app.evaluate("() => window.__SA3.setMotionFrame('mw')")
    shown = """() => { const S = window.__SA3, out = {};
        for (const l of S.lines()) if (l.userData.frame && l.visible) out[l.userData.frame] = (out[l.userData.frame] || 0) + 1;
        return out; }"""
    assert app.evaluate(shown) == {"mw": 93}
    app.get_by_role("button", name="Velocity Frame").click()
    assert app.evaluate("() => window.__SA3.motionFrame()") == "sun"
    assert app.evaluate(shown) == {"sun": 94}                       # the Milky Way moves against the Sun
    # A legend group switched off takes its galaxies' arrows and outlines with it.
    app.locator("label[data-kind=bgroup]", has_text="Andromeda").locator("input").uncheck()
    assert app.evaluate(shown)["sun"] < 94
    g = app.evaluate(_GALAXY, M31)
    assert not g["shown"] and not g["outline"]
    app.locator("label[data-kind=bgroup]", has_text="Andromeda").locator("input").check()
    assert app.evaluate(_GALAXY, M31)["outline"] and app.evaluate(shown) == {"sun": 94}
    # The outlines' own row hides every outline and no galaxy.
    app.locator("label[data-kind=band] input").uncheck()
    g = app.evaluate(_GALAXY, M31)
    assert g["shown"] and not g["outline"]
    app.locator("label[data-kind=band] input").check()
    app.evaluate("() => window.__SA3.setMotionFrame('mw')")


def test_app_nearest_galaxies_compress_distances_moves_outlines_with_their_galaxies_and_back(app):
    _open_galaxies(app)
    before = {n: app.evaluate(_GALAXY, n) for n in (M31, "Segue 1", "Milky Way")}
    for g in before.values():
        assert g["drawn"] == pytest.approx(g["at"]) and g["centre"] == pytest.approx(g["at"], abs=1e-3)
    app.get_by_role("button", name="Even more features").click()
    switch = app.locator("button[data-optional='compress-distances']")
    switch.click()
    assert switch.get_attribute("aria-checked") == "true"
    assert app.evaluate("() => window.__SA3.lines().filter(l => l.userData.compressOnly).map(l => l.visible)") == [True, True]
    half = 2600.0
    want = lambda r: half * math.log10(1 + r / 50) / math.log10(1 + half / 50)
    for name, was in before.items():
        g = app.evaluate(_GALAXY, name)
        true_r, drawn_r = math.hypot(*g["at"]), math.hypot(*g["drawn"])
        assert g["at"] == pytest.approx(was["at"])                           # where it is has not changed
        assert drawn_r == pytest.approx(want(true_r), rel=1e-4)
        assert g["centre"] == pytest.approx(g["drawn"], abs=1e-2) and g["n"] == was["n"]
    # The near satellite is drawn farther out and its outline far larger; Andromeda's hardly changes.
    assert app.evaluate(_GALAXY, "Segue 1")["reach"] > 5 * before["Segue 1"]["reach"]
    assert app.evaluate(_GALAXY, M31)["reach"] == pytest.approx(before[M31]["reach"], rel=0.15)
    switch.click()
    for name, was in before.items():
        g = app.evaluate(_GALAXY, name)
        assert g["drawn"] == pytest.approx(was["drawn"]) and g["reach"] == pytest.approx(was["reach"], rel=1e-5)
        assert g["centre"] == pytest.approx(was["centre"], abs=1e-3)


# A galaxy's place, its distance from the nearest point of its own orbit line as drawn, and how
# many of its velocity arrows show.
_ON_ORBIT = """n => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === n);
  const line = S.lines().find(l => l.userData.owner === n && l.userData.group === 'orbit');
  const a = line.geometry.attributes.instanceStart
    ? line.geometry.attributes.instanceStart.data.array : line.geometry.attributes.position.array;
  const stride = line.geometry.attributes.instanceStart ? 6 : 3, p = b.obj.position;
  let best = Infinity;
  const seg = (ax, ay, az, bx, by, bz) => {
    const dx = bx - ax, dy = by - ay, dz = bz - az, len = dx * dx + dy * dy + dz * dz;
    const px = p.x - line.position.x - ax, py = p.y - line.position.y - ay, pz = p.z - line.position.z - az;
    const t = len ? Math.max(0, Math.min(1, (px * dx + py * dy + pz * dz) / len)) : 0;
    best = Math.min(best, Math.hypot(px - dx * t, py - dy * t, pz - dz * t)); };
  if (stride === 6) for (let i = 0; i + 5 < a.length; i += 6) seg(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5]);
  else for (let i = 0; i + 5 < a.length; i += 3) seg(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5]);
  return { off: best, at: b.at.toArray(), path: b.data.path, lineShown: line.visible,
           arrows: S.lines().filter(l => l.userData.owner === n && l.userData.frame && l.visible).length }; }"""


def test_app_nearest_galaxies_play_carries_each_galaxy_and_its_outline_along_its_orbit(app):
    _open_galaxies(app)
    S = "window.__SA3"
    still = app.evaluate(_GALAXY, "Cetus II")                           # no velocity, and its parent is at rest
    assert app.evaluate(f"() => {S}.bodies().find(b => b.data.name === 'Cetus II').data.path") is None
    # Andromeda II has a radial velocity only: no orbit, so no orbit line, and it is carried with Andromeda.
    rider, host = app.evaluate(_GALAXY, "Andromeda II"), app.evaluate(_GALAXY, M31)
    beside = [a - b for a, b in zip(rider["at"], host["at"])]
    assert app.evaluate(f"() => {S}.lines().filter(l => l.userData.owner === 'Andromeda II' "
                        "&& l.userData.group === 'orbit').length") == 0
    names = (M31, "Large Magellanic Cloud", "Segue 1", "Milky Way")
    # Today: every galaxy where the tab puts it, on its orbit line, with its arrow.
    for name in names:
        g, o = app.evaluate(_GALAXY, name), app.evaluate(_ON_ORBIT, name)
        assert o["at"] == pytest.approx(o["path"][600:603], abs=1e-6) and o["off"] < 1e-3 and o["lineShown"]
        assert g["centre"] == pytest.approx(g["at"], abs=1e-3)
    assert app.evaluate(_ON_ORBIT, M31)["arrows"] == 1
    # The end of the run: 500 million years on, at the path's last sample, the outline with it.
    app.evaluate(f"() => {S}.setFrame(200)")
    assert "+500 Myr" in app.locator("body").inner_text()
    for name in names:
        g, o = app.evaluate(_GALAXY, name), app.evaluate(_ON_ORBIT, name)
        assert o["at"] == pytest.approx(o["path"][-3:], abs=1e-6) and o["off"] < 1e-3, name
        assert g["centre"] == pytest.approx(g["at"], abs=1e-2) and g["outline"], name
        assert o["arrows"] == 0, name                # an arrow is today's velocity: not drawn away from today
    assert app.evaluate(_GALAXY, "Cetus II")["at"] == pytest.approx(still["at"])
    moved, host_then = app.evaluate(_GALAXY, "Andromeda II"), app.evaluate(_GALAXY, M31)
    assert math.dist(moved["at"], rider["at"]) > 80                     # kly: it has gone with its parent
    assert [a - b for a, b in zip(moved["at"], host_then["at"])] == pytest.approx(beside, abs=2e-3)
    assert moved["centre"] == pytest.approx(moved["at"], abs=1e-2) and moved["outline"]
    # Between two samples it is on the straight line between them, so still on the drawn orbit.
    app.evaluate(f"() => {S}.setFrame(77.4)")
    o = app.evaluate(_ON_ORBIT, "Segue 1")
    a, b = o["path"][3 * 277:3 * 278], o["path"][3 * 278:3 * 279]
    assert o["at"] == pytest.approx([x + (y - x) * 0.4 for x, y in zip(a, b)], abs=1e-6) and o["off"] < 1e-3
    # The past, and both: the same paths, read from their other end.
    app.evaluate(f"() => {S}.setDriftRange('past')")
    assert app.evaluate(f"() => {S}.nFrames()") == 201
    app.evaluate(f"() => {S}.setFrame(0)")
    assert "\u2212500 Myr" in app.locator("body").inner_text()
    o = app.evaluate(_ON_ORBIT, M31)
    assert o["at"] == pytest.approx(o["path"][:3], abs=1e-6)
    app.evaluate(f"() => {S}.setDriftRange('both')")
    assert app.evaluate(f"() => {S}.nFrames()") == 401
    app.evaluate(f"() => {S}.setFrame(200)")
    assert app.evaluate(_ON_ORBIT, M31)["arrows"] == 1 and app.get_by_text("Now", exact=True).first.is_visible()
    # Play runs the frames on; Pause stops them.
    app.get_by_role("button", name="▶ Play").click()
    app.wait_for_function(f"() => {S}.anim().frame > 205", timeout=5_000)
    app.get_by_role("button", name="❚❚ Pause").click()
    app.evaluate(f"() => {{ {S}.setDriftRange('future'); {S}.setFrame(0); }}")
    for name in names:
        g = app.evaluate(_GALAXY, name)
        assert g["drawn"] == pytest.approx(g["at"]) and g["centre"] == pytest.approx(g["at"], abs=1e-3)


def test_app_nearest_galaxies_play_under_compressed_distances_and_back(app):
    _open_galaxies(app)
    S = "window.__SA3"
    names = (M31, "Large Magellanic Cloud", "Segue 1")
    before = {n: app.evaluate(_GALAXY, n) for n in names}
    app.evaluate(f"() => {S}.setOptional('compress-distances', true)")
    app.evaluate(f"() => {S}.setFrame(200)")
    half = 2600.0
    want = lambda r: half * math.log10(1 + r / 50) / math.log10(1 + half / 50)
    for name in names:
        g, o = app.evaluate(_GALAXY, name), app.evaluate(_ON_ORBIT, name)
        assert g["at"] == pytest.approx(o["path"][-3:], abs=1e-6), name
        assert math.hypot(*g["drawn"]) == pytest.approx(want(math.hypot(*g["at"])), rel=1e-4), name
        # The marker is on its bent orbit line, and its outline is redrawn about where it now is.
        assert o["off"] < 0.05 and g["centre"] == pytest.approx(g["drawn"], abs=1e-2), name
    # Switched off mid-run, everything is true again where Play has carried it; back at today, exact.
    app.evaluate(f"() => {S}.setOptional('compress-distances', false)")
    for name in names:
        g = app.evaluate(_GALAXY, name)
        assert g["drawn"] == pytest.approx(g["at"]) and g["centre"] == pytest.approx(g["at"], abs=1e-2), name
        assert g["reach"] == pytest.approx(before[name]["reach"], rel=1e-5), name
    app.evaluate(f"() => {S}.setFrame(0)")
    for name in names:
        g = app.evaluate(_GALAXY, name)
        assert g["drawn"] == pytest.approx(before[name]["drawn"]) and g["centre"] == pytest.approx(before[name]["centre"], abs=1e-3)


def test_app_nearest_galaxies_can_be_grouped_by_type_and_shows_its_satellite_planes(app):
    from hybrasil.viz import galaxies as gx
    _open_galaxies(app)
    fill = ("n => Array.from(window.__SA3.bodies().find(b => b.data.name === n).obj.material.map.image"
            ".getContext('2d').getImageData(32, 32, 1, 1).data).join(',')")
    assert app.evaluate(_GALAXY, "Segue 1")["colour"] == gx.PARENT_GROUPS["mw"][1].lower()
    assert app.evaluate(fill, "Draco II").endswith(",0")                      # a ring: nothing at its centre
    assert not app.evaluate(fill, "Segue 1").endswith(",0")
    app.get_by_role("button", name="Even more features").click()
    by_type = app.locator("button[data-optional='group-by-type']")
    by_type.click()
    assert set(_legend_groups(app)) == {t for k, (t, _, _) in gx.TYPE_GROUPS.items() if k != "other"}
    assert app.get_by_text("Galaxies by type", exact=True).is_visible()
    assert app.evaluate(_GALAXY, "Segue 1")["colour"] == gx.TYPE_GROUPS["ultrafaint"][1].lower()
    assert app.evaluate(fill, "Draco II").endswith(",0")                      # still a ring
    app.locator("label[data-kind=bgroup]", has_text="Ultra-faint").locator("input").uncheck()
    assert not app.evaluate(_GALAXY, "Segue 1")["shown"] and app.evaluate(_GALAXY, M31)["shown"]
    # Back by parent, every galaxy is shown again and coloured by its parent.
    app.get_by_role("button", name="Even more features").click()
    by_type.click()
    g = app.evaluate(_GALAXY, "Segue 1")
    assert g["shown"] and g["outline"] and g["colour"] == gx.PARENT_GROUPS["mw"][1].lower()
    assert _legend_groups(app) == [t for t, _ in gx.PARENT_GROUPS.values()]

    planes = "k => window.__SA3.lines().filter(l => l.userData.optional === k).map(l => l.visible)"
    for key, label in ((gx.VPOS_SET, "Milky Way satellite plane (VPOS)"), (gx.GPOA_SET, "M31 satellite plane")):
        assert app.evaluate(planes, key) == [False] * 6
        app.evaluate("k => window.__SA3.setOptional(k, true)", key)
        assert app.evaluate(planes, key) == [True] * 6
        assert label in [t.strip() for t in app.locator("label[data-kind=lgroup]").all_inner_texts()]
        app.evaluate("k => window.__SA3.setOptional(k, false)", key)
        assert app.evaluate(planes, key) == [False] * 6


def test_app_a_star_system_after_the_galaxies_still_draws_flat_bands(app):
    _open_galaxies(app)
    app.evaluate("() => window.__SA3.setOptional('compress-distances', true)")
    app.evaluate("() => window.__SA3.setOptional('group-by-type', true)")
    app.get_by_role("button", name="Alpha Centauri", exact=True).click()
    app.wait_for_function("() => window.__SA3.key === 'alpha-centauri'", timeout=30_000)
    app.evaluate("() => window.__SA3.setBands(true)")
    r = app.evaluate("""() => { const S = window.__SA3; const on = S.bands().filter(m => m.visible);
        return { flat: on.map(m => window.__t3.planarity(m)), owned: S.bands().filter(m => m.userData.owner).length,
                 units: S.units(), n: on.length }; }""")
    assert r["units"] == "AU" and r["owned"] == 0 and r["n"] >= 8 and max(r["flat"]) < 1e-5
    app.evaluate("() => { window.__SA3.setOptional('compress-distances', false);"
                 " window.__SA3.setOptional('group-by-type', false); }")


# ── Nearest Bursts, under the Other System Type, and the Galaxies view's overlay ──

BURSTS = "nearest-bursts"

# The colour at a marker's centre and at the corner of its texture: a disc and a diamond leave
# the corner empty where a square does not, and a ring leaves the centre empty.
_MARKER = """n => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === n);
  const g = b.obj.material.map.image.getContext('2d');
  const a = (x, y) => g.getImageData(x, y, 1, 1).data[3];
  return { shape: b.data.shape || 'disc', centre: a(32, 32), corner: a(8, 8), edge: a(32, 6),
           shown: b.obj.visible, at: b.at.toArray(), drawn: b.obj.position.toArray() }; }"""


def _open_bursts(page):
    page.evaluate("k => window.__SA3.openSystem(k)", BURSTS)
    page.wait_for_function("k => window.__SA3.key === k", arg=BURSTS, timeout=60_000)


def test_app_nearest_bursts_is_picked_from_the_other_system_type(app):
    from hybrasil.viz import bursts as bx
    app.get_by_role("button", name="More Modeled Systems").click()
    _system_type(app, "Other").click()
    assert app.get_by_role("option").count() == 5       # the four views and Proxima Centauri
    assert "5 systems" in app.locator("body").inner_text()
    app.get_by_role("option", name="Nearest Bursts").click()
    app.wait_for_function("k => window.__SA3.key === k", arg=BURSTS, timeout=60_000)
    r = app.evaluate("""() => { const S = window.__t3.own;
        return { units: S.units(), n: S.bodies().length, sky: S.sky().have, frames: S.nFrames(),
                 hollow: S.bodies().filter(b => !b.data.fill).length,
                 sight: S.lines().filter(l => l.userData.optional === 'sun-lines').map(l => l.visible),
                 shells: S.lines().filter(l => l.userData.compressOnly).map(l => l.visible) }; }""")
    assert r["units"] == "Mly" and r["n"] == 210 and r["hollow"] == 30
    assert len(r["sight"]) == 209 and not any(r["sight"]) and r["shells"] == [False] * len(bx.SHELLS_MLY)
    # No sky from outside the galaxy, and no solvent bands on a map of bursts.  Play opens on today,
    # the last frame of the whole story, with nothing in flight.
    _the_sky_is_behind_it_for_looks(app)
    assert not app.get_by_role("button", name="Bands").is_visible()
    assert r["frames"] == 601 and app.get_by_role("button", name="▶ Play").is_visible()
    assert app.evaluate("() => window.__SA3.anim().frame") == 600
    assert "Today: all 209 have arrived" in app.locator("body").inner_text()
    assert _legend_groups(app) == [t for t, _ in bx.CLASS_GROUPS.values()]
    # A disc, a diamond and a square; a ring where the distance is in doubt.
    frb, grb, flare, ring = (app.evaluate(_MARKER, n) for n in (
        "FRB 20121102A", "GRB 251129A", "27 December 2004 giant flare", "GRB 261010A"))
    assert (frb["shape"], grb["shape"], flare["shape"]) == ("disc", "diamond", "square")
    assert frb["centre"] and grb["centre"] and flare["centre"] and not ring["centre"]
    assert flare["corner"] and not frb["corner"] and not grb["corner"] and grb["edge"]
    app.get_by_role("button", name="Solar System", exact=True).click()
    app.wait_for_function("() => window.__SA3.key === 'solar'", timeout=30_000)
    assert app.get_by_role("button", name="Bands").is_visible()


def test_app_nearest_bursts_hover_panel_and_switches(app):
    _open_bursts(app)
    app.evaluate("n => window.__SA3.search(n)", "GRB 980425")
    app.wait_for_function("() => !window.__SA3.flying()", timeout=20_000)
    panel = app.locator("#_sa_info_panel").inner_text()
    assert "gamma-ray burst" in panel and "SN 1998bw" in panel and "119 Mly" in panel
    xy = app.evaluate("""n => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === n);
        const v = b.obj.position.clone().project(S.camera), r = S.renderer.domElement.getBoundingClientRect();
        return [(v.x + 1) / 2 * r.width + r.left, (1 - v.y) / 2 * r.height + r.top]; }""", "GRB 980425")
    app.mouse.move(*xy)
    app.wait_for_timeout(200)
    assert "119 Mly from the Sun" in app.locator("body").inner_text()
    # Lines from the Sun follow their bursts: a class switched off takes its lines with it.
    sight = "() => window.__SA3.lines().filter(l => l.userData.optional === 'sun-lines' && l.visible).length"
    app.evaluate("() => window.__SA3.setOptional('sun-lines', true)")
    assert app.evaluate(sight) == 209
    app.locator("label[data-kind=bgroup]", has_text="GRBs: short").locator("input").uncheck()
    assert app.evaluate(sight) == 209 - 36
    app.locator("label[data-kind=bgroup]", has_text="GRBs: short").locator("input").check()
    app.evaluate("() => window.__SA3.setOptional('sun-lines', false)")
    # Compressed, the Milky Way's magnetar is drawn well clear of the Sun, in the same direction.
    was = app.evaluate(_MARKER, "FRB 200428")
    app.evaluate("() => window.__SA3.setOptional('compress-distances', true)")
    now = app.evaluate(_MARKER, "FRB 200428")
    assert now["at"] == pytest.approx(was["at"])
    assert math.hypot(*now["drawn"]) > 20 * math.hypot(*was["drawn"])
    unit = lambda v: [x / math.hypot(*v) for x in v]
    assert unit(now["drawn"]) == pytest.approx(unit(was["drawn"]), abs=1e-4)
    app.evaluate("() => window.__SA3.setOptional('compress-distances', false)")
    assert app.evaluate(_MARKER, "FRB 200428")["drawn"] == pytest.approx(was["drawn"])


def test_app_nearest_bursts_arrows_jets_hosts_and_sizes_each_wait_for_their_switch(app):
    _open_bursts(app)
    count = """k => { const S = window.__SA3;
        const of = (xs) => xs.filter(o => o.userData.optional === k);
        return { lines: of(S.lines()).filter(l => l.visible).length, meshes: of(S.bands()).filter(m => m.visible).length,
                 rows: [...document.querySelectorAll('label[data-kind=band]')].length }; }"""
    want = {"expansion": (198, 0), "jets": (0, 100), "hosts": (0, 207)}
    for key, (lines, meshes) in want.items():
        assert app.evaluate(count, key) == {"lines": 0, "meshes": 0, "rows": 0}, key
        assert app.locator(f"button[data-optional='{key}']").count() == 1
        app.evaluate("k => window.__SA3.setOptional(k, true)", key)
        # Behind its switch alone: no legend row of its own.
        assert app.evaluate(count, key) == {"lines": lines, "meshes": meshes, "rows": 0}, key
    # A class switched off takes its jets and hosts with it.
    app.locator("label[data-kind=bgroup]", has_text="GRBs: short").locator("input").uncheck()
    assert app.evaluate(count, "jets")["meshes"] == 100 - 36
    assert app.evaluate(count, "hosts")["meshes"] == 207 - 36
    app.locator("label[data-kind=bgroup]", has_text="GRBs: short").locator("input").check()
    # Compressed, a jet still starts at its burst's marker.
    app.evaluate("() => window.__SA3.setOptional('compress-distances', true)")
    off = app.evaluate("""n => { const S = window.__SA3, b = S.bodies().find(b => b.data.name === n);
        const m = S.bands().find(m => m.userData.owner === n && m.userData.optional === 'jets');
        const p = m.geometry.getAttribute('position');
        const apex = new THREE_V(p.getX(0), p.getY(0), p.getZ(0)).add(m.position);
        return apex.distanceTo(b.obj.position) / b.obj.position.length(); }"""
                       .replace("new THREE_V(", "S.camera.position.clone().set("), "GRB 980425")
    assert off < 1e-4
    for key in (*want, "compress-distances"):
        app.evaluate("k => window.__SA3.setOptional(k, false)", key)
        assert app.evaluate(count, key)["meshes"] == 0
    # Andromeda's distance: one sphere, inside the nearest shell but one once compressed.
    assert app.evaluate(count, "andromeda-distance")["lines"] == 0
    app.evaluate("() => window.__SA3.setOptional('andromeda-distance', true)")
    assert app.evaluate(count, "andromeda-distance")["lines"] == 1
    # Its label is drawn by the next frame, not by the switch itself.
    app.wait_for_function("t => document.body.innerText.includes(t)",
                          arg="Andromeda Galaxy: 2.532 Mly", timeout=10_000)
    app.evaluate("() => window.__SA3.setOptional('andromeda-distance', false)")
    assert app.evaluate(count, "andromeda-distance")["lines"] == 0
    # Size by brightness: the brightest burst recorded grows, and goes back.
    size = "n => window.__SA3.bodies().find(b => b.data.name === n).obj.material.size"
    was = app.evaluate(size, "GRB 221009A")
    app.evaluate("() => window.__SA3.setOptional('size-by-brightness', true)")
    assert app.evaluate(size, "GRB 221009A") > 2 * was
    app.evaluate("() => window.__SA3.setOptional('size-by-brightness', false)")
    assert app.evaluate(size, "GRB 221009A") == was


def test_app_nearest_galaxies_shows_the_bursts_inside_it_at_a_switch(app):
    _open_galaxies(app)
    near = ["FRB 200428", "27 December 2004 giant flare", "27 August 1998 giant flare", "5 March 1979 event",
            "GRB 070201"]
    assert not any(app.evaluate(_MARKER, n)["shown"] for n in near)
    app.get_by_role("button", name="Even more features").click()
    switch = app.locator("button[data-optional='bursts']")
    switch.click()
    assert switch.get_attribute("aria-checked") == "true"
    marks = {n: app.evaluate(_MARKER, n) for n in near}
    assert all(m["shown"] for m in marks.values())
    assert marks["FRB 200428"]["shape"] == "disc" and marks["5 March 1979 event"]["shape"] == "square"
    assert not marks["GRB 070201"]["centre"]                            # a candidate: a ring
    assert math.hypot(*marks["FRB 200428"]["at"]) == pytest.approx(30.0, rel=1e-3)      # kly
    assert {"FRB sources: repeaters", "Magnetar giant flares"} <= set(_legend_groups(app))
    app.evaluate("n => window.__SA3.search(n)", "5 March 1979 event")
    app.wait_for_function("() => !window.__SA3.flying()", timeout=20_000)
    panel = app.locator("#_sa_info_panel").inner_text()
    assert "magnetar giant flare" in panel and "SGR 0526-66" in panel and "kly" in panel
    app.evaluate("() => window.__SA3.setOptional('bursts', false)")
    assert not any(app.evaluate(_MARKER, n)["shown"] for n in near)


_PULSES = """() => { const S = window.__SA3, p = S.pulses(), L = S.lines();
  const r = []; for (let i = 0; i < p.at.length; i += 3) r.push(Math.hypot(p.at[i], p.at[i + 1], p.at[i + 2]));
  return { act: p.act, years: p.years, flying: p.flying, drawn: p.drawn, shell: p.shell, r,
           sight: L.filter(l => l.userData.optional === 'sun-lines' && l.visible).map(l => l.userData.owner),
           near: L.filter(l => l.userData.flight === 1 && l.visible).map(l => l.userData.owner),
           rings: L.filter(l => l.userData.act === 1).map(l => l.visible),
           eye: S.camera.position.length(), frame: S.anim().frame, playing: S.anim().playing,
           text: document.body.innerText }; }"""


def test_app_nearest_bursts_play_sends_each_bursts_light_to_the_sun_and_lands_it_on_its_date(app):
    import datetime
    from hybrasil.data.bursts_loader import load_bursts
    from hybrasil.mechanics import light_travel as lt
    from hybrasil.viz import bursts as bx
    _open_bursts(app)
    S = "window.__SA3"
    table = lt.cone_table()
    rows = [b for kind in load_bursts().values() for b in kind]
    t = bx.pulse_timeline(rows)
    span, arrive = t["span"], t["arrive"]

    def state(frame=None):
        if frame is not None:
            app.evaluate(f"f => {S}.setFrame(f)", frame)
            app.wait_for_function(f"() => !{S}.flying()", timeout=20_000)
        return app.evaluate(_PULSES)

    def in_flight(years):
        return {b.name for b in rows if years > arrive[b.name]
                and lt.remaining_mly(years - arrive[b.name], table) < b.distance_mly}
    # The viewer's lookup of the light cone is the Python's: it holds no cosmology of its own.
    for years in (10.0, 3.0e4, 2.0e7, 1.3e9, 5.0e9):
        mly = lt.remaining_mly(years, table)
        assert app.evaluate(f"y => {S}.coneLookup(y, 0)", years) == pytest.approx(mly, rel=1e-6)
        assert app.evaluate(f"d => {S}.coneLookup(d, 1)", mly) == pytest.approx(years, rel=1e-6)
    # It opens on today: nothing in flight, no line of sight, no cone, the whole map in view.
    now = state()
    assert now["act"] is None and now["drawn"] == 0 and now["shell"] is None and not now["flying"]
    assert not now["sight"] and not now["near"] and not any(now["rings"]) and now["frame"] == 600
    far_eye = now["eye"]
    # The journey's first frame: the cone is past the farthest source, and nothing has left yet.
    p = state(0)
    far = max(b.distance_mly for b in rows)
    assert p["act"] == 0 and p["shell"] == pytest.approx(far * bx.FAR_MARGIN, rel=1e-5) and not p["flying"]
    assert "billion years ago \u00b7 0 on their way" in p["text"]
    # Midway: the cone has shrunk at a steady rate, the sources it has passed have sent their light,
    # and all of that light is on the cone.  Each line of sight is drawn while its light is in flight.
    p = state(150)
    assert p["shell"] == pytest.approx((far * bx.FAR_MARGIN + span * 1e-6) / 2, rel=1e-5)
    assert p["years"] == pytest.approx(lt.travel_years(p["shell"], table), rel=1e-6)
    assert set(p["flying"]) == in_flight(p["years"]) and 20 < len(p["flying"]) < 190
    assert p["drawn"] == len(p["flying"]) and p["r"] == pytest.approx([p["shell"]] * p["drawn"], rel=1e-5)
    assert set(p["sight"]) == set(p["flying"]) and not p["near"] and not any(p["rings"])
    assert f"{len(p['flying'])} on their way" in p["text"] and p["eye"] == pytest.approx(far_eye, rel=1e-6)
    # Compressed, the cone and its light are drawn through the same map, and the same frame is a later time.
    app.evaluate(f"() => {S}.setOptional('compress-distances', true)")
    q = state()
    assert q["years"] < p["years"] / 50 and set(q["flying"]) == in_flight(q["years"])
    assert q["r"] == pytest.approx([q["shell"]] * q["drawn"], rel=1e-5)
    app.evaluate(f"() => {S}.setOptional('compress-distances', false)")
    # The arrivals: calendar time, framed a few dozen light years wide.  Each burst's light is as many
    # light years out as it has years to go, on the last stretch of its line, and lands on its date.
    p = state(450)
    assert p["act"] == 1 and p["shell"] is None and p["years"] == pytest.approx(span / 2)
    flying = in_flight(p["years"])
    assert set(p["flying"]) == flying == {n for n, a in arrive.items() if a < p["years"]}
    assert sorted(p["r"]) == pytest.approx(sorted((p["years"] - arrive[n]) * 1e-6 for n in flying), rel=1e-4, abs=1e-11)
    assert set(p["near"]) == flying and not p["sight"] and all(p["rings"])
    arrived = len(rows) - len(flying)
    import datetime
    day = (datetime.datetime.combine(t["epoch"], datetime.time())
           - datetime.timedelta(days=p["years"] * 365.25)).date().isoformat()
    assert f"{day} \u00b7 {arrived} of 209 arrived" in p["text"] and 0 < arrived < 60
    assert p["eye"] == pytest.approx(2.4 * bx.ARRIVAL_MARGIN * span * 1e-6, rel=1e-3)
    # The day before the 1979 flare lands it is a light day out; the day after it has arrived.
    flare = next(b for b in rows if b.name == "5 March 1979 event")
    at = lambda years: 300 + 300 * (1 - years / span)
    p = state(at(arrive[flare.name] + 1 / 365.25))
    assert flare.name in p["flying"] and min(p["r"]) == pytest.approx(1e-6 / 365.25, rel=1e-3)
    assert "0 of 209 arrived" in p["text"]
    p = state(at(arrive[flare.name] - 1 / 365.25))
    assert flare.name not in p["flying"] and "1 of 209 arrived" in p["text"]
    # A class switched off in the legend takes its light with it.
    before = state(450)
    app.locator("label[data-kind=bgroup]", has_text="Magnetar giant flares").locator("input").click()
    hidden = {b.name for b in rows if b.kind == "flare"} & set(before["flying"])
    after = state()
    assert hidden and after["drawn"] == before["drawn"] - len(hidden) and not hidden & set(after["near"])
    app.locator("label[data-kind=bgroup]", has_text="Magnetar giant flares").locator("input").click()
    # Play runs to today and stops there, the camera back out; pressed again it starts from the beginning.
    state(597)
    app.get_by_role("button", name="▶ Play").click()
    app.wait_for_function(f"() => !{S}.anim().playing && !{S}.flying()", timeout=20_000)
    p = state()
    assert p["frame"] == 600 and p["act"] is None and p["drawn"] == 0 and not p["near"] and not any(p["rings"])
    assert p["eye"] == pytest.approx(far_eye, rel=1e-3) and "Today: all 209 have arrived" in p["text"]
    app.get_by_role("button", name="▶ Play").click()
    app.wait_for_function(f"() => {S}.anim().playing && {S}.anim().frame > 2 && {S}.anim().frame < 100", timeout=10_000)
    app.get_by_role("button", name="❚❚ Pause").click()
    # The journey alone ends on its own last frame: still the journey, not the arrivals' close-up.
    app.evaluate(f"() => {S}.setDriftRange('journey')")
    assert app.evaluate(f"() => {S}.nFrames()") == 301
    p = state(300)
    assert p["act"] == 0 and p["years"] == pytest.approx(span, rel=1e-6) and len(p["flying"]) == 209
    assert "49 years ago" in p["text"] and p["eye"] == pytest.approx(far_eye, rel=1e-3)
    app.evaluate(f"() => {S}.setDriftRange('arrivals')")
    assert app.evaluate(f"() => {S}.nFrames()") == 301 and state(150)["years"] == pytest.approx(span / 2)
    app.evaluate(f"() => {S}.setDriftRange('whole')")


def test_app_a_star_system_after_the_bursts_still_draws_flat_bands(app):
    _open_bursts(app)
    app.evaluate("() => window.__SA3.setOptional('compress-distances', true)")
    app.get_by_role("button", name="Alpha Centauri", exact=True).click()
    app.wait_for_function("() => window.__SA3.key === 'alpha-centauri'", timeout=30_000)
    app.evaluate("() => window.__SA3.setBands(true)")
    r = app.evaluate("""() => { const S = window.__SA3; const on = S.bands().filter(m => m.visible);
        return { flat: on.map(m => window.__t3.planarity(m)), units: S.units(), n: on.length,
                 shapes: S.bodies().filter(b => b.data.shape).length }; }""")
    assert r["units"] == "AU" and r["shapes"] == 0 and r["n"] >= 8 and max(r["flat"]) < 1e-5

# ── Nearest Black Holes, under the Other System Type ─────────────────────────

BLACK_HOLES = "nearest-black-holes"


def _open_black_holes(page):
    page.evaluate("k => window.__SA3.openSystem(k)", BLACK_HOLES)
    page.wait_for_function("k => window.__SA3.key === k", arg=BLACK_HOLES, timeout=60_000)


def test_app_nearest_black_holes_is_picked_from_the_other_system_type(app):
    from hybrasil.viz import black_holes as bh
    app.get_by_role("button", name="More Modeled Systems").click()
    _system_type(app, "Other").click()
    assert app.get_by_role("option").count() == 5       # the four views and Proxima Centauri
    assert "5 systems" in app.locator("body").inner_text()
    app.get_by_role("option", name="Nearest Black Holes").click()
    app.wait_for_function("k => window.__SA3.key === k", arg=BLACK_HOLES, timeout=60_000)
    r = app.evaluate("""() => { const S = window.__SA3;
        return { units: S.units(), n: S.bodies().length, sky: S.sky().have, frames: S.nFrames(),
                 hollow: S.bodies().filter(b => !b.data.fill).length, compressed: S.compressed(),
                 sight: S.lines().filter(l => l.userData.optional === 'sun-lines').map(l => l.visible),
                 andromeda: S.lines().filter(l => l.userData.optional === 'andromeda-distance').map(l => l.visible),
                 shells: S.lines().filter(l => l.userData.compressOnly).map(l => l.visible) }; }""")
    # 125 confirmed, 97 candidates and the Sun; every candidate hollow and nothing else.
    assert r["units"] == "Mly" and r["n"] == 223 and r["hollow"] == 97
    # The map opens at true distances, as the other views do, no shell drawn; the lines wait for
    # their switch.  The sphere at Andromeda's distance is drawn, and goes with its switch.
    assert r["compressed"] is False and r["shells"] == [False] * len(bh.SHELLS)
    assert len(r["sight"]) == 222 and not any(r["sight"])
    assert r["andromeda"] == [True]
    shown = ("() => window.__SA3.lines().filter(l => l.userData.optional === 'andromeda-distance')"
             ".map(l => l.visible)")
    app.evaluate("() => window.__SA3.setOptional('andromeda-distance', false)")
    assert app.evaluate(shown) == [False]
    app.evaluate("() => window.__SA3.setOptional('andromeda-distance', true)")
    assert app.evaluate(shown) == [True]
    # It is a reference of its own: hiding Andromeda's black hole with its group leaves it drawn.
    box = app.locator("label[data-kind=bgroup]", has_text="Confirmed: supermassive").locator("input")
    box.uncheck()
    assert app.evaluate(shown) == [True]
    box.check()
    # No sky, no solvent bands and nothing to play on a map of black holes.
    _the_sky_is_behind_it_for_looks(app)
    assert not app.get_by_role("button", name="Bands").is_visible()
    assert r["frames"] == 0 and not app.get_by_role("button", name="▶ Play").is_visible()
    assert _legend_groups(app) == [t for t, _ in bh.GROUPS.values()]
    # A disc, a diamond and a square, filled; a candidate is the same disc as a ring.
    star, mid, big, ring, claim = (app.evaluate(_MARKER, n) for n in (
        "Cygnus X-1", "M59-UCD3", "NGC 4486B nucleus", "V Puppis tertiary", "G1 (Mayall II, M31 cluster)"))
    # A disputed claim in a cluster is a hollow diamond.
    assert claim["shape"] == "diamond" and not claim["centre"] and claim["edge"]
    assert (star["shape"], big["shape"], ring["shape"]) == ("disc", "square", "disc")
    assert star["centre"] and big["centre"] and big["corner"] and not star["corner"]
    assert not ring["centre"] and ring["edge"]
    assert mid["shape"] in ("diamond", "square")         # whichever class the tab gives it
    app.get_by_role("button", name="Solar System", exact=True).click()
    app.wait_for_function("() => window.__SA3.key === 'solar'", timeout=30_000)
    assert app.get_by_role("button", name="Bands").is_visible()


def test_app_nearest_black_holes_panel_and_true_distances(app):
    _open_black_holes(app)
    app.evaluate("n => window.__SA3.search(n)", "Gaia BH1")
    app.wait_for_function("() => !window.__SA3.flying()", timeout=20_000)
    panel = app.locator("#_sa_info_panel").inner_text()
    assert "Confirmed" in panel and "1,543 light years" in panel and "8.69 Suns" in panel
    # Compressed, a black hole 1,543 light years away is drawn well clear of the Sun, in its true
    # direction; switched off, it goes back to where it is.
    app.evaluate("() => window.__SA3.setOptional('compress-distances', true)")
    was = app.evaluate(_MARKER, "Gaia BH1")
    assert math.hypot(*was["drawn"]) > 1000 * math.hypot(*was["at"])
    unit = lambda v: [x / math.hypot(*v) for x in v]
    assert unit(was["drawn"]) == pytest.approx(unit(was["at"]), abs=1e-4)
    app.evaluate("() => window.__SA3.setOptional('compress-distances', false)")
    now = app.evaluate(_MARKER, "Gaia BH1")
    assert now["drawn"] == pytest.approx(now["at"]) and now["at"] == pytest.approx(was["at"])
    # A group switched off takes its lines from the Sun with it.
    sight = "() => window.__SA3.lines().filter(l => l.userData.optional === 'sun-lines' && l.visible).length"
    app.evaluate("() => window.__SA3.setOptional('sun-lines', true)")
    assert app.evaluate(sight) == 222
    app.locator("label[data-kind=bgroup]", has_text="Candidates: Gaia survey").locator("input").uncheck()
    assert app.evaluate(sight) == 222 - 48
    app.locator("label[data-kind=bgroup]", has_text="Candidates: Gaia survey").locator("input").check()
    # Size by mass: a galaxy's nucleus grows, and goes back.
    size = "n => { const S = window.__SA3; return S.markerSize(S.bodies().find(b => b.data.name === n)); }"
    small = app.evaluate(size, "NGC 4486B nucleus")
    app.evaluate("() => window.__SA3.setOptional('size-by-mass', true)")
    assert app.evaluate(size, "NGC 4486B nucleus") > small
    app.evaluate("() => { window.__SA3.setOptional('size-by-mass', false);"
                 " window.__SA3.setOptional('sun-lines', false); }")
    assert app.evaluate(size, "NGC 4486B nucleus") == small


def test_app_a_star_system_after_the_black_holes_still_draws_flat_bands(app):
    _open_black_holes(app)
    app.get_by_role("button", name="Alpha Centauri", exact=True).click()
    app.wait_for_function("() => window.__SA3.key === 'alpha-centauri'", timeout=30_000)
    app.evaluate("() => window.__SA3.setBands(true)")
    r = app.evaluate("""() => { const S = window.__SA3; const on = S.bands().filter(m => m.visible);
        return { flat: on.map(m => window.__t3.planarity(m)), units: S.units(), n: on.length,
                 compressed: S.compressed(), shapes: S.bodies().filter(b => b.data.shape).length }; }""")
    assert r["units"] == "AU" and r["shapes"] == 0 and r["n"] >= 8 and max(r["flat"]) < 1e-5
    assert r["compressed"] is False
