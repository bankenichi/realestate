// Blueprint / floor-plan drawer: room schedule table fetched at runtime from
// /data/hero_a_schedule.json | /data/hero_b_schedule.json (Phase 5 refreshes these
// from blueprints/opt_*/hero_*_room_schedule.json). Degrades to a "pending" card
// on 404/parse errors. Optional plan SVG at /data/hero_*_plan.svg is inlined if present.

const $ = (sel) => document.querySelector(sel);

// Monotonic render token: switching option A→B while A's schedule/plan fetch is
// still in flight must not let A's late response overwrite B's drawer body.
let bpSeq = 0;

/**
 * Render the blueprint drawer body for the given option.
 * @param {'A'|'B'} optionKey
 * @returns {Promise<void>}
 */
export async function renderBlueprints(optionKey) {
  const body = $('#bp-body');
  const tag = $('#bp-option-tag');
  if (!body) return;
  const seq = ++bpSeq;
  if (tag) tag.textContent = optionKey;
  body.innerHTML = '<p class="muted">Loading room schedule…</p>';

  const file = `./data/hero_${optionKey.toLowerCase()}_schedule.json`;
  let data = null;
  try {
    const res = await fetch(file);
    if (res.ok) data = await res.json();
  } catch { /* offline or malformed → pending state below */ }
  if (seq !== bpSeq) return; // superseded by a newer render

  if (!data || !Array.isArray(data.rooms) || data.rooms.length === 0) {
    body.innerHTML = `
      <div class="pending-card">
        <b>Blueprint schedule pending</b>
        No room schedule found at <code>${file}</code>.<br>
        Phase 5 exports the hero-unit plans from Blender/blueprints and drops them here;
        this drawer will populate automatically.
      </div>`;
    return;
  }

  const frag = document.createDocumentFragment();

  // Optional plan SVG (Phase 5 may provide hero_*_plan.svg). R60: wrapped in a
  // zoom/pan viewport (wheel + buttons + drag) - the raw sheet rendered far too
  // large in the drawer ("zoomed in it's useless").
  try {
    const svgRes = await fetch(`./data/hero_${optionKey.toLowerCase()}_plan.svg`);
    if (svgRes.ok) {
      const svgText = await svgRes.text();
      const wrap = document.createElement('div');
      wrap.className = 'bp-zoom';
      const view = document.createElement('div');
      view.className = 'bp-plan';
      view.innerHTML = svgText; // trusted local asset
      wrap.appendChild(view);
      const bar = document.createElement('div');
      bar.className = 'bp-zoombar';
      bar.innerHTML = '<button type="button" data-z="out" aria-label="Zoom out">&minus;</button>'
        + '<button type="button" data-z="fit" aria-label="Fit sheet">fit</button>'
        + '<button type="button" data-z="in" aria-label="Zoom in">+</button>';
      wrap.appendChild(bar);
      const zoomCtl = initZoom(wrap, view);
      // R60.1: floor switcher for multi-floor sheets (B = ground|upper side by side).
      // Derives the seam from the UPPER FLOOR header x; crops via viewBox so each
      // floor fills the viewport instead of showing a quarter of the sheet.
      const svg = view.querySelector('svg');
      if (svg && !svg.getAttribute('viewBox')) {
        svg.setAttribute('viewBox', `0 0 ${svg.getAttribute('width')} ${svg.getAttribute('height')}`);
      }
      // R60.1: size the svg element to the crop aspect so the viewBox mapping
      // fills it exactly - with meet-letterboxing the side bands would render
      // the neighbouring floor's content outside the viewBox box.
      const applyAspect = (cw, ch) => {
        svg.style.display = 'block';
        svg.style.width = 'auto';
        svg.style.height = '100%';
        svg.style.aspectRatio = `${cw} / ${ch}`;
        svg.style.maxWidth = '100%';
        svg.style.margin = '0 auto';
      };
      const vbNow = (svg.getAttribute('viewBox') || '0 0 1 1').split(/[\s,]+/).map(Number);
      applyAspect(vbNow[2] || 1, vbNow[3] || 1);
      if (svg && /UPPER FLOOR/.test(svgText)) {
        const m = svgText.match(/<text x="([\d.]+)"[^>]*>\s*UPPER FLOOR/);
        const vb = (svg.getAttribute('viewBox') || '0 0 1 1').split(/[\s,]+/).map(Number);
        const W = vb[2] || 1;
        const H = vb[3] || 1;
        const seam = m ? Math.max(1, Math.min(W - 1, Number(m[1]) - 3)) : W / 2;
        // The sheet title line spans the full sheet width; hide it when cropped
        // to one floor so it doesn't clip mid-glyph at the seam.
        const titleEl = [...svg.querySelectorAll('text')].find((t) => t.getAttribute('y') === '12');
        const floors = [
          { label: 'Both floors', vb: `0 0 ${W} ${H}` },
          { label: 'Ground floor', vb: `0 0 ${seam} ${H}` },
          { label: 'Upper floor', vb: `${seam} 0 ${W - seam} ${H}` },
        ];
        const fb = document.createElement('div');
        fb.className = 'bp-floorbar';
        fb.innerHTML = floors
          .map((f, i) => `<button type="button" data-floor="${i}"${i === 0 ? ' class="active"' : ''}>${f.label}</button>`)
          .join('');
        fb.addEventListener('click', (e) => {
          const i = e.target.dataset && e.target.dataset.floor;
          if (i == null || !floors[i]) return;
          svg.setAttribute('viewBox', floors[i].vb);
          const fv = floors[i].vb.split(/[\s,]+/).map(Number);
          applyAspect(fv[2], fv[3]);
          if (titleEl) titleEl.style.display = i === '0' ? '' : 'none';
          fb.querySelectorAll('button').forEach((b) => b.classList.toggle('active', b === e.target));
          zoomCtl.reset();
        });
        wrap.appendChild(fb);
      }
      frag.appendChild(wrap);
    }
  } catch { /* no plan sheet yet — table only */ }
  if (seq !== bpSeq) return; // superseded while the plan SVG was loading

  const h = document.createElement('h3');
  h.style.cssText = 'font-size:13px;margin:2px 0 8px;';
  // R60: A's builder schedule carries unit "hero_a" (a filename, not a label).
  // Honest-area round: every space the buyer gets is listed, grouped as
  // Interior (net) / Enclosed garage / Exterior, with the headline row = total private area.
  const titles = {
    A: 'Hero Unit A — penthouse apartment (total private 139.3 m²: 100.3 interior + 39.0 terrace)',
    B: 'Hero Unit B — 2-storey townhome (total private 252.8 m²: 128.7 interior + 67.8 garage + 56.2 exterior)',
  };
  h.textContent = data.unit && !/^hero_[ab]$/.test(data.unit) ? data.unit : titles[optionKey];
  frag.appendChild(h);

  const table = document.createElement('table');
  table.className = 'sched';
  table.innerHTML = `
    <thead><tr><th>Room</th><th>Level</th><th>Class</th><th class="num">Dims (m)</th><th class="num">Area (m²)</th></tr></thead>
    <tbody></tbody>`;
  const tbody = table.querySelector('tbody');
  const sums = { interior: 0, garage: 0, exterior: 0 };
  const addRow = (name, level, cls, clsLabel, dims, area, rowClass) => {
    const tr = document.createElement('tr');
    if (rowClass) tr.className = rowClass;
    tr.innerHTML = `
      <td>${escapeHtml(name)}</td>
      <td>${escapeHtml(String(level ?? 'Main'))}</td>
      <td class="cls">${escapeHtml(clsLabel)}</td>
      <td class="num">${escapeHtml(String(dims))}</td>
      <td class="num">${area.toFixed(2)}</td>`;
    tbody.appendChild(tr);
  };
  for (const r of data.rooms) {
    // R60: two schedule dialects - B carries dims_m/level/area_m2 (+ category from the
    // honest-area round), A's builder JSON carries w/d + area_reported_m2 (interior only).
    const dims = r.dims_m
      ?? ((r.w != null && r.d != null) ? `${r.w.toFixed(2)} x ${r.d.toFixed(2)}` : '—');
    const area = Number(r.area_m2 ?? r.area_reported_m2 ?? r.area_exact_m2 ?? 0);
    const cat = r.category === 'garage' || r.parking ? 'garage' : (r.category === 'exterior' || r.terrace ? 'exterior' : 'interior');
    sums[cat] += area;
    const label = cat === 'garage' ? 'Enclosed garage' : cat === 'exterior' ? 'Exterior' : 'Interior (net)';
    const rowClass = cat === 'garage' ? 'garage' : cat === 'exterior' ? 'terrace' : '';
    addRow(r.name, r.level, cat, label, dims, area, rowClass);
  }
  // A's exterior terrace comes from the schedule's `terrace` object (not in `rooms`).
  const terr = data.terrace;
  if (terr) {
    const tArea = Number(terr.area_reported_m2 ?? terr.area_exact_m2 ?? 0); // reported 39.0 (exact 39.04 noted in schedule)
    sums.exterior += tArea;
    const td = terr.dims_clear_m;
    const tDims = td ? `${td.w.toFixed(2)} x ${td.d.toFixed(2)}` : '—';
    addRow(terr.name || 'Terrace', terr.level || 'Exterior', 'exterior', 'Exterior', tDims, tArea, 'terrace');
  }
  // Interior net uses the schedule's rounded net (A: 100.30; sum of rounded rooms is 100.10
  // per rounding rule §7.3). Garage / exterior sums are exact two-decimal figures.
  const interiorNet = Number(data.net_exact_m2 ?? data.interior_net_exact_m2 ?? sums.interior);
  const garageSum = sums.garage;
  const exteriorSum = sums.exterior;
  const totalPrivate = interiorNet + garageSum + exteriorSum;
  const totalRow = (label, value, cls) => {
    const tr = document.createElement('tr');
    tr.className = cls;
    tr.innerHTML = `<td colspan="4">${escapeHtml(label)}</td><td class="num">${value.toFixed(2)}</td>`;
    tbody.appendChild(tr);
  };
  totalRow('Interior net', interiorNet, 'sub');
  if (garageSum > 0) totalRow('Enclosed garage', garageSum, 'sub');
  if (exteriorSum > 0) totalRow('Exterior', exteriorSum, 'sub');
  totalRow('Total private area', totalPrivate, 'total');
  frag.appendChild(table);

  body.innerHTML = '';
  body.appendChild(frag);
}

