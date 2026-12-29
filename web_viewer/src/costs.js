// Cost comparison drawer: A vs B totals from /data/cost_summary.json (derived from
// specs/cost_estimate_cr_comparison.md + the two BOQs). Low/Base/High case toggle and
// USD/CRC switch. Numbers are millions (₡M / $M) per the source document.
const $ = (sel) => document.querySelector(sel);

const state = { case: 'base', currency: 'usd', data: null, loaded: false };

const fmt = (v, cur) =>
  cur === 'usd'
    ? `$${v.toFixed(2)}M`
    : `₡${v.toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 })}M`;

/**
 * Open/render the cost drawer. Fetches the summary once, then re-renders on toggle.
 * @returns {Promise<void>}
 */
export async function renderCosts() {
  const body = $('#cost-body');
  if (!body) return;

  if (!state.loaded) {
    body.innerHTML = '<p class="muted">Loading cost summary…</p>';
    try {
      const res = await fetch('./data/cost_summary.json');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      state.data = await res.json();
      state.loaded = true;
    } catch (err) {
      body.innerHTML = `
        <div class="pending-card">
          <b>Cost summary pending</b>
          Could not load <code>/data/cost_summary.json</code> (${escapeHtml(String(err.message ?? err))}).<br>
          Derive it from <code>specs/cost_estimate_cr_comparison.md</code> + the BOQ CSVs.
        </div>`;
      return;
    }
  }

  const d = state.data;
  const A = d.options.A, B = d.options.B;
  const c = state.case, cur = state.currency;
  const tA = cur === 'usd' ? A.totals_usd_millions : A.totals_crc_millions;
  const tB = cur === 'usd' ? B.totals_usd_millions : B.totals_crc_millions;
  const pDelta = (cur === 'usd' ? d.comparison.parking_delta_usd_millions : d.comparison.parking_delta_crc_millions)[c];
  const unit = cur === 'usd' ? 'USD' : 'CRC';
  // Case-aware delta: gap between the two case totals, signed off A.
  const gap = tA[c] - tB[c];
  const gapPct = Math.round((Math.abs(tB[c] - tA[c]) / tA[c]) * 100);

  // Per-m² figures use the exact CRC total (all cases) converted at the planning FX rate,
  // so the USD values reproduce the published $1,766 / $2,453 / $1,264 (A) and
  // $1,022 / $2,006 / $1,072 (B) without rounding drift from the displayed $M figures.
  const perM2 = (o, areaM2) => {
    const tot = cur === 'usd' ? o.totals_crc_millions[c] / d.fx.crc_per_usd : o.totals_crc_millions[c];
    // totals are in MILLIONS; area in m² -> scale by 1e6
    const v = (tot * 1e6) / areaM2;
    return cur === 'usd' ? `$${Math.round(v).toLocaleString('en-US')}/m²` : `₡${Math.round(v).toLocaleString('en-US')}/m²`;
  };
  const privateArea = (o) => o.units * o.unit_total_private_m2;
  const netArea = (o) => o.units * o.unit_net_m2;

  body.innerHTML = `
    <table class="cost">
      <thead>
        <tr><th>Metric</th><th>Option A<br>Apartments</th><th>Option B<br>Townhomes</th></tr>
      </thead>
      <tbody>
        <tr><td>Program — total private area per home</td>
            <td>${A.units} × ${A.unit_total_private_m2} m²<br><span class="muted">${A.unit_net_m2} interior net + ${A.unit_exterior_m2} exterior terrace</span></td>
            <td>${B.units} × ${B.unit_total_private_m2} m²<br><span class="muted">${B.unit_net_m2} interior net + ${B.unit_garage_m2} enclosed garage + ${B.unit_exterior_m2} exterior</span></td></tr>
        <tr><td>Total private area — 40 homes</td>
            <td>${privateArea(A).toLocaleString('en-US', { maximumFractionDigits: 1 })} m²<br><span class="muted">${A.totals_interior_net_m2.toLocaleString('en-US')} interior net + ${A.totals_exterior_m2.toLocaleString('en-US')} exterior terrace</span></td>
            <td>${privateArea(B).toLocaleString('en-US', { maximumFractionDigits: 1 })} m²<br><span class="muted">${B.totals_interior_net_m2.toLocaleString('en-US')} interior net + ${B.totals_garage_m2.toLocaleString('en-US')} enclosed garage + ${B.totals_exterior_m2.toLocaleString('en-US')} exterior</span></td></tr>
        <tr><td>Gross residential</td><td>${A.gross_residential_m2.toLocaleString('en-US')} m²</td><td>${B.gross_residential_m2.toLocaleString('en-US')} m²</td></tr>
        <tr><td>Parking</td><td>${A.parking_spaces} spaces<br><span class="muted">${escapeHtml(A.parking_note)}</span></td>
            <td>${B.parking_spaces} spaces<br><span class="muted">${escapeHtml(B.parking_note)}</span></td></tr>
        <tr><td>Total — Low</td><td>${fmt(tA.low, cur)}</td><td>${fmt(tB.low, cur)}</td></tr>
        <tr><td>Total — Base</td><td>${fmt(tA.base, cur)}</td><td>${fmt(tB.base, cur)}</td></tr>
        <tr><td>Total — High</td><td>${fmt(tA.high, cur)}</td><td>${fmt(tB.high, cur)}</td></tr>
        <tr class="hl"><td>${c === 'base' ? 'Base case total' : `${cap(c)} case total`}</td>
            <td>${fmt(c === 'low' ? tA.low : c === 'base' ? tA.base : tA.high, cur)}</td>
            <td>${fmt(c === 'low' ? tB.low : c === 'base' ? tB.base : tB.high, cur)}</td></tr>
        <tr class="hl"><td><b>Per m² total private (${cap(c)})</b><br><span class="muted">interior + garage + exterior</span></td><td><b>${perM2(A, privateArea(A))}</b></td><td><b>${perM2(B, privateArea(B))}</b></td></tr>
        <tr><td>Per m² interior net (${cap(c)})</td><td>${perM2(A, netArea(A))}</td><td>${perM2(B, netArea(B))}</td></tr>
        <tr><td>Per m² gross built (${cap(c)})<br><span class="muted">A incl. podium parking · B incl. garages</span></td><td>${perM2(A, A.built_area_m2)}</td><td>${perM2(B, B.built_area_m2)}</td></tr>
        <tr><td>Parking cost (${cap(c)})</td><td>${fmt(cur === 'usd' ? A.parking_usd_millions[c] : A.parking_crc_millions[c], cur)}</td>
            <td>${fmt(cur === 'usd' ? B.parking_usd_millions[c] : B.parking_crc_millions[c], cur)}</td></tr>
        <tr><td>Parking per space (${cap(c)})</td><td>${cur === 'usd' ? `$${(A.parking_per_space_crc_millions[c] / d.fx.crc_per_usd).toFixed(2)}M` : `₡${A.parking_per_space_crc_millions[c].toFixed(2)}M`}</td>
            <td>${cur === 'usd' ? `$${(B.parking_per_space_crc_millions[c] / d.fx.crc_per_usd).toFixed(2)}M` : `₡${B.parking_per_space_crc_millions[c].toFixed(2)}M`}</td></tr>
      </tbody>
    </table>
    <div class="cost-read">
      <b>${unit} · ${cap(c)} case.</b> ${gap <= 0 ? `B is ≈ ${fmt(-gap, cur)} (+${gapPct}%) more than A` : `A is ≈ ${fmt(gap, cur)} (+${gapPct}%) more than B`} at ${cap(c)}.
      Parking delta: A costs ≈ ${fmt(pDelta, cur)} more than B for the same ${A.parking_spaces}-space count.
      ${escapeHtml(d.comparison.read)}
      <br><br><span class="muted">Key assumptions to verify locally: ${d.key_assumptions_count}. FX planning rate ₡${d.fx.crc_per_usd}/USD.</span>
    </div>`;

  const disc = $('#cost-disclaimer');
  if (disc) disc.textContent = d.disclaimer;
}

/** Wire the Low/Base/High and USD/CRC segmented toggles once. */
export function initCostControls() {
  $('#cost-case')?.addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-case]');
    if (!btn) return;
    state.case = btn.dataset.case;
    syncSeg('#cost-case', 'case', state.case);
    renderCosts();
  });
  $('#cost-currency')?.addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-cur]');
    if (!btn) return;
    state.currency = btn.dataset.cur;
    syncSeg('#cost-currency', 'cur', state.currency);
    renderCosts();
  });
}

function syncSeg(sel, attr, value) {
  document.querySelectorAll(`${sel} button`).forEach((b) => {
    b.classList.toggle('active', b.dataset[attr] === value);
  });
}

function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
