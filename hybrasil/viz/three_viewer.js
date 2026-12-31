// SPDX-FileCopyrightText: 2026 Cade Summers
// SPDX-License-Identifier: AGPL-3.0-or-later
// Hybrasil Star and Exoplanet Map: the three.js viewer.  See hybrasil/viz/three_viewer.py.
//
// The scene arrives as window.SA3_SYSTEMS, converted from the Plotly figures
// the Plotly viewer draws, so both renderers draw identical geometry.  What
// this one does differently is the camera: a logarithmic depth buffer spreads
// depth precision over the whole range, so there is no axis box to re-cut as
// the camera moves in, and a zoom is a camera move and nothing else.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';

// Scenes by system id.  A file page arrives with its systems in it; the web
// app's page arrives empty and fetches each one from SA3_API the first time
// it is opened (hybrasil/web/app.py).  The static site has no server: its
// index is a file (SA3_INDEX_URL) and each entry names its scene file (url).
const SYSTEMS = window.SA3_SYSTEMS || {};
const LABELS = window.SA3_LABELS || {};
const KINDS = window.SA3_KINDS || {};   // System Type per system, file page only
const API = window.SA3_API || null;
const INDEX_URL = window.SA3_INDEX_URL || (API && `${API}/systems`);
// Embedded: the map inside something else, most of all the panel an AI
// assistant shows it in (web/mcp_panel.py).  ?embed=1 on the site is the same
// layout.  One system, so no intro, no opening picture, no way to another
// system and no Suggest Changes; the phone's layout whatever the size; the
// credit stays, with a way out to the full map.  SA3_PANEL is the panel's
// bridge to its host, there only in a panel.  docs/architecture/mcp.md.
const PANEL = window.SA3_PANEL || null;
const ABOUT_SITE = (window.SA3_ABOUT && window.SA3_ABOUT.site) || null;
const EMBED = !!PANEL || !!window.SA3_EMBED || /(^|[?&])embed=1(&|$)/.test(location.search);
// Where a relative scene URL is relative to: the page, or the site a panel was built for.
const BASE = window.SA3_BASE || null;
let INDEX = [];                     // every system the system dropdown can find
let CATALOG_TITLE = '';             // the workbook version the scenes were built from
const FLY_MS = 700;           // double-click and Orient camera flights
const PICK_PX = 14;           // how close the pointer must be to a body
// A phone: below 700 px wide, or 500 px tall (a phone on its side).  The
// controls fold away (setCompact, under "Compact") and every marker is drawn
// smaller, so a crowded inner system stays readable on a small screen.  The
// pick radius stays PICK_PX: a smaller marker is no smaller a target.
const COMPACT = window.matchMedia('(max-width: 700px), (max-height: 500px)');
const PHONE_MARKER = 0.55;
// A scene of many bodies (Nearby Stellar Motion's few hundred stars) draws each
// smaller still on a phone: by the square root of how far past CROWD_AT it
// is, down to CROWD_MIN.  No marker is drawn under MARKER_FLOOR px across, or
// under its own size where that is smaller.
const CROWD_AT = 60, CROWD_MIN = 0.5, MARKER_FLOOR = 2;

// ── Renderer, camera, controls ──────────────────────────────────────────────
const root = document.getElementById('sa3-root');
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
root.appendChild(renderer.domElement);

const labelRenderer = new CSS2DRenderer();
// CSS2DRenderer depth-sorts labels with a z-index each.  z-index 0 here makes
// the layer its own stacking context, so those numbers only rank labels
// against each other and never lift one over the bar, panels or dropdown.
Object.assign(labelRenderer.domElement.style,
  { position: 'absolute', inset: '0', pointerEvents: 'none', zIndex: '0' });
root.appendChild(labelRenderer.domElement);

// With a logarithmic depth buffer the near and far planes can sit fourteen
// orders of magnitude apart -- 1.5 km to a million AU -- which is the whole
// reason for this renderer.  Not further: OrbitControls' zoom-to-cursor
// unprojects a point on the far plane, and at a 1e21 ratio (1e-11 to 1e10,
// the first try) that point is infinite and the camera goes to NaN on the
// first wheel step.  Measured finite up to 1e14.
const camera = new THREE.PerspectiveCamera(45, 1, 1e-8, 1e6);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;      // wheel steps become continuous motion
controls.dampingFactor = 0.08;
controls.zoomToCursor = true;
controls.zoomSpeed = 2.5;           // 0.95^2.5 = 12% a notch, as the Plotly viewer
controls.screenSpacePanning = true;
controls.rotateSpeed = 0.6;        // read by the free rotation below, not by OrbitControls
controls.minDistance = 1e-8;
// Zoom and pan only: rotation is the free one under "Free rotation".  LEFT
// is null rather than ROTATE because OrbitControls turns Shift+left into a
// pan, and Shift+drag is the roll.
controls.enableRotate = false;
controls.mouseButtons = { LEFT: null, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN };
controls.touches = { ONE: null, TWO: THREE.TOUCH.DOLLY_PAN };

const scene = new THREE.Scene();

// ── The Milky Way behind every system ───────────────────────────────────────
// An all-sky map in galactic coordinates (hybrasil/viz/sky/README.md),
// drawn in a pass of its own before the system: a unit sphere around a camera
// that copies only the main camera's rotation, so the sky sits at infinity
// however far the view zooms.  Each system carries the rotation from galactic
// coordinates into its own frame (sys.sky, from orientation.galactic_to_frame)
// -- the frame its galactic-centre arrow is quoted in, so the arrow points at
// the galactic centre in the picture.  Dimmed so orbits stay readable.
const SKY_URL = window.SA3_SKY || null;
const SKY_DIM = 0.35;
const SKY_PREF = 'sa3.sky';
// A view that reaches beyond the Milky Way (Nearest Galaxies, Bursts, Black Holes) has the sky
// too, though no such sky is seen from where it looks: for looks only (sys.sky.optional), which
// the button's tooltip says.  One setting for every scene, on until switched off.
const sky = {
  on: (() => { try { return localStorage.getItem(SKY_PREF) !== 'off'; } catch (e) { return true; } })(),
  optional: false,        // this scene's sky is for looks (sys.sky.optional)
  loaded: false,          // the image has arrived
  have: false,            // this system says how to rotate it
  scene: new THREE.Scene(),
  camera: new THREE.PerspectiveCamera(45, 1, 0.1, 10),
  galFromWorld: new THREE.Matrix3(),
};
const skyMat = new THREE.ShaderMaterial({
  uniforms: { map: { value: null }, galFromWorld: { value: sky.galFromWorld },
              dim: { value: SKY_DIM } },
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  // Galactic longitude increases to the left of the image and the galactic
  // centre is its middle, so u = 0.5 - l / 2pi and v = 0.5 + b / pi.
  fragmentShader: `
    uniform sampler2D map;
    uniform mat3 galFromWorld;
    uniform float dim;
    varying vec3 vDir;
    const float PI = 3.141592653589793;
    void main() {
      vec3 g = normalize(galFromWorld * vDir);
      vec2 uv = vec2(0.5 - atan(g.y, g.x) / (2.0 * PI),
                     0.5 + asin(clamp(g.z, -1.0, 1.0)) / PI);
      // uv.x jumps from 1 to 0 across l = 180 deg.  Take the derivatives from
      // a copy whose seam is elsewhere, or the GPU drops to the smallest mip
      // level along that line and draws it.
      vec2 alt = vec2(fract(uv.x + 0.5), uv.y);
      vec2 dx = dFdx(uv), dy = dFdy(uv), dxa = dFdx(alt), dya = dFdy(alt);
      if (abs(dxa.x) < abs(dx.x)) dx.x = dxa.x;
      if (abs(dya.x) < abs(dy.x)) dy.x = dya.x;
      gl_FragColor = vec4(textureGrad(map, uv, dx, dy).rgb * dim, 1.0);
    }`,
  side: THREE.BackSide, depthTest: false, depthWrite: false,
});
sky.scene.add(new THREE.Mesh(new THREE.SphereGeometry(1, 64, 32), skyMat));
if (SKY_URL) {
  new THREE.TextureLoader().load(SKY_URL, (tex) => {
    // The JPG's sRGB values pass straight through: the shader writes them
    // out as they are, so no colour-space conversion either way.
    tex.colorSpace = THREE.NoColorSpace;
    tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
    skyMat.uniforms.map.value = tex;
    sky.loaded = true;
    try { ui.sync(); } catch (e) { /* the image beat the UI; its first sync shows it */ }
  }, undefined, () => { console.warn('Hybrasil: the background sky did not load'); });
}
const skyOn = () => sky.on;
function setSky(on) {
  sky.on = !!on;
  try { localStorage.setItem(SKY_PREF, sky.on ? 'on' : 'off'); } catch (e) { /* private mode */ }
  ui.sync();
}
// The sky's (u, v) for a direction in the current system's frame: the
// shader's lookup, for the tests that check the arrow lands on the centre.
function skyUV(dir) {
  const g = new THREE.Vector3(dir[0], dir[1], dir[2]).applyMatrix3(sky.galFromWorld).normalize();
  return [0.5 - Math.atan2(g.y, g.x) / (2 * Math.PI), 0.5 + Math.asin(g.z) / Math.PI];
}
renderer.autoClear = false;         // the sky pass, then the system over it

let world = null;                   // THREE.Group holding the current system
let current = null;                 // key into SYSTEMS
let sys = null;                     // SYSTEMS[current]
let bodies = [];                    // [{obj, data}]
let bandMeshes = [];                // THREE.Mesh, one per band/belt
let lineMats = [];                  // LineMaterials, which need the viewport size
let followers = [];                 // [{line, body, home, start}]: moon orbits riding their planet
                                    // (a band rides its star the same way, on userData.follow)
let clouds = [];                    // [{data, pts, arrows: {frame: LineSegments}, on}]: many points as one object

// ── Helpers ─────────────────────────────────────────────────────────────────
// A position array rebased on its own centre, in double precision, so the
// Float32 GPU buffer only has to hold small offsets.  55 Cnc B's planets sit
// 1,066 AU out; stored absolute, Float32 would round them to ~6e-5 AU.
//
// `about` names the centre instead of taking the mean: a solvent band is
// rebased on its star, so a band whose outline changes as the stars move
// keeps one anchor rather than drifting with its own average.
function rebased(flat, about) {
  let cx = 0, cy = 0, cz = 0;
  const n = flat.length / 3;
  if (about) {
    cx = +about[0]; cy = +about[1]; cz = +about[2];
  } else {
    for (let i = 0; i < flat.length; i += 3) { cx += flat[i]; cy += flat[i + 1]; cz += flat[i + 2]; }
    cx /= n || 1; cy /= n || 1; cz /= n || 1;
  }
  const out = new Float32Array(flat.length);
  for (let i = 0; i < flat.length; i += 3) {
    out[i] = flat[i] - cx; out[i + 1] = flat[i + 1] - cy; out[i + 2] = flat[i + 2] - cz;
  }
  return { local: out, centre: new THREE.Vector3(cx, cy, cz) };
}

// A body marker drawn the way Plotly draws it: a filled disc, a disc with an
// edge (a star's white outline), or an edge alone (a hypothetical or
// candidate body's hollow ring).  One texture per fill/edge pair.  `shape` is
// 'diamond' or 'square' where the scene asks for one (the Bursts view: an FRB
// is a disc, a GRB a diamond, a magnetar flare a square); anything else is a disc.
const _markerTex = new Map();
function markerTexture(fill, edge, sizePx, borderPx, shape) {
  const key = `${fill}|${edge}|${sizePx}|${borderPx}|${shape || ''}`;
  if (_markerTex.has(key)) return _markerTex.get(key);
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d');
  // The edge is borderPx wide on a sizePx marker; scale it to the canvas.
  const lw = edge ? Math.max(3, 64 * (borderPx || 2) / Math.max(sizePx, 1)) : 0;
  const r = 31 - lw / 2;
  g.beginPath();
  if (shape === 'diamond') {
    g.moveTo(32, 32 - r); g.lineTo(32 + r, 32); g.lineTo(32, 32 + r); g.lineTo(32 - r, 32); g.closePath();
  } else if (shape === 'square') {
    const h = r * 0.86; g.rect(32 - h, 32 - h, 2 * h, 2 * h);
  } else g.arc(32, 32, r, 0, Math.PI * 2);
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (edge) { g.lineWidth = lw; g.strokeStyle = edge; g.stroke(); }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  _markerTex.set(key, tex);
  return tex;
}

function labelEl(text, color, cls) {
  const el = document.createElement('div');
  el.textContent = text;
  el.className = cls || 'sa3-label';
  Object.assign(el.style, { color: color || '#ccccee', fontSize: '10px',
    fontFamily: 'monospace', transform: 'translateY(-14px)', whiteSpace: 'nowrap',
    textShadow: '0 0 3px #000' });
  return el;
}

function disposeWorld() {
  if (!world) return;
  world.traverse((o) => {
    if (o.isCSS2DObject && o.element) o.element.remove();
    if (o.geometry) o.geometry.dispose();
    if (o.material) o.material.dispose();
  });
  scene.remove(world);
  world = null;
}

// ── Building a system ───────────────────────────────────────────────────────
// A marker's drawn size in device pixels: Plotly's marker size, the 0.9
// that matches Plotly's look, the pixel ratio, and smaller on a phone.
function markerPx(size) {
  const full = size * 0.9, ratio = renderer.getPixelRatio();
  if (!COMPACT.matches) return full * ratio;
  return Math.max(full * phoneScale(), Math.min(full, MARKER_FLOOR)) * ratio;
}
function phoneScale() {
  const n = sys && sys.bodies ? sys.bodies.length : 0;
  return PHONE_MARKER * Math.max(CROWD_MIN, Math.min(1, Math.sqrt(CROWD_AT / Math.max(n, 1))));
}
// A scene with an `altSize` set (Brightest Stars: size by true luminosity)
// draws each body at its `altSize` while that set is on.
function bodySize(D) {
  return sys && sys.altSize && D.altSize != null && optionalOn(sys.altSize.set) ? D.altSize : D.size;
}
// A scene with an `altGroup` set (Nearest Galaxies: by type instead of by parent)
// groups and colours each body by its `altGroup` / `altColor` while that set is on.
function altGroupOn() { return !!(sys && sys.altGroup && optionalOn(sys.altGroup.set)); }
function bodyLook(D) {
  if (!altGroupOn() || !D.altGroup) {
    return { group: D.group, title: D.groupTitle, color: D.color, fill: D.fill, edge: D.edge };
  }
  // A ring stays a ring, a disc a disc: only the colour changes.
  return { group: D.altGroup, title: D.altGroup, color: D.altColor,
           fill: D.fill ? D.altColor : null, edge: D.edge ? D.altColor : null };
}
function recolour() {
  const look = new Map();
  for (const b of bodies) {
    const k = bodyLook(b.data);
    look.set(b.data.name, k);
    b.obj.material.map = markerTexture(k.fill, k.edge, b.data.size, b.data.border, b.data.shape);
    b.obj.material.needsUpdate = true;
  }
  for (const m of bandMeshes) {
    const k = m.userData.owner && look.get(m.userData.owner);
    if (k) m.material.color.set(k.color);
  }
}
// A scene with compressed distances and no Play (Nearest Galaxies) places its
// bodies here; one with Play does it every frame (driftFrame).  `at` is where a
// body is, the marker where the map draws it.
function placeStill() {
  const squashed = compressOn();
  for (const b of bodies) {
    const p = b.data.pos, at = b.at || (b.at = new THREE.Vector3());
    at.set(p[0], p[1], p[2]);
    if (squashed) squash(at.x, at.y, at.z, b.obj.position); else b.obj.position.copy(at);
  }
}
function resizeMarkers() {
  for (const b of bodies) b.obj.material.size = markerPx(bodySize(b.data));
  if (pulse) pulse.pts.material.size = markerPx(sys.pulses.size);
  for (const c of clouds) c.pts.material.size = markerPx(c.data.size);
}
COMPACT.addEventListener('change', resizeMarkers);

// A fat line whose segment runs behind the camera is cut short by its shader,
// at the near plane.  Ours is 1e-8 away, far below what float32 can place on a
// segment hundreds of AU long, so the cut landed on either side of the camera
// from one frame to the next and the whole segment came and went: a reference
// arrow (one segment, its star usually behind a zoomed-in camera) flickered.
// Cut it a thousandth of its own length ahead of the camera instead -- far
// enough to be exact, too near to see.  `trimmed` says the shader still holds
// the line this rewrites; the browser tests read it.
const TRIM_FRACTION = 1e-3;
const trimmed = { ok: null };
function trimAheadOfCamera(mat) {
  mat.onBeforeCompile = (shader) => {
    const was = shader.vertexShader;
    shader.vertexShader = was.replace(/(float nearEstimate = [^;]*;)/,
      `$1\n nearEstimate = min( nearEstimate, - ${TRIM_FRACTION} * length( end.xyz - start.xyz ) );`);
    trimmed.ok = shader.vertexShader !== was;
  };
  mat.customProgramCacheKey = () => 'trim-ahead-of-camera';
}

function build(key) {
  disposeWorld();
  current = key; sys = SYSTEMS[key];
  lineGroupsOff.clear();
  world = new THREE.Group();
  bodies = []; bandMeshes = []; lineMats = []; followers = []; clouds = [];
  following = null;
  renderer.setClearColor(new THREE.Color(sys.background || '#070714'));
  const rot = sys.sky && sys.sky.galactic_to_frame;
  sky.have = !!rot;
  sky.optional = !!(rot && sys.sky.optional);
  if (rot) sky.galFromWorld.set(...rot[0], ...rot[1], ...rot[2]).transpose();

  for (const L of sys.lines) {
    const { local, centre } = rebased(L.pts);
    const dashed = L.dash && L.dash !== 'solid';
    // Dashes are in world units, so size them to the curve they break up.
    let len = 0;
    if (dashed) {
      for (let i = 3; i < local.length; i += 3) {
        len += Math.hypot(local[i] - local[i - 3], local[i + 1] - local[i - 2], local[i + 2] - local[i - 1]);
      }
    }
    let line;
    if (L.width > 1.5) {
      // Fat lines draw every segment as its own quad: worth it for the few
      // wide ones (stars' companions, reference arrows), not for a 12,000-
      // point coil -- three of those took Alpha Centauri from 17 to 103 ms a
      // frame under software rendering.
      const geo = new LineGeometry();
      geo.setPositions(local);
      const mat = new LineMaterial({
        color: L.color, linewidth: L.width, transparent: L.opacity < 1,
        opacity: L.opacity, dashed, worldUnits: false });
      if (dashed) { mat.dashSize = len / 120; mat.gapSize = len / 180; }
      trimAheadOfCamera(mat);
      lineMats.push(mat);
      line = new Line2(geo, mat);
    } else {
      // One-pixel GL lines, which is what Plotly draws these as too.
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(local, 3));
      const opts = { color: L.color, transparent: L.opacity < 1, opacity: L.opacity };
      const mat = dashed
        ? new THREE.LineDashedMaterial({ ...opts, dashSize: len / 120, gapSize: len / 180 })
        : new THREE.LineBasicMaterial(opts);
      line = new THREE.Line(geo, mat);
    }
    if (dashed) line.computeLineDistances();
    line.position.copy(centre);
    line.userData = { name: L.name, legend: L.legend, color: L.color,
                      group: L.group, groupTitle: L.groupTitle, owner: L.owner,
                      frame: L.frame, optional: L.optional, reach: L.reach };
    if (sys.compress) {
      // Kept as built, in true distances, for applyCompress to redraw from.
      Object.assign(line.userData, { pts: L.pts, dashed: !!dashed, compressOnly: !!L.compressOnly });
    }
    if (L.coil) {
      // Kept as built, so the default span puts it back exactly (resampleCoils).
      line.userData.coil = L.coil;
      line.userData.coilHome = { geometry: line.geometry, position: centre.clone() };
    }
    if (L.follows) followers.push({ line, name: L.follows, home: centre.clone() });
    world.add(line);
    if (L.label) {
      const n = local.length;
      const tag = new CSS2DObject(labelEl(L.label, L.color));
      tag.position.set(local[n - 3], local[n - 2], local[n - 1]);
      line.add(tag);
    }
    if (L.compressOnly) setShown(line, false);
    // A scene with `pulses`: see refreshOwnedLines.
    if (L.flight != null) line.userData.flight = L.flight;
    if (L.act != null) line.userData.act = L.act;
  }

  // Every band gets a mesh, including one with no liquid phase at the
  // figure's pressure: a slider can give it a ring later.  `on` is whether the
  // viewer asked for it, `hasRing` whether there is anything to draw -- the
  // same split the Plotly viewer keeps as bandOn and a blank trace.
  for (const B of sys.bands) {
    const mat = new THREE.MeshBasicMaterial({ color: B.color, transparent: true,
      opacity: B.opacity, side: THREE.DoubleSide, depthWrite: false });
    const mesh = new THREE.Mesh(new THREE.BufferGeometry(), mat);
    mesh.renderOrder = 2;
    mesh.userData = { name: B.name, group: B.group, solvent: B.solvent, legend: B.legend,
                      meta: B.meta, on: B.visible, hasRing: false, follows: B.follows || null,
                      home: new THREE.Vector3(), follow: null, opacity: B.opacity, round: false,
                      // A body's own shape (a galaxy's outline): see ownerShown and applyCompress.
                      owner: (!B.solvent && B.owner) || null, shape: (!B.solvent && B.owner) ? B : null,
                      optional: (!B.solvent && B.owner && B.optional) || null };
    setRing(mesh, B.pos, B.index);
    applyBand(mesh);
    bandMeshes.push(mesh);
    world.add(mesh);
  }

  for (const D of sys.bodies) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3), 3));
    const mat = new THREE.PointsMaterial({ size: markerPx(bodySize(D)), sizeAttenuation: false,
      map: markerTexture(D.fill, D.edge, D.size, D.border, D.shape), alphaTest: 0.3, transparent: true });
    const obj = new THREE.Points(geo, mat);
    obj.position.set(D.pos[0], D.pos[1], D.pos[2]);
    obj.renderOrder = 3;
    if (D.label) obj.add(new CSS2DObject(labelEl(D.name)));
    obj.userData = { name: D.name };
    // A short label under the marker, written and shown by applyTags (its rank).
    let tag = null;
    if (sys.tags && D.tags) {
      tag = new CSS2DObject(labelEl('', D.color, 'sa3-tag'));
      tag.center.set(0.5, -0.5);
      tag.userData.hidden = true;
      tag.visible = false;
      obj.add(tag);
    }
    bodies.push({ obj, data: D, tag });
    world.add(obj);
  }
  // A cloud (Nearby Stellar Motion's unclassified objects): thousands of
  // points as one Points object and one LineSegments per motion frame, so
  // 10,000 objects cost three draw calls rather than 25,000.
  for (const C of sys.clouds || []) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(C.pos), 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: markerPx(C.size),
      sizeAttenuation: false, map: markerTexture(C.color, null, C.size, 0), alphaTest: 0.3, transparent: true }));
    pts.renderOrder = 3;
    pts.frustumCulled = false;          // Play moves the points; the bounds would go stale
    pts.userData = { cloud: C.key };
    world.add(pts);
    const arrows = {};
    for (const [frame, seg] of Object.entries(C.arrows || {})) {
      if (!seg.length) continue;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(seg), 3));
      const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: C.color, transparent: true,
        opacity: 0.45 }));
      l.userData = { cloudArrows: C.key, frame };
      world.add(l);
      arrows[frame] = l;
    }
    clouds.push({ data: C, pts, arrows, trails: {}, on: true });
  }
  if (sys.drift && sys.drift.ranges) {
    buildTrails();
    if (!sys.drift.ranges.some((r) => r.key === driftRange)) driftRange = sys.drift.default;
  }
  buildPulses();
  // A moon's ellipse is drawn round its planet where the planet is at frame
  // 0.  Each frame moves it by however far the planet has gone since, or the
  // planet and moon ride off it: CD-35 2722 b travels 0.32 au in the span
  // its moon's 0.2 au ellipse is drawn for.
  const P0 = (sys.frames.positions || [])[0];
  followers = followers.flatMap((f) => {
    const i = bodies.findIndex((b) => b.data.name === f.name);
    if (i < 0) return [];
    const p = P0 ? P0.slice(i * 3, i * 3 + 3) : bodies[i].data.pos;
    return [{ ...f, body: bodies[i].obj, start: new THREE.Vector3(p[0], p[1], p[2]) }];
  });
  // A band is built round its star where the star is at frame 0 and, like a
  // moon's orbit, moves by however far the star has gone since: Castor Ab's
  // bands circle Aa with Ab instead of staying where Ab started.
  for (const m of bandMeshes) {
    const i = m.userData.follows ? bodies.findIndex((b) => b.data.name === m.userData.follows) : -1;
    if (i < 0) continue;
    const p = P0 ? P0.slice(i * 3, i * 3 + 3) : bodies[i].data.pos;
    m.userData.follow = { body: bodies[i].obj, start: new THREE.Vector3(p[0], p[1], p[2]) };
  }
  // A scene with motion frames keeps the frame chosen last, if it has one of
  // that name, and opens showing only that frame's arrows.
  const mf = sys.motionFrames;
  if (mf && !mf.options.some((o) => o.key === motionFrame)) motionFrame = mf.default;
  // An optional set opens as it was left, else as its default (off).
  for (const o of sys.optionalSets || []) {
    if (!optionalState.has(o.key)) optionalState.set(o.key, o.persist ? keptOptional(o) : !!o.default);
  }
  applyOptional();
  if (sys.altGroup) recolour();
  refreshOwnedLines();
  applyTags();
  applyCompress();

  scene.add(world);
  // The spans name this system's bodies.  A star system opens on the one Python names for it,
  // playing ("Autoplay", below); anything else on the figure's own window, paused.
  const auto = autoplayKey();
  timeSpan = auto || 'default';
  if (auto) resampleCoils();
  anim.frame = nowFrame(); anim.playing = !!auto && intro.state !== 'map';
  setFrame(anim.frame);
  resize();
  orient(false, 'initial');
  ui.hideInfo();
  // The sliders carry across a switch: the new system's bands arrive built
  // at the figure's pressure, and are rebuilt at the panel's.
  const v = ui.bandValues();
  if (v) recomputeBands(v.P, v.A, v.G);
  ui.sync();
  keepSystem(key);
  linkSystem(key);
}

// ── Animation ───────────────────────────────────────────────────────────────
const anim = { frame: 0, playing: false, last: 0 };
function nFrames() {
  if (!sys.drift) return (sys.frames.positions || []).length;
  const r = driftSpan();
  return Math.round(sys.drift.steps * (r.to - r.from)) + 1;
}

// Where a sampled path ({jd: [...], pos: [x, y, z, ...]}) is at Julian date t: linear between
// its samples, held at either end (viz/special_objects.py, track_at).
function trackAt(T, t) {
  const J = T.jd, P = T.pos, n = J.length;
  let lo = 0, hi = n - 1;
  if (t <= J[0]) hi = 0; else if (t >= J[hi]) lo = hi;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (J[m] <= t) lo = m; else hi = m; }
  if (hi <= lo) { const k = (t <= J[0] ? 0 : n - 1) * 3; return [P[k], P[k + 1], P[k + 2]]; }
  const w = (t - J[lo]) / (J[hi] - J[lo]), a = lo * 3, b = hi * 3;
  return [P[a] + (P[b] - P[a]) * w, P[a + 1] + (P[b + 1] - P[a + 1]) * w, P[a + 2] + (P[b + 2] - P[a + 2]) * w];
}

