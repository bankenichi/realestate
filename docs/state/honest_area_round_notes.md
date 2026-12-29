# Honest area + cost + hero A elevation round — notes (SSOT)

Started 2026-12-28 (evening). Git base: main `97fb9c6` (notes commit on `58efff4`), gh-pages `6c204b1`, tree clean at start.

## User rulings / objective
- Every space belonging to each option is listed as interior / exterior (B garage included; physical 67.8 m2/unit not 33 classified).
- Headline = TOTAL private area (interior + exterior); "the headline has to be the total, since that is what a buyer gets"; "they dont just get one or the other"; "the calculations must include everything".
- Elevations: hero A gets NO windows on N and E walls (they face inside block 1 mass). Only S (terrace facade) + W (gable) exterior.

## Canonical area basis (approved)
- A per unit: interior net 100.3 (10 rooms incl. 10.9 internal corridor) + exterior terrace 39.0 -> TOTAL private 139.3 m2; plate 113.4; envelope 105.0 + terrace 39.0 = 144.0.
  - Hero terrace: clear 12.20 x 3.20 = 39.04 -> reported 39.0. Site facade slab 12.60 x 3.10 = 39.06 (site_a_build.py line 318). All 40 modules have N + S terrace slabs.
- B per unit: interior net 128.74 (GF 34.87 + UF 93.87) + enclosed garage 67.80 + exterior 56.24 (green corridor 19.44 + backyard 36.80) -> TOTAL private 252.78 (enclosed incl. garage 196.54); built plates 226.08; plot 169.28.
  - Rounded reported: 128.7 interior, 252.8 total.
- 40-unit totals: A interior 4,012, terrace 1,560, total private 5,572. B interior 5,148 (exact 5,149.6), garage 2,712, corridor 777.6, backyard 1,472, exterior 2,249.6, total private 10,111.2, plates 9,043.2.
- Headline per m2 total private: A $246,067/139.3 = $1,766/m2; B $258,215/252.78 = $1,022/m2 (B -42%).
- Per interior net (secondary): A $2,453; B $2,006 (-18%).
- B gross built: 9,634 = residential 6,332 + garages 2,712 + visitor 220 + amenity 370 -> $1,072/m2 (cross-check 6,332+2,712 = 9,044 ~ 40 x 226.08 plates). A 7,786 -> $1,264/m2. B cheaper -15%.
- Cost totals unchanged: A Base CRC 4,380.0M / $9.84M; B 4,596.23M / $10.33M; gap -216.24M (~ -$0.49M, -4.7%).
- Terminology: Interior (net) / Enclosed garage / Exterior / Total private (headline). No "Excluded" chips.

## Hero A geometry fact
- MW 12.60, MD 9.00, BLK_D 19.8, BLK1 (44.8, 12.0, 77.8, 31.8). Hero penthouse cell = SW bay top floor of BLK1 (x 44.8..57.4, y 12.0..21.0, z 15.0..18.0). Block mass abuts hero on N (y>=21.0) and E (x>=57.4). W = exterior gable (D1 entry + W8); S = terrace facade (S1, S2, W6, W7).
- site_a_build.py place_module skips hero cell (bi==1, fl==4, u==0) so site GLB has no hero window/gable meshes; gable decal skipped for hero cell (line 435-436).

## File facts (extracted from reads; do not re-read unless newer)

### scripts/build_site.py
- `stat_chips()` lines 170-176; `schedule_a_html()` 179-277; `schedule_b_html()` 280-403; `inject_schedule()` 406-419; `build_viewer()` 118-139 (copies fresh web_viewer/src, vendor, public/data, public/models into site/viewer/); `build_assets()` copies deliverables pdf/pptx + blueprints SVGs.

### blueprints/opt_A/hero_a_room_schedule.json
- keys: unit, source, rounding_rule, width_m 12.2, net_target_m2 100.0, net_tolerance_m2 0.5, net_exact_m2 100.3, net_reported_m2 100.3, net_within_tolerance, terrace_reported_m2 39.0, gross_reported_m2 144.0, rooms (10), sum_room_reported_m2 100.1, rounding_residual_m2 -0.2, residual_note, openings, door_graph, footprint_ext_m {w:12.6,d:9.0,area_m2:113.4}, wall_counts {4,8,12}, corridor_clear_m 1.3, net_ge_100.
- openings: D1_ENTRY (EXT WEST), D3-D11 interior, W6_KIT_S, W7_LND_S, W8_LIV_W, W10_MST_E, W11_MBATH_E (EAST), S1, S2. No W1-W5. -> remove W10/W11 from openings per block ruling.