/** R60: wheel / button zoom about the cursor + drag-to-pan for the plan sheet. */
function initZoom(wrap, view) {
  let scale = 1, tx = 0, ty = 0;
  const apply = () => { view.style.transform = `translate(${tx}px, ${ty}px) scale(${scale})`; };
  const bar = wrap.querySelector('.bp-zoombar');
  const zoomAt = (px, py, f) => {
    const ns = Math.min(8, Math.max(1, scale * f));
    if (ns === scale) return;
    tx = px - (ns / scale) * (px - tx);
    ty = py - (ns / scale) * (py - ty);
    scale = ns;
    if (scale === 1) { tx = 0; ty = 0; }
    apply();
  };
  bar.addEventListener('click', (e) => {
    const z = e.target.dataset && e.target.dataset.z;
    if (!z) return;
    const r = wrap.getBoundingClientRect();
    if (z === 'in') zoomAt(r.width / 2, r.height / 2, 1.4);
    else if (z === 'out') zoomAt(r.width / 2, r.height / 2, 1 / 1.4);
    else reset();
  });
  wrap.addEventListener('wheel', (e) => {
    e.preventDefault();
    const r = wrap.getBoundingClientRect();
    zoomAt(e.clientX - r.left, e.clientY - r.top, e.deltaY < 0 ? 1.15 : 1 / 1.15);
  }, { passive: false });
  let drag = null;
  wrap.addEventListener('pointerdown', (e) => {
    if (e.target.closest('.bp-zoombar, .bp-floorbar')) return;
    drag = { x: e.clientX, y: e.clientY, tx, ty };
    wrap.setPointerCapture(e.pointerId);
    wrap.classList.add('panning');
  });
  wrap.addEventListener('pointermove', (e) => {
    if (!drag) return;
    tx = drag.tx + (e.clientX - drag.x);
    ty = drag.ty + (e.clientY - drag.y);
    apply();
  });
  const end = () => { drag = null; wrap.classList.remove('panning'); };
  wrap.addEventListener('pointerup', end);
  wrap.addEventListener('pointercancel', end);
  const reset = () => { scale = 1; tx = 0; ty = 0; apply(); };
  apply();
  return { reset };
}

/** Minimal HTML escaping for schedule fields. */
function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