// Where elements put a body at Julian date t, relative to its parent: the
// pipeline of mechanics/kepler.py (elements_to_cartesian), step for step.
// el = [a, e, i, Omega, omega, M0, epoch, period]; tests/test_kepler_js.py
// runs this under node against the Python.
function keplerXYZ(el, t) {
  const [a, e, inc, node, peri, M0, epoch, period] = el;
  const D = Math.PI / 180;
  let Mdeg = (M0 + (360 / period) * (t - epoch)) % 360;
  if (Mdeg < 0) Mdeg += 360;
  const M = Mdeg * D;
  let E = M + e * Math.sin(M) * (1 + e * Math.cos(M));
  for (let k = 0; k < 100; k++) {           // Halley's method
    const s = Math.sin(E), c = Math.cos(E);
    const f = E - e * s - M, fp = 1 - e * c, fpp = e * s;
    const dE = -f / (fp - 0.5 * f * fpp / fp);
    E += dE;
    if (Math.abs(dE) < 1e-12) break;
  }
  const nu = 2 * Math.atan2(Math.sqrt(1 + e) * Math.sin(E / 2), Math.sqrt(1 - e) * Math.cos(E / 2));
  const r = a * (1 - e * e) / (1 + e * Math.cos(nu));
  const xo = r * Math.cos(nu), yo = r * Math.sin(nu);
  const cO = Math.cos(node * D), sO = Math.sin(node * D);
  const co = Math.cos(peri * D), so = Math.sin(peri * D);
  const ci = Math.cos(inc * D), si = Math.sin(inc * D);
  return [(cO * co - sO * so * ci) * xo + (-cO * so - sO * co * ci) * yo,
          (sO * co + cO * so * ci) * xo + (-sO * so + cO * co * ci) * yo,
          (so * si) * xo + (co * si) * yo];
}

// A body's position at t, its parents' added the way system_time_series adds
// them; `memo` holds the ones already placed at this t.
function keplerPosition(K, name, t, memo) {
  if (memo[name]) return memo[name];
  const B = K.bodies[name], p = keplerXYZ(B.el, t);
  if (B.parent) {
    const q = keplerPosition(K, B.parent, t, memo);
    p[0] += q[0]; p[1] += q[1]; p[2] += q[2];
  }
  return (memo[name] = p);
}

// Fractional frames are continuous at any frame rate rather than stepping at
// the figure's frame count.  A body with elements is placed by Kepler's
// equation at the fractional frame's moment, so it stays on its drawn orbit
// however far it goes in one frame step; anything else (a view's stars)
// interpolates linearly between frames.
function setFrame(f) {
  if (sys.drift) { driftFrame(f); return; }
  const P = sys.frames.positions, n = P.length;
  if (!n) return;
  anim.frame = ((f % n) + n) % n;
  const a = Math.floor(anim.frame), b = (a + 1) % n, t = anim.frame - a;
  const A = P[a], Bp = P[b];
  const w = (b === 0) ? 0 : t;            // never interpolate across the wrap
  const K = sys.kepler;
  const span = spanNow();
  // A span may start in the past (the special objects' Space age): `start` then replaces the figure's.
  const t0 = (span && span.start != null) ? span.start : (K ? K.t0 : 0);
  const tNow = (K && K.n === n && n > 1) ? t0 + (a + w) * (span ? span.days : K.t1 - K.t0) / (n - 1) : null;
  const memo = {};
  for (let i = 0; i < bodies.length; i++) {
    const name = bodies[i].data.name;
    if (tNow !== null && K.bodies[name]) {
      const p = keplerPosition(K, name, tNow, memo);
      bodies[i].obj.position.set(p[0], p[1], p[2]);
      continue;
    }
    if (tNow !== null && bodies[i].data.track) {
      // A special object with a sampled path (a spacecraft): where the path is at this moment.
      const p = trackAt(bodies[i].data.track, tNow);
      bodies[i].obj.position.set(p[0], p[1], p[2]);
      continue;
    }
    const k = i * 3;
    bodies[i].obj.position.set(A[k] + (Bp[k] - A[k]) * w,
                               A[k + 1] + (Bp[k + 1] - A[k + 1]) * w,
                               A[k + 2] + (Bp[k + 2] - A[k + 2]) * w);
  }
  for (const f of followers) {
    f.line.position.copy(f.home).add(f.body.position).sub(f.start);
  }
  for (const m of bandMeshes) placeBand(m);
  liveBands();
  // The figure's own window keeps its dates; another span reads as time elapsed.
  if (span && span.start != null && tNow !== null) ui.date(jdDate(tNow));
  else if (span && tNow !== null) ui.date(elapsedText(tNow - K.t0), jdDate(tNow));
  // Only every sixth frame carries a date (Plotly's slider ticks); the rest are worked out here.
  else ui.date(sys.frames.labels[Math.round(anim.frame) % n] || (tNow !== null ? jdDate(tNow) : ''));
}

