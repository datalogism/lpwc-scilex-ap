/* AP viewer: a dynamic Graffoo view of the application profile, by module.
   Reads window.AP_DATA (data.js, written by scripts/ap_viewer.py). No dependency. */
(() => {
  'use strict';
  const D = window.AP_DATA;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  if (!D) {
    $('#graph').innerHTML = '<p class="empty">data.js is missing: run <code>python scripts/ap_viewer.py</code>.</p>';
    return;
  }
  const SVGNS = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs = {}, parent) => {
    const n = document.createElementNS(SVGNS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (parent) parent.append(n);
    return n;
  };
  const text = (parent, x, y, str, cls) => { const t = el('text', { x, y, class: cls || '' }, parent); t.textContent = str; return t; };
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = n => Number(n || 0).toLocaleString('en');

  // ───────── data ─────────
  const T = D.terms;
  const PALETTE = ['#9aa3ad', '#e5604f', '#e8943a', '#c9a227', '#6aab73', '#2aacb8', '#5b8def', '#9d7be0', '#d86fb0', '#b08a6a'];
  const MOD = {}, GRID = {}, COLL = {}, CQ = {}, SHP = {};
  D.shapes ??= [];
  D.shapes.forEach(s => { SHP[s.id] = s; });
  D.modules.forEach((m, i) => { m.color = PALETTE[i % PALETTE.length]; MOD[m.id] = m; });
  D.grids.forEach(g => { GRID[g.id] = g; });
  D.collections.forEach(c => { COLL[c.slug] = c; });
  D.cqs.forEach(c => { CQ[c.id] = c; });
  D.edges.forEach((e, i) => { e.id = i; });
  const isNodeKind = k => k === 'class' || k === 'individual';
  const PROP = {};  // property -> where it is drawn
  const propEntry = p => (PROP[p] ??= { edges: [], classes: [] });
  D.edges.forEach(e => e.props.forEach(x => propEntry(x.p).edges.push(e)));
  for (const [cls, rows] of Object.entries(D.dataprops)) rows.forEach(r => { const pe = propEntry(r.p); if (!pe.classes.includes(cls)) pe.classes.push(cls); });

  // vocabularies: SKOS concept schemes only, those of the profile ('list') and those of the collections ('scheme': grid dimensions and other tags)
  const VOC = {}, VOCS = [];
  const modsOf = terms => [...new Set(terms.filter(q => T[q]).map(q => T[q].module))];
  const addVoc = v => {
    while (VOC[v.id]) v.id += '~';
    v.terms = [...new Set(v.terms)].filter(q => T[q] || PROP[q]);
    v.mods ??= modsOf(v.terms);
    v.hay = [v.id, v.short, v.text, v.sub, v.def, ...(v.members || []), ...(v.values || []).map(x => x[0])].join(' ').toLowerCase();
    VOC[v.id] = v; VOCS.push(v);
  };
  (D.vocabularies ?? []).forEach(v => addVoc({ ...v, type: 'list', short: v.id, text: v.label,
    sub: `${v.members.length} concepts · profile · ${MOD[v.module]?.title || v.module}`,
    terms: [v.id, ...v.members, ...v.uses.flatMap(u => [u.s, u.p]), ...v.shapes.map(x => x.path)], mods: [v.module] }));
  const vtName = vt => vt ? vt.replace('sxv:', '').replace('Values', '').toLowerCase() : '';
  const addScheme = (c, d, grid) => addVoc({ ...d, id: `${c.slug}/${d.name}`, type: 'scheme', short: d.name, text: '', coll: c.slug, grid, def: d.question,
    sub: `${c.slug} · ${grid ? 'grid dimension' : d.origin ? d.origin.replace('sxv:', '') : 'concept scheme'}${d.valueType ? ' · ' + vtName(d.valueType) : ''} · ${d.nvalues || 0} values`,
    terms: [...(d.seeAlso || []), ...(d.origin ? [d.origin] : [])] });
  D.collections.forEach(c => {
    (GRID[c.grid]?.dimensions || []).forEach(d => addScheme(c, d, c.grid));
    (c.schemes || []).forEach(d => addScheme(c, d, null));
  });

  const state = { sel: null, coll: null, individuals: false, seams: true, search: '', cqLevel: 'all', cqFilter: '', shLevel: 'all', shFilter: '', vcKind: 'all', vcFilter: '',
    tab: 'onto', cq: null, shape: null, vocab: null,  // cq, shape, vocab: the last one opened, kept in its tab
    pick: null };                                     // the class, property, arrow or module last selected: it filters the three lists
  const TAB_OF = { cq: 'cq', shape: 'shacl', vocab: 'vocab' };
  const PICKS = new Set(['node', 'prop', 'edge', 'module']);
  const involves = (terms, mods) => {
    const k = state.pick;
    if (!k) return true;
    if (k.type === 'module') return mods.includes(k.id);
    if (k.type === 'edge') { const e = D.edges[k.id]; return e.kind === 'object' ? e.props.some(p => terms.includes(p.p)) : terms.includes(e.s) && terms.includes(e.o); }
    return terms.includes(k.id);
  };
  const cqPicked = c => involves(c.terms, c.modules), shPicked = s => involves(s.terms, modsOf(s.targets)), vcPicked = v => involves(v.terms, v.mods);
  const src = file => D.meta.source ? `${D.meta.source}/${file}` : '';
  const count = x => state.coll ? (x.by?.[state.coll] || 0) : (x.n || 0);

  // ───────── layout ─────────
  const PAD = 14, TOP = 44, GX = 22, GY = 34, INNER = 430, GAP = 40;
  const sizeOf = q => T[q].kind === 'class' ? { w: Math.max(84, q.length * 7.5 + 24), h: 34 } : { w: q.length * 6.7 + 22, h: 24 };

  function layout(nodes, edges, aspect) {
    const degree = {};
    edges.forEach(e => { degree[e.s] = (degree[e.s] || 0) + 1; degree[e.o] = (degree[e.o] || 0) + 1; });
    const boxes = D.modules.map(m => {
      const mine = nodes.filter(q => T[q].module === m.id);
      const classes = mine.filter(q => T[q].kind === 'class').sort((a, b) => (degree[b] || 0) - (degree[a] || 0) || a.localeCompare(b));
      const inds = mine.filter(q => T[q].kind !== 'class').sort((a, b) => String(T[a].inScheme || T[a].types).localeCompare(String(T[b].inScheme || T[b].types)) || a.localeCompare(b));
      const local = {};
      let y = TOP, width = Math.max(m.title.length * 7.6, 150);
      for (const group of [classes, inds]) {
        let x = 0, rowH = 0;
        group.forEach(q => {
          const s = sizeOf(q);
          if (x && x + s.w > INNER) { x = 0; y += rowH + GY; rowH = 0; }
          local[q] = { x: PAD + x + s.w / 2, y: y + s.h / 2, ...s };
          x += s.w + GX; rowH = Math.max(rowH, s.h); width = Math.max(width, x - GX);
        });
        if (group.length) y += rowH + (group === classes ? GY - 6 : 0);
      }
      if (inds.length === 0 && classes.length) y -= GY - 6;
      return { id: m.id, w: width + 2 * PAD, h: (mine.length ? y : TOP) + PAD + 14, local };
    });
    // masonry: the number of columns whose overall shape is closest to the viewport
    let best = null;
    for (let k = 2; k <= Math.min(6, boxes.length); k++) {
      const cols = Array.from({ length: k }, () => ({ h: 0, w: 0, items: [] }));
      boxes.forEach(b => {
        const c = cols.reduce((a, c2) => (c2.h < a.h ? c2 : a));
        c.items.push({ b, y: c.h }); c.h += b.h + GAP; c.w = Math.max(c.w, b.w);
      });
      const W = cols.reduce((s, c) => s + c.w + GAP, -GAP), H = Math.max(...cols.map(c => c.h)) - GAP;
      const score = Math.abs(Math.log(W / H / aspect));
      if (!best || score < best.score) best = { score, cols };
    }
    const pos = {}, hull = {};
    let x0 = 0;
    best.cols.forEach(c => {
      c.items.forEach(({ b, y }) => {
        hull[b.id] = { x: x0, y, w: c.w, h: b.h };
        for (const [q, p] of Object.entries(b.local)) pos[q] = { ...p, x: x0 + p.x, y: y + p.y };
      });
      x0 += c.w + GAP;
    });
    return { pos, hull };
  }

  // ───────── diagram ─────────
  const host = $('#graph');
  const svg = el('svg', { role: 'group', 'aria-label': 'Classes and properties of the application profile, grouped by module' }, host);
  svg.innerHTML = `<defs>
    <marker id="m-obj" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker>
    <marker id="m-data" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker>
    <marker id="m-mem" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker>
    <marker id="m-sub" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M1 1L11 6L1 11z"/></marker>
  </defs>`;
  const gH = el('g', {}, svg), gE = el('g', {}, svg), gN = el('g', {}, svg), gL = el('g', {}, svg), gO = el('g', {}, svg);
  let G = null;                      // the drawn graph
  let vb = { x: 0, y: 0, w: 100, h: 100 };
  const setVB = () => svg.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  const svgPoint = ev => { const p = new DOMPoint(ev.clientX, ev.clientY).matrixTransform(svg.getScreenCTM().inverse()); return { x: p.x, y: p.y }; };

  function build() {
    [gH, gE, gN, gL, gO].forEach(g => g.replaceChildren());
    const ids = Object.keys(T).filter(q => T[q].kind === 'class' || (state.individuals && T[q].kind === 'individual'));
    const shown = new Set(ids);
    const edges = D.edges.filter(e => shown.has(e.s) && shown.has(e.o));
    const r = host.getBoundingClientRect();
    const { pos, hull } = layout(ids, edges, Math.max(.6, Math.min(2.6, r.width / Math.max(200, r.height))));
    G = { pos, hull, nodes: {}, edges: [], hulls: {}, adj: {} };

    D.modules.forEach(m => {
      const n = m.terms.filter(q => T[q].kind === 'class').length;
      const g = el('g', { class: 'hull', tabindex: 0, role: 'button', 'aria-label': `Module: ${m.title}`, style: `--c:${m.color}` }, gH);
      const rect = el('rect', { rx: 14 }, g);
      const t1 = text(g, 0, 0, m.title), t2 = text(g, 0, 0, `${m.id} · ${n} class${n === 1 ? '' : 'es'} · ${m.terms.length} terms`, 'sub');
      G.hulls[m.id] = { g, rect, t1, t2 };
      draggable(g, () => ids.filter(q => T[q].module === m.id), () => select('module', m.id, true));
      keyActivate(g, () => select('module', m.id, true));
    });

    edges.forEach(e => {
      const cross = T[e.s].module !== T[e.o].module;
      const unused = e.kind === 'object' && !e.props.some(p => p.n);
      const cls = `${e.kind}${cross ? ' x' : ''}${unused ? ' unused' : ''}`;
      const g = el('g', { class: `edge ${cls}` }, gE);
      const vis = el('path', { class: 'vis' }, g), hit = el('path', { class: 'hit' }, g);
      const label = text(gL, 0, 0, '', `elabel ${cls}`);
      const x = { e, g, vis, hit, label };
      G.edges.push(x);
      (G.adj[e.s] ??= []).push(x); if (e.o !== e.s) (G.adj[e.o] ??= []).push(x);
      g.addEventListener('pointerdown', ev => ev.stopPropagation());
      g.addEventListener('click', ev => { ev.stopPropagation(); select('edge', e.id, true); });
      g.addEventListener('pointerenter', () => { g.classList.add('hov'); label.classList.add('hov'); });
      g.addEventListener('pointerleave', () => { g.classList.remove('hov'); label.classList.remove('hov'); });
    });

    ids.forEach(q => {
      const p = pos[q], t = T[q];
      const g = el('g', { class: `node ${t.kind}`, tabindex: 0, role: 'button', 'aria-label': `${t.kind} ${q}` }, gN);
      el('rect', { class: 'box', x: -p.w / 2, y: -p.h / 2, width: p.w, height: p.h, rx: t.kind === 'class' ? 3 : p.h / 2 }, g);
      text(g, 0, 0, q);
      const nd = new Set((D.dataprops[q] || []).map(r2 => r2.p)).size;
      if (nd && t.kind === 'class') {
        const b = el('g', { class: 'badge', transform: `translate(${p.w / 2 - 3},${-p.h / 2 + 2})` }, g);
        el('circle', { r: 8.5 }, b); text(b, 0, 0, nd);
        el('title', {}, b).textContent = `${nd} data properties`;
      }
      G.nodes[q] = { g };
      draggable(g, () => [q], () => select('node', q, true));
      keyActivate(g, () => select('node', q, true));
      const hov = on => (G.adj[q] || []).forEach(x => { x.g.classList.toggle('hov', on); x.label.classList.toggle('hov', on); });
      g.addEventListener('pointerenter', () => hov(true));
      g.addEventListener('pointerleave', () => hov(false));
    });
    place(); fit(); render();
  }

  function keyActivate(g, fn) {
    g.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); fn(); } });
  }

  function draggable(g, getIds, onClick) {
    g.addEventListener('pointerdown', ev => {
      if (ev.button) return;
      ev.stopPropagation();
      const start = svgPoint(ev), ids = getIds(), orig = ids.map(id => ({ ...G.pos[id] }));
      let moved = false;
      const move = e => {
        if (!moved && Math.hypot(e.clientX - ev.clientX, e.clientY - ev.clientY) < 4) return;
        if (!moved) { moved = true; g.setPointerCapture(ev.pointerId); }
        const p = svgPoint(e);
        ids.forEach((id, i) => { G.pos[id].x = orig[i].x + p.x - start.x; G.pos[id].y = orig[i].y + p.y - start.y; });
        rehull(); place();
      };
      const up = () => {
        window.removeEventListener('pointermove', move); window.removeEventListener('pointerup', up); window.removeEventListener('pointercancel', up);
        if (!moved) onClick();
      };
      window.addEventListener('pointermove', move); window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);
    });
  }

  function rehull() {
    D.modules.forEach(m => {
      const ps = Object.keys(G.pos).filter(q => T[q].module === m.id).map(q => G.pos[q]);
      if (!ps.length) return;
      const x1 = Math.min(...ps.map(p => p.x - p.w / 2)) - PAD, x2 = Math.max(...ps.map(p => p.x + p.w / 2)) + PAD;
      const y1 = Math.min(...ps.map(p => p.y - p.h / 2)) - TOP, y2 = Math.max(...ps.map(p => p.y + p.h / 2)) + PAD;
      G.hull[m.id] = { x: x1, y: y1, w: Math.max(x2 - x1, m.title.length * 7.6 + 2 * PAD), h: y2 - y1 };
    });
  }

  // where the segment from the centre of box a towards point b leaves the box
  const clip = (a, b, pad = 0) => {
    const dx = b.x - a.x, dy = b.y - a.y;
    if (!dx && !dy) return { x: a.x, y: a.y };
    const t = Math.min(dx ? (a.w / 2 + pad) / Math.abs(dx) : Infinity, dy ? (a.h / 2 + pad) / Math.abs(dy) : Infinity);
    return { x: a.x + dx * t, y: a.y + dy * t };
  };

  function place() {
    for (const [id, h] of Object.entries(G.hull)) {
      const H = G.hulls[id];
      for (const [k, v] of Object.entries({ x: h.x, y: h.y, width: h.w, height: h.h })) H.rect.setAttribute(k, v);
      H.t1.setAttribute('x', h.x + 13); H.t1.setAttribute('y', h.y + 19);
      H.t2.setAttribute('x', h.x + 13); H.t2.setAttribute('y', h.y + 33);
    }
    for (const [q, n] of Object.entries(G.nodes)) n.g.setAttribute('transform', `translate(${G.pos[q].x},${G.pos[q].y})`);
    G.edges.forEach(x => {
      const A = G.pos[x.e.s], B = G.pos[x.e.o];
      let d, lx, ly;
      if (x.e.s === x.e.o) {
        const x1 = A.x + A.w / 2 - 34, x2 = A.x + A.w / 2 - 8, y = A.y - A.h / 2;
        d = `M${x1} ${y} C${x1 - 6} ${y - 30} ${x2 + 22} ${y - 30} ${x2} ${y - 3}`; lx = (x1 + x2) / 2 + 4; ly = y - 27;
      } else {
        const dx = B.x - A.x, dy = B.y - A.y, len = Math.hypot(dx, dy) || 1, bow = Math.min(46, len * .14);
        const c = { x: (A.x + B.x) / 2 - dy / len * bow, y: (A.y + B.y) / 2 + dx / len * bow };
        const p1 = clip(A, c), p2 = clip(B, c, 3);
        d = `M${p1.x} ${p1.y} Q${c.x} ${c.y} ${p2.x} ${p2.y}`;
        lx = .25 * p1.x + .5 * c.x + .25 * p2.x; ly = .25 * p1.y + .5 * c.y + .25 * p2.y - 4;
      }
      x.vis.setAttribute('d', d); x.hit.setAttribute('d', d);
      x.label.setAttribute('x', lx); x.label.setAttribute('y', ly);
    });
    overlays();
  }

  function bounds() {
    const hs = Object.values(G.hull);
    const x1 = Math.min(...hs.map(h => h.x)) - 30, y1 = Math.min(...hs.map(h => h.y)) - 30;
    return { x: x1, y: y1, w: Math.max(...hs.map(h => h.x + h.w)) + 30 - x1, h: Math.max(...hs.map(h => h.y + h.h)) + 30 - y1 };
  }
  function fit() { vb = bounds(); setVB(); }
  function zoom(f, at) {
    const b = bounds(), p = at || { x: vb.x + vb.w / 2, y: vb.y + vb.h / 2 };
    f = Math.max(160 / vb.w, Math.min(b.w * 3 / vb.w, f));
    vb = { x: p.x - (p.x - vb.x) * f, y: p.y - (p.y - vb.y) * f, w: vb.w * f, h: vb.h * f };
    setVB();
  }
  svg.addEventListener('wheel', ev => { ev.preventDefault(); zoom(Math.exp(ev.deltaY * .0015), svgPoint(ev)); }, { passive: false });
  svg.addEventListener('pointerdown', ev => {
    if (ev.button) return;
    const r = svg.getBoundingClientRect(), k = Math.max(vb.w / r.width, vb.h / r.height), v0 = { ...vb };
    let moved = false;
    const move = e => {
      const dx = e.clientX - ev.clientX, dy = e.clientY - ev.clientY;
      if (!moved && Math.hypot(dx, dy) < 4) return;
      moved = true; svg.classList.add('panning');
      vb = { ...v0, x: v0.x - dx * k, y: v0.y - dy * k }; setVB();
    };
    const up = () => {
      window.removeEventListener('pointermove', move); window.removeEventListener('pointerup', up); window.removeEventListener('pointercancel', up);
      svg.classList.remove('panning');
      if (!moved && (state.sel || state.pick)) select(null);
    };
    window.addEventListener('pointermove', move); window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);
  });

  // ───────── overlays: grid dimensions of a collection, data properties of the selected class ─────────
  function overlays() {
    gO.replaceChildren();
    const grid = state.coll && GRID[COLL[state.coll]?.grid];
    if (grid) {
      const by = {};
      grid.dimensions.forEach(d => (d.seeAlso || []).filter(q => T[q].kind === 'class').forEach(q => (by[q] ??= []).push(d.name)));
      const chips = Object.entries(by).map(([q, names]) => [q, names.length > 3 ? [...names.slice(0, 3), `+${names.length - 3} more`] : names]);
      chips.push(['skos:ConceptScheme', [`${grid.dimensions.length} grid dimensions`]]);
      chips.forEach(([q, names]) => {
        const b = G.pos[q];
        if (!b) return;
        names.forEach((name, i) => {
          const w = name.length * 6.6 + 18, cy = b.y + b.h / 2 + 16 + i * 22;
          const g = el('g', { class: 'chip' }, gO);
          if (i === 0) el('line', { x1: b.x, y1: b.y + b.h / 2, x2: b.x, y2: cy - 10 }, g);
          el('rect', { x: b.x - w / 2, y: cy - 10, width: w, height: 20, rx: 10 }, g);
          text(g, b.x, cy, name);
        });
      });
    }
    const s = state.sel;
    if (s?.type === 'node' && G.pos[s.id] && D.dataprops[s.id]) {
      const rows = D.dataprops[s.id].filter(r => !state.coll || r.by[state.coll]);
      if (!rows.length) return;
      const top = rows.slice(0, 14), more = rows.length - top.length, b = G.pos[s.id];
      const w = Math.max(150, ...top.map(r => (r.p.length + r.dt.length) * 6.3 + 34)), h = 26 + top.length * 16 + (more ? 16 : 0);
      const right = b.x + b.w / 2 + 34 + w < vb.x + vb.w || b.x - b.w / 2 - 34 - w < vb.x;
      const x = right ? b.x + b.w / 2 + 34 : b.x - b.w / 2 - 34 - w, y = b.y - 14;
      const g = el('g', { class: 'dcard' }, gO);
      el('path', { d: right ? `M${b.x + b.w / 2} ${b.y} L${x - 3} ${b.y}` : `M${b.x - b.w / 2} ${b.y} L${x + w + 3} ${b.y}` }, g);
      el('rect', { x, y, width: w, height: h, rx: 9 }, g);
      text(g, x + 10, y + 16, 'data properties', 'h');
      top.forEach((r, i) => { text(g, x + 10, y + 34 + i * 16, r.p); text(g, x + w - 10, y + 34 + i * 16, r.dt, 'dt'); });
      if (more) text(g, x + 10, y + 34 + top.length * 16, `+ ${more} more in the panel`);
    }
  }

  // ───────── what a selection highlights ─────────
  function focus() {
    const s = state.sel, N = new Set(), E = new Set(), H = new Set();
    let props = null;
    const edge = x => { E.add(x); N.add(x.e.s); N.add(x.e.o); };
    if (s?.type === 'node') {
      N.add(s.id); (G.adj[s.id] || []).forEach(edge); H.add(T[s.id].module);
    } else if (s?.type === 'edge') {
      G.edges.filter(x => x.e.id === s.id).forEach(edge);
    } else if (s?.type === 'prop') {
      props = new Set([s.id]);
      G.edges.filter(x => x.e.props.some(p => p.p === s.id)).forEach(edge);
      (PROP[s.id]?.classes || []).forEach(q => N.add(q));
      if (T[s.id]) H.add(T[s.id].module);
    } else if (s?.type === 'module') {
      H.add(s.id);
      Object.keys(G.nodes).filter(q => T[q].module === s.id).forEach(q => N.add(q));
      G.edges.filter(x => T[x.e.s].module === s.id && T[x.e.o].module === s.id).forEach(x => E.add(x));
    } else if (s?.type === 'cq') {
      const c = CQ[s.id];
      props = new Set(c.terms);
      c.terms.filter(q => G.nodes[q]).forEach(q => N.add(q));
      G.edges.filter(x => x.e.kind === 'object' && x.e.props.some(p => props.has(p.p))).forEach(edge);
      if (!N.size) c.terms.forEach(p => (PROP[p]?.classes || []).forEach(q => N.add(q)));
      c.modules.forEach(m => H.add(m));
    } else if (s?.type === 'shape') {
      const sh = SHP[s.id], targets = new Set(sh.targets);
      props = new Set(sh.props.map(p => p.path).concat(sh.terms.filter(q => T[q] && !isNodeKind(T[q].kind))));
      G.edges.filter(x => x.e.kind === 'object' && targets.has(x.e.s) && x.e.props.some(p => props.has(p.p))).forEach(edge);
      sh.terms.filter(q => G.nodes[q]).forEach(q => N.add(q));
      sh.targets.filter(q => G.nodes[q]).forEach(q => { N.add(q); H.add(T[q].module); });
    } else if (s?.type === 'vocab') {
      const v = VOC[s.id], members = new Set(v.members || []);
      props = new Set(v.terms.filter(q => !T[q] || !isNodeKind(T[q].kind)));
      v.terms.filter(q => G.nodes[q]).forEach(q => N.add(q));
      G.edges.filter(x => v.type === 'list' ? members.has(x.e.o) || members.has(x.e.s) : x.e.kind === 'object' && x.e.props.some(p => props.has(p.p))).forEach(edge);
      v.mods.forEach(m => H.add(m));
    } else if (state.search) {
      const k = state.search.toLowerCase(), hit = q => q.toLowerCase().includes(k) || (T[q]?.label || '').toLowerCase().includes(k);
      props = new Set(Object.keys(PROP).filter(hit));
      Object.keys(G.nodes).filter(hit).forEach(q => N.add(q));
      G.edges.filter(x => x.e.props.some(p => props.has(p.p))).forEach(edge);
      props.forEach(p => (PROP[p]?.classes || []).forEach(q => N.add(q)));
      N.forEach(q => T[q] && H.add(T[q].module));
    } else return null;
    return { N, E, H, props };
  }

  function edgeLabel(e, props) {
    if (e.kind === 'subclass') return 'rdfs:subClassOf';
    let ps = e.props.filter(p => !state.coll || p.by[state.coll] || !p.n);
    if (props) { const m = ps.filter(p => props.has(p.p)); if (m.length) ps = m; }
    const names = ps.map(p => p.p);
    return names.length > 3 ? `${names.slice(0, 3).join(', ')} +${names.length - 3}` : names.join(', ');
  }

  function render() {
    const F = focus(), s = state.sel, c = state.coll;
    svg.classList.toggle('focus', !!F);
    svg.classList.toggle('noseams', !state.seams);
    svg.classList.toggle('many', !!F && F.E.size > 28);
    for (const [q, n] of Object.entries(G.nodes)) {
      n.g.classList.toggle('hi', !!F && F.N.has(q));
      n.g.classList.toggle('sel', s?.type === 'node' && s.id === q);
      n.g.classList.toggle('off', !!c && T[q].kind === 'class' && !T[q].by?.[c]);
    }
    const offNode = q => !!c && T[q].kind === 'class' && !T[q].by?.[c];
    G.edges.forEach(x => {
      const on = !!F && F.E.has(x);
      x.g.classList.toggle('hi', on); x.label.classList.toggle('hi', on);
      x.g.classList.toggle('off', !!c && (x.e.kind === 'object' ? !x.e.props.some(p => p.by[c]) : offNode(x.e.s) || offNode(x.e.o)));
      x.label.textContent = edgeLabel(x.e, F?.props);
    });
    for (const [id, h] of Object.entries(G.hulls)) h.g.classList.toggle('on', !!F && F.H.has(id));
    $$('#modules .btn').forEach(b => b.classList.toggle('on', s?.type === 'module' && s.id === b.dataset.module));
    $$('#collections .btn').forEach(b => b.classList.toggle('on', c === b.dataset.coll));
    $$('#cq-list button').forEach(b => b.classList.toggle('on', s?.type === 'cq' && s.id === b.dataset.cq));
    const pk = state.pick ? `${state.pick.type} ${state.pick.id}` : '';
    if (pk !== render.pick) { render.pick = pk; cqList(); shList(); vcList(); pickBars(); }
    $$('#sh-list button').forEach(b => b.classList.toggle('on', s?.type === 'shape' && s.id === b.dataset.shape));
    $$('#vc-list button').forEach(b => b.classList.toggle('on', s?.type === 'vocab' && s.id === b.dataset.vocab));
    showTab();
    overlays();
    detail();
    writeHash();
  }

  // ───────── side panel ─────────
  const tlink = q => T[q] ? `<button class="t ${T[q].kind}" data-term="${esc(q)}" title="${esc(T[q].label)}">${esc(q)}</button>` : `<code>${esc(q)}</code>`;
  const mpill = id => MOD[id] ? `<button class="pill" style="--c:${MOD[id].color}" data-module="${esc(id)}">${esc(MOD[id].title)}</button>`
    : GRID[id] ? `<button class="pill" style="--c:var(--overlay)" data-coll="${esc(GRID[id].collection)}">${esc(id)}</button>` : esc(id);
  const cqpill = id => `<button class="pill" data-cq="${esc(id)}" title="${esc(CQ[id]?.question)}">${esc(id)}</button>`;
  const link = (file, label) => src(file) ? `<a href="${esc(src(file))}" target="_blank" rel="noopener">${esc(label || file)} ↗</a>` : `<code>${esc(file)}</code>`;
  const usage = t => {
    if (!t.n) return '<p class="m">Not used by the data of this iteration.</p>';
    const max = Math.max(...Object.values(t.by));
    return `<div class="bars">${D.collections.filter(c => t.by[c.slug]).map(c =>
      `<span>${esc(c.slug)}</span><i style="width:${Math.max(1, 100 * t.by[c.slug] / max)}%"></i><span class="n">${fmt(t.by[c.slug])}</span>`).join('')}</div>`;
  };
  const shpill = id => `<button class="pill" style="--c:var(--data)" data-shape="${esc(id)}" title="${esc(SHP[id]?.label)}">${esc(id)}</button>`;
  const vpill = id => VOC[id] ? `<button class="pill" style="--c:var(--voc)" data-vocab="${esc(id)}" title="${esc(VOC[id].sub)}">${esc(VOC[id].short)}</button>` : `<code>${esc(id)}</code>`;
  const listsOf = q => { const ids = VOCS.filter(v => v.type === 'list' && (v.id === q || v.members.includes(q))).map(v => v.id); return ids.length ? `<h3>Concept scheme</h3><p>${ids.map(vpill).join('')}</p>` : ''; };
  const sev = s => s && s !== 'Violation' ? ` <span class="sev ${esc(s.toLowerCase())}">${esc(s)}</span>` : '';
  const shapesOf = q => {
    const on = D.shapes.filter(s => s.targets.includes(q)).map(s => s.id), using = D.shapes.filter(s => !s.targets.includes(q) && s.terms.includes(q)).map(s => s.id);
    return (on.length ? `<h3>SHACL shapes targeting it (${on.length})</h3><p>${on.map(shpill).join('')}</p>` : '') +
      (using.length ? `<h3>SHACL shapes constraining or using it (${using.length})</h3><p>${using.map(shpill).join('')}</p>` : '');
  };
  const cqsUsing = q => { const ids = D.cqs.filter(c => c.terms.includes(q)).map(c => c.id); return ids.length ? `<h3>Competency questions using it (${ids.length})</h3><p>${ids.map(cqpill).join('')}</p>` : ''; };
  const termHead = (q, kindLabel) => {
    const t = T[q];
    return `<p class="kicker">${esc(kindLabel)}${t.inferred ? ' · declaration inferred from usage' : ''}</p><h2>${esc(q)}</h2>
      <p class="iri">${esc(t.iri)}</p>${t.label ? `<p><b>${esc(t.label)}</b></p>` : ''}${t.def ? `<p>${esc(t.def)}</p>` : ''}<p>${mpill(t.module)}</p>`;
  };
  const KIND = { class: 'Class', individual: 'Individual', object: 'Object property', data: 'Data property', property: 'Property (rdf:Property)', annotation: 'Annotation property' };

  function detail() {
    const box = $('#detail'), s = state.sel;
    let color = 'var(--accent)', html;
    if (s?.type === 'node') {
      const q = s.id, t = T[q];
      color = MOD[t.module].color;
      const out = D.edges.filter(e => e.s === q && e.kind === 'object'), inn = D.edges.filter(e => e.o === q && e.s !== q && e.kind === 'object');
      const row = (e, other, arrow) => e.props.filter(p => !state.coll || p.by[state.coll] || !p.n).map(p => `<li>${tlink(p.p)} ${arrow} ${tlink(other)} <span class="n">${p.n ? fmt(count(p)) : 'declared'}</span></li>`).join('');
      const dps = (D.dataprops[q] || []).filter(r => !state.coll || r.by[state.coll] || !r.n);
      html = termHead(q, KIND[t.kind]) +
        (t.subClassOf ? `<p class="m">subClassOf ${t.subClassOf.map(tlink).join(', ')}</p>` : '') +
        (t.types?.length ? `<p class="m">rdf:type ${t.types.map(tlink).join(', ')}</p>` : '') +
        (t.inScheme ? `<p class="m">skos:inScheme ${t.inScheme.map(tlink).join(', ')}</p>` : '') +
        (t.kind === 'class' ? `<h3>Instances${state.coll ? ` in ${esc(state.coll)}` : ''}: ${fmt(count(t))}</h3>${usage(t)}` : '') +
        listsOf(q) +
        (t.cotypes ? `<p class="m">also typed as ${t.cotypes.map(([o, n]) => `${tlink(o)} <span class="n">${fmt(n)}</span>`).join(', ')}</p>` : '') +
        (out.length ? `<h3>Object properties from it</h3><ul>${out.map(e => row(e, e.o, '→')).join('')}</ul>` : '') +
        (inn.length ? `<h3>Object properties to it</h3><ul>${inn.map(e => row(e, e.s, '←')).join('')}</ul>` : '') +
        (dps.length ? `<h3>Data properties and other values</h3><ul>${dps.map(r => `<li>${tlink(r.p)} <span class="m">${esc(r.dt)}</span> <span class="n">${r.n ? fmt(count(r)) : 'declared'}</span></li>`).join('')}</ul>` : '') +
        shapesOf(q) + cqsUsing(q);
    } else if (s?.type === 'prop') {
      const q = s.id, t = T[q], P = PROP[q] || { edges: [], classes: [] };
      if (t) color = MOD[t.module].color;
      html = (t ? termHead(q, KIND[t.kind] + (t.flags ? ` · ${t.flags.join(', ')}` : '')) : `<p class="kicker">Property outside the profile</p><h2>${esc(q)}</h2>`) +
        (t?.subPropertyOf ? `<p class="m">subPropertyOf ${t.subPropertyOf.map(tlink).join(', ')}</p>` : '') +
        (t?.domain || t?.range ? `<p class="m">declared domain ${(t.domain || ['–']).map(tlink).join(', ')} · range ${(t.range || ['–']).map(tlink).join(', ')}</p>` : '') +
        (t ? `<h3>Triples${state.coll ? ` in ${esc(state.coll)}` : ''}: ${fmt(count(t))}</h3>${usage(t)}` : '') +
        (P.edges.length ? `<h3>Between</h3><ul>${P.edges.map(e => { const p = e.props.find(x => x.p === q); return `<li>${tlink(e.s)} → ${tlink(e.o)} <span class="n">${p.n ? fmt(count(p)) : 'declared'}</span></li>`; }).join('')}</ul>` : '') +
        (P.classes.length ? `<h3>With a literal or untyped value, on</h3><p>${P.classes.map(tlink).join(' ')}</p>` : '') +
        (!P.edges.length && !P.classes.length ? '<p class="m">Not drawn: no declared domain and range, and no use in the data.</p>' : '') +
        shapesOf(q) + cqsUsing(q);
    } else if (s?.type === 'edge') {
      const e = D.edges[s.id];
      color = MOD[T[e.s].module].color;
      const cross = T[e.s].module !== T[e.o].module;
      html = `<p class="kicker">${e.kind === 'subclass' ? 'Subclass axiom' : e.kind === 'member' ? 'Individual' : 'Object properties'}${cross ? ' · link between two modules' : ''}</p>
        <h2>${esc(e.s)} → ${esc(e.o)}</h2><p>${tlink(e.s)} ${mpill(T[e.s].module)}<br>${tlink(e.o)} ${mpill(T[e.o].module)}</p>` +
        (e.kind === 'subclass' ? '<p><code>rdfs:subClassOf</code></p>' :
          `<ul>${e.props.map(p => `<li>${tlink(p.p)} <span class="n">${p.n ? fmt(count(p)) + ' triples' : e.kind === 'member' ? '' : 'declared, not used yet'}</span>${T[p.p]?.def ? `<br><span class="m">${esc(T[p.p].def)}</span>` : ''}</li>`).join('')}</ul>`);
    } else if (s?.type === 'module') {
      const m = MOD[s.id];
      color = m.color;
      const group = k => m.terms.filter(q => (Array.isArray(k) ? k : [k]).includes(T[q].kind));
      const sec = (title, list) => list.length ? `<h3>${title} (${list.length})</h3><p>${list.map(tlink).join(' ')}</p>` : '';
      const seams = new Set();
      D.edges.forEach(e => { const a = T[e.s].module, b = T[e.o].module; if (a !== b && (a === m.id || b === m.id)) seams.add(a === m.id ? b : a); });
      const mshapes = D.shapes.filter(x => x.targets.some(q => T[q]?.module === m.id));
      html = `<p class="kicker">General module · every SciLEx review</p><h2>${esc(m.title)}</h2><p>${esc(m.description)}</p><p>${link(m.file, `${m.id}.ttl`)}</p>` +
        sec('Classes', group('class')) + sec('Object properties', group('object')) + sec('Data properties', group('data')) +
        sec('Other properties', group(['property', 'annotation'])) + sec('Individuals', group('individual')) +
        (seams.size ? `<h3>Linked to</h3><p>${[...seams].map(mpill).join('')}</p>` : '') +
        (mshapes.length ? `<h3>SHACL shapes on its classes (${mshapes.length})</h3><p>${mshapes.map(x => shpill(x.id)).join('')}</p>` : '') +
        (m.cqs.general.length ? `<h3>General questions needing it (${m.cqs.general.length})</h3><p>${m.cqs.general.map(cqpill).join('')}</p>` : '') +
        (m.cqs.specific.length ? `<h3>Specific questions needing it (${m.cqs.specific.length})</h3><p>${m.cqs.specific.map(cqpill).join('')}</p>` : '');
    } else if (s?.type === 'cq' || s?.type === 'shape') {
      // the question or the shape itself is in its own tab: here, the part of the ontology it lights up
      const cq = s.type === 'cq', x = cq ? CQ[s.id] : SHP[s.id];
      const mods = cq ? x.modules : [...new Set(x.terms.map(q => T[q].module))];
      color = cq ? 'var(--accent)' : 'var(--data)';
      html = `<p class="kicker">Highlighted in the diagram · ${cq ? 'competency question' : 'SHACL shape'}</p>
        <h2>${esc(cq ? x.question.split(' -- ').slice(-1)[0] : x.label || x.id)}</h2><p>${cq ? cqpill(x.id) : shpill(x.id)}</p>
        <h3>Modules</h3><p>${mods.map(mpill).join('') || '<span class="m">none</span>'}</p>
        <h3>Terms of the profile (${x.terms.length})</h3><p>${x.terms.map(tlink).join(' ')}</p>`;
    } else if (s?.type === 'vocab') {
      const v = VOC[s.id];
      color = 'var(--voc)';
      html = `<p class="kicker">Highlighted in the diagram · vocabulary</p><h2>${esc(v.short)}</h2><p>${vpill(v.id)}</p>
        <h3>Modules</h3><p>${v.mods.map(mpill).join('') || '<span class="m">none</span>'}</p>
        <h3>Terms of the profile (${v.terms.length})</h3><p>${v.terms.map(tlink).join(' ') || '<span class="m">none: its values live in the data only</span>'}</p>`;
    } else if (s?.type === 'coll') {
      const c = COLL[s.id], g = GRID[c.grid];
      color = 'var(--overlay)';
      const used = D.modules.map(m => [m, m.terms.filter(q => T[q].by?.[c.slug]).length]).filter(x => x[1]);
      html = `<p class="kicker">Collection${c.use_case ? ` · ${esc(c.use_case)}` : ''} · ${fmt(c.triples)} triples</p><h2>${esc(c.title)}</h2>
        <p class="m">What this collection does not use is faded in the diagram; counts are those of this collection.</p>
        <h3>Modules it uses</h3><p>${used.map(([m, n]) => `<button class="pill" style="--c:${m.color}" data-module="${esc(m.id)}">${esc(m.title)} <span class="n">${n}/${m.terms.length}</span></button>`).join('')}</p>` +
        (g ? `<h3>Specific module: its grid (${g.dimensions.length} dimensions)</h3><p>${esc(g.title)} · ${link(g.file, `${g.id}.ttl`)}</p>
          <p class="m">needs ${g.requires.map(mpill).join('')}</p>
          ${g.cqs.specific.length ? `<p>${g.cqs.specific.map(cqpill).join('')}</p>` : ''}
          <ul class="dims">${g.dimensions.map(d => `<li><button class="t dim" data-vocab="${esc(c.slug + '/' + d.name)}">${esc(d.name)}</button>${d.valueType ? ` <span class="n">${esc(d.valueType.replace('sxv:', '').replace('Values', ''))}</span>` : ''}${d.seeAlso ? ' ' + d.seeAlso.map(tlink).join(' ') : ''}${d.question ? `<br><span class="m">${esc(d.question)}</span>` : ''}</li>`).join('')}</ul>`
          : '<p class="m">No annotation grid: a raw SciLEx collection.</p>');
    } else if (state.search) {
      const k = state.search.toLowerCase();
      const hits = Object.keys(T).filter(q => q.toLowerCase().includes(k) || T[q].label.toLowerCase().includes(k));
      html = `<p class="kicker">Search</p><h2>${hits.length} term${hits.length === 1 ? '' : 's'} matching “${esc(state.search)}”</h2><p>${hits.slice(0, 80).map(tlink).join(' ')}</p>`;
    } else {
      const n = D.meta.counts;
      html = `<p class="kicker">${esc(D.meta.version)}</p><h2>${esc(D.meta.title)}</h2><p>${esc(D.meta.description)}</p>
        <p class="m">The profile is cut into <b>${n.modules} general modules</b>, valid for every SciLEx review, and <b>${n.grids} specific modules</b>, one per annotation grid.
        Arrows are drawn where the data of the iteration uses a property (${fmt(n.triples)} triples in ${D.collections.length} collections), or where the ontology declares a domain and a range.</p>
        <p class="m">Pick a module or a class, overlay a collection, or or open a competency question, a SHACL shape or a vocabulary in the tabs to see the part of the profile it needs. A class, arrow or module picked in the diagram also filters these three lists.</p>`;
    }
    fill(box, color, html);
    cqDetail();
    shapeDetail();
    vocabDetail();
  }
  function fill(box, color, html) {
    if (box._html === html) return;           // unchanged: keep the scroll position
    box._html = html;
    box.style.setProperty('--c', color);
    box.innerHTML = html;
    box.scrollTop = 0;
  }
  const dimmed = on => on ? '' : '<p class="m">Not the current selection: click it in the list to highlight it in the diagram.</p>';

  function cqDetail() {
    const c = CQ[state.cq];
    if (!c) return fill($('#cq-detail'), 'var(--accent)', `<p class="kicker">Competency questions</p><h2>${D.cqs.length} questions</h2>
      <p class="m">Choose a question in the list: the classes and properties its query needs light up in the diagram, and its modules, terms and SPARQL show here.</p>`);
    const [code, ...rest] = c.question.split(' -- ');
    fill($('#cq-detail'), c.level === 'general' ? 'var(--accent)' : 'var(--overlay)',
      `<p class="kicker">${c.level} competency question${c.collection ? ` · ${esc(c.collection)}` : ''}</p><h2>${esc(rest.length ? rest.join(' -- ') : code)}</h2>
        <p class="m">${rest.length ? esc(code) + ' · ' : ''}${link(c.file, c.id + '.rq')}</p>${dimmed(state.sel?.type === 'cq' && state.sel.id === c.id)}
        <h3>Modules it needs</h3><p>${c.modules.map(mpill).join('') || '<span class="m">none</span>'}${c.grid_module ? mpill(c.grid_module) : ''}</p>` +
        (c.dimensions ? `<h3>Grid dimensions</h3><p>${c.dimensions.map(d => `<code>${esc(d)}</code>`).join(' ')}</p>` : '') +
        `<h3>Terms of the profile in the query (${c.terms.length})</h3><p>${c.terms.map(tlink).join(' ')}</p><h3>SPARQL</h3><pre>${esc(c.query)}</pre>`);
  }

  function shapeDetail() {
    const sh = SHP[state.shape];
    if (!sh) return fill($('#sh-detail'), 'var(--data)', `<p class="kicker">SHACL shapes</p><h2>${D.shapes.length} node shapes</h2>
      <p class="m">Choose a shape in the list: its target classes and the properties it constrains light up in the diagram, and its constraints, messages and Turtle source show here.</p>`);
    const facets = fs => fs.map(f => `<span class="facet">${esc(f)}</span>`).join('<br>');
    const n = sh.props.length + sh.node.length + sh.sparql.length;
    fill($('#sh-detail'), sh.level === 'general' ? 'var(--data)' : 'var(--overlay)',
      `<p class="kicker">${sh.level} SHACL shape · ${n} constraint${n === 1 ? '' : 's'}</p><h2>${esc(sh.label || sh.id)}</h2>
        <p class="iri">${esc(sh.iri)}</p><p class="m">${link(sh.file, sh.file.split('/').pop())}</p>${dimmed(state.sel?.type === 'shape' && state.sel.id === sh.id)}
        <h3>Target class${sh.targets.length === 1 ? '' : 'es'}</h3><p>${sh.targets.map(tlink).join(' ') || '<span class="m">none</span>'}${sev(sh.severity)}</p>` +
        (sh.note ? `<p class="m">${esc(sh.note)}</p>` : '') +
        (sh.props.length ? `<h3>Property constraints (${sh.props.length})</h3><table>${sh.props.map(p =>
          `<tr><td>${tlink(p.path)}</td><td>${facets(p.facets) || '<span class="m">any value</span>'}${sev(p.severity)}${p.message ? `<br><span class="m">${esc(p.message)}</span>` : ''}</td></tr>`).join('')}</table>` : '') +
        (sh.node.length ? `<h3>Constraints on the node (${sh.node.length})</h3><p>${facets(sh.node)}</p>${sh.message ? `<p class="m">${esc(sh.message)}</p>` : ''}` : '') +
        sh.sparql.map(c => `<h3>SPARQL constraint</h3>${c.message ? `<p class="m">${esc(c.message)}</p>` : ''}<pre>${esc(c.select)}</pre>`).join('') +
        `<h3>Turtle</h3><pre>${esc(sh.turtle)}</pre>`);
  }

  function vocabDetail() {
    const v = VOC[state.vocab], box = $('#vc-detail');
    if (!v) {
      const n = t => VOCS.filter(x => x.type === t).length;
      return fill(box, 'var(--voc)', `<p class="kicker">Vocabularies</p><h2>${VOCS.length} SKOS concept schemes</h2>
        <p class="m"><b>${n('list')} schemes of the profile</b>, with their concepts and the properties that take them as values.</p>
        <p class="m"><b>${n('scheme')} schemes in the data</b>: the grid dimensions of each review and its other tags, with their most used values.</p>
        <p class="m">Choose one in the list: what it touches lights up in the diagram.</p>`);
    }
    const on = dimmed(state.sel?.type === 'vocab' && state.sel.id === v.id), c = state.coll;
    if (v.type === 'list') {
      const uses = v.uses.filter(u => !c || u.by[c]);
      return fill(box, 'var(--voc)', `<p class="kicker">SKOS concept scheme of the profile · ${v.members.length} concepts</p>
        <h2>${esc(v.id)}</h2><p class="iri">${esc(v.iri)}</p>${v.label ? `<p><b>${esc(v.label)}</b></p>` : ''}${v.def ? `<p>${esc(v.def)}</p>` : ''}<p>${mpill(v.module)}${T[v.id] ? ' ' + tlink(v.id) : ''}</p>${on}
        <h3>Properties taking these values${c ? ` in ${esc(c)}` : ' in the data'}</h3>` +
        (uses.length ? `<ul>${uses.map(u => `<li>${tlink(u.s)} ${tlink(u.p)} <span class="n">${fmt(count(u))}</span></li>`).join('')}</ul>` : '<p class="m">None: no triple points to one of these values.</p>') +
        (v.shapes.length ? `<h3>SHACL constraints on these values</h3><ul>${v.shapes.map(x => `<li>${shpill(x.shape)} ${tlink(x.path)}${x.extra.length ? `<br><span class="m">also allows ${x.extra.map(tlink).join(', ')}: not in this list</span>` : ''}</li>`).join('')}</ul>` : '') +
        `<h3>Concepts (${v.members.length})</h3><table>${v.members.map(m => { const n = count(v.member_use[m] || {});
          return `<tr><td>${tlink(m)}</td><td>${esc(T[m]?.label)}${T[m]?.def ? `<br><span class="m">${esc(T[m].def)}</span>` : ''}</td><td class="n">${n ? fmt(n) : '–'}</td></tr>`; }).join('')}</table>`);
    }
    {
      const g = GRID[v.grid], vals = v.values || [], max = Math.max(1, ...vals.map(x => x[1]));
      const cqs = D.cqs.filter(q => q.collection === v.coll && q.dimensions?.includes(v.name)).map(q => q.id);
      fill(box, 'var(--overlay)', `<p class="kicker">${g ? 'Grid dimension' : 'Concept scheme of the data'} · ${esc(v.coll)}${v.valueType ? ' · ' + esc(vtName(v.valueType)) + ' values' : ''}</p>
        <h2>${esc(v.name)}</h2><p class="iri">${esc(v.iri)}</p>${v.question ? `<p>${esc(v.question)}</p>` : ''}
        <p><button class="pill" style="--c:var(--overlay)" data-coll="${esc(v.coll)}">${esc(v.coll)}</button>${g ? link(g.file, `${g.id}.ttl`) : ''}</p>${on}` +
        (v.origin || v.valueType ? `<p class="m">${v.origin ? `dcterms:type ${tlink(v.origin)}` : ''}${v.origin && v.valueType ? ' · ' : ''}${v.valueType ? `sxv:valueType ${tlink(v.valueType)}` : ''}</p>` : '') +
        (v.seeAlso ? `<h3>Anchored on</h3><p>${v.seeAlso.map(tlink).join(' ')}</p>` : '') +
        (v.related ? `<h3>Related dimensions</h3><p>${v.related.map(r => vpill(`${v.coll}/${r}`)).join('')}</p>` : '') +
        (cqs.length ? `<h3>Specific questions on it (${cqs.length})</h3><p>${cqs.map(cqpill).join('')}</p>` : '') +
        (vals.length ? `<h3>Values: ${fmt(v.nvalues)}${v.nvalues > vals.length ? `, the ${vals.length} most used shown` : ''} · ${fmt(v.uses)} uses</h3>
          <div class="bars vals">${vals.map(([label, n]) => `<span>${esc(label)}</span><i style="width:${Math.max(1, 100 * n / max)}%"></i><span class="n">${fmt(n)}</span>`).join('')}</div>`
          : '<h3>Values</h3><p class="m">No value in the data of this iteration.</p>'));
    }
  }

  const pickLabel = k => k.type === 'module' ? `module “${MOD[k.id].title}”` : k.type === 'edge' ? `${D.edges[k.id].s} → ${D.edges[k.id].o}` : k.id;
  function pickBars() {
    const k = state.pick;
    $$('.pick').forEach(p => { p.hidden = !k; p.innerHTML = k ? `Only what involves <b>${esc(pickLabel(k))}</b>, selected in the diagram <button class="pill" data-unpick>show all</button>` : ''; });
    const show = (id, all, n) => { $(id).textContent = k ? `${n}/${all}` : all; };
    show('#n-cq', D.cqs.length, D.cqs.filter(cqPicked).length);
    show('#n-shacl', D.shapes.length, D.shapes.filter(shPicked).length);
    show('#n-vocab', VOCS.length, VOCS.filter(vcPicked).length);
  }

  function showTab() {
    $$('#tabs button').forEach(b => { b.classList.toggle('on', b.dataset.tab === state.tab); b.setAttribute('aria-selected', b.dataset.tab === state.tab); });
    for (const t of ['onto', 'cq', 'shacl', 'vocab']) $(`#pane-${t}`).hidden = t !== state.tab;
  }
  // a selection opens the tab that describes it; one made in the diagram (stay) keeps the current tab, and filters its list
  function track(stay) {
    const s = state.sel;
    if (!s) return;
    if (s.type === 'cq') state.cq = s.id;
    if (s.type === 'shape') state.shape = s.id;
    if (s.type === 'vocab') state.vocab = s.id;
    if (PICKS.has(s.type)) state.pick = { ...s };
    state.tab = TAB_OF[s.type] || (stay ? state.tab : 'onto');
  }

  // ───────── selection ─────────
  function select(type, id, stay) {
    if (!type) state.sel = null;
    else if (state.sel?.type === type && state.sel.id === id) state.sel = null;
    else state.sel = { type, id };
    if (!state.sel && (!type || PICKS.has(type))) state.pick = null;
    if (state.sel) { state.search = ''; $('#search').value = ''; }
    track(stay);
    const s = state.sel;
    if (s?.type === 'node' && !G.nodes[s.id]) { state.individuals = true; $('#t-individuals').checked = true; build(); return; }
    render();
  }
  function selectTerm(q) {
    if (!T[q] && !PROP[q]) return;
    state.sel = null;
    select(T[q] && isNodeKind(T[q].kind) ? 'node' : 'prop', q);
  }
  function overlay(slug) {
    if (state.coll === slug && state.sel?.type === 'coll') { state.coll = null; state.sel = null; }
    else { state.coll = slug; state.sel = { type: 'coll', id: slug }; }
    track();
    render();
  }
  document.addEventListener('click', ev => {
    const b = ev.target.closest('[data-term],[data-module],[data-cq],[data-shape],[data-vocab],[data-coll],[data-tab],[data-unpick]');
    if (!b || b.closest('svg')) return;
    const inCard = b.closest('.card');   // a link in a card always opens its target, it never toggles it off
    if (b.dataset.tab) { state.tab = b.dataset.tab; showTab(); }
    else if (b.dataset.term) selectTerm(b.dataset.term);
    else if ('unpick' in b.dataset) { state.pick = null; render(); }
    else if (b.dataset.module) { if (inCard) state.sel = null; select('module', b.dataset.module, !inCard); }
    else if (b.dataset.vocab) { if (!VOC[b.dataset.vocab]) return; if (inCard) state.sel = null; select('vocab', b.dataset.vocab); }
    else if (b.dataset.cq) { if (inCard) state.sel = null; select('cq', b.dataset.cq); }
    else if (b.dataset.shape) { if (inCard) state.sel = null; select('shape', b.dataset.shape); }
    else if (b.dataset.coll) { if (inCard) { state.coll = b.dataset.coll; state.sel = { type: 'coll', id: b.dataset.coll }; track(); render(); } else overlay(b.dataset.coll); }
  });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && (state.sel || state.pick)) select(null); });

  // ───────── chrome ─────────
  function cqList() {
    const k = state.cqFilter.toLowerCase();
    $('#cq-list').innerHTML = D.cqs.filter(c => cqPicked(c) && (state.cqLevel === 'all' || c.level === state.cqLevel) && (!k || (c.question + ' ' + c.id).toLowerCase().includes(k))).map(c => {
      const [code, ...rest] = c.question.split(' -- ');
      return `<li class="${c.level}"><button data-cq="${esc(c.id)}">${rest.length ? `<b>${esc(code)}</b>${esc(rest.join(' -- '))}` : esc(code)}</button></li>`;
    }).join('') || '<li class="m">No question matches.</li>';
    $$('#cq-list button').forEach(b => b.classList.toggle('on', state.sel?.type === 'cq' && state.sel.id === b.dataset.cq));
  }

  function shList() {
    const k = state.shFilter.toLowerCase();
    $('#sh-list').innerHTML = D.shapes.filter(s => shPicked(s) && (state.shLevel === 'all' || s.level === state.shLevel) && (!k || [s.id, s.label, ...s.targets, ...s.terms].join(' ').toLowerCase().includes(k))).map(s =>
      `<li class="${s.level}"><button data-shape="${esc(s.id)}"><b>${esc(s.id)}</b>${esc(s.label)}<small>on ${esc(s.targets.join(', '))} · ${s.props.length + s.node.length + s.sparql.length} constraints${s.severity !== 'Violation' ? ' · ' + esc(s.severity.toLowerCase()) : ''}</small></button></li>`).join('') || '<li class="m">No shape matches.</li>';
    $$('#sh-list button').forEach(b => b.classList.toggle('on', state.sel?.type === 'shape' && state.sel.id === b.dataset.shape));
  }

  function vcList() {
    const k = state.vcFilter.toLowerCase();
    $('#vc-list').innerHTML = VOCS.filter(v => vcPicked(v) && (state.vcKind === 'all' || v.type === state.vcKind) && (!k || v.hay.includes(k))).map(v =>
      `<li class="${v.type}"><button data-vocab="${esc(v.id)}"><b>${esc(v.short)}</b>${esc(v.text)}<small>${esc(v.sub)}</small></button></li>`).join('') || '<li class="m">No vocabulary matches.</li>';
    $$('#vc-list button').forEach(b => b.classList.toggle('on', state.sel?.type === 'vocab' && state.sel.id === b.dataset.vocab));
  }

  function chrome() {
    const n = D.meta.counts;
    document.title = `${D.meta.title} · AP viewer`;
    $('#title').textContent = D.meta.title;
    $('#iteration').textContent = D.meta.version || D.meta.iteration;
    $('#stats').innerHTML = [[n.class, 'classes'], [(n.object || 0) + (n.data || 0) + (n.property || 0) + (n.annotation || 0), 'properties'], [n.modules + n.grids, 'modules'], [n.cqs, 'questions'], [D.shapes.length, 'shapes'], [fmt(n.triples), 'data triples']]
      .map(([v, l]) => `<div><b>${v}</b>${l}</div>`).join('');
    $('#modules').innerHTML = D.modules.map(m => `<button class="btn" style="--c:${m.color}" data-module="${esc(m.id)}" title="${esc(m.description)}">${esc(m.title)}</button>`).join('');
    $('#collections').innerHTML = D.collections.map(c => `<button class="btn" style="--c:var(--overlay)" data-coll="${esc(c.slug)}" title="${esc(c.title)}">${esc(c.slug)}${c.grid ? `<small>${GRID[c.grid].dimensions.length} dim.</small>` : ''}</button>`).join('');
    $('#foot').innerHTML = `<span>${esc(D.meta.iteration)} · generated ${esc(D.meta.generated)} by scripts/ap_viewer.py</span><span>Notation: <a href="https://essepuntato.it/graffoo/" target="_blank" rel="noopener">Graffoo</a></span>` +
      (D.meta.repo ? `<span><a href="${esc(D.meta.repo)}" target="_blank" rel="noopener">${esc(D.meta.repo.replace('https://', ''))}</a></span>` : '') +
      (D.meta.source ? `<span><a href="${esc(D.meta.source)}/ontology/scilex-lpwc-ap.ttl" target="_blank" rel="noopener">ontology (Turtle) ↗</a></span>` : '');
    $('#vc-kind').addEventListener('click', ev => { const b = ev.target.closest('button'); if (!b) return; state.vcKind = b.dataset.kind; $$('#vc-kind button').forEach(x => x.classList.toggle('on', x === b)); vcList(); });
    $('#vc-filter').addEventListener('input', ev => { state.vcFilter = ev.target.value.trim(); vcList(); });
    $('#sh-level').addEventListener('click', ev => { const b = ev.target.closest('button'); if (!b) return; state.shLevel = b.dataset.level; $$('#sh-level button').forEach(x => x.classList.toggle('on', x === b)); shList(); });
    $('#sh-filter').addEventListener('input', ev => { state.shFilter = ev.target.value.trim(); shList(); });
    $('#search').addEventListener('input', ev => { state.search = ev.target.value.trim(); state.sel = null; state.tab = 'onto'; render(); });
    $('#t-individuals').addEventListener('change', ev => { state.individuals = ev.target.checked; if (!state.individuals && state.sel?.type === 'node' && T[state.sel.id].kind !== 'class') state.sel = null; build(); });
    $('#t-seams').addEventListener('change', ev => { state.seams = ev.target.checked; render(); });
    $('#cq-level').addEventListener('click', ev => { const b = ev.target.closest('button'); if (!b) return; state.cqLevel = b.dataset.level; $$('#cq-level button').forEach(x => x.classList.toggle('on', x === b)); cqList(); });
    $('#cq-filter').addEventListener('input', ev => { state.cqFilter = ev.target.value.trim(); cqList(); });
    $('#z-in').addEventListener('click', () => zoom(.8));
    $('#z-out').addEventListener('click', () => zoom(1.25));
    $('#z-fit').addEventListener('click', fit);
    $('#z-reset').addEventListener('click', build);
    const root = document.documentElement;
    try { const saved = localStorage.getItem('ap-viewer-theme'); if (saved) root.dataset.theme = saved; } catch { /* private mode */ }
    $('#theme').addEventListener('click', () => {
      root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light';
      try { localStorage.setItem('ap-viewer-theme', root.dataset.theme); } catch { /* private mode */ }
    });
  }

  // ───────── the address keeps the view: #module=results  #cq=gcq17-paper-tasks  #shape=sxsh:PersonShape  #vocab=sxv:WorkflowStatuses  #term=lpwc:paper  &collection=re-slr ─────────
  let hashing = false;
  function writeHash() {
    const s = state.sel, parts = [];
    if (s && s.type !== 'coll' && s.type !== 'edge') parts.push(`${s.type === 'node' || s.type === 'prop' ? 'term' : s.type}=${encodeURIComponent(s.id)}`);
    if (state.coll) parts.push(`collection=${encodeURIComponent(state.coll)}`);
    const h = parts.length ? '#' + parts.join('&') : '';
    if (h !== location.hash) { hashing = true; history.replaceState(null, '', h || location.pathname + location.search); hashing = false; }
  }
  function readHash() {
    const p = new URLSearchParams(location.hash.slice(1));
    const coll = p.get('collection'), term = p.get('term'), mod = p.get('module'), cq = p.get('cq'), shape = p.get('shape');
    state.coll = COLL[coll] ? coll : null;
    state.sel = null;
    if (term && (T[term] || PROP[term])) {
      const node = T[term] && isNodeKind(T[term].kind);
      if (node && T[term].kind === 'individual') { state.individuals = true; $('#t-individuals').checked = true; }
      state.sel = { type: node ? 'node' : 'prop', id: term };
    } else if (MOD[mod]) state.sel = { type: 'module', id: mod };
    else if (CQ[cq]) state.sel = { type: 'cq', id: cq };
    else if (SHP[shape]) state.sel = { type: 'shape', id: shape };
    else if (VOC[p.get('vocab')]) state.sel = { type: 'vocab', id: p.get('vocab') };
    else if (state.coll) state.sel = { type: 'coll', id: state.coll };
    track();
  }
  window.addEventListener('hashchange', () => { if (hashing) return; const ind = state.individuals; readHash(); if (ind !== state.individuals) build(); else render(); });

  chrome();
  if (host.getBoundingClientRect().height < 560) $('.legend').open = false;
  readHash();
  cqList();
  shList();
  vcList();
  pickBars();
  build();
})();
