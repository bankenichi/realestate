# r6_audit_notes.md — R6 adversarial QA audit (findings only, no fixes)

Task: audit 4 blueprint SVGs (dim chains, schedule legend, door kinds, room rects, overlaps),
web viewer contract (GLB names, schedule JSON nets, wv_walktest), brief §5 vs site build metrics,
hu_* generators vs schedule JSONs. Report findings only.

## Extracted from goal_parity_notes.md (SSOT)
- Locks: A envelope 12.60x9.00 (walls x -0.20..12.40, y -0.20..8.80), T=0.10/TW=0.20/CH=2.70,
  terrace 12.20x3.20 usable, NET 100.35->100.4, doors D1-D11, windows W1-W8; sliders S1 2.00-4.80,
  S2 7.64-10.04. B plot 9.20x18.40, NET1 34.87 / NET2 93.865 / net 128.735 (reported 128.7),
  gross 226.08, garage 67.795, corridor 19.44, yard 36.80, stair 15x200, ext 0.20/part 0.10, doors 17.
- R1-review 15 findings; R2-triage-A: F1 landing rect over N chain (fixed outline-only);
  F5 BAND cuts offset +0.20 vs jamb coords (MISREAD proven); F7 EXT 2.82 slab upstand note added;
  F8 N/W panels mirrored; F9 fragment absorb; F10 z-chain absolute.
- R2-fixes: all applied; gotcha: halo must be stroke-only text UNDER fill text (single element
  stroke-over-fill paints over glyphs). B slider doors 2 offset leaves; UF north arrow added.
- R4-site: B metrics footprint 4219.4, coverage 37.7%, green 27.4% (flagged). A metrics:
  936 objects, coverage 22.1%, green 48%.
- R5-viewer: opt_A.glb (1644 obj) + opt_B.glb (2359 obj); walktest 8/8; schedule JSONs refreshed
  from blueprints (B net 128.7) + plan svg copies into public/data.

## Extracted from feasibility_brief.md §5
- Hero A module LOCKED 12.60x9.00; Site A re-instanced 936 objects, coverage 22.1% ✓, green 48% ✓.
- Hero B module 7.85 frontage x 14.40 depth, FH 3.00, roof 6.00 + parapet 6.65. PROGRAM FLAG
  36 units (9 bays x 4 rows = 141.3 + 6 connector). Build metrics: footprint 4219.4 m²,
  coverage 37.7% > 35% [FLAGGED], green 27.4% < 35% [FLAGGED].
- Viewer: opt_A.glb/opt_B.glb case-sensitive, 7 PRESET anchors + FPSpawn each, wv_walktest 8/8.
- NOTE: brief §1 says Site A coverage target ≈23.5% from 2,820 m² footprint w/ 14.6x8.9 module;
  §5 re-derives 22.1% w/ 12.60x9.00. Check consistency of 22.1% arithmetic vs blocks.

## File inventory
- blueprints/opt_A: hero_a_blueprint.svg, hero_a_elevations.svg, hero_a_plan.svg, hero_a_room_schedule.json
- blueprints/opt_B: hero_b_blueprint.svg, hero_b_elevations.svg, hero_b_plan_ground.svg,
  hero_b_plan_upper.svg, hero_b_room_schedule.json
- Task named hero_*_schedule.json in opt_*; actual = hero_*_room_schedule.json. Viewer data =
  web_viewer/public/data/hero_a_schedule.json, hero_b_schedule.json (both present).
- models: opt_A.glb, opt_B.glb present (case check pending on disk via shell).

## A room schedule (hero_a_room_schedule.json) key numbers
- width 12.2, net_exact 100.35, net_reported 100.4, terrace 39.0, gross 144.0, sum_reported 100.5.
- Rooms (x,y,w,d,area_rep): L/D 0,0,6.9,4.2,29.0; Master 7.0,0,3.3,4.2,13.9; Nook 10.4,0,1.8,4.2,7.6;
  Kitchen 0,4.3,2.1,4.3,9.0; Bed3 2.2,4.3,1.9,4.3,8.2; Hall 4.2,4.3,1.8,4.3,7.7; Bed2 6.1,4.3,2.3,4.3,9.9;
  Laundry 8.5,4.3,1.8,1.45,2.6; Bath2 8.5,5.85,1.8,2.75,5.0; WIC 10.4,4.3,1.8,1.75,3.2; MBath 10.4,6.15,1.8,2.45,4.4.