// ── Time spans: how long one run of Play covers ─────────────────────────────
// A system's kepler.spans (animation.time_spans) offer one cycle of its
// shortest planet orbit, a year, its longest planet orbit and, where longer,
// its longest star orbit, beside the window the figure was built for.  The
// frame count stays the figure's, so every span plays in the same time and a
// longer one is a faster system.  Every body with elements is placed by
// Kepler's equation at the moment shown, so nothing but the moment changes.
let timeSpan = 'default';
function timeSpans() {
  const K = sys && sys.kepler;
  return (K && K.spans && K.n === (sys.frames.positions || []).length && K.n > 1) ? K.spans : [];
}
// The chosen span when it is not the figure's own, else null.
function spanNow() {
  if (timeSpan === 'default') return null;
  return timeSpans().find((s) => s.key === timeSpan) || null;
}
function elapsedText(days) {
  if (days < 2 * 365.25) return `+${days.toFixed(days < 10 ? 2 : days < 100 ? 1 : 0)} d`;
  const yr = days / 365.25;
  return `+${yr < 100 ? yr.toFixed(1) : Math.round(yr).toLocaleString('en-US')} yr`;
}
// A Julian date as a calendar date (Fliegel & Van Flandern), for the tooltip.
function jdDate(jd) {
  let l = Math.floor(jd + 0.5) + 68569;
  const n = Math.floor(4 * l / 146097);
  l -= Math.floor((146097 * n + 3) / 4);
  const i = Math.floor(4000 * (l + 1) / 1461001);
  l -= Math.floor(1461 * i / 4) - 31;
  const j = Math.floor(80 * l / 2447), d = l - Math.floor(2447 * j / 80);
  l = Math.floor(j / 11);
  const m = j + 2 - 12 * l, y = 100 * (n - 49) + i + l;
  return `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
}
// A coil is the path its body walks over the window, so another span needs
// another coil: sampled here as mechanics/time_series.py samples it, 16 points
// a loop and no fewer than 360.  Where that would pass 12,000 points the coil
// is left out for the span, since fewer points would draw a scribble.
const COIL = { perLoop: 16, min: 360, max: 12000 };
function resampleCoils() {
  const K = sys.kepler, span = spanNow();
  for (const o of world.children) {
    const u = o.userData;
    if (!u || !u.coil) continue;
    const B = K && K.bodies[u.coil];
    let geo = u.coilHome.geometry, at = u.coilHome.position;
    if (span && B) {
      const want = Math.ceil(span.days / B.el[7] * COIL.perLoop);
      const n = want > COIL.max ? 0 : Math.max(COIL.min, want);
      const pts = new Float32Array(Math.max(n, 2) * 3);
      let c = null;
      for (let i = 0; i < n; i++) {
        const p = keplerPosition(K, u.coil, (span.start != null ? span.start : K.t0) + span.days * i / (n - 1), {});
        if (!c) c = p.slice();
        pts[i * 3] = p[0] - c[0]; pts[i * 3 + 1] = p[1] - c[1]; pts[i * 3 + 2] = p[2] - c[2];
      }
      at = new THREE.Vector3(...(c || [0, 0, 0]));
      if (o.isLine2) { geo = new LineGeometry(); geo.setPositions(pts); }
      else { geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pts, 3)); }
      u.coilLeftOut = !n;
    } else {
      u.coilLeftOut = false;
    }
    if (o.geometry !== geo && o.geometry !== u.coilHome.geometry) o.geometry.dispose();
    o.geometry = geo;
    o.position.copy(at);
    o.frustumCulled = false;
    if (o.material.isLineDashedMaterial || o.material.dashed) o.computeLineDistances();
  }
}
function setTimeSpan(key) {
  if (!timeSpans().some((s) => s.key === key)) return;
  timeSpan = key;
  anim.playing = false;
  resampleCoils();
  setFrame(0);
  ui.sync();
}

// Autoplay: a star system opens playing (19 Dec 2026).  Python names the span on the kepler
// meta (`autoplay`, animation.autoplay_span: one cycle of the quickest orbit round a star, the
// shortest planet's unless a star's is shorter), and build() opens on it with Play running.  A
// view, the Sgr A* cluster and a static figure carry none and open paused on their own window,
// as everything did before.  So does every system with ?intro=0 (the browser tests: nothing
// starts by itself) and where the visitor asks for reduced motion.  Under the arrival's map
// Play waits for the map to lift (closeIntro): the body the map shows is framed where it stands.
function autoplayKey() {
  const k = sys && sys.kepler && sys.kepler.autoplay;
  if (!k || INTRO_OFF || !timeSpans().some((s) => s.key === k)) return null;
  try { if (matchMedia('(prefers-reduced-motion: reduce)').matches) return null; } catch (e) { /* no matchMedia */ }
  return k;
}
function startAutoplay() {
  if (!sys || anim.playing || timeSpan !== autoplayKey()) return;
  anim.playing = true;
  ui.sync();
}

// A view's Play (Nearby Stellar Motion): every star slides along its own
// arrow, from where it is now (frame 0) to the arrow's tip at the last frame,
// `drift.years` later, in the motion frame the Galaxy Motion Type button
// chose.  The arrows stay put: they are the path.  A star with no measured
// motion, and the Sun in its own frame, has no drift and stays.
// The dropdown beside Play chooses what the frames run over (`drift.ranges`):
// now to `drift.years` ahead, as far back to now, or both.  The past is the
// same straight line run backwards, so a star sits at pos + drift * s for s
// in [from, to], and a faint trail marks where it came from.
let driftRange = null;
function driftSpan() {
  const rs = sys.drift.ranges || [];
  return rs.find((r) => r.key === driftRange) || rs[0] || { from: 0, to: 1 };
}
function driftMoment(frame) {
  const r = driftSpan();
  return r.from + (r.to - r.from) * frame / (nFrames() - 1);
}
// The frame that shows today, or the range's first if it does not hold it.
function nowFrame() {
  if (!sys.drift) return 0;
  if (sys.pulses) return nFrames() - 1;      // light on its way: today is where the story ends
  const r = driftSpan();
  return r.from <= 0 && r.to >= 0 ? -r.from * sys.drift.steps : 0;
}
function setDriftRange(key) {
  if (!sys.drift || !(sys.drift.ranges || []).some((r) => r.key === key)) return;
  const s = driftMoment(anim.frame);
  driftRange = key;
  const r = driftSpan();
  anim.playing = false;
  // Keep the moment on screen where the new range holds it, else show today.
  setFrame(s >= r.from && s <= r.to ? (s - r.from) * sys.drift.steps : nowFrame());
  refreshOwnedLines();
  ui.sync();
}
// One faint line per arrow, from where the star was `drift.years` ago to where
// it is now: built here from the drift the scene already carries.
const TRAIL_OPACITY = 0.3;
function buildTrails() {
  const byName = new Map(bodies.map((b) => [b.data.name, b.data]));
  for (const o of world.children.slice()) {
    const u = o.userData;
    if (!u || !u.owner || !u.frame) continue;
    const D = byName.get(u.owner), d = D && D.drift && D.drift[u.frame];
    if (!d) continue;
    const p = D.pos, g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(
      new Float32Array([p[0] - d[0], p[1] - d[1], p[2] - d[2], p[0], p[1], p[2]]), 3));
    const l = new THREE.Line(g, new THREE.LineBasicMaterial({ color: u.color, transparent: true,
      opacity: TRAIL_OPACITY }));
    l.userData = { owner: u.owner, frame: u.frame, group: u.group, optional: u.optional, trail: true };
    if (sys.compress) l.userData.pts = [p[0] - d[0], p[1] - d[1], p[2] - d[2], p[0], p[1], p[2]];
    world.add(l);
  }
  for (const c of clouds) {
    for (const [frame, D] of Object.entries(c.data.drift || {})) {
      const P = c.data.pos, seg = [];
      for (let i = 0; i < P.length; i += 3) {
        if (!D[i] && !D[i + 1] && !D[i + 2]) continue;
        seg.push(P[i] - D[i], P[i + 1] - D[i + 1], P[i + 2] - D[i + 2], P[i], P[i + 1], P[i + 2]);
      }
      if (!seg.length) continue;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(seg), 3));
      const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: c.data.color, transparent: true,
        opacity: TRAIL_OPACITY * 0.6 }));
      l.userData = { cloudTrails: c.data.key, frame };
      world.add(l);
      c.trails[frame] = l;
    }
  }
}
function trailsOn() { return !!(sys && sys.drift && sys.drift.ranges) && driftSpan().from < 0; }

function driftFrame(f) {
  const n = nFrames();
  // Light on its way is a story with an end: Play stops on today instead of running round.
  if (sys.pulses && anim.playing && f >= n - 1) { f = n - 1; anim.playing = false; }
  anim.frame = ((f % n) + n) % n;
  const s = driftMoment(anim.frame);
  const squashed = compressOn();
  for (const b of bodies) {
    const p = b.data.pos, d = b.data.drift && b.data.drift[motionFrame], path = b.data.path;
    // `at` is where the star is; the marker is drawn there unless distances are compressed.
    const at = b.at || (b.at = new THREE.Vector3());
    if (path) {
      // A sampled path (a galaxy's modelled orbit) runs from -1 to +1 of `drift.years`, whatever
      // the chosen range: straight between two samples, so the marker stays on the drawn line.
      const last = path.length / 3 - 1, x = Math.min(Math.max((s + 1) * last / 2, 0), last);
      const i = Math.min(Math.floor(x), last - 1), t = x - i, k = 3 * i;
      at.set(path[k] + (path[k + 3] - path[k]) * t, path[k + 1] + (path[k + 4] - path[k + 1]) * t,
             path[k + 2] + (path[k + 5] - path[k + 2]) * t);
    } else if (d) at.set(p[0] + d[0] * s, p[1] + d[1] * s, p[2] + d[2] * s);
    else at.set(p[0], p[1], p[2]);
    if (squashed) squash(at.x, at.y, at.z, b.obj.position); else b.obj.position.copy(at);
  }
  for (const c of clouds) {
    const D = c.data.drift && c.data.drift[motionFrame], P = c.data.pos;
    const attr = c.pts.geometry.attributes.position, a = attr.array;
    for (let i = 0; i < a.length; i++) a[i] = P[i] + (D ? D[i] * s : 0);
    attr.needsUpdate = true;
  }
  if (sys.drift.paths) {
    placeShapes();
    // An arrow is today's velocity from today's place: away from today it is not drawn.
    const away = s !== 0;
    if (away !== !!sys.awayFromNow) { sys.awayFromNow = away; refreshOwnedLines(); }
  }
  if (pulse) { pulseFrame(s); return; }
  const myr = sys.drift.unit === 'Myr';
  const yr = Math.round(s * sys.drift.years / (myr ? 1e6 : 1));
  ui.date(yr ? `${yr > 0 ? '+' : '\u2212'}${Math.abs(yr).toLocaleString('en-US')} ${myr ? 'Myr' : 'yr'}` : 'Now');
}
// ── Light on its way (Nearest Bursts) ───────────────────────────────────────
// A scene with `pulses` plays each body's light from the body to the origin.
// A body with a `pulse` ({arrive: years before pulses.epoch}) sends one.  The
// moment s runs over two acts, `drift.steps` frames each:
//   0..1  the journey: the Sun's past light cone, drawn as a pale sphere,
//         shrinks at a steady rate on the screen from pulses.far to the
//         light years that pulses.span years cover.  A source sends its light
//         as the sphere passes it, and the light rides the sphere in.
//   1..2  the arrivals: calendar time, linear, over pulses.span years, framed
//         pulses.half wide; each light lands on its date.
// The last frame is today: nothing in flight, the scene as it opens.
// Light that arrives in u years is coneLookup(u) from here: `pulses.cone` is
// that curve, [years, Mly] pairs integrated in Python
// (mechanics/light_travel.py).  There is no cosmology here, only its lookup.
let pulse = null;
function buildPulses() {
  pulse = null;
  const P = sys.pulses;
  if (!P) return;
  const list = [];
  for (const b of bodies) {
    const p = b.data.pos, D = Math.hypot(p[0], p[1], p[2]);
    if (!b.data.pulse || !D) continue;
    list.push({ b, D, dir: [p[0] / D, p[1] / D, p[2] / D], arrive: b.data.pulse.arrive,
                color: new THREE.Color(b.data.color) });
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3 * list.length), 3));
  geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(3 * list.length), 3));
  geo.setDrawRange(0, 0);
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: markerPx(P.size), sizeAttenuation: false,
    map: markerTexture('#ffffff', null, P.size, 0), alphaTest: 0.3, transparent: true, vertexColors: true }));
  pts.frustumCulled = false;       // its points move every frame
  pts.renderOrder = 4;
  world.add(pts);
  // The light cone: three great circles of a unit sphere, scaled to its radius.
  const ring = [], N = 96;
  for (const [i, j] of [[0, 1], [0, 2], [1, 2]]) {
    for (let k = 0; k < N; k++) {
      for (const a of [k, k + 1]) {
        const v = [0, 0, 0], t = 2 * Math.PI * a / N;
        v[i] = Math.cos(t); v[j] = Math.sin(t);
        ring.push(...v);
      }
    }
  }
  const sg = new THREE.BufferGeometry();
  sg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(ring), 3));
  const shell = new THREE.LineSegments(sg, new THREE.LineBasicMaterial({ color: P.cone_colour,
    transparent: true, opacity: 0.45 }));
  shell.visible = false;
  world.add(shell);
  pulse = { list, pts, shell, act: undefined, view: '', home: 0, years: 0, flying: new Set(), cone: P.cone };
}
// The light cone's lookup, straight in log-log between samples: years to Mly
// (col 0) or Mly to years (col 1).  Nearer than the table, light covers a
// light year a year.  light_travel._lookup is this in Python.
function coneLookup(x, col) {
  const T = pulse.cone, n = T.length / 2, o = 1 - col;
  if (x <= T[col]) return col === 0 ? x / 1e6 : x * 1e6;
  let lo = 0, hi = n - 1;
  if (x >= T[2 * hi + col]) lo = hi - 1;
  else while (hi - lo > 1) { const m = (lo + hi) >> 1; if (T[2 * m + col] <= x) lo = m; else hi = m; }
  const a = Math.log(T[2 * lo + col]), b = Math.log(T[2 * lo + 2 + col]);
  const c = Math.log(T[2 * lo + o]), d = Math.log(T[2 * lo + 2 + o]);
  return Math.exp(c + (d - c) * (Math.log(x) - a) / (b - a));
}
// Which act the moment s is in: 0 the journey, 1 the arrivals, null today.
// The journey played alone ends on its own last frame, not on the arrivals' first.
function pulseAct(s) {
  if (s < 1 || (s === 1 && driftSpan().to === 1)) return 0;
  return s < 2 ? 1 : null;
}
// Years before pulses.epoch at the moment s.
function pulseYears(s) {
  const P = sys.pulses;
  if (s >= 1) return P.span * (2 - s);
  const squashed = compressOn();
  const a = squashed ? squashR(P.far) : P.far, b = squashed ? squashR(P.span / 1e6) : P.span / 1e6;
  const rho = a + (b - a) * s;
  return coneLookup(squashed ? unsquashR(rho) : rho, 1);
}
function agoText(y) {
  if (y >= 1e9) return `${(y / 1e9).toFixed(2)} billion years ago`;
  if (y >= 1e6) return `${(y / 1e6).toFixed(y >= 1e8 ? 0 : 1)} million years ago`;
  const r = y >= 1e3 ? Math.round(y / 100) * 100 : Math.round(y);
  return `${r.toLocaleString('en-US')} years ago`;
}
function pulseFrame(s) {
  const P = sys.pulses, act = pulseAct(s), years = pulseYears(s);
  pulse.years = years;
  let changed = false, arrived = 0, latest = null;
  for (const q of pulse.list) {
    const u = years - q.arrive;
    let fly = false;
    if (u <= 0) { arrived++; if (!latest || q.arrive < latest.arrive) latest = q; }
    else if (act !== null) fly = coneLookup(u, 0) < q.D;
    if (fly !== pulse.flying.has(q.b.data.name)) {
      changed = true;
      if (fly) pulse.flying.add(q.b.data.name); else pulse.flying.delete(q.b.data.name);
    }
  }
  if (act !== pulse.act) { pulse.act = act; changed = true; }
  // The arrivals are framed close in, and everything else as the scene opens.
  const view = `${act === 1}|${act === 1 && compressOn()}`;
  if (view !== pulse.view) {
    if (pulse.view) {
      const t = flight ? flight.toT : controls.target, p = flight ? flight.toP : camera.position;
      const eye = p.clone().sub(t);
      // Going in, remember how far out the view was; coming out, go back there.
      if (act === 1 && !pulse.view.startsWith('true')) pulse.home = eye.length();
      const near = compressOn() ? squashR(P.half) : P.half, wide = sys.half || 1;
      const far = act === 1 ? fitDistance(near, near * 2.4) : (pulse.home || fitDistance(wide, wide * 2.4));
      flyTo(new THREE.Vector3(), eye.normalize().multiplyScalar(far));
    }
    pulse.view = view;
  }
  if (changed) refreshOwnedLines(); else placePulses();
  if (act === null) { ui.date(`Today: all ${P.total} have arrived`); return; }
  if (act === 0) { ui.date(`${agoText(years)} \u00b7 ${pulse.flying.size} on their way`); return; }
  const day = new Date(Date.parse(`${P.epoch}T00:00:00Z`) - years * 365.25 * 864e5).toISOString().slice(0, 10);
  ui.date(`${day} \u00b7 ${arrived} of ${P.total} arrived`, latest ? `latest: ${latest.b.data.name}` : '');
}
// Draw the light that is in flight, of the bodies the legend shows, and the cone.
function placePulses() {
  const act = pulse.act, squashed = compressOn();
  const pos = pulse.pts.geometry.attributes.position, col = pulse.pts.geometry.attributes.color;
  const v = new THREE.Vector3();
  let n = 0;
  for (const q of pulse.list) {
    if (!pulse.flying.has(q.b.data.name) || !q.b.obj.visible) continue;
    const R = coneLookup(pulse.years - q.arrive, 0);
    v.set(q.dir[0] * R, q.dir[1] * R, q.dir[2] * R);
    if (squashed) squash(v.x, v.y, v.z, v);
    pos.setXYZ(n, v.x, v.y, v.z);
    col.setXYZ(n, q.color.r, q.color.g, q.color.b);
    n++;
  }
  pulse.pts.geometry.setDrawRange(0, n);
  pos.needsUpdate = true; col.needsUpdate = true;
  pulse.shell.visible = act === 0;
  if (act === 0) {
    const R = coneLookup(pulse.years, 0);
    pulse.shell.scale.setScalar(squashed ? squashR(R) : R);
  }
}

// A body's own mesh (a galaxy's outline) goes where Play has carried the body.  Drawn true, the
// mesh is moved as it is; with distances compressed it is redrawn through the map from where its
// points now are, since the map shrinks a shape more the further out it sits.
function placeShapes() {
  const squashed = compressOn();
  for (const m of bandMeshes) {
    const u = m.userData;
    if (!u.owner || !u.shape) continue;
    if (u.ownerBody === undefined) u.ownerBody = bodies.find((b) => b.data.name === u.owner) || null;
    const b = u.ownerBody;
    if (!b || !b.data.path || !b.at) continue;
    const p = b.data.pos, dx = b.at.x - p[0], dy = b.at.y - p[1], dz = b.at.z - p[2];
    if (squashed) {
      const src = u.shape.pos, moved = new Array(src.length);
      for (let i = 0; i < src.length; i += 3) {
        moved[i] = src[i] + dx; moved[i + 1] = src[i + 1] + dy; moved[i + 2] = src[i + 2] + dz;
      }
      setRing(m, squashPts(moved, true), u.shape.index);
      applyBand(m);
    } else {
      placeBand(m);
      m.position.x += dx; m.position.y += dy; m.position.z += dz;
    }
  }
}

// ── Compressed distances, and rank labels ───────────────────────────────────
// A scene with `compress` ({set, r0}; Brightest Stars in the Night Sky, whose
// stars run from 4 to 2,600 ly) can draw every distance from the origin at its
// logarithm: a point r from the origin goes to log10(1 + r / r0) along its true
// direction, scaled so the scene's half-width stays where it is and the camera
// need not move.  Bodies, their arrows and trails, and the reference lines all
// go through the same map; lines marked compressOnly (shells at round
// distances) are drawn only then.  Switching it off redraws every line from the
// points it was built from, so nothing is left displaced.  Clouds are not
// mapped: a scene that has them does not declare `compress`.
function compressOn() { return !!(sys && sys.compress && optionalOn(sys.compress.set)); }
function squashR(r) {
  const h = sys.half || 1, r0 = sys.compress.r0;
  return h * Math.log10(1 + r / r0) / Math.log10(1 + h / r0);
}
function unsquashR(rho) {
  const h = sys.half || 1, r0 = sys.compress.r0;
  return r0 * (Math.pow(10, rho * Math.log10(1 + h / r0) / h) - 1);
}
function squash(x, y, z, out) {
  const r = Math.hypot(x, y, z);
  if (!r) return out.set(0, 0, 0);
  const k = squashR(r) / r;
  return out.set(x * k, y * k, z * k);
}
// A polyline's points through the map.  A short one (an arrow, a trail, an
// axis) is cut finer first: the map bends a straight line, and a star playing
// along its arrow should stay on it.
const SQUASH_CUTS = 8;
function squashPts(pts, whole) {
  // `whole`: a mesh's vertices, mapped one for one.
  const fine = !whole && pts.length / 3 <= SQUASH_CUTS ? [] : pts;
  if (fine !== pts) {
    for (let i = 0; i + 3 < pts.length; i += 3) {
      for (let k = 0; k < SQUASH_CUTS; k++) {
        const t = k / SQUASH_CUTS;
        fine.push(pts[i] + (pts[i + 3] - pts[i]) * t, pts[i + 1] + (pts[i + 4] - pts[i + 1]) * t,
                  pts[i + 2] + (pts[i + 5] - pts[i + 2]) * t);
      }
    }
    fine.push(...pts.slice(-3));
  }
  const out = new Array(fine.length), v = new THREE.Vector3();
  for (let i = 0; i < fine.length; i += 3) {
    squash(fine[i], fine[i + 1], fine[i + 2], v);
    out[i] = v.x; out[i + 1] = v.y; out[i + 2] = v.z;
  }
  return out;
}
// Redraw a line through new points: its geometry, where it sits, its dashes
// and the label at its far end.
function setLinePts(line, pts) {
  // A trail is built about the origin (buildTrails), and goes back exactly so.
  const { local, centre } = line.userData.trail
    ? { local: new Float32Array(pts), centre: new THREE.Vector3() } : rebased(pts);
  line.geometry.dispose();
  if (line.isLine2) {
    line.geometry = new LineGeometry();
    line.geometry.setPositions(local);
  } else {
    line.geometry = new THREE.BufferGeometry();
    line.geometry.setAttribute('position', new THREE.BufferAttribute(local, 3));
  }
  if (line.userData.dashed) {
    let len = 0;
    for (let i = 3; i < local.length; i += 3) {
      len += Math.hypot(local[i] - local[i - 3], local[i + 1] - local[i - 2], local[i + 2] - local[i - 1]);
    }
    line.material.dashSize = len / 120; line.material.gapSize = len / 180;
    line.computeLineDistances();
  }
  line.position.copy(centre);
  const n = local.length;
  for (const c of line.children) if (c.isCSS2DObject) c.position.set(local[n - 3], local[n - 2], local[n - 1]);
}
function applyCompress() {
  if (!world || !sys.compress) return;
  const on = compressOn();
  for (const o of world.children) {
    const u = o.userData;
    if (!u || !u.pts) continue;
    if (!!u.squashed !== on) { setLinePts(o, on ? squashPts(u.pts) : u.pts); u.squashed = on; }
    if (u.compressOnly) setShown(o, on);
  }
  // A body's own mesh goes through the same map, vertex by vertex, from the points it was built with.
  for (const m of bandMeshes) {
    const u = m.userData;
    if (!u.owner || !u.shape || !!u.squashed === on) continue;
    setRing(m, on ? squashPts(u.shape.pos, true) : u.shape.pos, u.shape.index);
    u.squashed = on;
    applyBand(m);
  }
  if (sys.drift) driftFrame(anim.frame); else placeStill();
}
// A scene with `tags` ({set, prefix}) labels each body with its `tags[mode]`
// in the chosen mode of that set (Brightest Stars: the three ranks), and with
// nothing while the set is off.
function applyTags() {
  if (!sys.tags) return;
  const mode = optionalState.get(sys.tags.set) || null;
  for (const b of bodies) {
    if (!b.tag) continue;
    const text = mode && b.data.tags[mode];
    b.tag.element.textContent = text ? `${sys.tags.prefix || ''}${text}` : '';
    b.tag.userData.hidden = !text;
    b.tag.visible = !!text && b.obj.visible;
  }
}

// A body's info-panel entry: the scene's own where it has one, else the page's
// table of bodies.  A view fetched by the web app keeps its entries with its
// scene (openSystem): its stars are other views' stars and catalog systems'
// stars too, under the same names, and one table for all of them showed
// whichever was loaded last.
function infoFor(name) {
  return (sys && sys.info && sys.info[name]) || (window._SA_BODY_INFO && window._SA_BODY_INFO[name]) || null;
}

// ── Camera moves ────────────────────────────────────────────────────────────
let flight = null;
function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

// A flight that changes `up` turns it over the flight rather than snapping,
// since a free rotation can leave the view rolled any way at all.
function flyTo(target, position, up) {
  spin = null;
  lastFraming = null;
  following = null;
  flight = { t0: performance.now(), fromT: controls.target.clone(), toT: target.clone(),
             fromP: camera.position.clone(), toP: position.clone() };
  if (up) {
    flight.fromU = camera.up.clone().normalize();
    flight.turnU = new THREE.Quaternion().setFromUnitVectors(flight.fromU, up.clone().normalize());
  }
}

function stepFlight(now) {
  if (!flight) return;
  const t = Math.min(1, (now - flight.t0) / FLY_MS), e = ease(t);
  controls.target.lerpVectors(flight.fromT, flight.toT, e);
  camera.position.lerpVectors(flight.fromP, flight.toP, e);
  if (flight.turnU) {
    camera.up.copy(flight.fromU).applyQuaternion(new THREE.Quaternion().slerp(flight.turnU, e));
  }
  if (t >= 1) flight = null;
}

// ── Free rotation ───────────────────────────────────────────────────────────
// OrbitControls is a turntable: it orbits one pole and stops there.  Worse,
// it reads that pole from camera.up once, at construction -- +Y, before
// orient() levels the view to the band plane -- so a drag stopped dead with
// the Solar System edge-on.  Its rotation is off, and this turns the camera
// about the screen's own axes and camera.up with it, so there is no pole to
// reach: drag tumbles, Shift+drag and a two-finger twist roll.  A drag feeds
// `spin`, which loop() spends a dampingFactor share of each frame, so a drag
// eases in and coasts out as OrbitControls' damped rotation did.  Only a
// flight discards it: what is left is part of the drag, not just momentum.
const ROT_STOP = 1e-4;            // radians a frame (~0.1 px) below which the coast ends
const Q_IDENTITY = new THREE.Quaternion();
let spin = null;                  // rotation still to apply, as a quaternion
const rot = { pointers: new Map(), id: null, x: 0, y: 0, moved: false, twist: null };

// Turn the view about controls.target.  camera.up is taken from the camera's
// real screen-up, not the old hint, so it stays square to the view direction.
function rotateView(q) {
  camera.updateMatrixWorld();
  const off = camera.position.clone().sub(controls.target).applyQuaternion(q);
  camera.up.setFromMatrixColumn(camera.matrixWorld, 1).applyQuaternion(q).normalize();
  camera.position.copy(controls.target).add(off);
  camera.lookAt(controls.target);
}

function addSpin(q) { lastFraming = null; spin = spin ? q.multiply(spin) : q; }

function stepSpin() {
  if (!spin) return;
  const f = controls.dampingFactor;
  rotateView(new THREE.Quaternion().slerp(spin, f));
  spin.slerp(Q_IDENTITY, f);
  if (2 * Math.acos(Math.min(1, Math.abs(spin.w))) < ROT_STOP) spin = null;
}

// A drag of (dx, dy) px: OrbitControls' scale, a full turn per two heights
// at rotateSpeed 1.  The scene follows the pointer.
function dragRotation(dx, dy, roll) {
  const k = 2 * Math.PI / renderer.domElement.clientHeight * controls.rotateSpeed;
  camera.updateMatrixWorld();
  const right = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0).normalize();
  const up = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 1).normalize();
  if (roll) return rollRotation(-dx * k);
  return new THREE.Quaternion().setFromAxisAngle(up, -dx * k)
    .multiply(new THREE.Quaternion().setFromAxisAngle(right, -dy * k));
}

// Positive turns the scene clockwise on screen.
function rollRotation(angle) {
  const fwd = controls.target.clone().sub(camera.position).normalize();
  return new THREE.Quaternion().setFromAxisAngle(fwd, -angle);
}

function twistAngle() {
  const [a, b] = [...rot.pointers.values()];
  return Math.atan2(b[1] - a[1], b[0] - a[0]);
}

const rotEl = renderer.domElement;
rotEl.addEventListener('pointerdown', (e) => {
  rot.pointers.set(e.pointerId, [e.clientX, e.clientY]);
  rot.twist = rot.pointers.size === 2 ? twistAngle() : null;
  if (rot.pointers.size === 1 && e.button === 0) {
    Object.assign(rot, { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false });
    rotEl.setPointerCapture(e.pointerId);
  } else if (rot.pointers.size > 1) {
    rot.id = null;                // a second finger: the pinch is OrbitControls'
  }
});
rotEl.addEventListener('pointermove', (e) => {
  if (!rot.pointers.has(e.pointerId)) return;
  rot.pointers.set(e.pointerId, [e.clientX, e.clientY]);
  if (rot.twist !== null && rot.pointers.size === 2) {
    const a = twistAngle();
    let d = a - rot.twist;
    d -= 2 * Math.PI * Math.round(d / (2 * Math.PI));
    rot.twist = a;
    if (d) addSpin(rollRotation(d));
    return;
  }
  if (e.pointerId !== rot.id) return;
  const dx = e.clientX - rot.x, dy = e.clientY - rot.y;
  if (!rot.moved) {
    if (Math.hypot(dx, dy) <= 4) return;      // still a click (see 'click' below)
    rot.moved = true;
    controls.dispatchEvent({ type: 'start' });
  }
  rot.x = e.clientX;
  rot.y = e.clientY;
  addSpin(dragRotation(dx, dy, e.shiftKey));
});
function rotEnd(e) {
  rot.pointers.delete(e.pointerId);
  rot.twist = null;
  if (e.pointerId === rot.id) {
    if (rot.moved) controls.dispatchEvent({ type: 'end' });
    rot.id = null;
  } else if (rot.pointers.size === 1 && e.pointerType === 'touch') {
    // The pinch is over and one finger is still down: it drags on from here.
    const [[id, [x, y]]] = rot.pointers;
    Object.assign(rot, { id, x, y, moved: true });
  }
}
rotEl.addEventListener('pointerup', rotEnd);
rotEl.addEventListener('pointercancel', rotEnd);

function viewNormal() {
  const u = sys.up || [0, 0, 1];
  return new THREE.Vector3(u[0], u[1], u[2]).normalize();
}

// ── Back: the camera before each deliberate jump ────────────────────────────
// A double-click or a search pushes where the camera was; Back flies there.
// Scroll and drag push nothing, so the history holds only jumps, and Orient
// and a system switch clear it -- the Plotly viewer's _sceneStack rules.
// A jump made mid-flight pushes where that flight was going, not the point
// it had reached, so Back lands on the body rather than short of it.
const viewHistory = [];
const HISTORY_MAX = 12;
// ── Following a body ────────────────────────────────────────────────────────
// A body the view was framed on (a double-click, a search, the info panel's
// button) is followed: as Play or the scrubber moves it, the camera and what
// it looks at move by as much, so the body stays where it was on the screen.
// Turning and zooming round it keep following; framing anything else, Orient,
// Back and a system switch let go.
let following = null;      // { b, at }: the body, and where it was when last followed
function follow(b) { following = b ? { b, at: b.obj.position.clone() } : null; }
const _moved = new THREE.Vector3();
function stepFollow() {
  if (!following) return;
  const p = following.b.obj.position;
  _moved.subVectors(p, following.at);
  if (!_moved.lengthSq()) return;
  following.at.copy(p);
  controls.target.add(_moved);
  camera.position.add(_moved);
  if (flight) for (const v of [flight.fromT, flight.toT, flight.fromP, flight.toP]) v.add(_moved);
}

function pushView() {
  const t = flight ? flight.toT : controls.target, p = flight ? flight.toP : camera.position;
  viewHistory.push({ t: t.clone(), p: p.clone(), up: camera.up.clone() });
  if (viewHistory.length > HISTORY_MAX) viewHistory.shift();
}
function goBack() {
  const v = viewHistory.pop();
  if (!v) return false;
  flyTo(v.t, v.p, v.up);
  return true;
}

// ── Showing and hiding a body or a line from the legend ─────────────────────
// A body's label is a child CSS2DObject, which the label renderer draws by
// its own visibility, not its parent's -- so both are set.
function setShown(obj, on) {
  obj.visible = on;
  // A label switched off for its own reasons (a rank tag) stays off.
  for (const c of obj.children) if (c.isCSS2DObject) c.visible = on && !c.userData.hidden;
}

// A line with an owner (a star's motion arrow) is shown when its line group
// is on and its owner is visible, so hiding a spectral class hides its arrows.
// A line drawn in a motion frame is shown only while that frame is chosen
// (the Galaxy Motion Type button): each arrow exists once per frame.  A line
// of an optional set (a photosynthesis ring) is shown only while its set is on.
const lineGroupsOff = new Set();
let motionFrame = null;
function refreshOwnedLines() {
  if (!world) return;
  const visible = new Map(bodies.map((b) => [b.data.name, b.obj.visible]));
  const past = trailsOn();
  // A scene with `pulses`: which act Play is in (null: today), and whose light is in flight.
  const act = pulse ? pulse.act : null;
  for (const o of world.children) {
    const u = o.userData;
    // A line of one act (the arrivals' yardsticks) is drawn only during it.
    if (u && u.act != null) { setShown(o, act === u.act); continue; }
    if (!u || !u.owner) continue;
    let inSet = !u.optional || optionalOn(u.optional);
    if (u.flight != null && pulse) {
      // A line of sight is also drawn while its body's light is on its way, in its own act.
      // The whole line is not drawn in the arrivals: its last light years are a line of their own.
      const flying = act === u.flight && pulse.flying.has(u.owner);
      inSet = u.optional ? (act !== 1 && (flying || inSet)) : flying;
    }
    setShown(o, !lineGroupsOff.has(u.group) && visible.get(u.owner) !== false
      && (!u.frame || (u.frame === motionFrame && !sys.awayFromNow))
      && inSet
      && (!u.trail || past));
  }
  if (pulse) placePulses();
  for (const m of bandMeshes) if (m.userData.owner) applyBand(m);
  // A cloud shows while its legend row is on and its optional set is; its
  // arrows also follow the motion frame and the Motion legend row.
  for (const c of clouds) {
    const shown = c.on && cloudInSet(c);
    c.pts.visible = shown;
    for (const [frame, l] of Object.entries(c.arrows)) {
      l.visible = shown && frame === motionFrame && !lineGroupsOff.has(c.data.motionGroup);
    }
    for (const [frame, l] of Object.entries(c.trails)) {
      l.visible = past && shown && frame === motionFrame && !lineGroupsOff.has(c.data.motionGroup);
    }
  }
}
function setMotionFrame(key) {
  motionFrame = key;
  if (sys.drift) setFrame(anim.frame);       // the stars move along the new frame's arrows
  refreshOwnedLines();
  ui.sync();
}

// Optional sets (Nearby Stellar Motion's High Star Count Systems): bodies a scene
// offers behind a button of their own, off until asked for, with the lines
// they own.  The choice is kept across a switch to another system and back,
// as the motion frame is.
// A set with `modes` (the Known objects: All, Excluding unconfirmed, Unconfirmed
// only) keeps the chosen mode's key as its state, false when off; its button
// steps through the modes and then back to off.
const optionalState = new Map();
function optionalOn(key) { return !!optionalState.get(key); }
function optionalModes(key) {
  const o = ((sys && sys.optionalSets) || []).find((x) => x.key === key);
  return (o && o.modes && o.modes.length) ? o.modes : null;
}
function optionalMode(key) {
  const m = optionalModes(key), v = optionalState.get(key);
  return m && v ? (m.find((x) => x.key === v) || m[0]) : null;
}
function nextOptional(key) {
  const m = optionalModes(key);
  if (!m) return !optionalOn(key);
  const i = m.findIndex((x) => x.key === optionalState.get(key));
  return i + 1 < m.length ? m[i + 1].key : false;
}
// A cloud shows in its set's mode when the mode names it, or names no clouds.
function cloudInSet(c) {
  const k = c.data.optional;
  if (!k) return true;
  if (!optionalOn(k)) return false;
  const mode = optionalMode(k);
  return !mode || !mode.clouds || mode.clouds.includes(c.data.key);
}
// A body of a set shows while the set is on -- or, when it names a `mode`, in
// that mode alone.
function bodyInSet(d) {
  if (!d.optional) return true;
  if (!optionalOn(d.optional)) return false;
  return !d.mode || optionalState.get(d.optional) === d.mode;
}
function applyOptional(key) {
  for (const b of bodies) {
    if (b.data.optional && (key === undefined || b.data.optional === key)) {
      setShown(b.obj, bodyInSet(b.data));
    }
  }
}
// A set declared `persist` is a preference rather than a state of the picture (whether a view
// plays its opening): it is remembered across visits, as the sky's switch is.
const OPTIONAL_PREF = 'sa3.set.';
function keptOptional(o) {
  try {
    const v = localStorage.getItem(OPTIONAL_PREF + o.key);
    return v === null ? !!o.default : v === 'on';
  } catch (e) { return !!o.default; }
}
function setOptional(key, on) {
  const m = optionalModes(key);
  if (m && on === true) on = m[0].key;          // "on" means the first mode
  if (m && on && !m.some((x) => x.key === on)) on = m[0].key;
  optionalState.set(key, on);
  if (((sys && sys.optionalSets) || []).some((o) => o.key === key && o.persist)) {
    try { localStorage.setItem(OPTIONAL_PREF + key, on ? 'on' : 'off'); } catch (e) { /* private mode */ }
  }
  applyOptional(key);
  if (key === HEATMAP_KEY) resolveBands();
  if (sys.altSize && key === sys.altSize.set) resizeMarkers();
  if (sys.tags && key === sys.tags.set) applyTags();
  if (sys.compress && key === sys.compress.set) applyCompress();
  if (sys.altGroup && key === sys.altGroup.set) {
    // The rows are other groups now: start from every body shown, as a fresh legend does.
    for (const b of bodies) setShown(b.obj, bodyInSet(b.data));
    recolour();
  }
  refreshOwnedLines();
  controls.maxDistance = zoomLimit();
  ui.relegend();          // the set's legend row is listed only while it is on
  ui.sync();
}
// How far out the camera may go: sixty half-widths of the system, or far
// enough to see a shown line that declares its `reach` (a reference orbit:
// Neptune's 30 AU round TRAPPIST-1, whose half-width is a tenth of an AU).
function zoomLimit() {
  let far = (sys.half || 1) * 60;
  for (const o of (world ? world.children : [])) {
    if (o.userData && o.userData.reach && o.visible) far = Math.max(far, o.userData.reach * 6);
  }
  return far;
}

// How far back shows a sphere of radius `r` whole.  `base` is the distance
// the caller has always used, right where the window's height is what limits
// the view; a window narrower than that (a phone held upright) is limited by
// its width, and the camera stands back until the width holds `r` too.  On a
// phone the height is what the bar and the dock leave of it.
const FIT_MARGIN = 0.92;      // of the scene's half-width, which is already padded by a tenth
function fitDistance(r, base) {
  const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
  let byHeight = base;
  if (COMPACT.matches) {
    const h = root.clientHeight || window.innerHeight, c = ui.chrome();
    byHeight = base * h / Math.max(h / 2, h - c.top - c.bottom);
  }
  return Math.max(byHeight, FIT_MARGIN * r / (tan * camera.aspect));
}
// The framing a resize repeats: Orient's or the opening view's, until the
// user moves the camera themselves (a drag, a pinch, a flight elsewhere).
let lastFraming = null;

// 'initial' opens on the figure's own three-quarter view; otherwise Orient
// looks straight down the band plane's normal, as the Plotly Orient does.
function orient(animate = true, mode = 'above', keepHistory = false) {
  const half = sys.half || 1;
  controls.maxDistance = zoomLimit();
  const n = viewNormal();
  let pos;
  if (mode === 'initial') {
    const e = new THREE.Vector3(sys.eye[0], sys.eye[1], sys.eye[2]);
    // Plotly's eye is in units of the box half-width; a little further back
    // keeps an eccentric outer orbit (Planet Nine) inside the frame.
    pos = e.clone().normalize().multiplyScalar(fitDistance(half, e.length() * half * 1.3));
  } else {
    // A hair off the normal: a camera exactly along `up` has no defined roll.
    const side = Math.abs(n.z) < 0.9 ? new THREE.Vector3(0, 0, 1) : new THREE.Vector3(1, 0, 0);
    pos = n.clone().multiplyScalar(fitDistance(half, half * 2.4)).addScaledVector(side.cross(n).normalize(), half * 1e-3);
  }
  if (!keepHistory) viewHistory.length = 0;
  const again = () => orient(false, mode, true);
  if (animate) { flyTo(new THREE.Vector3(), pos, n); lastFraming = again; return; }
  following = null;
  camera.up.copy(n);
  controls.target.set(0, 0, 0);
  camera.position.copy(pos);
  controls.update();
  lastFraming = again;
}

// Double-click framing: the same zoom_half_au the Plotly viewer uses, which
// holds a planet's moons (or a star's inner system) in view.
function frameBody(b) {
  revealBody(b);
  pushView();
  const { p, half } = bodyFrame(b);
  const dir = camera.position.clone().sub(controls.target).normalize();
  flyTo(p, p.clone().addScaledVector(dir, fitDistance(half, half * 2.2)));
  follow(b);
  ui.toast(b.data.name);
  ui.showInfo(b.data.name);
}

// Found by search while hidden from the legend: show it, since framing a
// body nobody can see is not an answer.  One of an optional set that is off
// turns its set on: the button then says what is showing.
function revealBody(b) {
  if (b.data.optional && !bodyInSet(b.data)) setOptional(b.data.optional, b.data.mode || true);
  if (b.cloud && !cloudInSet(b.cloud)) setOptional(b.data.optional, true);
  if (b.cloud) {
    if (!b.cloud.on) { b.cloud.on = true; refreshOwnedLines(); ui.sync(); }
    cloudInfo(b);
  } else if (!b.obj.visible) { setShown(b.obj, true); refreshOwnedLines(); ui.sync(); }
}

// Where a body is, and the half-width that frames it.  zoom_half is in the
// scene's own units (light years in a view); zoom_half_au is what every star
// system's bodies carry.
function bodyFrame(b) {
  const info = infoFor(b.data.name);
  const p = b.obj.position.clone();
  let half = (info && (info.zoom_half || info.zoom_half_au)) || Math.max(p.length() * 0.01, 1e-3);
  if (compressOn() && b.at) {
    // The same stretch of true distance, as it is drawn out here.
    const r = b.at.length();
    half = Math.max(squashR(r + half) - squashR(r), (sys.half || 1) * 0.01);
  }
  return { p, half };
}

// Frame a set of objects -- a band's rings, an orbit -- by their combined
// bounding box, since none of them has a zoom_half_au of its own.
function frameObjects(objs, label) {
  const box = new THREE.Box3();
  for (const o of objs) box.expandByObject(o);
  if (box.isEmpty()) return;
  pushView();
  const c = box.getCenter(new THREE.Vector3());
  const half = Math.max(box.getSize(new THREE.Vector3()).length() / 2, 1e-5);
  const dir = camera.position.clone().sub(controls.target).normalize();
  flyTo(c, c.clone().addScaledVector(dir, fitDistance(half, half * 2.6)));
  ui.toast(label);
}

// ── Search ──────────────────────────────────────────────────────────────────
// The Plotly viewer's two passes, ranked by the same shared _nameMatches:
// bodies first, so "Jupiter" finds the planet rather than its orbit; then
// bands, then orbits and coils.  A band found by name is switched on if it
// was off -- framing a ring nobody can see is not an answer -- and only that
// band, not every band in the system.
function search(query) {
  const q = String(query || '').trim();
  const K = window.SABandKit;
  if (!q || !K) return false;
  const hitB = K.nameMatches(bodies.map((b) => b.data.name), q);
  if (hitB.length) { frameBody(bodies[hitB[0]]); return true; }
  // A body's other names ("Capella", "Luyten's Star"), shipped in its info entry.
  const aka = [];
  bodies.forEach((b, i) => ((infoFor(b.data.name) || {}).aka || []).forEach((n) => aka.push([n, i])));
  const hitA = K.nameMatches(aka.map((a) => a[0]), q);
  if (hitA.length) { frameBody(bodies[aka[hitA[0]][1]]); return true; }
  for (const c of clouds) {
    const hitC = K.nameMatches(c.data.info.map((r) => r[0]), q);
    if (hitC.length) { frameBody(cloudPoint(c, hitC[0])); return true; }
  }

  const hitR = K.nameMatches(bandMeshes.map((m) => m.userData.name), q);
  if (hitR.length) {
    const ms = hitR.map((i) => bandMeshes[i]);
    for (const m of ms) { m.userData.on = true; applyBand(m); }
    if (multiStar()) resolveBands();
    ui.sync();
    const drawn = ms.filter((m) => m.userData.hasRing);
    if (!drawn.length) {
      ui.toast(`${ms[0].userData.name}: no liquid phase at this pressure`, false);
      return true;
    }
    frameObjects(drawn, ms[0].userData.name);
    return true;
  }

  const lines = world.children.filter((o) => o.userData && o.userData.name
    && !o.isPoints && !bandMeshes.includes(o));
  const hitL = K.nameMatches(lines.map((o) => o.userData.name), q);
  if (hitL.length) {
    // A ring of an optional set that is off, or of a legend row turned off,
    // is switched on first: framing a line nobody can see is not an answer.
    for (const i of hitL) {
      const u = lines[i].userData;
      if (u.optional && !optionalOn(u.optional)) setOptional(u.optional, true);
      if (u.compressOnly && !compressOn()) setOptional(sys.compress.set, true);
      if (u.group && lineGroupsOff.has(u.group)) { lineGroupsOff.delete(u.group); refreshOwnedLines(); ui.sync(); }
    }
    frameObjects(hitL.map((i) => lines[i]), lines[hitL[0]].userData.name);
    return true;
  }
  ui.toast(`No match for “${q}”`, false);
  return false;
}

// ── Picking, in screen space ────────────────────────────────────────────────
// Bodies are drawn a fixed number of pixels wide at every distance, so a
// world-space pick radius would be wrong at every zoom but one.
const _v = new THREE.Vector3();
function pick(clientX, clientY) {
  const r = renderer.domElement.getBoundingClientRect();
  let best = null, bd = PICK_PX;
  for (const b of bodies) {
    if (!b.obj.visible) continue;
    // Behind the camera?  Judged in view space: with near and far 1e14
    // apart, projected depth rounds to 1 for everything in the scene.
    _v.copy(b.obj.position).applyMatrix4(camera.matrixWorldInverse);
    if (_v.z >= 0) continue;
    _v.copy(b.obj.position).project(camera);
    const x = (_v.x + 1) / 2 * r.width + r.left, y = (1 - _v.y) / 2 * r.height + r.top;
    const d = Math.hypot(x - clientX, y - clientY);
    if (d < bd) { bd = d; best = b; }
  }
  for (const c of clouds) {
    if (!c.pts.visible) continue;
    const P = c.pts.geometry.attributes.position.array;   // where Play has moved them
    for (let i = 0; i < P.length; i += 3) {
      _v.set(P[i], P[i + 1], P[i + 2]).applyMatrix4(camera.matrixWorldInverse);
      if (_v.z >= 0) continue;
      _v.set(P[i], P[i + 1], P[i + 2]).project(camera);
      const x = (_v.x + 1) / 2 * r.width + r.left, y = (1 - _v.y) / 2 * r.height + r.top;
      const d = Math.hypot(x - clientX, y - clientY);
      if (d < bd) { bd = d; best = cloudPoint(c, i / 3); }
    }
  }
  return best;
}

// One point of a cloud, shaped like a body for pick, hover, search and framing.
function cloudPoint(c, i) {
  const P = c.pts.geometry.attributes.position.array;
  return { cloud: c, index: i, data: { name: c.data.info[i][0], optional: c.data.optional },
           obj: { position: new THREE.Vector3(P[3 * i], P[3 * i + 1], P[3 * i + 2]), visible: true } };
}

// A cloud point's Sources: its link template (star_motion.known_cloud, built
// by Python so every URL format lives in star_sources.py) with the point's own
// ids swapped in for the template's slots -- raw in a label, encoded in a URL.
function cloudSources(C, ids) {
  const tmpl = (C.linkTemplates || [])[ids.t] || [];
  const fill = (str, enc) => {
    for (const [k, slot] of Object.entries(C.idSlots || {})) {
      const id = ids[k] || '';
      str = str.split(enc ? encodeURIComponent(slot) : slot).join(enc ? encodeURIComponent(id) : id);
    }
    return str;
  };
  return tmpl.map(([label, url]) => [fill(label, false), fill(url, true)]);
}

// A cloud point's info panel, built from its compact row the first time it is
// opened: [name, distance, l, b, speed, motion l, motion b, RV, pm mas/yr, source,
// link template, Gaia DR3 id, SIMBAD id, CNS5 id, existence].
function cloudInfo(b) {
  const C = b.cloud.data;
  const [name, d, l, bb, v, ml, mb, rv, pm, si, ti, gaia, simbad, cns5, ei] = C.info[b.index];
  // Beside the view's own entries, where it has them (infoFor).
  const table = sys.info || (window._SA_BODY_INFO = window._SA_BODY_INFO || {});
  if (table[name]) return;
  const f = (x, n) => x.toFixed(n);
  const sgn = (x, n) => (x >= 0 ? '+' : '') + x.toFixed(n);
  const verdict = (C.existence || [])[ei] || '';
  const fid = /fidelity_v2 ([\d.]+)/.exec(verdict);
  const rows = C.slug
    ? [[C.slug[0], C.slug[1], fid ? `fidelity_v2 ${fid[1]} (Rybizki et al. 2022): its Gaia astrometry is `
        + 'probably spurious, and no other catalog lists it' : 'no other catalog lists it']]
    : [];
  rows.push(['Classification', 'not yet classified', 'Known within 100ly tab'],
            ['Distance', d == null ? 'no data' : `${f(d, 2)} ly (${f(d / 3.261563777, 2)} pc)`, ''],
            ['Galactic position', l == null ? 'no data' : `l ${f(l, 2)}°, b ${sgn(bb, 2)}°`, '']);
  if (v != null) {
    const r = Math.PI / 180;
    const u = [Math.cos(mb * r) * Math.cos(ml * r), Math.cos(mb * r) * Math.sin(ml * r), Math.sin(mb * r)];
    const uvw = u.map((c) => c * v);
    const lsr = uvw.map((c, k) => c + C.sunPeculiar[k]);
    const sl = Math.hypot(lsr[0], lsr[1], lsr[2]);
    const ll = ((Math.atan2(lsr[1], lsr[0]) / r) + 360) % 360;
    rows.push(['Speed', `${f(v, 2)} km/s`, 'relative to the Sun'],
              ['Direction of motion', `toward l ${f(ml, 2)}°, b ${sgn(mb, 2)}°`, ''],
              ['U, V, W', uvw.map((c) => sgn(c, 1)).join(', ') + ' km/s',
               'toward the galactic centre, along rotation, to the north pole'],
              ['Speed (LSR)', `${f(sl, 2)} km/s`, 'relative to the local standard of rest'],
              ['Direction (LSR)', `toward l ${f(ll, 2)}°, b ${sgn(Math.asin(lsr[2] / sl) / r, 2)}°`, ''],
              [`Travel in ${C.arrowYears.toLocaleString('en-US')} yr`,
               `${f(v * C.lyPerKms, 2)} ly (${f(sl * C.lyPerKms, 2)} ly LSR)`, 'the length of its arrow']);
  } else {
    rows.push(['Speed', 'no data', rv == null ? 'no radial velocity on file' : 'not computed']);
  }
  rows.push(['Radial velocity', rv == null ? 'no data' : `${sgn(rv, 2)} km/s`, rv == null ? '' : 'positive = receding'],
            ['Proper motion', pm == null ? 'no data' : `${f(pm, 1)} mas/yr`, '']);
  if (C.sources[si]) rows.push(['Kinematics source', C.sources[si], '']);
  table[name] = { rows, zoom_half: C.zoomHalf,
                                 sources: cloudSources(C, { t: ti, gaia, simbad, cns5 }) };
}

renderer.domElement.addEventListener('dblclick', (e) => {
  if (performance.now() - tappedTwice < DOUBLE_TAP_GUARD_MS) return;     // a double tap, framed already
  const b = pick(e.clientX, e.clientY);
  if (b) frameBody(b);
});
// A double tap on a body frames it, as a double-click does and as a search for it would
// (frameBody).  The browser's own dblclick is not enough on a phone, for two reasons:
//  - the first tap opens the info panel, which on a phone lies along the bottom and can cover
//    the body, so the second tap lands on the panel and never reaches the scene;
//  - not every phone browser sends dblclick for two taps on an element that takes its own
//    touches (touch-action: none, which the camera controls need).
// So two taps are counted here, from the pointer events: the first on the scene, the second
// within DOUBLE_TAP_MS and DOUBLE_TAP_PX of it, on the scene or on the panel's own surface (not
// on one of its buttons or links).  The body is the one the first tap picked.  A finger that
// moved, stayed down, or had another beside it (a drag, a long press, a pinch) is not a tap.
const DOUBLE_TAP_MS = 350, DOUBLE_TAP_PX = 30, TAP_MOVE_PX = 10, TAP_HELD_MS = 500;
const DOUBLE_TAP_GUARD_MS = 700;
let tapDown = null, lastTap = null, tappedTwice = -Infinity;
function tapOnPanel(t) {
  return !!(t && t.closest && t.closest('#_sa_info_panel') && !t.closest('button, a, summary, input, select'));
}
document.addEventListener('pointerdown', (e) => {
  if (e.pointerType !== 'touch') return;
  if (!e.isPrimary) { tapDown = null; lastTap = null; return; }      // a second finger: a pinch
  tapDown = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now() };
}, true);
document.addEventListener('pointercancel', () => { tapDown = null; lastTap = null; }, true);
document.addEventListener('pointerup', (e) => {
  if (e.pointerType !== 'touch') return;
  const d = tapDown, now = performance.now();
  tapDown = null;
  if (!d || d.id !== e.pointerId || now - d.t > TAP_HELD_MS
      || Math.hypot(e.clientX - d.x, e.clientY - d.y) > TAP_MOVE_PX) { lastTap = null; return; }
  const onScene = e.target === renderer.domElement;
  const first = lastTap;
  lastTap = null;
  if (first && now - first.t <= DOUBLE_TAP_MS && (onScene || tapOnPanel(e.target))
      && Math.hypot(e.clientX - first.x, e.clientY - first.y) <= DOUBLE_TAP_PX) {
    const b = first.b || (onScene ? pick(e.clientX, e.clientY) : null);
    if (b && (b.cloud || b.obj.visible)) { tappedTwice = now; frameBody(b); }
    return;
  }
  if (onScene) lastTap = { x: e.clientX, y: e.clientY, t: now, b: pick(e.clientX, e.clientY) };
}, true);
// A single click on a body opens its info panel where the camera is; a
// double-click also flies to it.  A click that ends a drag is a drag.
let pressedAt = null;
renderer.domElement.addEventListener('pointerdown', (e) => { pressedAt = [e.clientX, e.clientY]; });
renderer.domElement.addEventListener('click', (e) => {
  if (pressedAt && Math.hypot(e.clientX - pressedAt[0], e.clientY - pressedAt[1]) > 4) return;
  const b = pick(e.clientX, e.clientY);
  if (b && b.cloud) cloudInfo(b);
  // A tap on nothing puts the panel away: a phone has no other way to say so.
  if (b) ui.showInfo(b.data.name); else ui.hideInfo(400);
});
renderer.domElement.addEventListener('pointermove', (e) => {
  const b = pick(e.clientX, e.clientY);
  ui.hover(b, e.clientX, e.clientY);
});
// A user's own drag or wheel cancels a flight rather than fighting it, and
// puts the info panel away -- but not in the first 800 ms, or the flight a
// double-click starts would close the panel it just opened.
controls.addEventListener('start', () => {
  flight = null;
  lastFraming = null;
  ui.hideInfo(800);
});

// ── Bands ───────────────────────────────────────────────────────────────────
function solventBands() { return bandMeshes.filter((m) => m.userData.solvent); }

// A mesh with an owner (a galaxy's outline) is drawn only while its owner is.
function ownerShown(m) {
  const name = m.userData.owner;
  if (!name) return true;
  // One of an optional set (a burst's jets) is drawn only while that set is on too.
  if (m.userData.optional && !optionalOn(m.userData.optional)) return false;
  const b = bodies.find((x) => x.data.name === name);
  return !b || b.obj.visible;
}
function applyBand(m) { m.visible = !!(m.userData.on && m.userData.hasRing && ownerShown(m)); }

// Replace a band's ring.  `pos` is absolute AU, flat; `index` flat triangles.
// Empty means no liquid phase: the mesh stays, with nothing in it.
function setRing(mesh, pos, index) {
  mesh.geometry.dispose();
  const geo = new THREE.BufferGeometry();
  if (pos && pos.length) {
    const meta = mesh.userData.meta;
    const { local, centre } = rebased(pos, meta && meta.centre);
    geo.setAttribute('position', new THREE.BufferAttribute(local, 3));
    geo.setIndex(Array.from(index, (v) => v | 0));
    mesh.userData.home.copy(centre);
    mesh.userData.hasRing = true;
  } else {
    mesh.userData.home.set(0, 0, 0);
    mesh.userData.hasRing = false;
  }
  mesh.geometry = geo;
  placeBand(mesh);
}

// Where a band sits now: where it was built (`home`, around its star at
// frame 0), plus however far its star has moved since.  A band with no star
// to follow -- a belt, a primary at the origin -- stays at home.
function placeBand(mesh) {
  const u = mesh.userData, f = u.follow;
  mesh.position.copy(u.home);
  if (f) mesh.position.add(f.body.position).sub(f.start);
}

// 'On', 'Some', 'Off', read back off the bands rather than remembered, so a
// band switched on from its legend row cannot leave the button lying.
function bandState() {
  const s = solventBands();
  const on = s.filter((m) => m.userData.on).length;
  return !s.length ? 'None' : (on === 0 ? 'Off' : (on === s.length ? 'On' : 'Some'));
}
function setBands(on) {
  for (const m of solventBands()) { m.userData.on = on; applyBand(m); }
  if (on && multiStar()) resolveBands();
  ui.sync();
}
function setGroup(group, on) {
  for (const m of bandMeshes) {
    if (m.userData.group === group) { m.userData.on = on; applyBand(m); }
  }
  if (on && multiStar()) resolveBands();
  ui.sync();
}
// One solvent's band round every star: the legend's row for it while the
// legend is condensed (buildLegend).
function solventKey(m) { return (m.userData.solvent && m.userData.meta && m.userData.meta.solvent) || null; }
function setSolvent(solvent, on) {
  for (const m of solventBands()) {
    if (solventKey(m) === solvent) { m.userData.on = on; applyBand(m); }
  }
  if (on && multiStar()) resolveBands();
  ui.sync();
}
// The legend lists a solvent once for all its stars where that is fewer rows
// than once per star: more band stacks than solvents.  "Enable per-body
// solvents" (a legend row) undoes it, and is kept across a system switch.
let perBodyBands = false;
function bandsCondense() {
  const listed = bandMeshes.filter((m) => solventKey(m) && m.userData.legend);
  return new Set(listed.map((m) => m.userData.group)).size > new Set(listed.map(solventKey)).size;
}

// ── More than one star, and the third dimension ─────────────────────────────
// Every band-bearing star lights every band (band_kit.js, "More than one
// star"), so where a companion is close enough a band is bent out of round --
// and, since the stars move, it is solved again as they do.  Only the bands
// that are switched on are kept current during playback; switching one on
// solves it there and then.
//
// "Enable 3D Heatmap" (Even more features) draws each band as the two closed
// surfaces it lies between instead of the flat slice through them: spheres
// round a lone star, bulged toward a companion otherwise.  It is the same
// mesh with other geometry, so the Bands button, the legend rows, the sliders
// and the star it follows all work as they do flat.
const HEATMAP_KEY = 'heatmap3d';
const SHELL_GRID = { lone: [48, 24], solved: [36, 18] };   // longitudes, latitudes
const SHELL_OPACITY = 0.5;       // of the flat band's: a shell is seen through twice
const LIVE_MIN_MS = 33;          // at most this often during playback...
const LIVE_COST = 3;             // ...and never more than a third of the time
const live = { last: 0, cost: 0, timer: 0 };

function heatmapOn() { return optionalOn(HEATMAP_KEY); }

function bandSourcesNow(K, s) {
  const src = K.bandSources(s.map((m) => m.userData.meta));
  // The kit reads each star where its bands were built, at frame 0; here the
  // stars are wherever playback has put them.
  s.forEach((m, k) => {
    const f = m.userData.follow, own = src.own[k];
    if (f && own >= 0) {
      const p = f.body.position;
      src.sources[own][0] = p.x; src.sources[own][1] = p.y; src.sources[own][2] = p.z;
    }
  });
  return src;
}

function multiStar() {
  const K = window.SABandKit;
  if (!K || !sys) return false;
  if (sys._multiStar === undefined) {
    const s = solventBands().filter((m) => m.userData.meta);
    sys._multiStar = K.bandSources(s.map((m) => m.userData.meta)).sources.length > 1;
  }
  return sys._multiStar;
}

// Solve every band again at the panel's values: a band was switched on, or
// the heatmap was.
function resolveBands() {
  const v = ui.bandValues();
  if (v) recomputeBands(v.P, v.A, v.G);
}

// Playback has moved the stars.  Solving costs a few milliseconds a system,
// so it is rationed, with one more solve owed once the motion stops.
function liveBands() {
  clearTimeout(live.timer);
  if (!bandMeshes.length || !multiStar()) return;
  const now = performance.now();
  if (now - live.last < Math.max(LIVE_MIN_MS, LIVE_COST * live.cost)) {
    live.timer = setTimeout(liveBands, LIVE_MIN_MS);
    return;
  }
  const v = ui.bandValues();
  if (!v) return;
  recomputeBands(v.P, v.A, v.G, true);
  live.last = performance.now();
  live.cost = live.last - now;
}

// Rebuild every solvent band at pressure P (bar), albedo A and greenhouse
// offset G (K), through band_kit.js -- the same functions the Plotly viewer's
// sliders call, so the two cannot disagree about where a band is.
//
// `liveOnly` is the pass playback makes as the stars move: only bands that
// are switched on, and none that was a plain circle and still is.
function recomputeBands(P, A, G, liveOnly) {
  const K = window.SABandKit, C = K && K.bandConst();
  if (!C) return;
  const s = solventBands().filter((m) => m.userData.meta);
  if (!s.length) return;
  const metas = s.map((m) => m.userData.meta);
  const radii = metas.map((meta) => K.bandRadiiAU(meta, P, A, G));
  const outer = radii.map((r) => (r ? r[1] : 0)), inner = radii.map((r) => (r ? r[0] : 0));
  const offsets = K.stackOffsetsByCentre(metas, outer, inner);
  const src = bandSourcesNow(K, s), solid = heatmapOn();
  s.forEach((m, k) => {
    const meta = metas[k], u = m.userData, normal = meta.normal || [0, 0, 1];
    if (liveOnly && !u.on) return;
    if (!liveOnly) u.name = K.bandName(meta, P) || u.name;
    m.material.opacity = u.opacity * (solid ? SHELL_OPACITY : 1);
    if (!radii[k]) {
      if (!liveOnly) setRing(m, [], []);
    } else {
      // The outline also says whether a companion matters to this band at
      // all; where none does, it is its own circle (or sphere) and stays so.
      const ol = K.bandOutline(src.own[k], src.sources, normal, radii[k][0], radii[k][1],
                               solid ? 4 : C.ring_pts);
      if (liveOnly && !ol && u.round) return;
      let r;
      if (solid) {
        const grid = ol ? SHELL_GRID.solved : SHELL_GRID.lone;
        r = K.shellMesh(ol ? src.own[k] : -1, src.sources, normal, radii[k][0], radii[k][1],
                        grid[0], grid[1], meta.centre);
      } else if (ol) {
        r = K.outlineMesh(ol[0], ol[1], normal, offsets[k], meta.centre);
      } else {
        r = K.ringMesh(radii[k][0], radii[k][1], normal, offsets[k], C.ring_pts, meta.centre);
      }
      const n = r.x.length, pos = new Array(n * 3), idx = new Array(r.i.length * 3);
      for (let i = 0; i < n; i++) { pos[3 * i] = r.x[i]; pos[3 * i + 1] = r.y[i]; pos[3 * i + 2] = r.z[i]; }
      for (let t = 0; t < r.i.length; t++) { idx[3 * t] = r.i[t]; idx[3 * t + 1] = r.j[t]; idx[3 * t + 2] = r.k[t]; }
      setRing(m, pos, idx);
      u.round = !ol;
    }
    applyBand(m);
  });
  if (!liveOnly) ui.sync();
}

// ── Music ───────────────────────────────────────────────────────────────────
// The web app's music (docs/architecture/web-app.md, "Music"; hybrasil/web/music/): one track of
// SA3_MUSIC's, looping, from the moment the intro's map has faded -- or, where no map plays (a
// reload, back/forward, reduced motion), once the first scene is up -- and on through every system
// opened after, since opening one never reloads the page.  Each file ends at the loop point
// (make_music.py), so `loop` is all the looping there is.  Off is remembered across visits, as the
// sky's switch is, and so is a track once one is picked; until then each visit draws one at random.
// Most browsers hold a page's sound until the page has been clicked or a key pressed: there the
// music starts at the first of either.  ?intro=0 (the browser tests) starts with it off.
// An embedded page (?embed=1, a chat panel) has none and no control for it: it is a figure in
// someone else's page, and a click on it must not start a sound there.
const MUSIC = !EMBED && window.SA3_MUSIC && window.SA3_MUSIC.tracks && window.SA3_MUSIC.tracks.length
  ? window.SA3_MUSIC : null;
const MUSIC_PREF = 'sa3.music', MUSIC_TRACK_PREF = 'sa3.music.track';
const INTRO_OFF = /(^|[?&])intro=0(&|$)/.test(location.search);
const music = (() => {
  const self = { available: !!MUSIC, onchange() {}, own: null, on: () => false, track: () => null,
                 element: () => null, state: () => null, start() {}, setOn() {}, pick() {} };
  if (!MUSIC) return self;
  const read = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const write = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } };
  const audio = new Audio();
  audio.loop = true;
  audio.preload = 'none';       // nothing is fetched until it is to play: off costs no download
  const kept = MUSIC.tracks.find((t) => t.key === read(MUSIC_TRACK_PREF));
  let track = kept || MUSIC.tracks[Math.floor(Math.random() * MUSIC.tracks.length)];
  let on = read(MUSIC_PREF) !== 'off' && !INTRO_OFF;
  let due = false;              // the intro has gone: it may sound
  let held = false;             // the browser refused: waiting for a click or a key
  let loaded = null;            // the track the element holds
  let seekTo = 0;               // where a newly picked track takes over from the last
  let swapping = false;         // the element is between two tracks, not paused by anyone

  audio.addEventListener('loadedmetadata', () => { if (seekTo > 0) audio.currentTime = seekTo; seekTo = 0; });
  // Paused or started from outside (a media key, a headset, a phone call): the icon says what is
  // so.  Only the icon and the dropdown write the remembered setting.
  audio.addEventListener('pause', () => { if (on && !swapping) { on = false; self.onchange(); } });
  audio.addEventListener('play', () => { if (!on) { on = true; due = true; self.onchange(); } });

  function load() {
    if (loaded === track) return;
    // The tracks are one piece, bar for bar: the new one carries on where the last had got to.
    seekTo = loaded ? (audio.currentTime % MUSIC.loop_seconds) || 0 : 0;
    swapping = !audio.paused;
    loaded = track;
    audio.src = track.url;
    if (navigator.mediaSession && window.MediaMetadata) {
      navigator.mediaSession.metadata = new MediaMetadata({ title: track.label, artist: MUSIC.artist });
    }
  }
  // The gestures a browser takes as the visitor's own (HTML, "activation triggering input event").
  const GESTURES = ['pointerdown', 'pointerup', 'keydown', 'touchend', 'click'];
  function hold(yes) {
    if (held === yes) return;
    held = yes;
    for (const ev of GESTURES) window[yes ? 'addEventListener' : 'removeEventListener'](ev, gesture, true);
  }
  // Not a gesture on the music's own control: that click says what it wants itself.
  function gesture(ev) { if (!(self.own && ev.target instanceof Node && self.own.contains(ev.target))) play(); }
  function play() {
    if (!on || !due) { hold(false); return; }
    load();
    const mine = track;
    audio.play().then(() => { swapping = false; hold(false); self.onchange(); }, (e) => {
      swapping = false;
      if (e && e.name === 'NotAllowedError') { if (on && due) hold(true); }
      else if (!e || e.name !== 'AbortError') {       // the file did not come, or cannot be played
        console.warn('music:', e);
        if (track === mine) on = false;
      }
      self.onchange();
    });
  }

  return Object.assign(self, {
    on: () => on,
    track: () => track,
    element: () => audio,
    state: () => ({ on, due, held, playing: !audio.paused, track: track.key, picked: !!read(MUSIC_TRACK_PREF),
                    remembered: read(MUSIC_PREF), time: audio.currentTime, duration: audio.duration,
                    loop: audio.loop, src: audio.currentSrc || audio.src }),
    // The intro's map has gone (or there was none): play, if it is on.
    start() { due = true; play(); },
    // The icon: off stays off across visits until it is switched on again.
    setOn(yes) {
      on = !!yes;
      write(MUSIC_PREF, on ? 'on' : 'off');
      if (on) { due = true; play(); } else { hold(false); audio.pause(); }
      self.onchange();
    },
    // The dropdown: that track from now on, and playing -- a pick is a wish to hear it.
    pick(key) {
      const t = MUSIC.tracks.find((x) => x.key === key);
      if (!t) return;
      write(MUSIC_TRACK_PREF, t.key);
      write(MUSIC_PREF, 'on');
      track = t; on = true; due = true;
      play();
      self.onchange();
    },
  });
})();

// ── UI ──────────────────────────────────────────────────────────────────────
const ui = (() => {
  const css = 'background:#111130;color:#aaddff;border:1px solid #333366;border-radius:4px;'
            + 'padding:4px 10px;font-family:monospace;font-size:12px;cursor:pointer;';
  // A phone's browser bars come and go: dvh is the height that is showing now.
  const VH = window.CSS && CSS.supports && CSS.supports('height', '1dvh') ? 'dvh' : 'vh';
  const MENU_MAX_H = `calc(100${VH} - 120px)`;
  const bar = document.createElement('div');
  bar.id = 'sa3-bar';
  // Above the legend and panels (10), so the system dropdown drops over them.
  // Clear of a notch or a rounded corner: never less than the usual 8 px.
  Object.assign(bar.style, { position: 'absolute', top: 'max(8px, env(safe-area-inset-top))',
    left: 'max(8px, env(safe-area-inset-left))', right: 'max(8px, env(safe-area-inset-right))',
    display: 'flex', flexWrap: 'wrap', gap: '6px', alignItems: 'center', zIndex: 12 });
  root.appendChild(bar);
  bar.style.touchAction = 'manipulation';
  // Playback has the bottom edge to itself, on every screen: Play, the time
  // range, a scrubber as wide as the window and the date.  It is over every
  // panel (the info panel is 9997), so nothing can cover Play, and under a
  // dialog.  Hidden where there is nothing to play.
  const DOCK_Z = '9999';
  const dock = document.createElement('div');
  dock.id = 'sa3-dock';
  Object.assign(dock.style, { position: 'absolute', left: '0', right: '0', bottom: '0',
    display: 'none', flexWrap: 'nowrap', gap: '8px', alignItems: 'center', boxSizing: 'border-box',
    padding: '14px max(8px, env(safe-area-inset-right)) max(6px, env(safe-area-inset-bottom)) '
      + 'max(8px, env(safe-area-inset-left))',
    background: 'linear-gradient(rgba(6,6,24,0), rgba(6,6,24,0.88) 45%)',
    touchAction: 'manipulation', zIndex: DOCK_Z });
  root.appendChild(dock);
  const btn = (text, onClick) => {
    const b = document.createElement('button'); b.textContent = text; b.style.cssText = css;
    b.addEventListener('click', onClick); bar.appendChild(b); return b;
  };
  const orientBtn = btn('⦿  Orient', () => orient(true, 'above'));
  const backBtn = btn('◁  Back', () => {
    if (!goBack()) toast('Already at the widest view', false);
  });
  backBtn.title = 'Return to the view before the last double-click or search';
  // Anything short of all-on switches everything on: the button is a way out
  // of a mess of individually toggled bands, not another one.
  const bandsBtn = btn('◎  Bands: Off', () => setBands(bandState() !== 'On'));
  // In a scene with motion frames (Nearby Stellar Motion) this takes the Bands
  // button's place -- such a scene has no bands -- and steps through them.
  const frameBtn = btn('⇢', () => {
    const opts = sys.motionFrames.options;
    const i = opts.findIndex((o) => o.key === motionFrame);
    setMotionFrame(opts[(i + 1) % opts.length].key);
  });
  frameBtn.title = 'Which frame the motion arrows are measured in: the Sun, or the '
    + 'local standard of rest (the mean motion of stars near the Sun)';
  // One button per optional set the scene declares with no `menu`, made
  // when first needed and hidden in a scene without that set.
  const optWrap = document.createElement('span');
  optWrap.style.display = 'contents';
  bar.appendChild(optWrap);
  const optBtns = new Map();
  const SKY_TITLE = 'The Milky Way behind the system, turned so the galactic-centre arrow points at its centre';
  const SKY_FAR_TITLE = 'The Milky Way as the Sun sees it, behind the map. For looks: this map reaches beyond the Milky Way, where no such sky is seen';
  const skyBtn = btn('✦  Sky: On', () => setSky(!skyOn()));
  skyBtn.title = SKY_TITLE;
  if (!SKY_URL) skyBtn.style.display = 'none';
  // A dropdown of tick boxes, one per optional set, built like the More Modeled
  // Systems dropdown and hidden in a scene that gives it no rows.  `sync(sets,
  // menu)` fills it: `menu.label` is the button's text, `menu.base` a ticked,
  // fixed first row naming what is always drawn, and `menu.all` a last row that
  // ticks every box (or, with all ticked, clears them).  A set with modes steps
  // through them and then off (nextOptional).
  // sync() runs on every played frame (the render loop), so it must leave a row where it is:
  // a row taken out of its box and put back between a press and its release gets no click, and
  // for as long as Play ran no switch in these menus answered.  Rows are moved only when the
  // box's order is not the scene's, and a row's text only when it has changed.
  const setMenus = [];
  const setText = (el, text) => { if (el.textContent !== text) el.textContent = text; };
  function setMenu(parent) {
    const wrap = document.createElement('span');
    wrap.style.cssText = 'position:relative;display:inline-block';
    parent.appendChild(wrap);
    const button = document.createElement('button');
    button.style.cssText = css;
    button.setAttribute('aria-haspopup', 'menu');
    button.setAttribute('aria-expanded', 'false');
    wrap.appendChild(button);
    const box = document.createElement('div');
    box.setAttribute('role', 'menu');
    box.style.cssText = 'position:absolute;top:calc(100% + 4px);left:0;width:300px;max-width:calc(100vw - 16px);'
      + `max-height:${MENU_MAX_H};overflow-y:auto;`
      + 'box-sizing:border-box;display:none;flex-direction:column;gap:6px;z-index:20;'
      + 'background:rgba(10,10,30,0.97);border:1px solid #333366;border-radius:4px;'
      + 'padding:6px;box-shadow:0 6px 18px rgba(0,0,0,0.5)';
    wrap.appendChild(box);
    const rows = new Map();
    let open = false, shown = [];
    const row = (role) => {
      const b = document.createElement('button');
      b.style.cssText = css + 'text-align:left;';
      b.setAttribute('role', role);
      return b;
    };
    const baseRow = row('menuitemcheckbox'), allRow = row('menuitemcheckbox');
    baseRow.dataset.row = 'base'; allRow.dataset.row = 'all';
    baseRow.disabled = true;
    baseRow.setAttribute('aria-checked', 'true');
    baseRow.setAttribute('aria-disabled', 'true');
    baseRow.style.cssText += 'cursor:default;opacity:0.75;';
    allRow.addEventListener('click', () => {
      const on = !shown.every((o) => optionalOn(o.key));
      for (const o of shown) if (optionalOn(o.key) !== on) setOptional(o.key, on);
    });
    function setOpen(on) {
      if (open === on) return;
      open = on;
      // As the systems dropdown does: over the band kit's panels while open.
      box.style.display = on ? 'flex' : 'none';
      bar.style.zIndex = on ? '10000' : '12';
      sync();
    }
    button.addEventListener('click', () => setOpen(!open));
    document.addEventListener('pointerdown', (ev) => { if (open && !wrap.contains(ev.target)) setOpen(false); });
    const self = {
      wrap, box,
      sync(sets, menu) {
        shown = sets;
        // In the phone's ⋯ menu it is a full-width row like the others.
        wrap.style.display = sets.length ? (compact ? 'block' : 'inline-block') : 'none';
        button.style.width = compact ? '100%' : '';
        if (!sets.length) {
          if (open) { open = false; box.style.display = 'none'; bar.style.zIndex = '12'; }
          return;
        }
        const lit = sets.some((o) => optionalOn(o.key));
        button.textContent = `${menu.label} ${open ? '▴' : '▾'}`;
        button.style.background = lit || open ? '#2a2a70' : '#111130';
        button.setAttribute('aria-expanded', String(open));
        for (const [k, b] of rows) b.style.display = sets.some((o) => o.key === k) ? '' : 'none';
        baseRow.style.display = menu.base ? '' : 'none';
        if (menu.base) setText(baseRow, `☑  ${menu.base}`);
        const order = menu.base ? [baseRow] : [];
        for (const o of sets) {
          let b = rows.get(o.key);
          if (!b) {
            b = row('menuitemcheckbox');
            b.dataset.optional = o.key;
            b.addEventListener('click', () => setOptional(o.key, nextOptional(o.key)));
            rows.set(o.key, b);
          }
          order.push(b);               // in this scene's order
          const on = optionalOn(o.key), mode = optionalMode(o.key);
          setText(b, `${on ? '☑' : '☐'}  ${o.label}${mode ? `: ${mode.label}` : ''}`);
          b.dataset.mode = on ? (mode ? mode.key : 'on') : 'off';
          b.title = (o.title || '') + (o.count ? ` (${o.count.toLocaleString('en-US')})` : '');
          b.setAttribute('aria-checked', String(on));
          b.style.background = on ? '#2a2a70' : '#111130';
        }
        allRow.style.display = menu.all ? '' : 'none';
        if (menu.all) {
          const every = sets.every((o) => optionalOn(o.key));
          setText(allRow, `${every ? '☑' : '☐'}  ${menu.all}`);
          allRow.setAttribute('aria-checked', String(every));
          allRow.style.background = every ? '#2a2a70' : '#111130';
          order.push(allRow);
        }
        // This scene's rows first and in its order; another scene's (hidden) stay behind them.
        if (order.some((b, i) => box.children[i] !== b)) box.prepend(...order);
      },
    };
    setMenus.push(self);
    return self;
  }
  // A scene's own dropdowns (`optionalMenus`: Nearby Stellar Motion's Systems
  // Modeled), made when first needed, where the set buttons are.
  const menusWrap = document.createElement('span');
  menusWrap.style.display = 'contents';
  bar.appendChild(menusWrap);
  const sceneMenus = new Map();
  // Even more features: optional sets that are not bodies to list but extra
  // things to draw (the photosynthesis rings), one toggle each.
  const features = setMenu(bar);
  const featWrap = features.wrap;
  function syncSetMenus(allSets) {
    features.sync(allSets.filter((o) => o.menu === 'features'), { label: '✧  Even more features' });
    const declared = (sys && sys.optionalMenus) || {};
    for (const key of Object.keys(declared)) {
      if (!sceneMenus.has(key)) { const m = setMenu(menusWrap); m.wrap.dataset.menu = key; sceneMenus.set(key, m); }
    }
    for (const [key, m] of sceneMenus) {
      m.sync(declared[key] ? allSets.filter((o) => o.menu === key) : [], declared[key]);
    }
  }
  const searchIn = document.createElement('input');
  Object.assign(searchIn, { type: 'text', placeholder: 'Find in system…', spellcheck: false });
  searchIn.style.cssText = css + 'cursor:text;width:130px;';
  searchIn.setAttribute('aria-label', 'Search bodies, bands and orbits');
  searchIn.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') search(searchIn.value);
    e.stopPropagation();     // typing must not reach the camera controls
  });
  bar.appendChild(searchIn);
  const searchBtn = btn('⌕', () => search(searchIn.value));
  searchBtn.title = 'Search';
  const playBtn = btn('▶ Play', () => {
    // A story that has ended on today (a scene with `pulses`) starts again from its first frame.
    if (!anim.playing && sys.pulses && anim.frame >= nFrames() - 1) setFrame(0);
    anim.playing = !anim.playing; sync();
  });
  // The arrow beside Play: what a view's Play runs over (`drift.ranges`), in a
  // menu built like Even more features.  Hidden in a scene that declares none.
  const rangeWrap = document.createElement('span');
  rangeWrap.style.cssText = 'position:relative;display:none;flex:none';
  dock.append(playBtn, rangeWrap);
  playBtn.style.flex = 'none';
  const rangeBtn = document.createElement('button');
  rangeBtn.style.cssText = css;
  rangeBtn.title = 'Time range';
  rangeBtn.setAttribute('aria-label', 'Time range');
  rangeBtn.setAttribute('aria-haspopup', 'menu');
  rangeBtn.setAttribute('aria-expanded', 'false');
  rangeWrap.appendChild(rangeBtn);
  const rangeBox = document.createElement('div');
  rangeBox.setAttribute('role', 'menu');
  // Upward: the dock is at the bottom.  A list taller than the window scrolls.
  rangeBox.style.cssText = 'position:absolute;bottom:calc(100% + 4px);left:0;width:max-content;min-width:230px;'
    + 'max-width:min(440px, calc(100vw - 16px));'
    + `max-height:calc(100${VH} - 72px);overflow-y:auto;`
    + 'box-sizing:border-box;display:none;flex-direction:column;gap:6px;z-index:20;'
    + 'background:rgba(10,10,30,0.97);border:1px solid #333366;border-radius:4px;'
    + 'padding:6px;box-shadow:0 6px 18px rgba(0,0,0,0.5)';
  rangeWrap.appendChild(rangeBox);
  let rangeOpen = false, rangeFor = null;
  function closeRanges() {
    rangeOpen = false;
    rangeBox.style.display = 'none';
    dock.style.zIndex = DOCK_Z;
  }
  rangeBtn.addEventListener('click', () => {
    if (rangeOpen) closeRanges();
    else { rangeOpen = true; rangeBox.style.display = 'flex'; dock.style.zIndex = '10000'; }
    sync();
    if (rangeOpen) {
      // Keep the menu on the screen, measured once sync() has filled its rows:
      // Play sits near the right edge on a wide screen, and a phone is narrow.
      // The page's own width, not innerWidth: a phone widens that to fit the overflow.
      rangeBox.style.left = '0';
      const over = rangeBox.getBoundingClientRect().right - (document.documentElement.clientWidth - 8);
      if (over > 0) rangeBox.style.left = `${-over}px`;
    }
  });
  document.addEventListener('pointerdown', (ev) => {
    if (rangeOpen && !rangeWrap.contains(ev.target)) { closeRanges(); sync(); }
  });
  function syncRanges() {
    const drifting = !!(sys && sys.drift);
    const ranges = (drifting ? sys.drift.ranges : sys && timeSpans()) || [];
    const chosen = drifting ? driftRange : timeSpan;
    const heading = !drifting && ranges.length ? sys.kepler.spansHeading : '';
    rangeWrap.style.display = ranges.length ? 'inline-block' : 'none';
    if (!ranges.length && rangeOpen) closeRanges();
    rangeBtn.textContent = rangeOpen ? '▴' : '▾';
    // Lit for a choice other than the one the system opened on.
    rangeBtn.style.background = rangeOpen || (ranges.length
      && chosen !== (drifting ? sys.drift.default : autoplayKey() || 'default')) ? '#2a2a70' : '#111130';
    rangeBtn.setAttribute('aria-expanded', String(rangeOpen));
    if (rangeFor !== ranges) {
      rangeFor = ranges;
      rangeBox.replaceChildren();
      if (heading) {
        const h = document.createElement('div');
        h.textContent = heading;
        h.style.cssText = 'font:11px monospace;color:#8888bb;padding:0 2px';
        rangeBox.appendChild(h);
      }
      for (const r of ranges) {
        const b = document.createElement('button');
        b.style.cssText = css + 'text-align:left;white-space:normal;';
        b.dataset.range = r.key;
        b.setAttribute('role', 'menuitemradio');
        b.addEventListener('click', () => {
          closeRanges();
          if (sys.drift) setDriftRange(r.key); else setTimeSpan(r.key);
        });
        rangeBox.appendChild(b);
      }
    }
    for (const b of rangeBox.querySelectorAll('button')) {
      const r = ranges.find((x) => x.key === b.dataset.range), on = r.key === chosen;
      b.textContent = `${on ? '◉' : '○'}  ${r.label}${r.plays ? ` · ${r.plays}` : ''}`;
      b.setAttribute('aria-checked', String(on));
      b.style.background = on ? '#2a2a70' : '#111130';
    }
  }
  const slider = document.createElement('input');
  Object.assign(slider, { type: 'range', min: 0, step: 'any', value: 0 });
  // The whole width that Play and the date leave: room to stop on a moment.
  slider.style.cssText = 'flex:1 1 60px;min-width:60px;width:auto;height:28px;margin:0;cursor:pointer';
  slider.setAttribute('aria-label', 'Time');
  slider.addEventListener('input', () => { anim.playing = false; setFrame(+slider.value); sync(); });
  dock.appendChild(slider);
  // The date keeps the widest it has been in this system, so the scrubber
  // beside it does not change length as Play runs.
  const dateEl = document.createElement('span');
  dateEl.style.cssText = 'font-size:12px;white-space:nowrap;text-align:right;flex:none';
  dock.appendChild(dateEl);
  let dateCh = 0, dateFor = null;
  const spacer = document.createElement('span'); spacer.style.flex = '1'; bar.appendChild(spacer);

  // On a phone (compact, below) everything not reached for constantly moves
  // into this menu -- search, Sky, Even more features, the optional sets,
  // Suggest Changes and About -- leaving Orient, Back, Bands, Play and the
  // time slider on one row.  The same elements move, so nothing about what
  // they do changes; on a wider screen the menu is hidden and empty.
  const menuWrap = document.createElement('span');
  menuWrap.style.cssText = 'position:relative;display:none';
  const menuBtn = document.createElement('button');
  menuBtn.textContent = '⋯';
  menuBtn.style.cssText = css;
  menuBtn.title = 'More controls';
  menuBtn.setAttribute('aria-label', 'More controls');
  menuBtn.setAttribute('aria-haspopup', 'menu');
  menuBtn.setAttribute('aria-expanded', 'false');
  const menuBox = document.createElement('div');
  menuBox.style.cssText = 'position:absolute;top:calc(100% + 4px);right:0;width:240px;'
    + 'max-width:calc(100vw - 16px);box-sizing:border-box;display:none;flex-direction:column;'
    + 'gap:6px;z-index:20;background:rgba(10,10,30,0.97);border:1px solid #333366;'
    + 'border-radius:4px;padding:6px;box-shadow:0 6px 18px rgba(0,0,0,0.5);'
    + `max-height:calc(100${VH} - 64px);overflow-y:auto`;
  const menuSearch = document.createElement('div');
  menuSearch.style.cssText = 'display:flex;gap:6px';
  menuBox.appendChild(menuSearch);
  menuWrap.append(menuBtn, menuBox);
  spacer.before(menuWrap);

  // ── Music ────────────────────────────────────────────────────────────────
  // The audio icon, right of the search button (on a phone right of ⋯, where the search is): a
  // click turns the music off or on, and the icon is crossed out while it is off.  The arrow
  // beside it lists the tracks, as the arrow beside Play lists its time ranges.  It stays on the
  // bar on a phone, one touch from silence.  Hidden on a page with no music (the file-based one).
  const musicWrap = document.createElement('span');
  musicWrap.id = 'sa3-music';
  musicWrap.style.cssText = `position:relative;display:${music.available ? 'inline-flex' : 'none'};gap:2px;flex:none`;
  menuWrap.after(musicWrap);
  music.own = musicWrap;
  const SPEAKER = '<path d="M1.5 5.6h2.7L8 2.5v11L4.2 10.4H1.5z" fill="currentColor"/>';
  const WAVES = 'M10.3 5.7a3.3 3.3 0 0 1 0 4.6M12.2 3.7a6.1 6.1 0 0 1 0 8.6';
  const MUSIC_ICONS = {
    on: `${SPEAKER}<path d="${WAVES}" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>`,
    // Crossed out: the same icon, dimmed, under a stroke from corner to corner.
    off: `<g opacity="0.5">${SPEAKER}<path d="${WAVES}" fill="none" stroke="currentColor" stroke-width="1.4" `
      + 'stroke-linecap="round"/></g><path d="M1.7 14.3L14.3 1.7" fill="none" stroke="#111130" stroke-width="4" '
      + 'stroke-linecap="round"/><path class="sa3-cross" d="M1.7 14.3L14.3 1.7" fill="none" stroke="#ff9a9a" '
      + 'stroke-width="1.7" stroke-linecap="round"/>',
  };
  const musicBtn = document.createElement('button');
  musicBtn.style.cssText = css + 'display:inline-flex;align-items:center;justify-content:center;';
  musicBtn.dataset.music = 'toggle';
  musicBtn.addEventListener('click', () => music.setOn(!music.on()));
  const musicArrow = document.createElement('button');
  musicArrow.style.cssText = css + 'padding-left:6px;padding-right:6px;';
  musicArrow.dataset.music = 'tracks';
  musicArrow.title = 'Choose the track';
  musicArrow.setAttribute('aria-label', 'Music track');
  musicArrow.setAttribute('aria-haspopup', 'menu');
  musicArrow.setAttribute('aria-expanded', 'false');
  const musicBox = document.createElement('div');
  musicBox.setAttribute('role', 'menu');
  musicBox.style.cssText = 'position:absolute;top:calc(100% + 4px);left:0;width:max-content;min-width:210px;'
    + 'max-width:calc(100vw - 16px);box-sizing:border-box;display:none;flex-direction:column;gap:6px;z-index:20;'
    + 'background:rgba(10,10,30,0.97);border:1px solid #333366;border-radius:4px;'
    + 'padding:6px;box-shadow:0 6px 18px rgba(0,0,0,0.5)';
  musicWrap.append(musicBtn, musicArrow, musicBox);
  let musicOpen = false;
  function setMusicOpen(open) {
    if (musicOpen === open) return;
    musicOpen = open;
    musicBox.style.display = open ? 'flex' : 'none';
    bar.style.zIndex = open ? '10000' : '12';       // over the panels, as the other dropdowns are
    paintMusic();
    if (open) {
      // Kept on the screen, as the time ranges' menu is: on a phone the icon sits mid-row.
      musicBox.style.left = '0';
      const over = musicBox.getBoundingClientRect().right - (document.documentElement.clientWidth - 8);
      if (over > 0) musicBox.style.left = `${-over}px`;
    }
  }
  if (music.available) {
    const head = document.createElement('div');
    head.textContent = `Music: ${MUSIC.title}, by ${MUSIC.artist}`;
    head.style.cssText = 'font:11px monospace;color:#8888bb;padding:0 2px';
    musicBox.appendChild(head);
    for (const t of MUSIC.tracks) {
      const b = document.createElement('button');
      b.style.cssText = css + 'text-align:left;';
      b.dataset.track = t.key;
      b.setAttribute('role', 'menuitemradio');
      b.addEventListener('click', () => { setMusicOpen(false); music.pick(t.key); });
      musicBox.appendChild(b);
    }
    musicArrow.addEventListener('click', () => setMusicOpen(!musicOpen));
    document.addEventListener('pointerdown', (ev) => {
      if (musicOpen && !musicWrap.contains(ev.target)) setMusicOpen(false);
    });
  }
  // Painted when the music changes, not with every sync(): nothing in a scene changes it.
  function paintMusic() {
    if (!music.available) return;
    const on = music.on(), t = music.track();
    if (musicBtn.dataset.state !== (on ? 'on' : 'off')) {
      musicBtn.dataset.state = on ? 'on' : 'off';
      musicBtn.innerHTML = '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" '
        + `style="display:block">${MUSIC_ICONS[on ? 'on' : 'off']}</svg>`;
    }
    musicBtn.setAttribute('aria-label', 'Music');
    musicBtn.setAttribute('aria-pressed', String(on));
    const piece = `${t.label}, by ${MUSIC.artist}`;
    musicBtn.title = !on ? `Music off. Click to play ${piece}`
      : music.state().held ? `Music on: ${piece}. It starts at your first click or key press. Click here to turn it off`
        : `Music on: ${piece}. Click to turn it off`;
    musicArrow.textContent = musicOpen ? '▴' : '▾';
    musicArrow.style.background = musicOpen ? '#2a2a70' : '#111130';
    musicArrow.setAttribute('aria-expanded', String(musicOpen));
    for (const b of musicBox.querySelectorAll('button')) {
      const mine = b.dataset.track === t.key, row = MUSIC.tracks.find((x) => x.key === b.dataset.track);
      b.textContent = `${mine ? '◉' : '○'}  ${row.label}`;
      b.setAttribute('aria-checked', String(mine));
      b.style.background = mine ? '#2a2a70' : '#111130';
    }
  }
  music.onchange = paintMusic;
  paintMusic();

  // ── Systems: featured buttons, and a More Modeled Systems dropdown ────
  // The featured systems -- the literature-built set -- get a button each.
  // "More Modeled Systems ▾" opens a dropdown headed by a System Type row
  // (Planetary, High Star Count (Planetless), Stellar Motion -- which holds the
  // Sgr A* Cluster (Galactic Center) beside Nearby Stellar Motion;
  // each index entry's `kind`).
  // Planetary lists every catalog system, most planets first, then nearest,
  // twelve rows tall and scrolling for the rest; the other two list every
  // system of their type, featured ones included.  The search box searches
  // the chosen type, ranked by system_search.js, which forgives typos and
  // understands catalog-style names ("tau Cet").
  const sysWrap = document.createElement('div');
  sysWrap.style.cssText = 'display:flex;flex-wrap:wrap;gap:6px;align-items:center';
  bar.appendChild(sysWrap);
  const mk = (tag, text) => { const e = document.createElement(tag); if (text) e.textContent = text; return e; };
  const featuredLabel = mk('span', '★ Featured systems');
  featuredLabel.style.cssText = 'font-size:12px;color:#8899bb;padding:0 2px';
  sysWrap.appendChild(featuredLabel);
  // On a phone (compact, below) the same buttons fold into a dropdown under
  // a toggle named for the open system; on a wider screen the wrapper is
  // display:contents and the toggle hidden, so the row lays out as it always has.
  const featuredWrap = mk('span');
  featuredWrap.style.cssText = 'display:contents';
  sysWrap.appendChild(featuredWrap);
  const featuredToggle = mk('button');
  featuredToggle.style.cssText = css + 'display:none;';
  featuredToggle.setAttribute('aria-haspopup', 'menu');
  featuredToggle.setAttribute('aria-expanded', 'false');
  featuredWrap.appendChild(featuredToggle);
  const featuredRow = mk('span');
  const FEATURED_ROW_CSS = 'display:flex;flex-wrap:wrap;gap:6px';
  featuredRow.style.cssText = FEATURED_ROW_CSS;
  featuredWrap.appendChild(featuredRow);
  // The dropdown hangs from its own button, so it lines up under it however
  // the bar wraps.
  const moreWrap = mk('span');
  moreWrap.style.cssText = 'position:relative;display:inline-block';
  sysWrap.appendChild(moreWrap);
  const tabMore = mk('button');
  tabMore.style.cssText = css;
  tabMore.setAttribute('aria-haspopup', 'listbox');
  tabMore.setAttribute('aria-expanded', 'false');
  moreWrap.appendChild(tabMore);
  const moreBox = mk('div');
  moreBox.style.cssText = 'position:absolute;top:calc(100% + 4px);right:0;width:680px;max-width:calc(100vw - 16px);box-sizing:border-box;display:none;'
    + 'z-index:20;background:rgba(10,10,30,0.97);border:1px solid #333366;border-radius:4px;'
    + 'padding:6px;box-shadow:0 6px 18px rgba(0,0,0,0.5)';
  // The System Type row: which kind of system the list below holds.
  // Other holds every kind with no button of its own: the Galaxies, Bursts and Black Holes views,
  // and a subview (Proxima Centauri, a closer look at part of a featured system).
  const KIND_OPTIONS = [['planetary', 'Planetary'], ['planetless', 'High Star Count (Planetless)'],
    ['motion', 'Stellar Motion'], ['other', 'Other']];
  const kindRow = mk('div');
  kindRow.style.cssText = 'display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:6px';
  const kindLabel = mk('span', 'System Type:');
  kindLabel.style.cssText = 'font-size:12px;color:#8899bb;padding:0 2px';
  kindRow.appendChild(kindLabel);
  const kindBtns = {};
  let moreKind = 'planetary';     // kept between opens; Planetary on a fresh page
  for (const [key, text] of KIND_OPTIONS) {
    const b = mk('button', text);
    b.style.cssText = css;
    b.dataset.kind = key;
    // mousedown, like the rows: the search box keeps its focus.
    b.addEventListener('mousedown', (ev) => { ev.preventDefault(); setKind(key); });
    kindRow.appendChild(b);
    kindBtns[key] = b;
  }
  const moreIn = mk('input');
  Object.assign(moreIn, { type: 'text', spellcheck: false, placeholder: 'Search systems…' });
  moreIn.style.cssText = css + 'cursor:text;width:100%;box-sizing:border-box;';
  moreIn.setAttribute('aria-label', 'Search all systems');
  const moreCaption = mk('div');
  moreCaption.style.cssText = 'padding:6px 4px 0;color:#8899bb;font-size:10px';
  const moreList = mk('div');
  moreList.setAttribute('role', 'listbox');
  moreList.style.cssText = `margin-top:6px;font-size:12px;max-height:60${VH};overflow-y:auto`;
  moreBox.append(kindRow, moreIn, moreCaption, moreList);
  const VISIBLE_ROWS = 12;      // the list's height, in systems; the rest scroll
  moreWrap.appendChild(moreBox);
  const sysBtns = {};
  let moreOpen = false, hits = [], hi = 0;

  // An entry's System Type: its kind where that has a button, Other where it has none.
  const kindOf = (e) => (kindBtns[e.kind || 'planetary'] ? e.kind || 'planetary' : 'other');
  // A search hit of another System Type than the chosen one says which it is, by its own kind.
  const KIND_NAMES = { planetary: 'Planetary', planetless: 'High Star Count', motion: 'Stellar Motion',
                       galaxies: 'Galaxies', bursts: 'Bursts', 'black-holes': 'Black Holes',
                       pulsars: 'Pulsars' };
  const pool = () => INDEX.filter((e) => kindOf(e) === moreKind);

  function paintKinds() {
    for (const [key, b] of Object.entries(kindBtns)) {
      b.setAttribute('aria-pressed', String(key === moreKind));
      b.style.background = key === moreKind ? '#2a2a70' : '#111130';
    }
    moreIn.placeholder = moreKind === 'planetary'
      ? `Search ${pool().length} systems — star, nickname or planet`
      : `Search ${pool().length} system${pool().length === 1 ? '' : 's'}`;
  }

  function setKind(key) {
    moreKind = key;
    paintKinds();
    renderHits();
    moreIn.focus();
  }

  function openMore() {
    moreOpen = true;
    // The panel hangs leftward from the button's right edge -- unless the bar
    // has wrapped the button to the left of the window, where that would push
    // the panel off-screen; then it hangs rightward from the button's left.
    const room = tabMore.getBoundingClientRect().right;
    const leftward = room >= Math.min(440, window.innerWidth - 16);
    moreBox.style.right = leftward ? '0' : 'auto';
    moreBox.style.left = leftward ? 'auto' : '0';
    // Over the band kit's slider and info panels (z-index 9997-9998) while
    // open: hung from a wrapped button, the list drops right across them.
    bar.style.zIndex = '10000';
    moreBox.style.display = 'block';
    moreIn.value = '';
    renderHits();
    moreIn.focus();
    sync();
  }
  function closeMore() {
    if (!moreOpen) return;
    moreOpen = false;
    moreBox.style.display = 'none';
    bar.style.zIndex = '12';
    moreIn.blur();
    sync();
  }
  // The button is a toggle: a second click puts the list away.
  tabMore.addEventListener('click', () => (moreOpen ? closeMore() : openMore()));
  // So does a click anywhere outside the dropdown.
  document.addEventListener('pointerdown', (ev) => {
    if (moreOpen &&!moreWrap.contains(ev.target)) closeMore();
  });

  function setIndex(index) {
    featuredRow.innerHTML = '';
    for (const key of Object.keys(sysBtns)) delete sysBtns[key];
    for (const e of index.filter((x) => x.featured)) {
      const b = mk('button', LABELS[e.id] || e.name);
      b.style.cssText = css;
      b.addEventListener('click', () => { closeMore(); closeFeatured(); openSystem(e.id); });
      featuredRow.appendChild(b);
      sysBtns[e.id] = b;
    }
    paintKinds();
  }

  function describe(e) {
    const bits = [];
    if (e.featured) bits.push('★ featured');
    if (e.n_planets) bits.push(`${e.n_planets} planet${e.n_planets === 1 ? '' : 's'}`);
    if (e.n_stars) bits.push(`${e.n_stars} stars`);
    if (e.stellar_class) bits.push(e.stellar_class);
    if (e.distance_ly) bits.push(`${(+e.distance_ly).toFixed(1)} ly`);
    return bits.join(' · ');
  }

  function note(text) {
    const n = mk('div', text);
    n.style.cssText = 'padding:6px 10px;color:#667788;font-size:10px;font-style:italic';
    return n;
  }

  function renderHits() {
    const q = moreIn.value.trim();
    const S = window.SASystemSearch;
    // Nothing typed: every catalog system, most planets first, then nearest
    // (SASystemSearch.shelf), and only systems of the chosen System Type.
    // Typed: the ranked search over every system the index holds, of every
    // type and featured ones included -- "Capella" is found from Planetary,
    // though it is a High Star Count system -- each hit of another type
    // saying which.  Planetary's
    // featured systems keep their buttons and are not shelved; the other
    // types shelve everything they have, since that is all featured so far.
    const browsing = !(q && S);
    const planetary = moreKind === 'planetary';
    if (!browsing) {
      hits = S.rank(INDEX, q, 8);
    } else {
      const shelf = S ? S.shelf(pool()) : { featured: [], more: [] };
      const shown = planetary ? shelf.more : shelf.featured.concat(shelf.more);
      hits = shown.map((e) => ({ entry: e, tier: null, via: null }));
    }
    hi = 0;
    moreList.innerHTML = '';
    moreList.scrollTop = 0;
    const noun = hits.length && hits.every((h) => h.entry.view) ? 'view' : 'system';
    const count = `${hits.length} ${noun}${hits.length === 1 ? '' : 's'}`;
    moreCaption.textContent = browsing && hits.length
      ? (planetary ? `${count} · most planets first, then nearest`
        : moreKind === 'planetless' ? `${count} · most stars first, then nearest` : count) : '';
    moreCaption.style.display = moreCaption.textContent ? 'block' : 'none';
    if (!browsing && hits.length && hits[0].tier === 'typo') {
      // The autocorrect, said out loud: what was typed matched nothing as
      // written, and this is the nearest name.
      const h = mk('div', `Did you mean ${hits[0].entry.name}?`);
      h.style.cssText = 'padding:5px 10px;color:#99aacc;font-size:11px;border-bottom:1px solid #222244';
      moreList.appendChild(h);
    }
    if (!hits.length) {
      moreList.appendChild(note(!browsing ? `No system matches “${q}”`
        : !planetary ? 'No systems of this type yet'
        : API ? 'The catalog is unavailable — only the featured systems are here' : 'This file holds only the featured systems — '
          + 'run python -m hybrasil.cli --serve for the rest'));
    }
    hits.forEach((hit, i) => {
      const row = mk('div');
      row.setAttribute('role', 'option');
      row.dataset.id = hit.entry.id;
      row.style.cssText = 'padding:5px 10px;cursor:pointer;border-bottom:1px solid #1a1a3a';
      const name = mk('div', hit.entry.name);
      name.style.cssText = 'color:#ddeeff';
      const other = !browsing && kindOf(hit.entry) !== moreKind
        ? KIND_NAMES[hit.entry.kind || 'planetary'] || 'Other' : '';
      const meta = mk('div', [other, describe(hit.entry)].filter(Boolean).join(' · ')
        + (hit.via ? ` · matched “${hit.via}”` : ''));
      meta.style.cssText = 'color:#778899;font-size:10px';
      row.append(name, meta);
      // mousedown, not click: acting before the box loses focus.
      row.addEventListener('mousedown', (ev) => { ev.preventDefault(); choose(i); });
      row.addEventListener('mouseenter', () => { hi = i; paint(); });
      moreList.appendChild(row);
    });
    fitList();
    paint();
  }

  // Twelve rows tall, measured rather than assumed, since a row's height
  // depends on its text; never taller than 60% of the window.
  function fitList() {
    moreList.style.maxHeight = `60${VH}`;
    const rows = moreList.querySelectorAll('[role=option]');
    if (rows.length <= VISIBLE_ROWS) return;
    const first = rows[0], last = rows[VISIBLE_ROWS - 1];
    const h = last.offsetTop + last.offsetHeight - first.offsetTop;
    moreList.style.maxHeight = `min(${h}px, 60${VH})`;
  }

  // Keep the highlighted row in view while the arrow keys move it.
  function reveal() {
    const row = moreList.querySelectorAll('[role=option]')[hi];
    if (row) row.scrollIntoView({ block: 'nearest' });
  }

  function paint() {
    moreList.querySelectorAll('[role=option]').forEach((r, i) => {
      r.style.background = i === hi ? '#1a1a50' : 'transparent';
      r.setAttribute('aria-selected', String(i === hi));
    });
  }

  function choose(i) {
    const hit = hits[i];
    if (!hit) return;
    closeMore();
    openSystem(hit.entry.id);
  }

  moreIn.addEventListener('input', renderHits);
  moreIn.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); hi = Math.min(hi + 1, hits.length - 1); paint(); reveal(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); hi = Math.max(hi - 1, 0); paint(); reveal(); }
    else if (e.key === 'Enter') { e.preventDefault(); choose(hi); }
    else if (e.key === 'Tab' && hits[hi]) {
      // Tab completes the name in the box without opening it yet.
      e.preventDefault(); moreIn.value = hits[hi].entry.name; renderHits();
    } else if (e.key === 'Escape') { e.preventDefault(); closeMore(); }
    e.stopPropagation();     // typing must not reach the camera controls
  });

  const legend = document.createElement('div');
  Object.assign(legend.style, { position: 'absolute', top: '48px', right: '8px', maxHeight: '70%',
    overflowY: 'auto', background: 'rgba(10,10,30,0.8)', border: '1px solid #333366',
    borderRadius: '4px', padding: '6px 8px', fontSize: '11px', zIndex: 10 });
  root.appendChild(legend);
  legend.id = 'sa3-legend';
  legend.style.touchAction = 'manipulation';
  // The header shows only on a phone (compact), where the rows fold behind it.
  const legendHead = document.createElement('button');
  legendHead.type = 'button';
  legendHead.style.cssText = 'display:none;width:100%;text-align:left;background:none;border:0;'
    + 'padding:0;font:inherit;color:#aaddff;cursor:pointer;';
  legendHead.setAttribute('aria-expanded', 'false');
  const legendBody = document.createElement('div');
  legend.append(legendHead, legendBody);

  const tip = document.createElement('div');
  Object.assign(tip.style, { position: 'absolute', pointerEvents: 'none', display: 'none',
    background: 'rgba(10,10,30,0.9)', border: '1px solid #333366', borderRadius: '4px',
    padding: '4px 8px', fontSize: '11px', zIndex: 11 });
  root.appendChild(tip);

  // ── Dialogs ──────────────────────────────────────────────────────────────
  // A modal over the viewer (Suggest Changes, About): Escape and a click
  // outside close it, Tab stays inside, typing never reaches the camera
  // controls, and focus goes back to whatever opened it.
  function makeDialog(tag, labelId) {
    const overlay = document.createElement('div');
    Object.assign(overlay.style, { position: 'fixed', inset: '0', background: 'rgba(0,0,12,0.6)',
      display: 'none', alignItems: 'center', justifyContent: 'center', zIndex: 10001 });
    const box = document.createElement(tag);
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-labelledby', labelId);
    Object.assign(box.style, { background: 'rgba(10,10,30,0.97)', border: '1px solid #333366',
      borderRadius: '6px', boxShadow: '0 6px 24px rgba(0,0,0,0.6)', color: '#aaddff',
      fontFamily: 'monospace', fontSize: '12px', padding: '14px 16px', boxSizing: 'border-box',
      width: 'min(560px, calc(100vw - 32px))', maxHeight: `calc(100${VH} - 32px)`, overflowY: 'auto' });
    overlay.appendChild(box);
    document.body.appendChild(overlay);
    let opener = null;
    const d = {
      box,
      isOpen: () => overlay.style.display !== 'none',
      open(from, focus) {
        opener = from || document.activeElement;
        overlay.style.display = 'flex';
        box.scrollTop = 0;
        (focus || box.querySelector('input,textarea,button,a[href]'))?.focus();
      },
      close() {
        if (!d.isOpen()) return;
        overlay.style.display = 'none';
        if (opener && document.contains(opener)) opener.focus();
      },
    };
    overlay.addEventListener('mousedown', (e) => { if (e.target === overlay) d.close(); });
    box.addEventListener('keydown', (e) => {
      e.stopPropagation();
      if (e.key === 'Escape') { e.preventDefault(); d.close(); return; }
      if (e.key !== 'Tab') return;
      const f = [...box.querySelectorAll('input,textarea,button,a[href]')]
        .filter((x) => !x.disabled && x.offsetParent);
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    });
    return d;
  }

  // ── Suggest Changes ──────────────────────────────────────────────────────
  // A correction or an addition: any system (one this page has, or one it
  // has never heard of), any objects (new ones too), what should change, and
  // the sources for it.  It posts to SA3_SUGGEST_URL -- the web app's
  // /api/suggestions, or the hosted site's Cloudflare function -- which
  // records it for review and never touches the catalog workbook
  // (docs/architecture/suggestions.md).  A file page has nowhere to send it.
  const SUGGEST_URL = window.SA3_SUGGEST_URL || null;
  const SITEKEY = window.SA3_TURNSTILE_SITEKEY || null;
  const SG = window.SASuggest || null;
  const suggestBtn = btn('✎  Suggest Changes', () => openSuggest({}, suggestBtn));
  suggestBtn.title = 'Suggest a correction or an addition: a system, its objects, what should change, and your sources';
  suggestBtn.setAttribute('aria-haspopup', 'dialog');
  if (!SUGGEST_URL || !SG || EMBED) suggestBtn.style.display = 'none';
  bar.insertBefore(suggestBtn, sysWrap);   // the first row's right end, not a row of its own

  const sgDialog = makeDialog('form', 'sa3-sg-title');
  const sgForm = sgDialog.box;
  sgForm.noValidate = true;
  const fieldCss = css + 'cursor:text;width:100%;box-sizing:border-box;margin-top:3px;resize:vertical;';
  const field = (id, label, hint, el) => `<label for="${id}" style="display:block;margin-top:10px;color:#ddeeff;">`
    + `${label}${hint ? ` <span style="color:#667788;">${hint}</span>` : ''}</label>${el}`;
  sgForm.innerHTML = `<div id="sa3-sg-title" style="font-size:14px;font-weight:bold;color:#ddeeff;">Suggest Changes</div>`
    + `<div style="color:#778899;margin-top:4px;">Corrections and additions are welcome, including systems and objects
       this map does not have yet. Every suggestion is checked against its sources before anything changes.</div>`
    + field('sa3-sg-system', 'System', '', `<input id="sa3-sg-system" list="sa3-sg-systems" autocomplete="off" style="${fieldCss}">`)
    + '<datalist id="sa3-sg-systems"></datalist>'
    + field('sa3-sg-objects', 'Object(s)', 'one per line, optional', `<textarea id="sa3-sg-objects" rows="2" style="${fieldCss}"></textarea>`)
    + field('sa3-sg-description', 'What should change', '', `<textarea id="sa3-sg-description" rows="4" style="${fieldCss}"></textarea>`)
    + field('sa3-sg-sources', 'Source(s)', 'one per line: a paper, DOI, catalogue or URL', `<textarea id="sa3-sg-sources" rows="3" style="${fieldCss}"></textarea>`)
    + '<div style="display:flex;gap:10px;">'
    + `<div style="flex:1;">${field('sa3-sg-name', 'Name', 'optional', `<input id="sa3-sg-name" autocomplete="name" style="${fieldCss}">`)}</div>`
    + `<div style="flex:1;">${field('sa3-sg-email', 'Email', 'optional', `<input id="sa3-sg-email" type="email" autocomplete="email" style="${fieldCss}">`)}</div>`
    + '</div>'
    + '<div style="color:#667788;margin-top:6px;font-size:11px;">Your name and email are kept private and used only'
    + ' to follow up on this suggestion. They are never published.</div>'
    + '<div id="sa3-sg-turnstile" style="margin-top:10px;"></div>'
    + '<div id="sa3-sg-error" role="alert" style="color:#ff9999;margin-top:8px;white-space:pre-line;"></div>'
    + '<div style="display:flex;justify-content:flex-end;gap:8px;margin-top:12px;">'
    + `<button type="button" id="sa3-sg-cancel" style="${css}">Cancel</button>`
    + `<button type="submit" id="sa3-sg-send" style="${css}border-color:#4477aa;color:#ddeeff;">Send suggestion</button>`
    + '</div>';
  const sgEl = (id) => sgForm.querySelector(`#sa3-sg-${id}`);
  const SG_LABELS = { system: 'System', objects: 'Object(s)', description: 'What should change',
    sources: 'Source(s)', name: 'Name', email: 'Email' };
  let tsWidget = null;
  let tsToken = '';

  function loadTurnstile() {
    if (!SITEKEY || tsWidget !== null) return;
    tsWidget = 'loading';
    const render = () => {
      tsWidget = window.turnstile.render(sgEl('turnstile'), { sitekey: SITEKEY, theme: 'dark',
        callback: (t) => { tsToken = t; }, 'expired-callback': () => { tsToken = ''; } });
    };
    if (window.turnstile) { render(); return; }
    window.sa3TurnstileReady = render;
    const s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=sa3TurnstileReady';
    s.async = true;
    s.onerror = () => { tsWidget = null; sgEl('error').textContent = 'The bot check could not load; please try again later.'; };
    document.head.appendChild(s);
  }

  // Opening fills System with the current system and, from an info panel,
  // Object(s) with the body; a half-written description and sources stay.
  function openSuggest({ object } = {}, opener = null) {
    if (!SUGGEST_URL || !SG) return;
    const names = [...new Set(INDEX.map((e) => e.name))];
    sgEl('systems').innerHTML = names.map((n) => `<option value="${n.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')}">`).join('');
    const entry = INDEX.find((e) => e.id === current);
    sgEl('system').value = entry ? entry.name : '';
    if (object) sgEl('objects').value = object;
    sgEl('error').textContent = '';
    sgDialog.open(opener, object || sgEl('system').value ? sgEl('description') : sgEl('system'));
    loadTurnstile();
  }

  const closeSuggest = () => sgDialog.close();
  sgEl('cancel').addEventListener('click', closeSuggest);

  const showErrors = (errors) => {
    sgEl('error').textContent = Object.entries(errors)
      .map(([k, m]) => `${SG_LABELS[k] || k} ${m}`).join('\n');
  };

  sgForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const systemName = sgEl('system').value.trim();
    const match = INDEX.find((x) => x.name.toLowerCase() === systemName.toLowerCase());
    const payload = {
      system: systemName, objects: sgEl('objects').value, description: sgEl('description').value,
      sources: sgEl('sources').value, name: sgEl('name').value, email: sgEl('email').value,
      system_id: match ? match.id : '', site_build: CATALOG_TITLE,
    };
    const { clean, errors } = SG.validate(payload, SG.rules);
    if (Object.keys(errors).length) { showErrors(errors); return; }
    if (SITEKEY && !tsToken) { sgEl('error').textContent = 'Please complete the bot check.'; return; }
    const send = sgEl('send');
    send.disabled = true;
    sgEl('error').textContent = '';
    try {
      const r = await fetch(SUGGEST_URL, { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign(clean, SITEKEY ? { turnstile: tsToken } : {})) });
      let d = {};
      try { d = await r.json(); } catch (err) { d = {}; }
      if (!r.ok) {
        if (d.fields) showErrors(d.fields);
        else sgEl('error').textContent = d.error || `The suggestion could not be sent (${r.status}).`;
        return;
      }
      for (const k of ['objects', 'description', 'sources']) sgEl(k).value = '';
      closeSuggest();
      toast('Thanks — your suggestion was recorded for review', false);
    } catch (err) {
      sgEl('error').textContent = 'The suggestion could not be sent. Please check your connection and try again.';
    } finally {
      send.disabled = false;
      if (SITEKEY && window.turnstile && tsWidget && tsWidget !== 'loading') {
        window.turnstile.reset(tsWidget);
        tsToken = '';
      }
    }
  });

  // ── About ────────────────────────────────────────────────────────────────
  // Who made the map, how to cite it, its licences, its data credits and what
  // it keeps about a visitor -- all from hybrasil/about.json (SA3_ABOUT), so a
  // DOI or a support link is added there, not here.  Every page has it.
  const ABOUT = window.SA3_ABOUT || null;
  const aboutBtn = btn('ⓘ  About', () => openAbout(aboutBtn));
  aboutBtn.title = 'Who made this map, how to cite it, its licences and its data credits';
  aboutBtn.setAttribute('aria-haspopup', 'dialog');
  if (!ABOUT) aboutBtn.style.display = 'none';
  bar.insertBefore(aboutBtn, sysWrap);
  const aboutDialog = makeDialog('div', 'sa3-ab-title');
  const escHtml = (v) => String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const link = (url, text) => `<a href="${escHtml(url)}" target="_blank" rel="noopener" `
    + `style="color:#77aadd;">${escHtml(text || url)}</a>`;

  // The two citations, plain (APA) and BibTeX, for the software and for the
  // dataset at the version these scenes were built from.  A DOI replaces the
  // site link once about.json has one, when Zenodo has minted it.
  function citations() {
    const A = ABOUT, au = A.author, initial = `${au.given[0]}.`;
    const where = (doi) => (doi ? `https://doi.org/${doi}` : A.site);
    const ver = CATALOG_TITLE;
    const bib = (type, key, fields) => `@${type}{${key},\n`
      + fields.filter(([, v]) => v).map(([k, v]) => `  ${k} = {${v}}`).join(',\n') + '\n}';
    return [
      { what: 'The map (software)',
        apa: `${au.family}, ${initial} (${A.year}). ${A.title} [Computer software]. ${where(A.dois.software)}`,
        bibtex: bib('software', `${au.family.toLowerCase()}${A.year}hybrasil`, [
          ['author', `${au.family}, ${au.given}`], ['title', A.title], ['year', A.year],
          ['url', A.site], ['doi', A.dois.software]]) },
      { what: 'The data (dataset)',
        apa: `${au.family}, ${initial} (${A.year}). ${A.dataset_title}${ver ? ` (Version ${ver})` : ''} [Data set]. `
          + where(A.dois.dataset),
        bibtex: bib('misc', `${au.family.toLowerCase()}${A.year}hybrasildata`, [
          ['author', `${au.family}, ${au.given}`], ['title', A.dataset_title], ['year', A.year],
          ['version', ver], ['howpublished', 'Data set'], ['url', A.site], ['doi', A.dois.dataset]]) },
    ];
  }

  function aboutHtml() {
    const A = ABOUT, au = A.author;
    const h = (t) => `<div style="margin-top:14px;color:#ddeeff;font-weight:bold;">${t}</div>`;
    const p = (t) => `<div style="margin-top:5px;line-height:1.5;">${t}</div>`;
    const copyBtn = (i, kind) => `<button type="button" data-copy="${i}:${kind}" style="${css}font-size:11px;`
      + `padding:2px 8px;margin-left:6px;">Copy ${kind === 'apa' ? 'APA' : 'BibTeX'}</button>`;
    let html = `<div id="sa3-ab-title" style="font-size:15px;font-weight:bold;color:#ddeeff;">${escHtml(A.title)}</div>`
      + p(escHtml(A.tagline));
    html += h('Made by') + p(`${escHtml(au.name)} · ORCID ${link(`https://orcid.org/${au.orcid}`, au.orcid)}`
      + ` · ${link(`https://github.com/${au.github}`, 'GitHub')} · ${link(A.site, A.site.replace(/^https?:\/\//, ''))}`
      + ` · ${link(`mailto:${A.contact}`, A.contact)}`);
    html += h('How to cite it');
    citations().forEach((c, i) => {
      html += p(`<span style="color:#ddeeff;">${escHtml(c.what)}</span>${copyBtn(i, 'apa')}${copyBtn(i, 'bibtex')}`
        + `<br>${escHtml(c.apa)}`)
        + `<pre style="margin:4px 0 0;padding:6px 8px;background:#0b0b22;border:1px solid #222244;`
        + `border-radius:4px;white-space:pre-wrap;color:#99bbdd;">${escHtml(c.bibtex)}</pre>`;
    });
    html += h('Licences')
      + p(`The code is free software under the ${link(A.licences.code.url, A.licences.code.name)}: use it, study it, `
        + 'share it and change it. Anyone who offers a changed copy to the public as a website must offer its '
        + `source code too. ${link(A.source, 'Source code')}.`)
      + p(`The compiled data is under ${link(A.licences.data.url, A.licences.data.name)}: credit `
        + `${escHtml(au.name)}, and share anything built on it under the same licence. Data from the `
        + 'sources below keeps its own terms.')
      // The music is its composer's, under a licence of its own; the credit it asks for is about.json's.
      + (A.licences.music && A.music_credit
        ? p(`The music is under ${link(A.licences.music.url, A.licences.music.name)}: use it, share it and build `
          + `on it, with this credit.<br><span id="sa3-ab-music-credit" style="color:#ddeeff;">`
          + `${escHtml(A.music_credit)}</span>`)
        : '');
    const sup = [];
    if (A.support.ko_fi) sup.push(link(`https://ko-fi.com/${A.support.ko_fi}`, 'Ko-fi'));
    if (A.support.patreon) sup.push(link(`https://www.patreon.com/${A.support.patreon}`, 'Patreon'));
    if (sup.length) html += h('Support the map') + p(sup.join(' · '));
    html += h('Data and credits') + A.credits.map(([what, who, url]) =>
      `<div style="margin-top:4px;line-height:1.45;"><span style="color:#778899;">${escHtml(what)}:</span> `
      + `${url ? link(url, who) : escHtml(who)}</div>`).join('')
      + p('<span style="color:#778899;">Each body\'s own sources are listed in its info panel.</span>');
    html += h('Privacy')
      + p('The map keeps a few settings in your browser (whether the sky is shown, whether the music plays and '
        + 'which track, and a switch or two of a view\'s). It has no ads and no tracking.'
        + (SUGGEST_URL ? ' Suggest Changes stores what you send, your name and email if you give them, and a salted '
          + 'hash of your network address, to review the suggestion and follow up. None of it is published. '
          + `To have a suggestion removed, email ${link(`mailto:${A.contact}`, A.contact)}.` : ''));
    html += '<div style="display:flex;justify-content:flex-end;margin-top:14px;">'
      + `<button type="button" id="sa3-ab-close" style="${css}">Close</button></div>`;
    return html;
  }

  function openAbout(opener) {
    if (!ABOUT) return;
    const box = aboutDialog.box;
    box.innerHTML = aboutHtml();
    const cites = citations();
    box.querySelector('#sa3-ab-close').addEventListener('click', () => aboutDialog.close());
    box.querySelectorAll('[data-copy]').forEach((b) => b.addEventListener('click', async () => {
      const [i, kind] = b.dataset.copy.split(':');
      try {
        await navigator.clipboard.writeText(cites[+i][kind]);
        toast('Citation copied', false);
      } catch (e) {
        toast('Could not copy; select the text instead', false);
      }
    }));
    aboutDialog.open(opener);      // the first link, at the top: the panel opens unscrolled
  }

  // The credits along the bottom: NASA's for the sky, shown whenever the sky
  // is (sky/README.md), and the author's, bottom right and always shown, its
  // name about.json's like the About panel's.  One row, so on a phone the sky
  // credit wraps beside the author's rather than running under it.
  const credits = document.createElement('div');
  Object.assign(credits.style, { position: 'absolute', left: '8px', right: '8px', bottom: '6px',
    display: 'flex', alignItems: 'flex-end', gap: '12px',
    fontSize: '10px', color: '#667788', pointerEvents: 'none', zIndex: 11 });
  const skyCredit = document.createElement('div');
  skyCredit.textContent = 'Milky Way: NASA/Goddard Space Flight Center Scientific Visualization '
    + 'Studio, Deep Star Maps 2020 · Gaia DR2: ESA/Gaia/DPAC';
  Object.assign(skyCredit.style, { flex: '1 1 auto', display: 'none' });
  const authorCredit = document.createElement('div');
  authorCredit.id = 'sa3-author-credit';
  authorCredit.textContent = ABOUT ? `Created by ${ABOUT.author.name}` : '';
  Object.assign(authorCredit.style, { marginLeft: 'auto', flex: 'none', whiteSpace: 'nowrap',
    display: ABOUT ? 'block' : 'none' });
  credits.append(skyCredit, authorCredit);
  root.appendChild(credits);
  // Embedded, the credit is also the way out to the whole map, on the system shown.
  if (EMBED && ABOUT) {
    authorCredit.style.display = 'none';
    const out = document.createElement('a');
    out.id = 'sa3-open-full';
    out.textContent = `Hybrasil · created by ${ABOUT.author.name} · open the full map ↗`;
    out.target = '_blank';
    out.rel = 'noopener';
    Object.assign(out.style, { marginLeft: 'auto', flex: 'none', whiteSpace: 'nowrap', pointerEvents: 'auto',
      color: '#aabbee', textDecoration: 'underline', cursor: 'pointer', fontSize: '11px' });
    out.addEventListener('click', (ev) => {
      out.href = fullMapUrl();
      // A panel cannot open a window itself: its host does it.
      if (PANEL) { ev.preventDefault(); PANEL.openLink(out.href); }
    });
    out.href = ABOUT.site;
    credits.append(out);
  }
  // Nor can any other link in a panel: the info panel's sources, the About text.
  if (PANEL) {
    document.addEventListener('click', (ev) => {
      const a = ev.target && ev.target.closest && ev.target.closest('a[href]');
      if (!a || a.id === 'sa3-open-full' || !/^https?:$/.test(a.protocol)) return;
      ev.preventDefault();
      PANEL.openLink(a.href);
    }, true);
  }
  const toastEl = document.createElement('div');
  Object.assign(toastEl.style, { position: 'absolute', top: '48px', left: '50%',
    transform: 'translateX(-50%)', background: '#111130', border: '1px solid #333366',
    borderRadius: '4px', padding: '4px 12px', fontSize: '12px', opacity: '0',
    transition: 'opacity 0.3s', zIndex: 11, pointerEvents: 'none' });
  root.appendChild(toastEl);
  function toast(text, icon = true) {
    toastEl.textContent = icon ? `⊕ ${text}` : text; toastEl.style.opacity = '1';
    clearTimeout(toastEl._t); toastEl._t = setTimeout(() => { toastEl.style.opacity = '0'; }, 2200);
  }
  function clearToast() { clearTimeout(toastEl._t); toastEl.style.opacity = '0'; }

  // The pressure, albedo and greenhouse panel: band_kit.js's, the very one
  // the Plotly viewer shows, handing over its values once per frame.
  const K = window.SABandKit;
  const panel = K ? K.bandPanel({ toast: (t) => toast(t, false), top: '48px',
    onChange: (P, A, G) => recomputeBands(P, A, G),
    onToggle: (open) => { if (open) setLegendOpen(false); layout(); } }) : null;
  if (panel) root.appendChild(panel.el);

  // ── Compact: a phone ─────────────────────────────────────────────────────
  // Below 700 px wide, or 500 px tall (a phone on its side), the featured
  // buttons, the band panel and the legend each fold into a one-line
  // dropdown, closed until asked for, so the system itself has the screen.
  // Opening the band panel or the legend closes the other.  Nothing here
  // changes what a control does, only whether it is folded away.
  let compact = false, featuredOpen = false, legendOpen = false, menuOpen = false;
  // What moves into the ⋯ menu, each with a marker left where it stood so it
  // goes back to exactly that place.  The search box and its button share a row.
  const MENU_ITEMS = [[searchIn, menuSearch], [searchBtn, menuSearch], [skyBtn, menuBox],
    [featWrap, menuBox], [menusWrap, menuBox], [optWrap, menuBox], [suggestBtn, menuBox], [aboutBtn, menuBox]]
    .map(([el, into]) => {
      const mark = document.createComment('compact');
      el.before(mark);
      return { el, into, mark };
    });
  function setCompact(on, resync = true) {
    compact = on;
    featuredOpen = false;
    legendOpen = false;
    menuOpen = false;
    for (const { el, into, mark } of MENU_ITEMS) {
      if (compact) into.appendChild(el); else mark.after(el);
    }
    menuWrap.style.display = compact ? 'inline-block' : 'none';
    // Inside the menu, Even more features and a scene's own dropdowns open in
    // place rather than as a second popup hanging off the screen's edge.
    for (const m of setMenus) {
      // In place it is part of the ⋯ menu's own scroll, not a second one inside it.
      Object.assign(m.box.style, compact
        ? { position: 'static', width: 'auto', marginTop: '6px', maxHeight: 'none', overflowY: 'visible' }
        : { position: 'absolute', width: '300px', marginTop: '', maxHeight: MENU_MAX_H, overflowY: 'auto' });
    }
    searchIn.style.width = compact ? '100%' : '130px';
    searchIn.style.boxSizing = compact ? 'border-box' : '';
    // The dock: a thumb's worth of Play and scrubber on a phone.
    slider.style.height = compact ? '36px' : '28px';
    Object.assign(playBtn.style, compact ? { minWidth: '44px', minHeight: '40px', fontSize: '15px' }
      : { minWidth: '', minHeight: '', fontSize: '12px' });
    Object.assign(rangeBtn.style, compact ? { minWidth: '36px', minHeight: '40px' } : { minWidth: '', minHeight: '' });
    dateEl.style.fontSize = compact ? '11px' : '12px';
    // The frame button names its frame alone, and gives way rather than taking a row.
    Object.assign(frameBtn.style, compact
      ? { maxWidth: '100%', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }
      : { maxWidth: '', overflow: '', textOverflow: '', whiteSpace: '' });
    spacer.style.display = compact ? 'none' : '';
    // More Modeled Systems drops from the whole bar, edge to edge, rather than
    // from its button, which on a phone sits too far right for a list that wide.
    moreWrap.style.position = compact ? 'static' : 'relative';
    Object.assign(moreBox.style, compact ? { left: '0', right: '0', width: 'auto' }
      : { left: '', right: '0', width: '680px' });
    // Icons alone on the first row; the full name stays as the accessible one.
    for (const [b, full, icon] of [[orientBtn, '⦿  Orient', '⦿'], [backBtn, '◁  Back', '◁']]) {
      b.textContent = compact ? icon : full;
      if (compact) b.setAttribute('aria-label', full.slice(3)); else b.removeAttribute('aria-label');
    }
    featuredLabel.style.display = compact ? 'none' : '';
    featuredWrap.style.cssText = compact ? 'position:relative;display:inline-block' : 'display:contents';
    featuredToggle.style.display = compact ? '' : 'none';
    if (panel) panel.setCompact(compact);
    if (resync) sync();     // not before the first scene: sync() reads it
  }
  function paintMenu() {
    menuBox.style.display = compact && menuOpen ? 'flex' : 'none';
    menuBtn.style.background = menuOpen ? '#2a2a70' : '#111130';
    menuBtn.setAttribute('aria-expanded', String(menuOpen));
  }
  function setMenuOpen(open) {
    menuOpen = open;
    if (open) { closeMore(); closeFeatured(); }
    bar.style.zIndex = open ? '10000' : '12';
    paintMenu();
  }
  menuBtn.addEventListener('click', () => setMenuOpen(!menuOpen));
  document.addEventListener('pointerdown', (ev) => {
    if (menuOpen && !menuWrap.contains(ev.target)) setMenuOpen(false);
  });
  // A search, Suggest Changes or About is somewhere to go: fold the menu.
  searchIn.addEventListener('keydown', (e) => { if (e.key === 'Enter' && menuOpen) setMenuOpen(false); });
  for (const b of [searchBtn, suggestBtn, aboutBtn]) {
    b.addEventListener('click', () => { if (menuOpen) setMenuOpen(false); });
  }
  function paintFeatured() {
    featuredRow.style.cssText = !compact ? FEATURED_ROW_CSS
      : 'position:absolute;top:calc(100% + 4px);left:0;flex-direction:column;align-items:stretch;'
        + 'gap:6px;z-index:20;background:rgba(10,10,30,0.97);border:1px solid #333366;'
        + 'border-radius:4px;padding:6px;box-shadow:0 6px 18px rgba(0,0,0,0.5);'
        + `white-space:nowrap;display:${featuredOpen ? 'flex' : 'none'}`;
    const lit = Object.prototype.hasOwnProperty.call(sysBtns, current);
    const name = lit ? sysBtns[current].textContent : 'Featured systems';
    featuredToggle.textContent = `★  ${name} ${featuredOpen ? '▴' : '▾'}`;
    featuredToggle.style.background = lit || featuredOpen ? '#2a2a70' : '#111130';
    featuredToggle.setAttribute('aria-expanded', String(featuredOpen));
  }
  function closeFeatured() {
    if (!featuredOpen) return;
    featuredOpen = false;
    bar.style.zIndex = '12';
    sync();
  }
  featuredToggle.addEventListener('click', () => {
    if (featuredOpen) { closeFeatured(); return; }
    closeMore();
    featuredOpen = true;
    bar.style.zIndex = '10000';     // over the panels, as the other dropdowns are
    sync();
  });
  document.addEventListener('pointerdown', (ev) => {
    if (featuredOpen && !featuredWrap.contains(ev.target)) closeFeatured();
  });
  function setLegendOpen(open) {
    legendOpen = open;
    if (open && panel && panel.isOpen() && compact) panel.setOpen(false);
    paintLegend();
    layout();
  }
  function paintLegend() {
    legendHead.style.display = compact ? 'block' : 'none';
    legendHead.textContent = `☰  Legend ${legendOpen ? '▴' : '▾'}`;
    legendHead.setAttribute('aria-expanded', String(legendOpen));
    legendBody.style.display = !compact || legendOpen ? '' : 'none';
    legendBody.style.paddingTop = compact && legendOpen ? '4px' : '';
    legend.style.maxWidth = compact ? 'calc(100% - 16px)' : '';
    legend.style.boxSizing = compact ? 'border-box' : '';     // the cap includes the padding
    // Opaque while open on a phone: it is drawn over the band panel's header.
    legend.style.background = compact && legendOpen ? 'rgb(10,10,30)' : 'rgba(10,10,30,0.8)';
  }
  legendHead.addEventListener('click', () => setLegendOpen(!legendOpen));

  let infoShownAt = 0;

  // The Plotly legend, ported: every body, every solvent band and belt, and
  // the reference arrows, in that order.  Clicking a body hides its marker
  // and label and leaves its orbit, as a Plotly legend click does; a band row
  // moves its whole legend group through setGroup, the one band writer.
  function legendRow(kind, key, swatch) {
    const row = document.createElement('label');
    row.style.cssText = 'display:flex;gap:6px;align-items:center;cursor:pointer;white-space:nowrap';
    row.dataset.kind = kind;
    const box = document.createElement('input'); box.type = 'checkbox';
    box.dataset.kind = kind; box.dataset.key = key;
    const text = document.createElement('span');
    text.className = 'sa3-legend-name';
    row.append(box, swatch, text);
    return { row, box, text };
  }
  function heading(text) {
    const h = document.createElement('div');
    h.textContent = text;
    h.style.cssText = 'color:#778899;font-size:10px;margin:4px 0 2px;';
    return h;
  }

  function buildLegend() {
    legendBody.innerHTML = '';
    let n = 0;
    // A body of an optional set that is off (a special object) is not listed until its switch is on.
    const shownBodies = bodies.filter((b) => b.data.legend !== false && !bodyLook(b.data).group
      && bodyInSet(b.data));
    if (shownBodies.length) legendBody.appendChild(heading('Bodies'));
    shownBodies.forEach((b) => {
      const sw = document.createElement('span');
      sw.style.cssText = 'display:inline-block;width:10px;height:10px;border-radius:50%;box-sizing:border-box;'
        + `background:${b.data.fill || 'transparent'};`
        + (b.data.edge ? `border:2px solid ${b.data.edge};` : '');
      const r = legendRow('body', b.data.name, sw);
      r.text.textContent = b.data.name;
      // Its owned lines follow it: the Solar System's own LSR arrow.
      r.box.addEventListener('change', () => { setShown(b.obj, r.box.checked); refreshOwnedLines(); sync(); });
      legendBody.appendChild(r.row); n++;
    });

    // Bodies in a legend group get one row per group, in first-seen order --
    // the Nearby Stellar Motion view's spectral classes.  Toggling a group hides
    // its bodies and every line they own (their motion arrows).
    const groups = new Map();
    for (const b of bodies) {
      const g = bodyLook(b.data).group;
      if (!g) continue;
      if (!groups.has(g)) groups.set(g, []);
      groups.get(g).push(b);
    }
    // A group of an optional set that is off is not listed until its button turns it on.
    for (const [group, members] of groups) {
      if (members.every((b) => b.data.optional && !bodyInSet(b.data))) groups.delete(group);
    }
    if (groups.size) {
      legendBody.appendChild(heading((altGroupOn() && sys.altGroup.heading) || sys.groupHeading || 'Groups'));
    }
    for (const [group, members] of groups) {
      const sw = document.createElement('span');
      // A group drawn with a ring (the planetless systems, every class) shows
      // the ring, not one member's class colour.
      // A group with filled members (the galaxies, some of them rings) shows the fill.
      const leadBody = (members.find((b) => b.data.fill && !b.data.edge) || members[0]).data;
      const lead = bodyLook(leadBody);
      const ring = lead.edge;
      const shape = leadBody.shape === 'diamond' ? 'transform:rotate(45deg) scale(0.8);'
        : leadBody.shape === 'square' ? '' : 'border-radius:50%;';
      sw.style.cssText = `display:inline-block;width:10px;height:10px;${shape}box-sizing:border-box;`
        + (ring ? `border:2px solid ${ring};background:transparent;`
                : `background:${lead.fill || lead.color};`);
      const r = legendRow('bgroup', group, sw);
      r.text.textContent = `${lead.title || group} (${members.length})`;
      r.box.addEventListener('change', () => {
        for (const b of members) setShown(b.obj, r.box.checked);
        refreshOwnedLines(); sync();
      });
      legendBody.appendChild(r.row); n++;
    }
    // A cloud is one row, listed only while its optional set's mode shows it.
    for (const c of clouds) {
      if (!cloudInSet(c)) continue;
      const sw = document.createElement('span');
      sw.style.cssText = `display:inline-block;width:10px;height:10px;border-radius:50%;background:${c.data.color}`;
      const r = legendRow('cloud', c.data.key, sw);
      r.text.textContent = `${c.data.name} (${c.data.info.length.toLocaleString('en-US')})`;
      r.box.addEventListener('change', () => { c.on = r.box.checked; refreshOwnedLines(); sync(); });
      legendBody.appendChild(r.row); n++;
    }
    const lineGroups = new Map();
    for (const o of world.children) {
      const g = o.userData && o.userData.group;
      if (g && !o.isPoints && !bandMeshes.includes(o)) {
        if (!lineGroups.has(g)) lineGroups.set(g, o);
      }
    }
    // A line group of an optional set (the photosynthesis rings) is listed
    // only while its set is on, under the set's own heading, in its colour.
    let setHeading = null;
    for (const [group, first] of lineGroups) {
      const opt = first.userData.optional;
      if (opt && !optionalOn(opt)) continue;
      if (opt && setHeading !== opt) {
        const o = ((sys && sys.optionalSets) || []).find((x) => x.key === opt);
        legendBody.appendChild(heading(o ? o.label : opt));
        setHeading = opt;
      }
      const sw = document.createElement('span');
      sw.style.cssText = 'display:inline-block;width:12px;height:2px;'
        + `background:${opt ? first.userData.color : '#cccccc'}`;
      const r = legendRow('lgroup', group, sw);
      r.text.textContent = first.userData.groupTitle || group;
      r.box.addEventListener('change', () => {
        if (r.box.checked) lineGroupsOff.delete(group); else lineGroupsOff.add(group);
        refreshOwnedLines(); sync();
      });
      legendBody.appendChild(r.row); n++;
    }

    // Round more than one star every solvent has a band per star, and a row
    // each would bury the legend (Alpha Centauri: 24).  So one row per
    // solvent, moving that solvent's band round every star, unless "Enable
    // per-body solvents" asks for a row per star and solvent again.  A belt,
    // and a system with one band stack, are listed as they always were.
    const seen = new Set();
    const bandRows = [];
    const condensed = bandsCondense() && !perBodyBands;
    for (const m of bandMeshes) {
      const { group, legend: shown } = m.userData;
      const solvent = solventKey(m);
      const bySolvent = condensed && !!solvent;
      const key = bySolvent ? `solvent:${solvent}` : `group:${group}`;
      if (!shown || seen.has(key)) continue;
      seen.add(key);
      const sw = document.createElement('span');
      sw.style.cssText = `display:inline-block;width:10px;height:10px;background:${m.material.color.getStyle()}`;
      const r = legendRow(bySolvent ? 'bandsolvent' : 'band', bySolvent ? solvent : group, sw);
      r.box.addEventListener('change', () => (bySolvent ? setSolvent(solvent, r.box.checked)
                                                         : setGroup(group, r.box.checked)));
      bandRows.push(r.row);
    }
    if (bandRows.length) legendBody.appendChild(heading(sys.bandHeading || 'Bands and belts'));
    if (bandsCondense()) {
      // Above the rows it changes, so it stays in reach when they run off the bottom of the legend.
      const r = legendRow('perbody', '', document.createElement('span'));
      r.text.textContent = 'Enable per-body solvents';
      r.row.title = 'List every solvent band once per star, instead of once for all of them';
      r.row.style.cssText += ';margin-bottom:3px;color:#aab8c8';
      r.box.addEventListener('change', () => { perBodyBands = r.box.checked; legend._world = null; sync(); });
      legendBody.appendChild(r.row); n++;
    }
    for (const row of bandRows) { legendBody.appendChild(row); n++; }

    const arrows = world.children.filter((o) => o.userData && o.userData.legend
      && !o.userData.group && !o.isPoints && !bandMeshes.includes(o));
    if (arrows.length) legendBody.appendChild(heading('Reference'));
    for (const o of arrows) {
      const sw = document.createElement('span');
      sw.style.cssText = `display:inline-block;width:12px;height:2px;background:${o.userData.color}`;
      const r = legendRow('line', o.userData.name, sw);
      r.text.textContent = o.userData.name;
      r.box.addEventListener('change', () => { setShown(o, r.box.checked); sync(); });
      legendBody.appendChild(r.row); n++;
    }
    legend.style.display = n ? 'block' : 'none';
  }

  // The bar wraps on a narrow window, so what sits under it is placed from
  // its measured height rather than a fixed offset.  On a phone the two
  // folded headers share a row; an open band panel pushes the legend below
  // it, and an open legend (the panel is then folded) is drawn over the
  // panel's header rather than under it.
  function layout() {
    const t = bar.offsetTop + bar.offsetHeight + 8;
    toastEl.style.top = `${t}px`;
    if (panel) panel.el.style.top = `${t}px`;
    let lt = t;
    if (compact && panel && panel.el.style.display !== 'none' && panel.isOpen()) {
      lt = panel.el.getBoundingClientRect().bottom - root.getBoundingClientRect().top + 6;
    }
    // Everything at the bottom stands on the dock, and nothing reaches under it.
    const d = dock.offsetHeight;
    chrome.top = t; chrome.bottom = d;
    legend.style.top = `${lt}px`;
    legend.style.maxHeight = compact ? `calc(100% - ${lt + 8 + d}px)` : `min(70%, calc(100% - ${lt + 8 + d}px))`;
    legend.style.zIndex = compact && legendOpen ? '9999' : '10';
    credits.style.bottom = `${d + 6}px`;
    if (panel) panel.el.style.maxHeight = `calc(100% - ${t + 8 + d}px)`;
    // On a phone the info panel stops below the two folded headers as well, or a long one
    // (its sources are most of it) covers the button that opens the band inputs.
    let heads = 0;
    if (compact) {
      for (const [box, head] of [[panel && panel.el, panel && panel.el.firstElementChild], [legend, legendHead]]) {
        if (!box || box.style.display === 'none') continue;
        heads = Math.max(heads, head.offsetHeight + 2 * (head.offsetTop + box.clientTop));
      }
    }
    // band_kit.js's info panel is the page's, not this bar's: it reads these.
    const rs = document.documentElement.style;
    if (rs.getPropertyValue('--sa-heads') !== `${heads}px`) rs.setProperty('--sa-heads', `${heads}px`);
    if (rs.getPropertyValue('--sa-dock') !== `${d}px`) rs.setProperty('--sa-dock', `${d}px`);
    if (rs.getPropertyValue('--sa-top') !== `${t}px`) rs.setProperty('--sa-top', `${t}px`);
  }
  const chrome = { top: 0, bottom: 0 };
  // Long text (a burst's "… · 12 of 30 arrived") has a line of its own on a phone, over the scrubber.
  function paintDate() {
    const ownLine = compact && !!(sys && (sys.pulses || dateCh > 16));
    dock.style.flexWrap = ownLine ? 'wrap' : 'nowrap';
    Object.assign(dateEl.style, ownLine ? { order: '-1', flex: '1 0 100%', textAlign: 'center', minWidth: '' }
      : { order: '', flex: 'none', textAlign: 'right', minWidth: dateCh ? `${dateCh}ch` : '' });
  }
  window.addEventListener('resize', layout);

  function sync() {
    const bandsText = `◎  Bands: ${bandState() === 'None' ? 'Off' : bandState()}`;
    bandsBtn.textContent = compact ? bandsText.replace('  Bands:', '') : bandsText;
    if (compact) bandsBtn.setAttribute('aria-label', bandsText.slice(3)); else bandsBtn.removeAttribute('aria-label');
    const mf = sys && sys.motionFrames;
    // No Bands button for a scene with a frame button, or one not in AU (a view: it has no solvent bands).
    bandsBtn.style.display = mf || (sys && sys.units && sys.units !== 'AU') ? 'none' : '';
    frameBtn.style.display = mf ? '' : 'none';
    if (mf) {
      const o = mf.options.find((x) => x.key === motionFrame) || mf.options[0];
      const full = `${mf.title}: ${o.label}`;
      frameBtn.textContent = compact ? `⇢  ${o.label}` : `⇢  ${full}`;
      if (compact) frameBtn.setAttribute('aria-label', full); else frameBtn.removeAttribute('aria-label');
    }
    const allSets = (sys && sys.optionalSets) || [];
    const sets = allSets.filter((o) => !o.menu);
    for (const [k, b] of optBtns) b.style.display = sets.some((o) => o.key === k) ? '' : 'none';
    syncSetMenus(allSets);
    for (const o of sets) {
      let b = optBtns.get(o.key);
      if (!b) {
        b = document.createElement('button');
        b.style.cssText = css;
        b.dataset.optional = o.key;
        b.addEventListener('click', () => setOptional(o.key, nextOptional(o.key)));
        optWrap.appendChild(b);
        optBtns.set(o.key, b);
      }
      const on = optionalOn(o.key), mode = optionalMode(o.key);
      b.textContent = `✚  ${o.label}: ${on ? (mode ? mode.label : 'On') : 'Off'}`;
      b.dataset.mode = on ? (mode ? mode.key : 'on') : 'off';
      b.title = (o.title || '') + (o.count ? ` (${o.count})` : '');
      b.setAttribute('aria-pressed', String(on));
      b.style.background = on ? '#2a2a70' : '#111130';
    }
    skyBtn.textContent = `✦  Sky: ${skyOn() ? 'On' : 'Off'}`;
    skyBtn.title = sky.optional ? SKY_FAR_TITLE : SKY_TITLE;
    // A scene with no sky rotation has nothing to switch.
    skyBtn.style.display = SKY_URL && sky.have ? '' : 'none';
    skyCredit.style.display = skyOn() && sky.loaded && sky.have ? 'block' : 'none';
    if (panel) panel.el.style.display = solventBands().length ? 'block' : 'none';
    playBtn.textContent = anim.playing ? (compact ? '❚❚' : '❚❚ Pause') : (compact ? '▶' : '▶ Play');
    if (compact) playBtn.setAttribute('aria-label', anim.playing ? 'Pause' : 'Play');
    else playBtn.removeAttribute('aria-label');
    // A static figure (--mode static) has one moment and nothing to play.
    const animated = nFrames() > 1;
    for (const el of [playBtn, slider, dateEl]) el.style.display = animated ? '' : 'none';
    dock.style.display = animated ? 'flex' : 'none';
    paintDate();
    syncRanges();
    slider.max = Math.max(0, nFrames() - 1);
    slider.value = anim.frame;
    for (const [k, b] of Object.entries(sysBtns)) {
      b.style.background = k === current ? '#2a2a70' : '#111130';
    }
    // A system opened from the dropdown has no button; the dropdown names it
    // and is lit, as a featured system's button is.
    const entry = INDEX.find((e) => e.id === current);
    const other = !!(entry && !entry.featured);
    tabMore.textContent = `More Modeled Systems${other ? ` · ${entry.name}` : ''} ${moreOpen ? '▴' : '▾'}`;
    tabMore.style.background = other || moreOpen ? '#2a2a70' : '#111130';
    tabMore.setAttribute('aria-expanded', String(moreOpen));
    // Rebuilt whenever the scene is -- keyed on the world object, not the
    // system name, since re-opening the same system builds new objects and
    // rows still bound to the old ones would toggle nothing.
    if (legend._world !== world) { buildLegend(); legend._world = world; }
    // Bodies and arrows: the box follows the object.
    for (const box of legend.querySelectorAll('input[data-kind=body]')) {
      const b = bodies.find((x) => x.data.name === box.dataset.key);
      box.checked = !!(b && b.obj.visible);
    }
    for (const box of legend.querySelectorAll('input[data-kind=bgroup]')) {
      box.checked = bodies.some((b) => bodyLook(b.data).group === box.dataset.key && b.obj.visible);
    }
    for (const box of legend.querySelectorAll('input[data-kind=cloud]')) {
      const c = clouds.find((x) => x.data.key === box.dataset.key);
      box.checked = !!(c && c.pts.visible);
    }
    for (const box of legend.querySelectorAll('input[data-kind=lgroup]')) {
      box.checked = !lineGroupsOff.has(box.dataset.key);
    }
    for (const box of legend.querySelectorAll('input[data-kind=line]')) {
      const o = world.children.find((x) => x.userData && x.userData.name === box.dataset.key);
      box.checked = !!(o && o.visible);
    }
    // Names follow the sliders ("Water band (17.8 bar)"); a band with no
    // liquid phase at this pressure stays listed, dimmed, and says why.
    for (const box of legend.querySelectorAll('input[data-kind=band]')) {
      const group = bandMeshes.filter((m) => m.userData.group === box.dataset.key);
      box.checked = group.some((m) => m.userData.on);
      const row = box.parentElement, ring = group.some((m) => m.userData.hasRing);
      // Bodies' own shapes (galaxy outlines) are one row for them all, named by the group.
      row.querySelector('.sa3-legend-name').textContent = group[0].userData.owner
        ? `${box.dataset.key} (${group.length})` : group[0].userData.name;
      row.style.opacity = ring ? '1' : '0.45';
      row.title = ring ? '' : 'No liquid phase at this pressure';
    }
    // A solvent's one row for every star: on while any of its bands is, and
    // half-ticked while only some are (a search or a per-body row did that).
    // Its name is a band's own without the star.
    for (const box of legend.querySelectorAll('input[data-kind=bandsolvent]')) {
      const group = bandMeshes.filter((m) => solventKey(m) === box.dataset.key && m.userData.legend);
      if (!group.length) continue;       // mid-build: the rows are rebuilt on the next sync
      const on = group.filter((m) => m.userData.on).length;
      box.checked = on > 0;
      box.indeterminate = on > 0 && on < group.length;
      const row = box.parentElement, ring = group.some((m) => m.userData.hasRing);
      const u = group[0].userData, star = u.meta && u.meta.star;
      row.querySelector('.sa3-legend-name').textContent = star ? u.name.replace(` — ${star}`, '') : u.name;
      row.style.opacity = ring ? '1' : '0.45';
      row.title = ring ? '' : 'No liquid phase at this pressure';
    }
    for (const box of legend.querySelectorAll('input[data-kind=perbody]')) box.checked = perBodyBands;
    if (sys) document.title = sys.title;
    paintFeatured();
    paintLegend();
    paintMenu();
    // Last: the bar's height depends on the text just written into it.
    layout();
  }
  COMPACT.addEventListener('change', (e) => setCompact(e.matches || EMBED));
  if (COMPACT.matches || EMBED) setCompact(true, false);
  if (EMBED) sysWrap.style.display = 'none';     // one system: no featured row, no More Modeled Systems


  return {
    sync,
    setIndex,
    closeMore,
    // The next sync rebuilds the legend: an optional set came or went.
    relegend() { legend._world = null; },
    bandValues() { return panel ? panel.values() : null; },
    showInfo(name) {
      if (!K) return;
      K.showInfoPanel(name, sys && sys.info && sys.info[name]);
      infoShownAt = Date.now();
    },
    // Hide the info panel, unless it was opened less than `grace` ms ago.
    hideInfo(grace = 0) {
      if (K && Date.now() - infoShownAt >= grace) K.hideInfoPanel();
    },
    date(text, title) {
      dateEl.textContent = text; dateEl.title = title || '';
      if (dateFor !== world) { dateFor = world; dateCh = 0; }
      if (text.length > dateCh) { dateCh = text.length; paintDate(); }
    },
    // What the controls take of the window, top and bottom, in pixels.
    chrome: () => chrome,
    hover(b, x, y) {
      if (!b) { tip.style.display = 'none'; renderer.domElement.style.cursor = ''; return; }
      const p = b.at || b.obj.position;       // where it is, not where compressed distances draw it
      // Where Play moves the Sun too (modelled orbits), the distance is to where the Sun then is.
      const sun = sys.drift && sys.drift.paths
        && bodies.find((o) => o.data.path && !o.data.pos[0] && !o.data.pos[1] && !o.data.pos[2]);
      const far = sun && sun.at ? p.distanceTo(sun.at) : p.length();
      tip.innerHTML = sys.units && sys.units !== 'AU'
        // A view in light years (or thousands of them) is centred on the Sun: say how far away.
        ? `<b>${b.data.name}</b><br>${sys.units === 'ly' ? far.toFixed(2)
          : far.toLocaleString('en-US', far < 1 ? { maximumSignificantDigits: 2 }
            : { maximumFractionDigits: far < 100 ? 1 : 0 })} ${sys.units} from the Sun`
        : `<b>${b.data.name}</b><br>x ${p.x.toFixed(4)} AU<br>y ${p.y.toFixed(4)} AU<br>z ${p.z.toFixed(4)} AU`;
      Object.assign(tip.style, { display: 'block', left: `${x + 14}px`, top: `${y + 14}px` });
      renderer.domElement.style.cursor = 'pointer';
    },
    toast,
    clearToast,
    suggest: openSuggest,
    about: () => openAbout(null),
  };
})();