### blueprints/opt_B/hero_b_room_schedule.json
- totals {net_m2 128.74, net_reported_m2 128.7, net_gf_m2 34.87, net_uf_m2 93.87, gross_m2 226.08, garage_m2 67.8, corridor_m2 19.44, backyard_m2 36.8}; definitions {net, gross, plot, corridor, backyard}; rooms with category, counts_net, net_m2, rect_m, material; door_schedule/window_schedule.

### web_viewer/public/data/hero_a_schedule.json = copy of A schedule (+net_ge_100).
### web_viewer/public/data/hero_b_schedule.json
- keys option, unit, status, source, levels, rooms, interior_net_area_m2 128.7, notes. rooms {name, level, dims_m, area_m2, terrace, parking}; garage parking:true; Green Corridor & Backyard terrace:true.

### web_viewer/src/blueprints.js lines 122-160
- Titles A 'Hero Unit A - penthouse apartment (net 100.3 m2 + terrace 39.0 m2)', B 'Hero Unit B - 2-storey townhome (3 bed, 2 bath, 2-car garage)'. Table skips `if (r.parking) continue;` (line 140); total only if `!r.terrace && !r.parking`; total row 'Interior net (excl. terrace)'; columns Room | Level | Dims (m) | Area (m2); `.terrace` row class.

### web_viewer/src/costs.js
- rows Program (unit_net_m2), Gross residential, Parking, Low/Base/High totals, Base case total, Per m2 gross via perM2(o)=tot*1e6/o.built_area_m2, Parking cost, Parking per space; read text from comparison.read.

### web_viewer/src/main.js lines 102-103
- 'Option A - Apartments - 40 x 100.3 m2 net, 4-5 storeys, shared podium parking' / 'Option B - Condo Townhomes - 40 x 128.7 m2 net, 2 storeys, 2-car garages'

### web_viewer/public/data/cost_summary.json
- A: typology "40 apartments x 100.3 m2 net (R18 measured lock), 4-5 storeys, structured podium parking"; unit_net_m2 100.3, gross_residential_m2 4536, built_area_m2 7786, usd_per_m2_gross_base 1264.
- B: typology "...40 townhomes x 128.7 m2 net..., attached 2-car garage 67.8 m2/unit (classified 33 m2/unit in gross area)"; unit_net_m2 128.7, gross_residential_m2 6332, built_area_m2 8242, usd_per_m2_gross_base 1253.
- comparison: base_gap_crc -216.24, usd -0.49, pct -4.7, base_gap_direction "A is LESS expensive...", read "At 40 units each... A costs -4.7% Base vs B because A's units are 28% smaller net; B wins per delivered net m2 ($2,006 vs $2,453, -18%), marginally per gross built m2 ($1,253 vs $1,264) and per parking space (CRC 3.89M vs 10.47M Base); A's total remains dominated by the parking decision."; source mentions garages classified 33 m2/unit; key_assumptions_count 10.

### site/index.html (stale lines)
- 58 hero hstat `100.3 / 128.7 m2` / `Net area per home - A / B`
- 84 A para; 86 A typology `40 apartments x 100.3 m2 net` small `4-5 storeys - 3-bed product`
- 89 A per home `$246.1k all-in` small `$2,453 per net m2 - $1,264 per gross m2`
- 107 B para (67.8 garage + 36.8 backyard, no corridor); 109 B typology `40 townhomes x 128.7 m2 net` small `2 storeys - +33 m2 garage - std family product`
- 112 B per home `$258.2k all-in` small `$2,006 per net m2 - $1,253 per gross m2`
- 289 A teaser `12.2 m wide - 100.3 m2 net - 39.0 m2 terrace`; 293 B teaser `128.7 m2 net - 2 storeys - 67.8 m2 garage`
- 309 heading `A costs 4.7% less at Base. B costs less per net square metre.`
- 317 KPI `B units are 28% larger net`; 324 read callout (old text).