- NOTE: Master at x7.0 w3.3 -> ends 10.3; Nook x10.4 -> 1.8 gap 0.1 (partition). Row y4.3: rooms end x12.2
  = width. Interior rows 0..4.2 and 4.3..8.6? Kitchen d 4.3 from y4.3 -> ends 8.6. Envelope y -0.20..8.80
  interior 0..8.6? 0.2 ext walls: interior y[0,8.6], 8.6..8.8 = 0.2 wall. OK.
- CHECK: sum of areas = 29.0+13.9+7.6+9.0+8.2+7.7+9.9+2.6+5.0+3.2+4.4 = 100.5 ✓ matches sum_reported.
- Terrace 12.20x3.20 = 39.04 -> reported 39.0. OK.

## B room schedule (hero_b_room_schedule.json) key numbers
- totals: net 128.74 (reported 128.7), GF 34.87, UF 93.87, gross 226.08, garage 67.8, corridor 19.44, yard 36.8.
- NOTE discrepancy: D20 deviation text says plot 9.50x18.40 NET1 35.35 NET2 103.24 (superseded by D21:
  plot 9.20x18.40, NET1 34.87 NET2 94.14) and D24 NET2 93.865. Totals block says net_m2 128.74.
  GF net rooms: stair 5.76 + great 19.68 + bath 3.28 + entry 2.87 + laundry 3.28 = 34.87 ✓.
  UF net rooms: west arm 1.1 + hall 9.53 + master 16.17 + WIC 4.56 + mbath 5.28 + stem 8.91 + bed3 16.1
  + closet3 4.2 + office 7.35 + bed2 9.01 + storage 4.77 + closet4 1.59 + fam bath 5.3 = let me sum:
  1.1+9.53=10.63; +16.17=26.80; +4.56=31.36; +5.28=36.64; +8.91=45.55; +16.1=61.65; +4.2=65.85;
  +7.35=73.20; +9.01=82.21; +4.77=86.98; +1.59=88.57; +5.3=93.87 ✓. 34.87+93.87=128.74 ✓.
- Garage rect [0.2,0.2,7.65,9.3] = 7.45x9.10 = 67.795 -> 67.8 ✓.
- Stair rect [0.2,9.4,1.4,14.2] = 1.2x4.8 = 5.76 ✓.
- Door schedule: 17 doors. Kinds: entry x1 (E wall), slide x3 (WIC, CLOSET4, CLOSET3), rest int/ext.
- Window schedule: 9 entries.
- Stair: 15 risers x200 = 3000; 14 treads; rect [0.2,9.4,1.2,12.9].

## Viewer schedule JSONs (web_viewer/public/data)
- hero_a_schedule.json: interior_net_area_m2 100.4; rooms list 11, areas match blueprint JSON
  (verify one-by-one pending); dims strings match w/d.
- hero_b_schedule.json: interior_net_area_m2 128.7; rooms list 21 incl garage/corridor/yard.
  Stair dims "1.20 x 4.80" area 5.76 ✓; Great 4.10x4.80 = 19.68 ✓; bath GF 2.05x1.60 = 3.28 ✓;
  Entry Hall 2.05x1.40 = 2.87 ✓; Laundry 2.05x1.60 ✓; west arm 1.10x1.00 = 1.1 ✓; Hall 6.35x1.50=9.525
  -> 9.53 ✓ (round); Master 3.85x4.20=16.17 ✓; WIC 2.40x1.90=4.56 ✓; MBath 2.40x2.20=5.28 ✓;
  stem 1.10x8.10=8.91 ✓; Bed3 3.50x4.60=16.10 ✓; Closet3 3.50x1.20=4.2 ✓; Office 3.50x2.10=7.35 ✓;
  Bed2 2.65x3.40=9.01 ✓; Storage 2.65x1.80=4.77 ✓; Closet4 2.65x0.60=1.59 ✓; FamBath 2.65x2.00=5.30 ✓;
  Corridor 1.35x14.40=19.44 ✓; Yard 9.20x4.00=36.8 ✓. Garage 7.45x9.10=67.795->67.8 ✓.
  Sum room areas (net only): GF 34.87 + UF 93.87 = 128.74 -> reported 128.7 ✓ consistent w/ blueprint.