// ── Loop ────────────────────────────────────────────────────────────────────
// A phone browser draws its own bars over the page (Safari's address bar,
// along the bottom), and a root as tall as the layout viewport leaves the
// dock under them.  The visual viewport is the part that shows: the root is
// exactly that.  Not while the page is pinch-zoomed, and not for a keyboard,
// which would squeeze the scene for as long as a search is being typed.
function fitRoot() {
  const vv = window.visualViewport;
  if (!vv || Math.abs(vv.scale - 1) > 0.01) return;
  const a = document.activeElement;
  const typing = a && (a.tagName === 'TEXTAREA' || (a.tagName === 'INPUT' && /^(text|search|email|url|number|)$/.test(a.type)));
  if (typing && vv.height < window.innerHeight - 100) return;
  root.style.top = `${vv.offsetTop}px`;
  root.style.height = `${vv.height}px`;
}
function resize() {
  fitRoot();
  const w = root.clientWidth || window.innerWidth, h = root.clientHeight || window.innerHeight;
  const changed = w !== sizedTo[0] || h !== sizedTo[1];
  sizedTo = [w, h];
  renderer.setSize(w, h);
  labelRenderer.setSize(w, h);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  for (const m of lineMats) m.resolution.set(w, h);
  return changed;
}
let sizedTo = [0, 0];
// A turned phone, or a window dragged narrower, is framed again -- if the view
// is still the one Orient or the opening gave, and not the user's own.
// Only where the size did change: a keyboard put away, or Safari's bars moving
// the viewport without resizing it, calls this too and has nothing to re-frame.
function resized() {
  if (resize() && lastFraming && sys) lastFraming();
}
window.addEventListener('resize', resized);
if (window.visualViewport) {
  window.visualViewport.addEventListener('resize', resized);
  // The bars sliding in or out can move the viewport without resizing it.
  window.visualViewport.addEventListener('scroll', () => { if (root.style.top !== `${window.visualViewport.offsetTop}px`) resized(); });
}
// A keyboard put away: the root takes the whole window again.
document.addEventListener('focusout', () => setTimeout(resized, 300));