### site/costs.html (stale lines)
- 61 lead; 68 KPI gap; 70 KPI `$/m2 gross built - A / B` `$1,264 / $1,253` span `A 7,786 m2 - B 8,242 m2 built (B garages at 1,320 m2 = 33 m2/unit; amenity included)`
- 71 All-in per home `$246.1k / $258.2k` `CRC 109.50M vs 114.91M per unit (excl. land)`
- 72 `All-in per net m2 - A / B` `$2,453 / $2,006` `A 4,012 m2 - B 5,148 m2 net (40 homes each)`
- 73 parking cost; 77 read callout (old); 78 src-note
- 141 sanity bracket "A $/m2 gross (Base) is $1,264 and B is $1,253"
- 232 building delta callout (6,332 vs 4,536 gross residential - still valid)
- 297 A 88.4% bullet; 300 A calibration; 309 B bullet (garages classified 1,320 m2 ... B 8,242 built); 312 B calibration
- 351 Product & FX fit (100.3 apt ... 128.7 townhome (+33 m2 garage) ... 10-18% $/m2 premium)

### site/blueprints.html (stale lines)
- 43-44 chips `Option A - hero apartment 100.3 m2 net` / `Option B - hero townhome 128.7 m2 net`
- 71 A panel para; 94 A plan lightbox sub `12.2 m wide - 100.3 m2 net - 39.0 m2 terrace`
- 106-107 A elevation lightbox title/sub `Four elevations of the penthouse apartment`
- 118 A floor plate sub `Issued for floors F1-F5 - 1,482 x 654 drawing units`
- 204 B panel para (128.7 net, 67.8 garage, 1.35 m corridor, 36.8 backyard); 227 B ground plan lightbox sub; 251-252 B elevation lightbox title/sub; 257 B elevation SVG link
- schedule blocks lines 132-193 (A) and 265-315 (B) regenerate from build_site; `.lvl up` class used on "Excluded" badge.

### specs/cost_estimate_cr_comparison.md
- stale old B figures lines 6, 20, 27, 29, 32, 34, 43, 48, 51, 52, 73, 183, 253, 280 (1,320 classified / 8,242 built / $1,253 / marginally / 33 m2/unit); line 107 roof/terraces ~1,300 m2 note; no terrace accounting. Only 107, 164, 168 contain 'terrace'.

### Deck deliverables/cost_comparison_A_vs_B.deckcraft (9 slides, sha 72a6a4c92a, 25,406 B)
- s0 id273 `40 HOMES - A 100.3 m2 / B 128.7 m2 NET`; id274 `A: 4,012 m2 net (40 x 100.3 m2) - B: 5,148 m2 net (40 x 128.7 m2)`
- s1 id292 p0 same as id274; p3 `Option B: 2 dedicated garage spaces per home (67.8 m2; 33 m2/unit classified) + 8 visitor/ADA surface`
- s2 id315 `CRC 4,596.2M - 2-storey rows + attached garages`; id327 `$1,264 / $1,253`; id328 `$/m2 gross built (Base)`; id329 `A 7,786 m2 - B 8,242 m2 built - B garages 1,320 m2 @ 33 m2/unit classified [VERIFY]`; id335 `$2,453 / $2,006`; id336 `All-in per net m2`; id337 `A 4,000 m2 - B 5,148 m2 net` (verify); id344 read text (386 chars old)
- s3 id356 `A $/m2 gross (Base): $1,264 - B $/m2 gross (Base): $1,253 - brackets sit between published CR anchors (CR House Builder 2026: $900-3,200/m2; Acunaiyp 2025: CRC 250-320k/m2).`
- s6 id430 p3 `Townhome net-to-gross standard 88-92%; 81.3% measured gross-exterior incl. corridor; garages 1,320 m2 (40 x 33 m2/unit) classified`
- s7 id537 `PRODUCT & FX FIT - 100.3 m2 apt = large 3-bed; 128.7 m2 townhome (67.8 m2 garage; 33 m2 classified) = std family product; A +22% per net m2 vs B; A upfront capital, B phases 2x20; USD scope separate from CRC; FX +/-10% symmetric.`
- Other deck ids chart values unchanged (s3 id352 7.20/9.84/13.63 vs 7.52/10.33/14.08).