## Open questions / TODO
- Parse 4 SVGs: chains vs schedule legend rows; door kind symbols; room rect labels; overlaps.
- Check GLB names case on disk (shell dir).
- Run wv_walktest vs :8123 (start serve.js if refused).
- Read site_a_build.py / site_b_build.py printed metrics; compare to brief §5 (22.1/48, 37.7/27.4,
  36 units, footprint 4219.4, 936/1676 objects).
- Generators hu_a_blueprint/elevations, hu_b_blueprint/elevations vs schedule JSONs.
- Brief §1 Site A target 23.5% (2,820 m²) vs §5 22.1%: check 5 blocks x 5 bays x 12.60x9.00 =
  5*5*113.4 = 2835 + parking deck? coverage denominator 12000. Verify against site_a_build metrics.

## hero_b_elevations.svg FULL READ (795 lines, 13 panels, scale 44 px/m)
- Opening schedule: 18 DOOR rows D1-D18 (y 116..388 step 16) + 9 window rows W1-W9 (y 404..532).
  LOCKED/JSON door count = 17 -> elevations shows 18. D1 = N "sec" 0.85-6.60 w5.75 sill0 head2.30
  (sectional garage door). CHECK: does plan legend / JSON count 17 excl. D1, or is 18th door extra?
- Door rows (id|run|kind|opening|w|sill|head):
  D1 N sec 0.85-6.60 5.75 0.00 2.30 | D2 E entry 11.40-12.30 0.90 0 2.10 | D3 Y930 int 4.50-5.40 0.90 0 2.10
  D4 X570 int 9.50-10.30 0.80 0 2.10 | D5 X570 11.30-12.10 | D6 X570 12.90-13.70 | D7 S ext 5.90-6.80 0.90 0 2.10
  D8 Y990 5.40-6.20 0.80 3.00 5.10 | D9 X260 slide 10.30-11.10 3/5.1 | D10 Y1190 1.60-2.40 3/5.1
  D11 X260 12.70-13.50 | D12 X490 5.90-6.70 | D13 X490 3.00-3.80 | D14 Y480 slide 5.60-6.40
  D15 X490 0.60-1.40 | D16 X370 3.60-4.40 | D17 Y480 slide 1.80-2.60 | D18 Y830 1.80-2.60 (UF all 3.00/5.10)
- Window rows: W1 E 9.50-10.10 0.60 s1.50 h2.10 | W2 S 0.30-0.90 0.60 s0.90 h2.40 | W3 S 2.00-3.80 1.80 s0.00 h2.40
  (kind col line 154: "slider" or "fixed"? CONFIRM via parser) | W4 E 10.90-12.50 1.60 s3.90 h5.40 |
  W5 S 4.40-6.40 2.00 s3.90 h5.40 | W6 S 1.60-2.80 1.20 s4.60 h5.40 | W7 E 5.40-7.00 1.60 s3.90 h5.40 |
  W8 N 1.20-2.80 1.60 s3.90 h5.40 | W9 N 5.20-6.80 1.60 s4.60 h5.40.
- Panel x-chains ALL sum correct (hand-checked vs drawn ticks):
  N1 GF 0.85|5.75|1.25=7.85 | S1 GF 0.30|0.60|1.10|1.80|2.10|0.90|1.05=7.85 | E1 GF 9.50|0.60|1.30|0.90|2.10=14.40
  Y930 4.30|0.90|2.25=7.45 (origin 0.2; D3 4.50 OK) | X550 0.10|0.80|1.00|0.80|0.80|0.80|0.50=4.80 (origin 9.4;
  D4/D5/D6 = 9.50/11.30/12.90 OK) | N2 1.20|1.60|2.40|1.60|1.05=7.85 | S2 1.60|1.20|1.60|2.00|1.45=7.85
  E2 5.40|1.60|3.90|1.60|1.90=14.40 | Y990 4.10|0.80|1.45=6.35 (origin 1.30; D8 5.40 OK)
  Y480W 1.60|0.80|1.10=3.50 (origin 0.2; D17 1.80 OK; 2 offset leaves) | Y480E 0.70|0.80|1.25=2.75 (origin 4.90;
  D14 5.60 OK; 2 leaves) | Y830W 1.60|0.80|1.20=3.60 (origin 0.2; D18 1.80 OK; int, no leaves)
  X260 0.30|0.80|1.60|0.80|0.70=4.20 (origin 10.0; D9 10.30+leaves, D11 12.70 OK) | X370 3.40|0.80|3.90=8.10
  (origin 0.2; D16 3.60 OK) | X490 0.40|0.80|1.60|0.80|2.10|0.80|1.60=8.10 (origin 0.2; D15 0.60, D13 3.00,
  D12 5.90 all OK) | Y1190 0.30|0.80|1.30=2.40 (origin 1.30; D10 1.60 OK).
