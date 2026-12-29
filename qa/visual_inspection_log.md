# Visual Inspection Log

## 2026-12-27 — web_viewer (Costa Rica 40-unit showcase) — qa_engineer + visual_inspector combined review

**Verdict: BLOCK (conditional)** — placeholder-mode experience is production-quality (44/44 self-test reproduced, all 6 screenshots clean, contracts verified), but one proven blocker (WV-01) breaks the GLB drop-in contract that Phase 5 exists to deliver. Full details: `qa/qa_report_web_viewer.json`.

### Method
- Re-ran the 44-check self-test harness read-only (`node scripts/serve.js 8123`, cwd `web_viewer`; puppeteer-core via `createRequire`). Server started/stopped cleanly; port 8123 verified free afterwards. Ports 8080/8081 (LLM server) never touched; Blender MCP never called (9876 reserved for orchestrator GUI).
- Backed up builder's `docs_screenshots/*.png` to `qa/pre_review_backup/` before re-run (harness overwrites them).
- MD5-compared re-run screenshots vs builder copies: **all byte-identical** (deterministic rendering).
- Visual pass on all 6 PNGs at 1x, plus targeted crops/zooms of shot 06 (cost drawer) written to `qa/crops/` via file-based PowerShell scripts (`qa/scripts/crop06.ps1`, `crop06b.ps1`).

### Evidence refs
- `qa/pre_review_backup/` — builder's original screenshots (pre-overwrite backup).
- `qa/scripts/proof_applylayers.mjs` — puppeteer proof of WV-01 (simulated GLB-mode state + real `applyLayers()` call; exit 0 = bug confirmed).
- `qa/crops/06_highcase_row.png`, `06_crc_note.png`, `06_totals_rows.png` — shot 06 drawer regions at 1x.
- `qa/crops/06_highcase_valueA_6x.png`, `06_totalhigh_valueA_6x.png` — 6x zoom pair showing identical monospace digits but divergent ₡ glyph between bold `.hl` rows and normal-weight cells.

### Per-shot findings
- **01 / 02 (hero pairs A/B):** clean. No overlap, badges/subtitle legible, palette on-spec.
- **03 / 04 (pedestrian pairs):** clean. **Fix note:** the earlier label-dominance issue is addressed by the screen-size clamp in `main.js` (`LABEL_REF_DIST = 34`, lines 174–189; code comment: "a near camera made the pool pill dominate the frame"). Verified effective in the re-run shots — annotation pills keep constant pixel size at street level, aerial pills unchanged. Fix confirmed working.
- **05 (blueprint drawer):** clean. Room tables render from the STUB schedules; "pending" path for missing plan SVG exercised by harness 404 probe and behaving.
- **06 (cost drawer):** data correct — base values $7.72M (A) / $5.61M (B), ₡445/USD, +37% gap all match `public/data/cost_summary.json`. One cosmetic legibility finding (WV-02, minor): ₡ (U+20A1) renders as a barred fallback glyph in bold `.hl` rows and `.cost-read`, correct in normal-weight monospace cells. Not intentional markup (no `line-through`/`<s>`/`<del>` outside vendored Draco), not a data error.

### 03/04 fix notes (summary)
Label screen-size clamp (`main.js:174–189`) verified present and effective in the byte-identical re-run screenshots; pedestrian shots no longer show oversized annotation pills. No residual legibility issue in 03/04.

### A-vs-B consistency
- Identical preset set (7 PRESET_DEFS, `presets.js:12–18`) and identical paired camera language for both options, per `specs/comparison_shot_list.md`.
- Same layer-token contract (`PLACEHOLDER_*`, `LABEL_`, `LAND_`, `FURN_`, ROOF/CEILING/SLAB_TOP dollhouse tokens) and same palette/theme tokens applied to both roots.
- Hero schedule stubs are structurally parallel (A: single-level apartment, 9 rooms; B: 2-storey townhome with garage, 10 rooms) with matching note style and the same Phase 5 replacement path documented.
- Cost drawer renders both options with identical formatting/totals structure; figures traceable to `cost_summary.json` for both.
- Screenshots 01/02 and 03/04 are framed as matched pairs with consistent lighting preset and label treatment.

### Tool failures (explicit)
- Inline PowerShell crop commands failed twice (outer shell expanded `$vars`; array-multiply parse errors) → switched to written `.ps1` + `powershell -NoProfile -ExecutionPolicy Bypass -File`. All crops eventually produced; no data loss.
- Forced server kill reported exit code 4294967295 — expected PowerShell behavior for `Stop-Process` on a background job, not a failure. PID gone + port free verified.
- No other failures.

### Unassessable
- Real-GPU FPS: headless SwiftShader software rendering (~10 fps reading) is non-indicative; substituted the Phase 5 budget check (68 draw calls / 3,728 tris ≪ ≤300 calls/option budget, `feasibility_brief.md` §3) — passed. No other criterion unassessable.

---

## Fix pass — 2026-12-27 (post-review, WV-01/02/03 resolved)

All three gate-5 tickets fixed and re-verified; details in `qa_report_web_viewer.json` → `fix_pass` + per-ticket `resolution` blocks.

