// SPDX-FileCopyrightText: 2026 Cade Summers
// SPDX-License-Identifier: AGPL-3.0-or-later
// The map as a panel in an AI assistant's conversation: its side of the MCP
// Apps conversation with the host (SEP-1865, 2026-01-26), in plain JavaScript.
//
// web/mcp_panel.py puts this in the panel page ahead of the viewer, which
// finds it as window.SA3_PANEL (three_viewer.js, EMBED).  The host is the
// parent window; every message is JSON-RPC 2.0 over postMessage:
//
//   panel -> host   ui/initialize                   who we are; the host answers with its context
//   panel -> host   ui/notifications/initialized    after which the host may speak
//   host -> panel   ui/notifications/tool-input     show_system's arguments
//   host -> panel   ui/notifications/tool-result    its result: the slug to open, a body, bands
//   panel -> host   ui/notifications/size-changed   how tall we would like to be
//   panel -> host   ui/open-link                    a panel cannot open a window itself
//
// It says it is ready before the viewer has loaded anything: Claude gives a
// panel 15 seconds to do so.  docs/architecture/mcp.md, "The panel".
(function () {
  'use strict';
  var HEIGHT = 560;             // what we ask for; the host caps it
  var host = window.parent, nextId = 1, waiting = {};
  var target = null, settled = false, heard = [], panel;

  function post(msg) { try { host.postMessage(msg, '*'); } catch (e) { /* no host: a page opened by hand */ } }
  function request(method, params) {
    return new Promise(function (resolve) {
      var id = nextId++;
      waiting[id] = resolve;
      post({ jsonrpc: '2.0', id: id, method: method, params: params || {} });
    });
  }
  function notify(method, params) { post({ jsonrpc: '2.0', method: method, params: params || {} }); }

  // The result names the system by slug; the arguments are what the model typed.
  // A host may pass only its text, which is the same JSON.  A call that failed has a
  // message and no system: what was typed is then not to be guessed at.
  function fromResult(p) {
    var s = p && p.structuredContent;
    var text = p && p.content && p.content[0] && p.content[0].text;
    if (p && p.isError) return { failed: String(text || 'The map could not be opened.') };
    if (!s && text) { try { s = JSON.parse(text); } catch (e) { s = null; } }
    return s && s.slug ? { system: s.slug, body: s.body || '', bands: !!s.bands } : null;
  }
  function fromInput(p) {
    var a = p && p.arguments;
    return a && a.system ? { system: String(a.system), body: a.body || '', bands: !!a.bands } : null;
  }
  function want(t, final) {
    if (!t) return;
    target = t;
    settled = !!final;                        // the viewer may not be listening yet
    if (panel.onTarget && panel.shown) { if (final) panel.onTarget(t); return; }
    if (final) heard.splice(0).forEach(function (f) { f(t); });
  }

  window.addEventListener('message', function (ev) {
    if (ev.source !== host) return;
    var m = ev.data;
    if (!m || m.jsonrpc !== '2.0') return;
    if (m.method === undefined) {             // an answer to one of ours
      var done = waiting[m.id];
      delete waiting[m.id];
      if (done) done(m.error ? null : (m.result || {}));
      return;
    }
    if (m.method === 'ui/notifications/tool-input') want(fromInput(m.params), false);
    else if (m.method === 'ui/notifications/tool-result') want(fromResult(m.params) || target, true);
    else if (m.id !== undefined) post({ jsonrpc: '2.0', id: m.id, result: {} });   // ui/resource-teardown, ping
  });

  panel = window.SA3_PANEL = {
    shown: false,
    onTarget: null,
    // What to open: the tool result's, else after `ms` whatever the arguments said, else nothing.
    wanted: function (ms) {
      return new Promise(function (resolve) {
        var settle = function (t) { panel.shown = true; resolve(t); };
        if (settled) { settle(target); return; }
        heard.push(settle);
        setTimeout(function () { var i = heard.indexOf(settle); if (i >= 0) { heard.splice(i, 1); settle(target); } }, ms);
      });
    },
    openLink: function (url) { request('ui/open-link', { url: url }); },
    context: null,
  };

  request('ui/initialize', {
    appInfo: { name: 'hybrasil', version: '1.0.0' },
    appCapabilities: { availableDisplayModes: ['inline', 'fullscreen'] },
    protocolVersion: '2026-01-26',
  }).then(function (r) {
    panel.context = r && r.hostContext || null;
    notify('ui/notifications/initialized');
    var dim = panel.context && panel.context.containerDimensions || {};
    var h = dim.height || Math.min(HEIGHT, dim.maxHeight || HEIGHT);
    notify('ui/notifications/size-changed', { height: h });
  });
})();