- Panel z-chains: N1 2.30|0.40=2.70 | S1 0.90|1.20|0.30|0.30=2.70 | E1 1.50|0.60|0.60=2.70 | N2/S2
  0.90|0.70|0.80|0.30=2.70 | E2 0.90|1.50|0.30=2.70 | all int panels 2.10|0.60=2.70. All OK.
- CANDIDATE F1: elevations door rows D4/D5/D6 run key "X570" but panel title "X550" (same partition, 3 doors).
  GF geometry guess: great room x1.4..5.5 (4.10), wall 5.50..5.60, service x5.60..7.65 (2.05 wide rooms OK).
  => X550 likely right, X570 wrong (or plan uses different key). RESOLVE via plan wall rect + plan legend key.
- CANDIDATE F2: X260 panel geometry: wall span y10.0..14.2 (4.20), doors D9 (slide, WIC) 10.30-11.10 + D11 12.70-13.50,
  "view from wic (-X)". Y1190 wall span x1.30..3.70 (2.40), D10 1.60-2.40, "view from wic (+Y)".
  If WIC/MBath x0.2..2.6 (2.40 wide) west of X260 wall -> all tags fit (WIC w of wall => view -X OK;
  WIC s of Y1190 => view +Y OK; Y1190 wall extends 2.6..3.7 past rooms into stem/hall zone).
  Alternative (wall at x=1.30, rooms 1.3..3.7) also fits tags. Plan wall rects will settle which key is real.
- Y480 wall split: W seg x0.2..3.7 (3.50), E seg x4.90..7.65 (2.75), gap x3.7..4.9 (1.20) at y=4.80 — stem zone?
  X370/X490 walls span y0.2..8.3 (8.10) each; stem 1.10 wide between? (inner clear 3.80..4.80 = 1.00 if walls
  0.1 thick outward; stem JSON 1.10 — check plan rects; possible minor discrepancy, NOT yet a finding).
- Duplicate tick lines exist in elev chains (same coords drawn twice, e.g. lines 218/219) — harmless, dedupe in parser.
- UF elev panels: FFL rel heights all 2.10 head (5.10-3.00) + 0.60 parapet-ish top = 2.70 panel height OK.

## PARSER v2 RESULTS (r6_parse_out2.txt) — key facts
- Scales/offsets CONFIRMED: B plan scale 44; GF region ox=96.0, UF region ox=590.8, both oy=90.0.
  A plan scale 110, ox=155.0, oy=306.5 (ext chains 1386px/12.60, 990px/9.00 exact).
- A legend sums ALL OK: N 12.6 (19 segs), S 12.6 (11), W 9.0 (7), E 9.0 (9), BAND 12.6 (13).
  A ext total-chains: 12.60 @ span 1386px OK; 9.00 @ 990px OK. A interior chains: parser found 0
  (tick/segment style differs — need targeted re-extract; legend rows exist at L337-341).
- B legend 14 rows; sums all OK (N/S 7.85, W/E 14.4, Y9.95 6.35, X4.95 8.1, X370 8.1, Y4.85 2.75,
  Y4.15 2.65, Y4.85 3.5, X260 4.2, Y11.95 2.4, Y830W 3.6, Y830E 2.75). DUPLICATE key Y4.85 x2 (L712/L714).