const FRAME_MS = 50;       // one figure frame per 50 ms, as the Plotly player
// A span that declares how long it plays (`seconds`, animation.play_seconds: a
// long one plays for longer, so the inner bodies can be followed) spreads the
// figure's frames over that; anything else keeps the Plotly player's pace.
function frameMs() {
  const span = !sys.drift && spanNow();
  return span && span.seconds ? span.seconds * 1000 / nFrames() : FRAME_MS;
}
function loop(now) {
  requestAnimationFrame(loop);
  const dt = anim.last ? now - anim.last : 0;
  anim.last = now;
  if (sys && anim.playing && nFrames() > 1) { setFrame(anim.frame + dt / frameMs()); ui.sync(); }
  stepFollow();
  stepFlight(now);
  stepSpin();
  controls.update();
  renderer.clear();
  if (skyOn() && sky.loaded && sky.have) {
    sky.camera.quaternion.copy(camera.quaternion);
    if (sky.camera.fov !== camera.fov || sky.camera.aspect !== camera.aspect) {
      sky.camera.fov = camera.fov; sky.camera.aspect = camera.aspect;
      sky.camera.updateProjectionMatrix();
    }
    renderer.render(sky.scene, sky.camera);
  }
  renderer.render(scene, camera);
  labelRenderer.render(scene, camera);
}