### Hero A elevations
- `blender/work/hu_a_elevations.py` (pure python; WALLS list lines 28-46: EXT N 5 windows W1-W5, EXT S S1+W6+W7+S2, EXT W W8+D1, EXT E W10+W11, plus BAND_S/BAND_N/MST_W/P_KIT/P_LND/P_B23/P_BA2 interior runs; header lines 24-25; writes blueprints/opt_A/hero_a_elevations.svg).
- `blender/work/hu_a_blueprint.py` (reads hu_a_geo.json + schedule; loops i in 1..11 skip 9 to draw W1-W5, W6, W7, W8, W10, W11; WINSIDE 1-5 N, 6-7 S, 8 W, 10-11 E; door list with D1 west; title line 35 `(net %.1f m2 + terrace 39.0 m2)`; writes hero_a_blueprint.svg).
- `blueprints/opt_A/hero_a_plan.svg` (5.4 KB, 17:31; title `HERO UNIT A - GROUND FLOOR PLAN`, sub `NET 100.3 m2 interior / TERRACE 39.0 m2 / SHELL + OPENINGS + FIXED BUILT-INS ONLY`, terrace rect x 105..1001 y 832..1056).
- `blueprints/opt_A/a_floor_f1..f5.svg` from `blender/work/gen_a_floor_plans.py` lines 156/206 stale `113.4 m2 gross - 100.0 net` and `Net 4 x 100.0 = 400.1 m2 ... 88.2%`.

### Hero B elevations
- `blender/work/hu_b_elevations.py` runs N1 street, S1 yard, E1 corridor-facing long side 0..14.4; no W wall drawn; writes realestate blueprints/opt_B/hero_b_elevations.svg.

## QA scripts (C:\Users\kenic\AppData\Local\Temp\opencode)
- wv_test\site_qa.mjs, drawer_esc.mjs, mobile_probe.mjs, live_smoke.mjs, cost_drawer_probe.mjs (line 25 checks USD keys 9.84,10.33,4.7,1,264,1,253,246.1,258.2,10.47,3.89,2,453,2,006), near_after_exit.mjs, door_audit.mjs.
- dump_deck.py (args deck path regex); gen_deck_cost_splices.py recipe.
- serve_site.mjs (port arg; mounts site/ under /realestate/). Dev server 8132 running (PID 25168). Never touch 8080/8081.