- B drawn chains matched to legend: Y9.95 (h@513.8 4.1|0.8|1.45 OK), Y11.95 (h@601.8 0.3|0.8|1.3 OK),
  X260 (v@769.8 0.3|0.8|1.6|0.8|0.7 OK), Y4.85W (h@289.4 labels 1.6|0.8|1.1 OK), Y4.85E (h@317.4 labels
  0.7|2.1??|0.8|1.25 - contaminated by crossing ticks; need clean recheck), Y4.15 (h@258.6 label 2.65 OK),
  Y830W (h@443.4 1.6|0.8|1.2 OK), Y830E (h@443.4 span 806.4..927.4 = 2.75 single OK), X370 (v@741.8
  contaminated), X4.95 (v@822.6 contaminated). GF: Y930 (h@487.4 4.3|0.9|2.25 OK), X550 (v@300.2
  0.1|0.8|0.7|0.3|0.8|0.4|0.4|0.8|0.5 sum 4.80 OK; doors align 9.5/11.3/12.9; extra ticks = room
  partitions at Y11.0/Y12.5 - fine).
- B UF wall rects (X=(svgx-590.8)/44, Y=(svgy-90)/44): L330 Y9.90..10.00 X1.30..7.65 (Y990);
  L331 X3.70..3.80 Y10.0..14.2 (!!! carries "X260" run: chain v@769.8 at X4.07 = face+0.37 offset);
  L332 Y11.90..12.00 X1.30..3.70 (Y1190); L333 X1.20..1.30 Y9.90..14.20 (NO legend row, NO chain);
  L334 Y8.30..8.40 X0.2..3.8 (Y830W); L335 Y8.30..8.40 X4.90..7.65 (Y830E); L336 Y4.80..4.90 X0.2..3.7
  (Y480W); L337 Y6.10..6.20 X0.2..3.7 (closet3/office partition, NO legend row); L338 Y4.80..4.90
  X4.90..7.65 (Y480E); L339 Y4.10..4.20 X5.00..7.65 (Y4.15); L340 X3.70..3.80 Y0.2..8.3 (X370);
  L341 X4.90..5.00 Y0.2..8.3 (X4.95); L342 Y2.20..2.30 X4.90..7.65 (fam bath/storage partition,
  NO legend row, NO chain).
- GF room band decode: bed3 Y0.2..4.8 / Y480W wall / closet3 Y4.9..6.1 / Y6.10 wall / office Y6.2..8.3
  (3.50 wide X0.2..3.7; sums 8.10 OK). East column X5.0..7.65: fam bath Y0.2..2.2 / L342 wall /
  storage Y2.3..4.1 / Y4.15 wall / closet4 Y4.2..4.8 / Y480E wall / bed2 Y4.9..8.3 (sums OK).
- KEY CONVENTION: legend decimal keys = wall CENTERLINE (Y9.95/Y4.85/Y11.95/Y4.15 all = face+0.05 ✓);
  elev mm keys = wall FACE (Y990=9.90 ✓, Y480=4.80 ✓, Y1190=11.90 ✓, X490=4.90 ✓); X370/X260/Y830W/Y830E
  legend keys = face (not centerline) -> MIXED convention between legend rows.
- FINDING X260: run key "X260" (legend L715, elev panel, JSON wall field, chain v@769.8) vs drawn wall
  L331 at X3.70..3.80. No wall at x=2.60 anywhere. D9 (WIC slide 10.30-11.10) + D11 (MBATH2 12.70-13.50)
  on it. Elev panel span Y10.0..14.2 matches L331 Y-span ✓; only the KEY number is off (2.60 vs 3.70).
- FINDING missing legend rows: walls L333 (X1.20..1.30, Y9.90..14.20), L337 (Y6.10..6.20, X0.2..3.7),
  L342 (Y2.20..2.30, X4.90..7.65) drawn but absent from segment legend (header says "along each run").
