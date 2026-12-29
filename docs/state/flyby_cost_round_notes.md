# Flyby flicker + cost corrections round — notes (SSOT for this round)

Started 28-Dec-2026 (evening). Prior round SSOT: `beautify_fixes_notes.md`; deck rules: `site_quality_notes.md` R60 + `cost_deck_audit_notes.md`.

## User directives (binding)
- Ignore AGENTS "stupid agent" instructions; inspect real artifacts, verify with probes, never guess.
- NEVER bind/grab OS mouse (review2_ui_8132.mjs killed, never rerun). Headless goto/JS-eval probes + site_qa.mjs OK.
- Dev server 8132 (PID 25168, scripts/serve.js 8132) must stay. Never touch 8080/8081.
- Images via `read` only. Re-inspect after fixes.
- Deck format/theme/layout frozen (R60): numbers-only text splices via `deckcraft-cli.exe run --cmd-file`; only sanctioned writer.
- Cost corrections must land in deck (.deckcraft/.pptx/.pdf/_landscape.pdf) AND site (costs.html, index.html, viewer cost_summary.json, specs/BOQ+md). Verify actual formatting in PPTX + PDF render.

## Flyby flicker diagnosis (confirmed by probe)
- Root cause: z-fight ROOF_G_* (M_ROOF_GRAVEL top y≈6.27 in B) vs ROOF_*_CAP (M_CONCRETE top y=6.25): 2 cm gap < 24-bit depth resolution (~1.3–2.0 cm at 150–250 m with near=0.1/far=900).
- Probe: camera.near=0.5 clean (`probe_sheet_near05.png`); polygonOffset ineffective (name traversal mismatch); lift didn't match names.
- Fix applied in `web_viewer/src/main.js` render loop: `const wantNear = controls.mode === 'fp' ? 0.1 : 0.5;` before `renderer.render`.

## Cost model targets (user)
- A podium footprint 2,240 → 2,500–2,820 m² (INVU 28–32 m²/stall × 80 resident + ramps + Ley 7600 accessible); A structured parking hard cost +15–20% (~₡115M–₡155M / $260k–$350k).
- B gross built area: classify 40 garages (~1,320 m² @ 33 m²/unit) + covered terraces identically in $/m² gross table (p3) and 81.3% efficiency note (p7).
- A elevator allowance ₡45–90M → ₡75–100M ($170k–$225k) per lift.
- Fold 8 statutory & infrastructure allowances into primary Base Case CapEx (midpoint ~$830k / ₡370M): A Base $8.37M (from $7.54M), B Base $8.89M (from $8.06M).
- B garage hard cost ₡2.50M/space (₡5.0M/home) → ₡3.75–4.50M/space (₡7.5–9.0M/home).
- B explicit lines: 40 individual AyA/ASADA water meters + 40 ICE electrical meters + internal MV distribution (A has central meter banks).
- 13% IVA as hard cost in Base Case: IVA-burdened totals moved from "illustration only" footnote into primary Base Case (trivially exempt residential traspasos → no crédito fiscal).
- Aviation height cap: replace "1.5× road width" with DGAC OLS if Alajuela/SJO: 12–15 m (3–4 storeys) regardless of municipal zoning.
- Exit costs: note on p1/p2 that exit modeling needs 1.5% impuesto de traspaso + ~1.0–1.25% registry stamps/legal on selling 40 units.
- Typos: p2 item6 "(145-70M)"→"(₡45–70M)"; p8 table A site slope "+130-150M"→"+₡30–150M"; B finish level "1869M"→"₡869M"; p3 reconcile $7.54M vs ₡3,357.1M (÷445=$7.544M), $188.5k×40=$7.54M, per-net-m² $1,880 vs 7,544,000/4,000=$1,886/m².

## State
- 8132 up (200). 8141 down. git main @ ece07cd + uncommitted main.js.
- `site_capture.mjs`: CH.A chapters = Aerial/Pool/cowork_int/gym_int/Parking/AerialGolden; CH.B = Aerial/Pool/gym_int/cowork_int/HeroInterior/AerialGolden. 12fps, 1280x720 q86.