// Test and debugging handle.  Nothing in the viewer reads it.
window.__SA3 = {
  get key() { return current; },
  switchTo: build, setBands, setGroup, setSolvent, bandsCondense, perBodyBands: () => perBodyBands, orient, frameBody, search, recomputeBands,
  bandState, bandValues: () => ui.bandValues(), goBack,
  viewHistory: () => viewHistory.length,
  flying: () => !!flight,
  bands: () => bandMeshes, bodies: () => bodies, clouds: () => clouds,
  camera, controls, renderer, scene,
  lineTrim: () => trimmed.ok,
  markerPx,
  rotateView, spinning: () => !!spin,
  settle: () => { if (spin) { rotateView(spin); spin = null; } },   // the coast, at once
  pick,
  sky: () => ({ on: skyOn(), loaded: sky.loaded, have: sky.have, optional: sky.optional, url: !!SKY_URL }),
  lines: () => world ? world.children.filter((o) => o.userData && o.userData.name && !o.isPoints
    && !bandMeshes.includes(o)) : [],
  units: () => (sys && sys.units) || 'AU',
  motionFrame: () => motionFrame, setMotionFrame,
  driftRange: () => driftRange, setDriftRange,
  pulses: () => pulse && { act: pulse.act, years: pulse.years, flying: [...pulse.flying],
    drawn: pulse.pts.geometry.drawRange.count,
    at: Array.from(pulse.pts.geometry.attributes.position.array.slice(0, 3 * pulse.pts.geometry.drawRange.count)),
    shell: pulse.shell.visible ? pulse.shell.scale.x : null },
  coneLookup: (x, col) => coneLookup(x, col),
  timeSpan: () => timeSpan, setTimeSpan, timeSpans, autoplay: autoplayKey,
  trails: () => (world ? world.children.filter((o) => o.userData && o.userData.trail) : []),
  optional: (key) => optionalOn(key), setOptional,
  optionalMode: (key) => (optionalState.get(key) || false),
  compressed: compressOn, markerSize: (b) => bodySize(b.data), infoFor,
  showInfo: (name) => ui.showInfo(name),
  setSky, skyUV,
  setFrame, nFrames, anim: () => anim, frameMs, following: () => following && following.b.data.name,
  open: (id) => openSystem(id),
  music: () => music.state(), setMusic: (on) => music.setOn(on), pickTrack: (key) => music.pick(key),
  musicElement: () => music.element(),
  linked: () => linkedTo,
};