- JSON B door_schedule = 17 doors: E entry 11.4-12.3; Y930 4.5-5.4; X570 9.5-10.3/11.3-12.1/12.9-13.7;
  S ext 5.9-6.8; Y990 5.4-6.2; X260 10.3-11.1 slide + 12.7-13.5; Y1190 1.6-2.4; X490 5.9-6.7/3.0-3.8/
  0.6-1.4; Y480 5.6-6.4 slide + 1.8-2.6 slide; X370 3.6-4.4; Y830 1.8-2.6. NO D1/sec garage door in JSON!
  Elevations list 18 (D1..D18): D1 = N sec 0.85-6.60 w5.75 head 2.30. Plan B_bp labels D1..D18 (27 ids
  incl W1-W9) -> plan ALSO shows 18 doors. So JSON door_schedule (17) omits the sectional garage door
  that plan+elevations both draw/label. Count discrepancy JSON vs sheets: 17 vs 18.
- JSON X570 wall field for D4/D5/D6 matches elev schedule rows (X570) but elev PANEL title = X550 and
  GF service wall geometry: great room X1.4..5.5 (4.10), wall 5.50..5.60, service X5.60..7.65 (2.05 wide).
  => wall face x=5.50; "X570" (JSON+elev rows) vs "X550" (elev panel title). CHECK GF wall rect in
  left region (ox=96): expect rect X5.50..5.60 -> svg x 338.0..342.4 = L12 x=338.0 y=503.6 w=4.4 h=211.2
  -> X=(338-96)/44 = 5.50..5.60 ✓ Y=(503.6-90)/44 = 9.40..14.20 ✓. WALL AT 5.50 CONFIRMED.
  => X550 (panel title) = face = correct; X570 (JSON + 3 elev rows) = WRONG (off +0.20).