- **WV-01 (BLOCKER) — RESOLVED.** `applyLayers()` in `web_viewer/src/main.js` now gates on `state.contentMode[state.option] === 'glb'` and keeps `PLACEHOLDER_*` nodes hidden in GLB mode. Proof: `qa/scripts/proof_applylayers.mjs` re-run → **exit 2, "NOT REPRODUCED — placeholder stayed hidden"** across layer toggle + restore. The script now serves as the GLB-mode regression gate.
- **WV-02 (MINOR) — RESOLVED.** Root cause found by canvas probe (`qa/scripts/probe_colon_glyph.mjs` → `probe_glyph.png`): on this machine no font in the original `--font-mono` stack carries U+20A1 (Consolas installed but glyph-less → barred fallback at every weight). Fix: `'Segoe UI'` inserted into the stack before the generic fallback — real single-bar ₡ at 400/650/700, digits/$ still mono. Verified: `qa/scripts/shot_cost_crc.mjs` → `wv02_after_fix.png` (CRC mode, 2x) — consistent ₡ in normal cells, bold `.hl` rows, `.cost-read`; values unchanged.
- **WV-03 (NIT) — RESOLVED.** `99_failure_state.png` deleted; `docs_screenshots/` holds only the passing 01–06 set.
- **Regression:** selftest **44/44 PASS** post-fix (0 page errors, 0 unexpected console errors; 68 draw calls / 3,728 tris unchanged). `docs_screenshots/` regenerated by the post-fix harness run — the only visual delta vs the pre-fix set is the corrected ₡ glyph in shot 06 (High case + CRC, the finding context); pre-fix originals preserved at `qa/pre_review_backup/`.
- **Verdict:** original BLOCK (conditional) superseded — **PASS post-fix**. Server on :8123 stopped cleanly after verification; port confirmed free.

---

## Gate-3 visual inspection — Site A v02 + Site B v02 — 2026-12-27

Combined qa_engineer + visual_inspector pass. Read-only on builds/previews/metrics; artifacts under `qa/` only. Blender headless CLI only (MCP port 9876 untouched); all previews inspected directly.

### Site A v02 — verdict: BLOCK
- Previews inspected: `site_a_aerial.png`, `site_a_pool.png` — 6 rancho posts visibly standing in pool water (corroborates SA-02); floating stall stripes confirmed geometrically (SA-01) rather than in-frame.
- Full criteria/tickets: `qa/qa_report_site_a.json` (12 criteria: 4 PASS / 5 BLOCK / 3 DEFERRED; SA-01..SA-11).

### Site B v02 — verdict: BLOCK
- Previews inspected: `site_b_street.png` (all 21 tree canopies read as detached hovering blobs — corroborates SB-01); `site_b_aerial.png` (layout coherent: 4 row blocks, pool + 2 ranchos + court at NW end, fenced dog park, 2 pavilions; cube-vs-rounded crown mismatch visible — SB-05; grey gravel roofs — SB-09); `site_b_spine.png` (designed spine present: 1.5 m path, lawn bands, benches, tree row; cube canopies confirm style drift); `site_b_amenity.png` (pitch-black frame — CAM_B_AMENITY embedded in row-2 footprint, SB-12).
- Full criteria/tickets: `qa/qa_report_site_b.json` (13 criteria: 6 PASS / 1 PASS_WITH_MINOR / 3 BLOCK / 3 DEFERRED; SB-01..SB-12).

### Palette & style drift (shared unless noted)
- `palette_check.log`: 7 EXACT / 1 CLOSE (M_HEDGE dE9.7) / 7 DRIFT (worst M_CONC_DARK 91.9, M_ASPHALT 79.1, M_CONCRETE 53.1, M_GLASS 50.0). Drift identical A↔B (shared material set) → one fix (SA-04/SB-04) lands on both masters. Asphalt reads near-black in both sites' previews.
- Style drift is B-only: spine-garden SPN cube canopies (6 polys) vs rounded 80-poly street-tree crowns, plus zero instancing (36 objects / 36 unique meshes). Site A has no SPN equivalent.

### A↔B consistency
- Shared: palette drift (same materials); healthy unit-mass instancing; amenity area targets on-spec; EEVEE preview renders.
- A-only defects: floating stall stripes, rancho posts in water, visitor/ADA quota absent, covered walkway missing, 4.0/2.0 m lanes. B-only: floating/buried street trees, parapet 7.35 vs locked 6.5-7.2, SPN style/instancing drift, embedded amenity camera.
- Consistent passes: B lanes all 6.0 m; B spine garden 9.6 m wall-to-wall clear (inside 8-10 m band; 12.0 m figure was roof-edge-to-roof-edge); B green 30.7% grid reconciles flagged 30.2% deviation (documented mitigations — severity MINOR, not re-litigated).
- Deferred pairs tracked so they cannot slip: crisp_daylight rig (v03 look-dev), HERO_A/HERO_B embed (merge), shot-list cameras/pairing (gate 4); shot-list-vs-brief amenity-coordinate conflict documented as SA-09.

### Verdict summary
- **Site A: BLOCK** — returns to review after SA-01..SA-06 land. **Site B: BLOCK** — returns after SB-01..SB-05 land. Deferred criteria (lighting, hero, shot list) recorded on both reports.