// ── Opening systems ─────────────────────────────────────────────────────────
// The index is what the system dropdown searches: the server's list in the
// web app, or just the systems in the file otherwise.
async function loadIndex() {
  if (API) {
    try {
      const r = await fetch(INDEX_URL);
      const d = await r.json();
      INDEX = d.systems || [];
      CATALOG_TITLE = (d.catalog && d.catalog.title) || '';
    } catch (e) {
      INDEX = [];
      ui.toast('Could not reach the Hybrasil server', false);
    }
  } else {
    INDEX = Object.keys(SYSTEMS).map((k) => ({
      // A subview (Proxima Centauri) has no button: it is listed under Other, as the web app lists it.
      id: k, name: LABELS[k] || k, featured: KINDS[k] !== 'subview', aliases: [], kind: KINDS[k] || 'planetary',
      planets: (SYSTEMS[k].bodies || []).map((b) => b.name) }));
  }
  ui.setIndex(INDEX);
}

// Open a system by id, fetching its scene first if this page does not have
// it.  Picks can overlap -- a slow catalog system, then a quick click on a
// featured one -- so only the latest pick is built.
let openToken = 0;
async function openSystem(id) {
  const token = ++openToken;
  const entry = INDEX.find((e) => e.id === id);
  const name = entry ? entry.name : id;
  if (!SYSTEMS[id]) {
    if (!API) {
      ui.toast(`${name} is not in this file — run python -m hybrasil.cli --serve`, false);
      return false;
    }
    ui.toast(`Loading ${name}…`, false);
    try {
      const from = (entry && entry.url) || `${API}/systems/${encodeURIComponent(id)}`;
      const r = await fetch(BASE ? new URL(from, BASE) : from);
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || r.statusText);
      // A view's entries stay with its scene; a system's go in the page's table (infoFor).
      if (entry && entry.view) d.scene.info = Object.assign({}, d.scene.info, d.body_info);
      else window._SA_BODY_INFO = Object.assign(window._SA_BODY_INFO || {}, d.body_info || {});
      SYSTEMS[id] = d.scene;
    } catch (e) {
      if (token === openToken) ui.toast(`Could not load ${name}: ${e.message}`, false);
      return false;
    }
  }
  if (token !== openToken) return false;
  ui.clearToast();              // the "Loading…" is done
  build(id);
  // A view with a picture to open on plays it when it is picked, not when a tab is reopened on it.
  cancelOpening();
  if (!booting) playOpening();
  return true;
}