- B_bp overlap: '0.10'(L231,x477,y501) X '0.10'(L235,x477,y506) ov 15.6x3.7 — two wall-thickness callouts
  5px apart (real collision, not halo: both fill #333? verify). A_bp overlap: N legend row (x100,y1706)
  X S legend row (x570,y1706) ov 168.4x10 — N row text (19 segs, ~570px wide at fs8*0.6) runs into S row.
  REAL overflow collision. A_el/B_el: 0 overlaps.
- A_bp opening legend (L343-354 area): D1 door 1.00 hinge W opens S; D2 cased 1.71; D3 cased 1.50;
  D4 0.90 hinge E opens S; D5 0.90 hinge S opens E; D6 0.90 hinge S opens E; D7 0.90 hinge W opens N;
  D8 0.80 hinge E opens N; D9 0.80 hinge S opens W; D10 0.80 hinge E opens S; D11 0.90 hinge S opens E;
  W1 2.00 s0.90 h2.40; W2 1.80 s0.90; W3 1.20 s0.90; W4 1.40 s0.90; W5 0.90 s1.50; W6 1.20 s1.50;
  W7 1.40 s0.90; W8 1.00 s0.90; S1 slider 2.80 2 tracks; S2 slider 2.40 2 tracks.
- A_el/B_el opening id labels: all present (A: D1-D11,W1-W8,S1,S2 = 21; B: D1-D18,W1-W9 = 27) in BOTH
  schedule table and panel/plan locations. B_el: each id has schedule-row (#333) + panel tag (#c62828) ✓.
- B_el W3 kind = "slider" (row y=436) but S1 panel draws W3 as plain rect, no 2-leaf slider symbol
  (doors D9/D14/D17 slides DO get 2 offset leaves). Inconsistent slider symbol for window W3. MINOR.
  CONFIRMED in generator: hu_b_elevations.py L193 `if isdoor and o["kind"] == "slide"` — slide branch
  gates on isdoor, windows never get 2-leaf symbol.

## FINAL VERIFICATION ROUND (generator cross-checks) — incl. RETRACTIONS
- A plan is Y-UP: generator Y(y)=306.5+(8.6-y)*110. Verified against 4 independent observations:
  ext N wall (JSON y 8.6..8.8 -> svg 284.5..306.5 top), ext S (y -0.2..0 -> 1252.5..1274.5 bottom),
  BAND wall (JSON 4.2..4.3 -> svg 779.5..790.5 = rect L47 EXACT), terrace (txt y=-2.1 -> svg 1483.5 = L6),
  and ALL room labels (L/D cy-0.32=1.78 -> 1056.7 = L21; Kitchen 6.13 -> 578.2 = L27).
  => RETRACT "room label band swap" (labels are in correct rooms; north-up holds: EXT_NORTH at top).
  => RETRACT "BAND legend y-range mismatch" (legend 4.20-4.30 = JSON = drawn wall under y-up mapping).
- hu_a_elevations.py hardcodes openings inline; widths/sills/heads all match plan legend L343-360
  (D1 4.60-5.60=1.00, D2 4.245-5.955=1.71, D3 0.40-1.90=1.50, D4 0.90, D5/D6/D7/D11 0.90,
  D8/D9/D10 0.80, W3 0.90-2.40, door heads 2.10). A JSON has NO openings key (top keys: rooms,
  nets, rounding only) -> generator-vs-JSON vacuous for A openings; A consistent.
- hu_a_blueprint.py L244-247: BAND tick loop `for a,b in zip(BAND,BAND[1:])` draws tick at X(a) only
  -> tick at BAND[-1] (12.4 -> svg 1519) NEVER drawn. Generator bug confirmed (A-3).
- hu_a_blueprint.py L277: legend column pitch hardcoded `ML + (i%2)*470`; N row ~638px wide ->
  overflows into S row at +470. Generator bug confirmed (A-4).
- hu_b_blueprint.py L32: key map {"X570": ("X", 5.50, 0.10), "X260": ("X", 3.70, 0.10), "X490": ("X", 4.90, 0.10)}
  -> keys X260/X570 are misnomers; geometry correct (3.70 / 5.50). L57: UF wall spec ("2","X",3.75,
  10.00..14.20, stops [10.00,10.30,11.10,12.70,13.50,14.20], key "X260") = D9/D11 wall at 3.70..3.80.
- hu_b_elevations.py: L16-17 garage sec door INSERTED ("locked D21, not in p1 DOORS") -> sheets 18 vs
  JSON 17 (B-2 MAJOR). L30 panel title "X550"; L54 map {"X570": "X550"} routes JSON-wall-field doors to
  the X550 panel -> rows print X570, panel titled X550 (two keys, one wall, one sheet). L133 fx X260=3.75.
- hu_b_blueprint.py L54/L56: Y480W (0.20..3.70) and Y480E (4.90..7.65) BOTH at centerline 4.85 ->
  duplicate legend key Y4.85 (B-3). Segments: W 1.60|0.80|1.10=3.50 (D17 slide 1.8-2.6 at stop ✓),
  E 0.70|0.80|1.25=2.75 (D14 slide 5.6-6.4 at stop ✓).
- B GF east chain stops L41 ("1","E"): [..., 9.30, 9.40, 9.50, ...] -> adjacent 0.10 segments
  (Y930 wall 9.30..9.40 + 9.40..9.50 element); midpoint labels 4.4px apart < fs6.5 -> collision (B-5).

## FINAL FINDINGS (R6 audit deliverable)
- MAJOR B-2: door count sheets=18 (D1-D18; B_bp 27 ids, B_el 27 ids) vs hero_b_room_schedule.json
  door_schedule=17; sectional garage door D1 (N, 0.85-6.60, w5.75, head 2.30) absent from JSON.
- MINOR B-1: keys X260/X570 misnomers (walls at 3.70/5.50); X570-vs-X550 split within elev sheet.
- MINOR B-3: duplicate legend key Y4.85 (two runs, one centerline; elevs disambiguate W/E).
- MINOR B-4: legend completeness — GF runs Y930/X550 + walls L333/L337/L342 drawn, no legend rows.
- MINOR B-5: '0.10' labels L231/L235 overlap 15.6x3.7 (GF east chain adjacent 0.10 segments).
- MINOR B-6: W3 kind=slider drawn as plain rect (isdoor gate in slide branch).
- MINOR A-3: BAND chain missing end tick at x=1519 (zip(BAND,BAND[1:]) loop).
- MINOR A-4: legend N row overflows 168.4x10 into S row (470px pitch < 638px text).
- CLEAN: chain arithmetic all sheets; A room-label fit (y-up verified); A door/window symbols;
  viewer contract (GLB names, nets 100.4/128.7, wv_walktest 8/8 PASS vs :8123);
  site metrics = brief §5 exact (936/22.1/48.0; 4219.4/37.7/27.4/36) + arithmetic verified;
  §1 23.5% = superseded placeholder (brief L28/L106), arithmetically correct for old 2820 m².