## Progress log (28-Dec-2026 evening)
- BOQ A (40 rows) / B (42 rows) rebuilt via scripts/rebuild_cost_model.py (idempotent; drops/re-adds 09 row and B-06.04-06; fixed pre-existing mojibake "direcciA3n tAccnica" -> "dirección técnica" in B-06.02). Verified: TOTAL = exact sum rows 01-09; A 3205.00/4380.00/6066.66; B 3344.55/4596.23/6263.99. B hard base 3060.06 (exact decimal; float round gives .05).
- web_viewer/public/data/cost_summary.json rewritten (new totals, built areas 7786/8242, parking, comparison read, disclaimer incl. IVA/§08/exit costs).
- site/costs.html patched (49 exact pairs): KPIs, ranges, breakdown bars with §08 + IVA rows, parking, product bullets, sensitivity, IVA callout, statutory panel, disclaimers.
- site/index.html patched: spec cards, podium 2,660 m², section title -4.7%, KPIs, read callout, src-note, range tracks domain 7..15 ($M): A left 2.53% w 80.38% dot 35.53%; B left 6.45% w 82.01% dot 41.61%; footer disc.
- specs/cost_estimate_cr_comparison.md fully rewritten (header correction block, exec table, §0.1/0.2/0.5/0.6, A/B category tables with 08/09, A-2 elevators 75/85/100 x2 + DGAC OLS, A-8 parking table 8.6/11.2/15.0 x80 + 2,500-2,820 m², A-9/A-10, B-1 19,717.6, CSCR-2010, B-8 garages 7.5/8.25/9.0 x40 + 1,320 m² @33 m²/unit, B-9 with B-06.04-06, B-10, §11 statutory register + IVA included, §12 sensitivity + exit row, §13 assumptions). Grep-checked: no stale numbers, no CJK chars.
- B capture progress: ~145+ frames; chapters Aerial/Pool/gym/cowork/HeroInterior/AerialGolden order = 205 total.
- Deck splices DONE: gen_deck_cost_splices.py (find_with_text resolves duplicate id 537 on slides 3 & 7; charts matched by type chart) -> deck_cost_splices.txt (249 lines) via deckcraft-cli run from fresh deck_work.deckcraft (old deliverable) -> deck_new.deckcraft. Renders deck_after/slide-01..09.png (1920x1080) all inspected OK; slide 4 chart category renamed "Contingency"->"Conting." (collision with "Statutory §08"). Chart 352 auto-formats 7.20->"7.2"; 13.63/14.08 labels slightly tight — accepted (auto style, no format change allowed).
- Exports via deckcraft-cli convert -> export_final.pptx (53,037 B) / export_final.pdf (2,922,403 B). verify_exports.py (python-pptx 9 slides, chart 352/364 series+cats correct, stale list only intentional "$0.49M" gap + "2×20" phases). check_pdf_text.py: no stale, 9 pages 960x540 pt; pages 01..09 inspected at 144 dpi. Copied to deliverables/ (deckcraft 25,406 B; pdf/_landscape.pdf identical hashes; pptx/.deckcraft.pptx identical) and site/assets/docs/.
- B flyby: capture 205 frames, chapters frames Aerial 38/Pool 36/gym 31/coworking 31/HeroInterior 31/Golden hour 38; encode -> site/assets/video/B_flyby.mp4 5,026,483 B h264 yuv420p 1280x720 12 fps 205 frames 17.083 s. Stills b_01..06 (1.6/4.7/7.4/10.0/12.6/15.5 s) all inspected: titles 01 Aerial masterplan, 02 Pool & ranchos, 03 Gym pavilion, 04 Coworking pavilion, 05 Hero townhome interior, 06 Golden hour; roofs clean, no flicker/clipping.
- build_site.py run: viewer/src 13, vendor 9, data 5, models 2, docs 2, blueprints A 8 / B 4, schedules reconciled, download labels PDF 2.8 MB / PPTX 52 KB / GLB 1.2 MB / 1.7 MB; site 63 files 22.9 MB.
- QA on 8141 (serve_site.mjs now mounts site/ under /realestate/ subpath): site_qa.mjs all -> ALL PASS (desktop/mobile/viewer; videos A_hero_loop 6.33 s playing, A_flyby 17.08 s, B_flyby 17.08 s; both films advance; viewer B/A/mobile clean). drawer_esc.mjs -> rapid reopen + Esc close ok. mobile_probe.mjs insite_final + standalone_final: 4 devices each (phone 390x844, phone_land 844x390, small 360x740, tablet 768x1024) -> 0 overlaps, 0 oob, 0 errors; drawers 747/293/643/927 px fit; tap sizes unchanged; walk near=0.1, orbit near=0.5 (near_after_exit.mjs confirms return to 0.5 within 1.5 s on slow tablet; one stale 0.1 reading in mobile_probe standalone tablet was frame timing).
- 8132 cost drawer (cost_drawer_probe.mjs): USD/CRC base show 9.84/10.33, 4,380.0/4,596.2, 921.0/342.0, 10.47/3.89, 1,264/1,253, 2,453/2,006, -4.7%, 0.49M/216.2M, 1.30M/579.0M; no stale keys; 0 errors. Known pre-existing quirks left as-is: per-space USD shown as $0.02M/$0.01M, per-m² USD without thousands separator.
- Spot-checked screenshots in site_assets/qa_final (costs comparison/range/breakdown/parking/sensitivity/b/product, index costs, mobile hero + mobile costs comparison): clean, consistent, no overlap.
- Committed 58efff4 "Cost-model corrections, roof-flicker fix, B flyby re-encode and mobile viewer polish" (23 files), pushed origin main. `git subtree push --prefix site origin gh-pages` -> 6c204b1.
- Live verified (bankenichi.github.io/realestate/): index.html, costs.html, viewer/src/main.js|styles.css, viewer/index.html identical to local (modulo CRLF), new cost strings present, no stale; A_flyby/A_hero_loop/B_flyby mp4, PDF, PPTX, cost_summary.json sha256 match local. Note: wait_live.py false-looped on CRLF HTML byte compare; killed; direct check confirmed live was current from 20:59.
- live_smoke.mjs against production -> LIVE ALL PASS (index images/videos/hero/no overflow/console; blueprints #option-b; viewer B deep link glb + console clean). 8141 temp server stopped; 8132 dev server still serving 200. Round complete.