window.__SA3.openSystem = openSystem;
window.__SA3.index = () => INDEX;

// The info panel's "Go to system" button, on a star in Nearby Stellar Motion.
// Offered only for a system this page can open: any the server lists in the
// web app, only the featured ones in a file page.
if (window.SABandKit && window.SABandKit.setInfoGoto) {
  window.SABandKit.setInfoGoto({
    can: (id) => id !== current && (!!SYSTEMS[id] || INDEX.some((e) => e.id === id)),
    // The star's hover tooltip would otherwise outlive the view it was in.
    go: (id) => { ui.hideInfo(); ui.hover(null); openSystem(id); },
  });
}
// Its "Suggest Changes" button: the form, with that body as the object.
if (window.SABandKit && window.SABandKit.setInfoClose) window.SABandKit.setInfoClose(true);
if (window.SA3_SUGGEST_URL && !EMBED && window.SABandKit && window.SABandKit.setInfoSuggest) {
  window.SABandKit.setInfoSuggest({ go: (name) => ui.suggest({ object: name }) });
}

// ── Intro ───────────────────────────────────────────────────────────────────
// The web app's arrival (docs/architecture/web-app.md, "Intro").  The page's
// inline script has already decided it (SA3_ARRIVED: a link, a typed or
// searched URL; never a reload) and put up the map (SA3_INTRO_PLAY, the slide
// nearest the window's shape) before this module loaded.  An arrival opens a
// random body of a random system -- weighted by n_bodies, so every star,
// planet and moon of every system but the Stellar Motion ones is about as
// likely as any other -- framed small, where the island is.  Then the whole
// map fades at once, and the camera eases out to the body's usual
// double-click framing and names it.  A reload reopens the
// system the tab was last on (keepSystem), with no intro.
const INTRO = window.SA3_INTRO_PLAY || null;
const introEl = document.getElementById('sa3-intro');
const INTRO_MAP_MS = 1500;      // the map, before it fades
const INTRO_FADE_MS = 1250;     // the map fading (the CSS transition's), slow then fast
const INTRO_WAIT_MS = 12000;    // a scene this slow: lift the map without it
const intro = { state: INTRO && introEl ? 'map' : 'off', slide: INTRO ? INTRO.name : null,
                body: null };
let introSkip = () => {};
const introSkipped = new Promise((r) => { introSkip = r; });
if (intro.state === 'map') {
  // A click or a key skips to the fades; before there is a body to show, it
  // simply lifts the map.
  const skip = () => { introSkip(); if (!intro.body) closeIntro(null); };
  introEl.addEventListener('pointerdown', skip);
  window.addEventListener('keydown', skip, { once: true });
  setTimeout(() => { if (intro.state === 'map' && !intro.body) closeIntro(null); }, INTRO_WAIT_MS);
} else if (introEl) introEl.remove();

function keepSystem(key) {
  if (!API) return;
  try { sessionStorage.setItem('sa3.system', key); } catch (e) { /* storage blocked */ }
}
function keptSystem() {
  if (!API) return null;
  try { return sessionStorage.getItem('sa3.system'); } catch (e) { return null; }
}

function randomSystem() {
  const pool = INDEX.filter((e) => e.kind !== 'motion' && !e.view && e.n_bodies > 0);
  let r = Math.random() * pool.reduce((n, e) => n + e.n_bodies, 0);
  for (const e of pool) if ((r -= e.n_bodies) < 0) return e.id;
  return pool.length ? pool[pool.length - 1].id : null;
}

// ── Links ───────────────────────────────────────────────────────────────────
// ?system=<slug> opens the map on one system or view, with no intro and no
// random pick (the page's inline script has already let the intro go).  The
// slug is the index entry's (web/links.py); an id, a name or an alias is taken
// too, so a link typed by hand works.  &body=<name> frames one body, as a
// search for it would, and &bands=1 switches the bands on, as the Bands button
// would.  The address follows the reader from system to system (linkSystem), so
// what is in the address bar is always a link to what is on screen.
// docs/architecture/web-app.md, "Links".
const LINK = (() => { try { return new URLSearchParams(location.search); } catch (e) { return new URLSearchParams(''); } })();
let linkedTo = null;            // the system the link opened, while its &body and &bands still apply
// In a panel the link is what the assistant's tool call asked for, not the address.
let panelTarget = null;
const linkValue = (k) => (panelTarget ? (panelTarget[k] === true ? '1' : String(panelTarget[k] || ''))
  : (LINK.get(k) || ''));
function fullMapUrl() {
  const e = INDEX.find((x) => x.id === current);
  const site = (ABOUT_SITE || location.origin).replace(/\/$/, '');
  const on = (e && e.slug) || current;
  return on ? `${site}/?system=${encodeURIComponent(on)}` : `${site}/`;
}
function linkedSystem() {
  const want = linkValue('system').trim();
  if (!want) return null;
  const low = want.toLowerCase();
  const same = (s) => String(s || '').toLowerCase() === low;
  const e = INDEX.find((x) => x.slug === low) || INDEX.find((x) => same(x.id))
    || INDEX.find((x) => same(x.name)) || INDEX.find((x) => (x.aliases || []).some(same));
  if (e) return e.id;
  return Object.keys(SYSTEMS).find(same) || null;
}
function linkSystem(key) {
  if (!API || PANEL) return;    // a file page has one address; a panel's is its host's
  const e = INDEX.find((x) => x.id === key);
  try {
    const u = new URL(location.href);
    if (key !== linkedTo) { u.searchParams.delete('body'); u.searchParams.delete('bands'); }
    u.searchParams.set('system', (e && e.slug) || key);
    history.replaceState(history.state, '', u);
  } catch (err) { /* a sandboxed frame: the address stays as it is */ }
}
// What the link asked for beyond the system, once it is on screen.
function applyLink() {
  const body = linkValue('body').trim();
  if (/^(1|on|true)$/i.test(linkValue('bands'))) setBands(true);
  if (!body) return;
  // The name as written first: a search takes "ups And B", a star, for "ups And b", its neighbour's planet.
  const b = bodies.find((x) => x.data.name === body);
  if (b) frameBody(b); else search(body);
}

function startingSystem() {
  const known = (id) => !!id && (!!SYSTEMS[id] || INDEX.some((e) => e.id === id));
  linkedTo = linkedSystem();
  if (linkedTo) return linkedTo;
  const pick = window.SA3_ARRIVED ? randomSystem() : keptSystem();
  if (known(pick)) return pick;
  const first = window.SA3_INITIAL;
  return known(first) ? first : (INDEX[0] && INDEX[0].id);
}

// Any star, planet or moon, candidates and hypotheticals included (framing
// one shows it); not a barycentre, nor a reference body from an optional set.
function randomBody() {
  const info = window._SA_BODY_INFO || {};
  const typed = bodies.filter((b) => !b.data.optional);
  const pool = typed.filter((b) => info[b.data.name] && info[b.data.name].type
    && info[b.data.name].type !== 'barycentre');
  const from = pool.length ? pool : typed;
  return from.length ? from[Math.floor(Math.random() * from.length)] : null;
}

// The island on screen, in px: the slide is drawn `cover`, centred.
function islandOnScreen(slide) {
  const W = innerWidth, H = innerHeight;
  const k = Math.max(W / slide.width, H / slide.height);
  return { x: (W - slide.width * k) / 2 + slide.island.x * slide.width * k,
           y: (H - slide.height * k) / 2 + slide.island.y * slide.height * k,
           r: Math.max(slide.island.r * slide.width * k, 8), W, H };
}

// Frame `b` at once, its framing half-width the island's size, and the view
// shifted so the body sits where the island is rather than mid-screen: as the
// map fades, the body is found where the island was.
function frameOnIsland(b, slide) {
  const { p, half } = bodyFrame(b);
  const h = islandOnScreen(slide);
  const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
  const d = half * (h.H / 2) / (h.r * tan);
  const wpp = 2 * d * tan / h.H;                     // world units per pixel at the body
  const dir = camera.position.clone().sub(controls.target).normalize();
  camera.updateMatrixWorld();
  const right = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0);
  const up = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 1);
  const t = p.clone().addScaledVector(right, -(h.x - h.W / 2) * wpp)
    .addScaledVector(up, (h.y - h.H / 2) * wpp);
  flight = null; spin = null; lastFraming = null; following = null;
  controls.target.copy(t);
  camera.position.copy(t).addScaledVector(dir, d);
  controls.update();
}

const introWait = (ms) => Promise.race([new Promise((r) => setTimeout(r, ms)), introSkipped]);
const introFrames = (n) => new Promise((r) => {
  const f = () => (--n <= 0 ? r() : requestAnimationFrame(f));
  requestAnimationFrame(f);
});

async function arrive() {
  const b = randomBody();
  if (!b) { closeIntro(null); return; }
  intro.body = b.data.name;
  if (intro.state !== 'map') { frameBody(b); return; }     // no map, or it was lifted
  revealBody(b);
  pushView();                         // Back: the whole system
  frameOnIsland(b, INTRO);
  try {
    const t0 = await Promise.race([window.SA3_INTRO_SHOWN, introSkipped.then(() => 0)]);
    await introWait(Math.max(0, t0 + INTRO_MAP_MS - performance.now()));
  } catch (e) { /* the map never loaded: straight to the body */ }
  await introFrames(2);
  closeIntro(b);
}

function closeIntro(b) {
  if (intro.state !== 'map') return;
  intro.state = 'fading';
  introEl.classList.add('sa3-intro-out');
  if (b) {
    const { p, half } = bodyFrame(b);
    const dir = camera.position.clone().sub(controls.target).normalize();
    flyTo(p, p.clone().addScaledVector(dir, fitDistance(half, half * 2.2)));
    follow(b);
    ui.toast(b.data.name);
    ui.showInfo(b.data.name);
  }
  // The system starts to move as the map lifts, the camera with the body it shows ("Autoplay").
  startAutoplay();
  // And the music begins as the map is gone ("Music", above).
  setTimeout(() => { introEl.remove(); intro.state = 'done'; music.start(); }, INTRO_FADE_MS);
}

window.__SA3.intro = () => ({ ...intro, arrived: !!window.SA3_ARRIVED });

// ── Opening ─────────────────────────────────────────────────────────
// A view may open on a picture (docs/architecture/web-app.md, "Opening"): the scene's
// `opening` names it, the switch that allows it and the set it turns on, and gives two points
// of the scene, `anchor` and `ruler`.  Each slide gives the same two points of the picture
// (`mark`, `ruler`), how large the whole picture starts (`full`) and the part of it, centred
// on the mark, that it then zooms in to (`box`).  The camera looks down `normal` with the
// anchor under the mark and the ruler's end under the ruler's as they lie once zoomed in, the
// mark at the window's centre, so what is drawn on the picture lies over what is drawn in the
// scene; then the picture fades as the intro's map does, and the camera stays where it is:
// the reader is left looking at the picture's own framing, in the scene.  Orient leaves it.
// It plays when the view is picked, never when the page starts on it, and not with ?intro=0,
// reduced motion, or its switch off.  The viewer knows no view by name.
const OPENINGS = window.SA3_OPENINGS || null;
const OPENING_REST_MS = 500;    // on the whole picture, before it moves
const OPENING_ZOOM_MS = 500;    // the whole picture to its box
const OPENING_NOTE_MS = 7000;   // the note stays this long once the picture has gone
const OPENING_NOTE_FADE_MS = 1000;
const opening = { state: 'off', image: null, slide: null, view: null };
let openingEl = null, openingNoteEl = null, openingToken = 0, booting = true;

function openingAllowed() {
  const o = sys && sys.opening;
  if (!o || !OPENINGS || !OPENINGS[o.image] || !OPENINGS[o.image].slides.length) return false;
  if (EMBED || !optionalOn(o.set) || INTRO_OFF) return false;
  try { if (matchMedia('(prefers-reduced-motion: reduce)').matches) return false; } catch (e) { /* no matchMedia */ }
  return true;
}

function cancelOpening() {
  openingToken++;
  if (openingEl) { openingEl.remove(); openingEl = null; }
  if (openingNoteEl) { openingNoteEl.remove(); openingNoteEl = null; }
  opening.state = 'off'; opening.image = null; opening.slide = null; opening.view = null;
}

// Where a slide's picture lies in the window: its left, top and px per picture px.
// 'full': the whole picture, centred.  'box': the slide's box covering the window, the mark centred.
function slideFrame(slide, view) {
  const W = innerWidth, H = innerHeight;
  if (view === 'full') {
    const k = Math.min(W, H) * slide.full / Math.max(slide.width, slide.height);
    return { x: (W - slide.width * k) / 2, y: (H - slide.height * k) / 2, k };
  }
  const k = Math.max(W / (slide.box.w * slide.width), H / (slide.box.h * slide.height));
  return { x: W / 2 - slide.mark.x * slide.width * k, y: H / 2 - slide.mark.y * slide.height * k, k };
}

// A point of a slide on screen, in px, once the picture has zoomed in to its box.
function slidePoint(slide, p) {
  const f = slideFrame(slide, 'box');
  return { x: f.x + p.x * slide.width * f.k, y: f.y + p.y * slide.height * f.k };
}

// Look down `o.normal` with o.anchor under the slide's mark and o.ruler under its ruler's end:
// two points fix the scale and the roll.  The camera sits a hair off the normal, toward screen-down,
// which is what gives a camera looking along its own `up` a roll (orient()).
function frameUnderPicture(slide, o) {
  const m = slidePoint(slide, slide.mark), r = slidePoint(slide, slide.ruler);
  const A = new THREE.Vector3(...o.anchor), n = new THREE.Vector3(...o.normal).normalize();
  const along = new THREE.Vector3(...o.ruler).sub(A);
  const px = Math.hypot(r.x - m.x, r.y - m.y);
  const wpp = along.length() / px;                     // world units per pixel
  const d = wpp * innerHeight / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2));
  const e = along.normalize(), f = n.clone().cross(e).normalize();
  const c = (r.x - m.x) / px, s = -(r.y - m.y) / px;  // the ruler's direction on screen, y up
  const right = e.clone().multiplyScalar(c).addScaledVector(f, -s);
  const up = e.clone().multiplyScalar(s).addScaledVector(f, c);
  const t = A.clone().addScaledVector(right, (innerWidth / 2 - m.x) * wpp)
    .addScaledVector(up, (m.y - innerHeight / 2) * wpp);
  flight = null; spin = null; lastFraming = null; following = null;
  controls.maxDistance = Math.max(controls.maxDistance, d * 1.01);
  camera.up.copy(n);
  controls.target.copy(t);
  camera.position.copy(t).addScaledVector(n, d).addScaledVector(up, -d * 1e-3);
  controls.update();
}

// The opening's note: what the picture is, in the scene's own words (`opening.note`: a title
// and paragraphs).  Bottom right, over the picture from the start; it outlasts the picture by
// OPENING_NOTE_MS, then fades.  Its close button, or leaving the view, takes it away sooner.
// Not on a phone (COMPACT): there it would cover half the picture it is about.
function showOpeningNote(note) {
  if (!note || !(note.paragraphs || []).length || COMPACT.matches) return null;
  const box = document.createElement('div');
  box.id = 'sa3-opening-note';
  box.setAttribute('role', 'note');
  box.style.cssText = 'position:fixed;right:12px;bottom:28px;z-index:100001;box-sizing:border-box;'
    + 'width:380px;max-width:calc(100vw - 24px);max-height:calc(100dvh - 56px);overflow:auto;'
    + 'background:rgba(17,17,48,0.94);color:#cfe6ff;border:1px solid #333366;border-radius:6px;'
    + 'padding:12px 14px;font-family:monospace;font-size:12px;line-height:1.5;'
    + `transition:opacity ${OPENING_NOTE_FADE_MS}ms ease;`;
  const close = document.createElement('button');
  close.type = 'button';
  close.textContent = '\u00d7';
  close.setAttribute('aria-label', 'Close');
  close.style.cssText = 'float:right;margin:-6px -6px 0 8px;background:none;border:none;color:#aaddff;'
    + 'font-size:18px;line-height:1;cursor:pointer;padding:4px;';
  close.addEventListener('click', () => { box.remove(); if (openingNoteEl === box) openingNoteEl = null; });
  box.appendChild(close);
  if (note.title) {
    const h = document.createElement('div');
    h.textContent = note.title;
    h.style.cssText = 'font-weight:bold;color:#ffffff;margin-bottom:6px;';
    box.appendChild(h);
  }
  note.paragraphs.forEach((t, i) => {
    const para = document.createElement('p');
    para.textContent = t;
    para.style.margin = i ? '8px 0 0' : '0';
    box.appendChild(para);
  });
  document.body.appendChild(box);
  openingNoteEl = box;
  return box;
}

COMPACT.addEventListener('change', () => {
  if (COMPACT.matches && openingNoteEl) { openingNoteEl.remove(); openingNoteEl = null; }
});

function fadeOpeningNote(box) {
  if (!box || !box.isConnected) return;
  box.style.opacity = '0';
  setTimeout(() => { box.remove(); if (openingNoteEl === box) openingNoteEl = null; }, OPENING_NOTE_FADE_MS);
}

async function playOpening() {
  if (!openingAllowed()) return;
  const o = sys.opening, token = ++openingToken, key = sys;
  const live = () => token === openingToken && sys === key;
  const aspect = Math.log(innerWidth / Math.max(innerHeight, 1));
  const shape = (sl) => Math.log(sl.box.w * sl.width / (sl.box.h * sl.height));
  const slide = OPENINGS[o.image].slides.reduce((a, b) =>
    (Math.abs(shape(b) - aspect) < Math.abs(shape(a) - aspect) ? b : a));
  const el = document.createElement('div');
  el.id = 'sa3-opening';
  el.setAttribute('aria-hidden', 'true');
  el.style.cssText = 'position:fixed;inset:0;z-index:100000;cursor:pointer;overflow:hidden;'
    + `background-color:${slide.colour};transition:opacity ${INTRO_FADE_MS}ms cubic-bezier(0.5, 0, 0.75, 0);`;
  el.style.transitionTimingFunction = 'linear(0, 0.1 20%, 0.5 80%, 1)';     // kept where it is understood
  const pic = document.createElement('div');
  pic.id = 'sa3-opening-picture';
  pic.style.cssText = `position:absolute;left:0;top:0;width:${slide.width}px;height:${slide.height}px;`
    + 'transform-origin:0 0;background-size:100% 100%;background-repeat:no-repeat;will-change:transform;';
  const place = (view) => {
    const f = slideFrame(slide, view);
    pic.style.transform = `translate(${f.x}px, ${f.y}px) scale(${f.k})`;
    opening.view = view;
  };
  el.appendChild(pic);
  document.body.appendChild(el);
  openingEl = el;
  if (openingNoteEl) openingNoteEl.remove();
  const note = showOpeningNote(o.note);
  Object.assign(opening, { state: 'picture', image: o.image, slide: slide.name });
  place('full');
  if (o.show) setOptional(o.show, true);
  frameUnderPicture(slide, o);
  const reframe = () => { if (live() && opening.state !== 'done') { place(opening.view); frameUnderPicture(slide, o); } };
  window.addEventListener('resize', reframe);
  let skip = () => {}, wasSkipped = false;
  const skipped = new Promise((r) => { skip = () => { wasSkipped = true; r(); }; });
  const wait = (ms) => Promise.race([new Promise((r) => setTimeout(r, ms)), skipped]);
  el.addEventListener('pointerdown', skip);
  window.addEventListener('keydown', skip, { once: true });
  const loaded = new Promise((resolve) => {
    const img = new Image();
    img.onload = () => { pic.style.backgroundImage = `url("${slide.image}")`; resolve(true); };
    img.onerror = () => resolve(false);
    img.src = slide.image;
  });
  // The whole picture, a moment; then in to its box; then on the box for the rest of the time the
  // intro's map is held.  A click or a key goes straight to the box and the fade; a picture that
  // fails to load, or is slow, is lifted.
  if (await Promise.race([loaded, wait(INTRO_WAIT_MS)])) {
    await introFrames(2);
    await wait(OPENING_REST_MS);
    if (live() && !wasSkipped) {
      pic.style.transition = `transform ${OPENING_ZOOM_MS}ms cubic-bezier(0.45, 0, 0.55, 1)`;
      opening.state = 'zoom';
      place('box');
      await wait(OPENING_ZOOM_MS);
      await wait(Math.max(0, INTRO_MAP_MS - OPENING_REST_MS - OPENING_ZOOM_MS));
    }
  }
  if (live()) {
    pic.style.transition = 'none';
    place('box');
  }
  await introFrames(2);
  if (live()) {
    opening.state = 'fading';
    el.style.opacity = '0';
    await new Promise((r) => setTimeout(r, INTRO_FADE_MS));
  }
  window.removeEventListener('resize', reframe);
  window.removeEventListener('keydown', skip);
  if (!live()) return;
  el.remove();
  openingEl = null;
  opening.state = 'done';       // and the camera stays: the picture's framing, in the scene
  setTimeout(() => fadeOpeningNote(note), OPENING_NOTE_MS);
}

window.__SA3.opening = () => ({ ...opening });

// ── In a panel ──────────────────────────────────────────────────────────────
// A panel shows the system its tool call named or says why it cannot.  It never
// falls back to another system, as the site does: that would be a map of the Sun's
// planets under a question about Sirius.
let panelCalls = 0;
function panelNotice(text) {
  let el = document.getElementById('sa3-panel-notice');
  if (!text) { if (el) el.remove(); return; }
  if (!el) {
    el = document.createElement('div');
    el.id = 'sa3-panel-notice';
    el.setAttribute('role', 'status');
    // Over the whole map: what is under it is not what was asked for.
    Object.assign(el.style, { position: 'fixed', inset: '0', zIndex: 10000, display: 'flex',
      flexDirection: 'column', gap: '10px', alignItems: 'center', justifyContent: 'center', padding: '24px', boxSizing: 'border-box',
      textAlign: 'center', background: '#05050f', color: '#ccccee', font: '14px/1.5 sans-serif' });
    document.body.appendChild(el);
  }
  el.textContent = text;
  const site = document.createElement('a');     // its click goes to the host, as every link's does here
  site.href = ABOUT_SITE || 'https://hybrasil.app';
  site.textContent = 'Open Hybrasil ↗';
  site.style.color = '#aabbee';
  el.appendChild(site);
}
async function openPanelTarget(t) {
  const call = ++panelCalls;        // only the latest call may speak: an overtaken load also ends false
  panelTarget = t;
  linkedTo = t && !t.failed ? linkedSystem() : null;
  if (!linkedTo) {
    const asked = t && t.system;
    panelNotice(!INDEX.length ? 'The Hybrasil map could not be loaded.'
      : t && t.failed ? 'There is no map to show: the system asked for was not found on the Hybrasil map.'
        : asked ? `“${asked}” is not on the Hybrasil map.` : 'No system was named for the map to show.');
    return;
  }
  const entry = INDEX.find((e) => e.id === linkedTo);
  const opened = await openSystem(linkedTo);
  if (call !== panelCalls) return;
  if (!opened) { panelNotice(`The map of ${entry ? entry.name : linkedTo} could not be loaded.`); return; }
  panelNotice(null);
  applyLink();
}

requestAnimationFrame(loop);
(async () => {
  await loadIndex();
  // A panel waits to be told which system its tool call was for, then follows any later call.
  if (PANEL) {
    const first = PANEL.wanted(8000);
    PANEL.onTarget = openPanelTarget;
    await openPanelTarget(await first);
    booting = false;
    window.__SA3.ready = true;
    closeIntro(null);
    return;
  }
  const start = startingSystem();
  let opened = start ? await openSystem(start) : false;
  // A random catalog system that failed to load: the usual first system.
  const first = window.SA3_INITIAL;
  if (!opened && start !== first && (SYSTEMS[first] || INDEX.some((e) => e.id === first))) {
    opened = await openSystem(first);
  }
  if (opened && linkedTo && current === linkedTo) applyLink();
  else linkedTo = null;
  booting = false;
  window.__SA3.ready = true;
  if (window.SA3_ARRIVED && opened) await arrive();
  else closeIntro(null);
  // No map to fade (a reload, back/forward, reduced motion): the music starts with the scene.
  if (intro.state === 'off') music.start();
})();