## Progress log
- [start] Notes created. Working tree clean at 97fb9c6.
- [step 2 done] cost_summary.json (A/B unit+totals areas, built 9634, usd_per_m2_* 1766/2453/1264 & 1022/2006/1072, typology/read/source updated; B totals_interior_net_m2 5149.6 so breakdown sums to 10111.2). costs.js: Program + Total private + per m² total private (hl) / interior net / gross built, exact USD = CRC/fx, commas. blueprints.js: titles, 5 cols (Class), all rooms incl. garage + A terrace row, subtotal rows Interior net / Enclosed garage / Exterior / Total private; styles.css .garage/.cls/.sub added. main.js subtitles. build_site.py schedules A & B rewritten with reconciliation checks (incl. terrace 39.04/39.0, total private 139.34/139.3; B exterior 56.24/enclosed 196.54/total 252.78) — build run OK. index.html/costs.html/blueprints.html copy + footer credit + CSS `.footer-credit` + `.lvl.garage/.lvl.ext/tr.grandtotal` done.
- [step 1 done] SSOT JSONs updated (apply_ssot_json.py): A schedule both copies identical, W10/W11 removed (15 openings: 1 entry, 2 cased, 7 door, 3 win, 2 slide), terrace added (39.04/39.0), total private 139.34/139.3, envelope 105.0, orientation note. B blueprints totals + exterior 56.24 / enclosed 196.54 / total private 252.78 / 252.8, definitions net/enclosed/exterior/total_private. Viewer B: category per room (18 interior / 1 garage / 2 exterior), sums 128.74 + 67.8 + 56.24 = 252.78, notes updated.
- [step 3 done] Hero A elevations regenerated (`hu_a_elevations.py` ELEVATIONS_A_OK panels=11 rows=15; EXT N/E blank with "(party wall - inside block)" + "faces inside block building - no openings (party wall)"; EXT S S1/W6/W7/S2; EXT W W8/D1). `hu_a_blueprint.py` BLUEPRINT_A_OK doors=10 wins=3; title "total private 139.3 m2 = 100.3 interior net + 39.0 terrace", sub N+E party walls, 15 openings. Inspected via read.
- [step 4 done] `hero_a_plan.svg` static sub + footnote patched (generator `hu_a_build.py` line ~1249 patched to match; NOT rerun). `gen_a_floor_plans.py` lines 156/206 patched → regenerated `a_floor_f1..f5.svg` (f1 inspected: "100.3 net", "Net 4 x 100.3 = 401.2 m² per floor/block (eff 88.4%)").
- [step 5 done] `specs/cost_estimate_cr_comparison.md` fully on honest-area basis (header note (8), exec table Program honest areas + new headline row $1,766/$1,022, interior net secondary, gross built B $1,072 / 9,634, per-unit 81%/28%, base-gap row, read paragraph, §0.1/§0.2, calibration, A-3 terrace scope, B-8 gross-area counting, decision shorthand, key assumption #7). Remaining 33 m²/1,320/8,242 mentions are intentional "retired" history.
- [step 6 done] `scripts/rebuild_cost_model.py` B-03.01 + TOTAL notes updated; ran OK (totals asserted 3205.00/4380.00/6066.66 and 3344.55/4596.23/6263.99); BOQ CSVs rewritten; diff vs backup = notes only (no numeric change); no stale tokens in CSVs.
- [step 7 done] Deck spliced on working copy `deck_honest_work.deckcraft` → `deck_honest_out.deckcraft` via `gen_deck_honest_splices.py` (58 cmd lines, deckcraft-cli --cmd-file). Text widths measured with PIL/Segoe UI (`measure_deck_text.py`). Final splices: s0 273 "40 HOMES · A 139.3 / B 252.8 m² PRIVATE", 274 "A: 5,572 m² · B: 10,111 m² total private (40 homes)"; s1 292 p0 "40 homes · A 139.3 m² total private (5,572 m²) · B 252.8 m² (10,111 m²)", p3 "…(67.8 m² enclosed, counted in full)…"; s2 327 "$1,766 / $1,022", 328 "$/m² total private (Base)", 329 "A 5,572 m² · B 10,111 m² total private (interior + garage + exterior)", 336 "All-in per interior net m²", 337 "A 4,012 m² · B 5,149.6 m² interior net", 344 read rewritten (500 ch, 3 lines rendered: B −42% total private / −18% net / −15% gross built); s3 356 "A $/m² total private (Base): $1,766 · B: $1,022 — gross built $1,264 vs $1,072; both sit between published CR anchors…"; s6 430 p3 "…garages counted in full at 2,712 m² (40 × 67.8) → B built 9,634 m²"; s7 537 "PRODUCT & FX FIT — A: 100.3 m² interior + 39.0 terrace = 139.3 total private; B: 128.7 interior + 67.8 garage + 56.2 ext = 252.8 total; B −42% per total-private m², −18% per net m²; A upfront capital, B phases 2×20; FX ±10% symmetric." Rendered all edited slides via deckcraft render (scale 1.5) and inspected via read: no overflow/overlap (s7 537 still ONE line, s6 430 p3 same 2 lines, s2 344 3 lines in tile).
- [step 8 done] Deck exported to deliverables: `.deckcraft` (25,472 B), `.deckcraft.pptx` = `.pptx` (53,087 B), `.pdf` = `_landscape.pdf` (2,939,459 B). Verified: pptx slide XML has 0 hits for 1,253/33 m/8,242/classified/marginally/1,320 and has 1,766×3, 1,022×3, 9,634, 2,712, 252.8×4, 139.3×4, 5,149.6, 5,572×4, 10,111×4; PDF 9 pages 960×540, pages 3 and 8 rendered (fitz) and inspected via read.
- [step 9 done] `node --check` OK on web_viewer/src/{costs,blueprints,main}.js. Fixed stale phrase in `cost_summary.json` source ("classified 33 m2/unit in gross area" → "counted physically at 67.8 m2/unit = 2,712 m2 in gross area; B built 9,634 m2"). `python -X utf8 scripts\build_site.py` OK: site/ 64 files 23.0 MB; schedule tables A/B reconciled; footer credit present in index/costs/blueprints.html + site.css.
- [step 10 done] QA on temp server 8141 (`serve_site.mjs 8141`; stopped after QA; dev 8132 confirmed 200):
  - site_qa desktop: ALL PASS (index/blueprints/costs; A openings 15 rows; A rows 11 incl. terrace; A tfoot Total private 139.3; B subtotals GF 34.87 / UF 93.87 / Exterior 56.24 / Interior 128.74 / Enclosed 196.54; B openings 25).
  - site_qa mobile: ALL PASS. site_qa viewer: ALL PASS.
  - cost_drawer_probe (8141 site viewer): USD keys 9.84/10.33/4.7/1,766/1,022/1,264/1,072/10.47/3.89/2,453/2,006/139.3/252.8/5,572/10,111/9,634/2,712/5,149.6 all true; STALE hits []; errors 0. (USD drawer has no per-unit row and no 339k/348k calibration — pre-existing drawer layout.)
  - drawer full text + screenshot inspected: rows Program/total private per home + 40-home totals, Per m² total private (hl), interior net, gross built; read paragraph matches spec.
  - drawer_esc (8132): ESC closes ok. near_after_exit (8141): exit back to orbit near 0.5 ok. mobile_probe (8141): errors 0, no overlaps (phone/tablet).
  - Screenshots inspected via read: d_index_footer (K logo + "Created by Kenichi · bankenichi.com"), d_bp_sched_a_top (139.3 total private, 10 interior rooms + terrace, Interior (net) chips), d_bp_sched_b_top (252.8 / 252.78, chips Enclosed garage / Interior (net)), d_costs_comparison (headline $1,766/$1,022, interior net $2,453/$2,006, gross built $1,264/$1,072, per home $246.1k/$258.2k), drawer_usd_8141.
  - QA helper updates: site_qa.mjs A openings 17→15 + ROW AUDIT log; cost_drawer_probe.mjs new USD keys + extra stale tokens.
- [step 11 done] Committed main `0f9edbc` (54 files: specs, BOQ CSVs, SVGs, generators, viewer src/data, site, deliverables, notes, logo), pushed origin main; `git subtree push --prefix site origin gh-pages` → `432b358`. Live verify (`verify_live.py`): 18/18 live files match local site/ (text normalized, sha256 for logo/pdf/pptx). `live_smoke.mjs`: LIVE ALL PASS. Temp server 8141 stopped; dev server 8132 still listening (PID 25168). No background shells left.

## Follow-up 28-Dec-2026 (late): dead Hero B pre-merge split sheets
- User screenshot: blueprints/opt_B/hero_b_plan_upper.svg ("HERO B - UPPER FLOOR PLAN", floating labels, red dashed "STAIR OPEN (full run)" outside wall). Asked why included.
- Root cause: pre-merge split sheets (committed 54d49be, last written 18:36 by legacy blender/work/hu_b_p1.py / hu_b_p3.py / hu_b_build.py). goal_parity_notes line 289 already flagged them "F1 MISREAD-ORPHAN" dead; superseded by merged hero_b_blueprint.svg (two-floor sheet, 1091x1189).
- Refs found: site/blueprints.html lines 228-250 (2 figure cards: hero_b_plan_ground.svg + hero_b_plan_upper.svg), site/index.html line 292 (bp-teaser 2 uses hero_b_plan_ground.svg; teaser 3 line 296 already uses hero_b_blueprint.svg). Nothing else user-facing. Legacy generators + qa/scripts/r12_dump.py still name them (not shipped).
- build_site.py: copy_flat (lines 79-92) copies blueprints/opt_B/*.svg -> site/assets/blueprints/opt_B and unlinks stale *.svg; inject_schedule only replaces between <!--SCHEDULE_B:START-->..END markers, so card edits persist; build_download_labels touches only size labels in index.html.
- SVG sizes: B blueprint 1091x1189 (~square), B elevations 3336x1648 (2:1 landscape); A elevations 1100x2008 (portrait). CSS .bp-grid 3 cols, .bp-card.wide span 2 + frame 16/10.
- Plan: delete the 2 Option B split cards; make remaining B blueprint + elevations full-width rows (inline grid-column:1 / -1 via .wide); teaser 2 -> hero_b_blueprint.svg, teaser 3 -> hero_a_blueprint.svg (matches its #option-a href, avoids duplicate thumbnail); git rm both dead SVGs from blueprints/opt_B and site/assets/blueprints/opt_B; rebuild; QA 8141; commit/push/subtree; verify live; final note.
- [follow-up done] QA on temp 8141: site_qa desktop ALL PASS (B cards 2: blueprint + elevations, lightbox on hero_b_blueprint.svg, A/B tables 55/26 rows unchanged), mobile ALL PASS; screenshots inspected via read: d_bp_b_cards, fu_b_grid2 (full-width blueprint sheet legible, elevations opening sheet below), d_index_blueprints teasers (A plan / B blueprint / A blueprint, no duplicate). Build: site/ 62 files 23.0 MB, blueprints/opt_B 2 SVG sheets, zero dead refs in site/**. Committed main 9a0b26e, pushed origin main; subtree push gh-pages -> f4b7ec8. verify_live.py (20 files incl. hero_b_blueprint.svg + hero_b_elevations.svg): all 20 match local site/. live_smoke: LIVE ALL PASS. Temp 8141 stopped; dev 8132 stopped on user request (was PID 25168); tree clean.
