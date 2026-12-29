# hero_a_redo_notes.md — FULL REDO hero A interior (R16 ruling)

Task: R16 (angry, autonomous mandate): plan A has no real circulation. Redo interior so NO room is
entered through another bedroom; every private room opens off a proper corridor. Envelope LOCKED:
ext 12.60x9.00, int 12.20x8.60, terrace 12.20x3.20 S (-Y) ~39 m2. Site A instancing, coverage/green
metrics, brief §2/§5 A figures survive untouched. Program ~10 rooms: Living/Dining, Kitchen,
Master, Master Bath (en-suite OK), WIC, Bed 2, Bed 3/Study, Bath 2, Laundry, corridor/hall.

Circulation rules (binding):
- corridor spine >= 1.10 m clear width
- entry door on north face opens into corridor (or foyer adjoining it)
- EVERY bedroom/bath/laundry door opens directly off the corridor
- living/dining open to corridor via cased opening >= 1.5 m
- master bath accessed from master only (en-suite, conventional)
- no enfilade through bedrooms
- every room must reach an exterior wall or the terrace

Conventions: rects = usable clear space; partitions 0.10 + ext 0.20 OUTSIDE rects (D20); dims 2dp;
areas 0.1 m2 half-up (spec §7); drafting language per goal_parity_notes (dim chains end ticks,
halo stroke-only-under-fill, red leaf+swing doors, 2-leaf sliders, glass-line windows, ring tags,
D#/W# tags, segment schedules, N arrow above arrowhead, landing inset N margin w/ stubs above
overall rule, 3-col openings legend, 3-col per-run elev grid). Read-only images via `read` only.

Pipeline: blender headless only (C:\Program Files\Blender Foundation\Blender 5.3\blender.exe);
A chain in blender/work: hu_a_p1_core.py (reset+data), hu_a_build.py, hu_a_p3_fitout.py, hu_a_p4.py;
run parts in order ONE session; never re-run part without resetting part. Blueprints:
hu_a_blueprint.py + hu_a_elevations.py read hero_a_room_schedule.json (SSOT) + hu_a_geo.json
(regen via hu_a_geo_dump.py — stale-dump class known). Gates from Temp\opencode: bp_audit_a.py
(AUDIT_A PASS), bp_text_overlap.py (silent), live dup-line census (NOT qa/scripts/r12_dupall.py).
GLB: purge wrapper (in-memory delete colls 00..04 in master_opt_A_apartments.blend, no save) +
export_viewport_glb.py -- A. Walktest qa/scripts/wv_walktest.mjs (:8123; never 8080/8081).
Renders: find p-part/cam list writing renders/preview/hu_a_*.png; READ new renders with `read`.

## Pipeline facts (read 1x, extracted)
- hu_a_build.py (72388 B) = concatenation p1_core + p2_openings_a + p2_openings_b + p3_fitout +
  p3b_decor + p4 (verified segment boundaries: 1-376 / 377-527 / 529-649 / 651-836 / 838-940 / 942-1453).
  p1_core resets scene (read_factory_settings use_empty). Running build once = full chain, one session.
- p4: saves hu_a.blend PRE-cut (C1), writes hero_a_room_schedule.json (C1b), legacy hero_a_plan.svg
  (_svg_plan, hardcoded "NET 100.4" + "Living-Dining 6.9 x 4.2" strings -> make data-driven),
  dollhouse/plan cut tool (C3a, CUTQA zmax 1.30), anno layer, per-shot rig, GRID QA, renders 5 shots
  hu_a_{plan,south_elevation,north_elevation,interior_living,dollhouse}.png via HUA_RENDER_SHOTS env
  (default all). Cams: CAM_PLAN ortho (rig sets 24.5, y 2.75), CAM_S/N (y -40/45, z 1.6, lens 85),
  CAM_INT (6.40,3.60,1.50)->(1.20,0.80,1.10) lens 24 (OLD living coords - must move), CAM_DOLL
  (-17.94,-21.44,26)->(6.1,2.6,0). _KNOBS per shot. GPU 1920x1080@64 / CPU 1280x720@32.
- hu_a_geo_dump.py: opens hu_a.blend, dumps HUA_* mesh bboxes -> hu_a_geo.json (run AFTER build).
- hu_a_blueprint.py: reads geo+schedule; HARD-PCODED per plan: DOOR table (name,ax,hinge,opens),
  band maps (D1 (8.6,8.8); D2/D3/D4/D7/D10 (4.2,4.3); D8 (6.05,6.15); D5/D6/D9/D11 y-bands),
  WINSIDE {1:W,2:W,3:N,4:N,5:N,6:E,7:E,8:S}, cuts_side side-map {D1,W3,W4,W5:N; S1,S2,W8:S; W1,2:W; W6,7:E},
  BAND chain at y 4.2 (old full-width), landing inset rect (3.8,9.80,6.4,11.11)+stubs, terrace/landing
  context, legend rows. S=110 px/m, sheet SW/SH from window X0W=-0.5,Y0W=10.75.
- hu_a_elevations.py: WALLS table hardcoded per plan (EXT N/S/W/E + BAND_S + 9 narrow runs),
  schedule 3-col pitch 412, per-run 3-col grid inset 70 slot 343.33, ROWG 226, fragment absorb <0.10,
  mir N/W panels, @@H@@ height. S=60.
- bp_audit_a.py (Temp\opencode): locks NET 100.35/net_reported 100.4, wall count 14, D1..D11 >=2 objs,
  W1..W8 >=3 objs, win_z count 8, S1 2.00-4.80 / S2 7.64-10.04, jamb/head tie, terrace 12.80x3.20 +
  39.0. Constants must be updated to new plan (established practice: audit edited when design locked
  changes, e.g. R1 jamb semantics). ADD circulation/door-graph check here (independent recompute).
- bp_text_overlap.py: text-overlap gate (run, expect silent).
- export_viewport_glb.py -- A: appends 05_Hero collection from hu_a.blend under HERO_A empty at
  (79,24,0), 7 PRESET anchors + FPSpawn (relative target offsets), selects collections 00-05 + hero
  + presets, exports web_viewer/public/models/opt_A.glb. PURGE WRAPPER needed first (master carries
  site content in 00-04; R13 note): delete those objects in-memory, do NOT save master, same session.
- wv_walktest.mjs: 8 checks (A GLB anchors, B GLB anchors, FP KB walk >1 m, B presets pos+target,
  touch stick visible/walks, touch look yaw, console clean). Needs :8123 (serve.js) + puppeteer-core
  in Temp\opencode\wv_test. Chrome path C:\Users\kenic\AppData\Local\Google\Chrome\Application.
- Brief: line 10 "40 homes x 100 m2 net" (program-level); §5 L106-108 Hero A LOCKED 12.60x9.00,
  coverage <=35%, green 48%, 4 x 12.60 bays. New net reports 100.0 -> still "100 m2 net" consistent;
  envelope/terrace/site metrics untouched. NO brief edit needed.
- R9 F1 precedent: public/data/hero_a_plan.svg must be a copy of hero_a_blueprint.svg (hash equal).
  blueprints/opt_A/hero_a_plan.svg is the p4-legacy simple sheet (stale-artifact class, keep alive
  but data-driven).

## DESIGN LOCK (R16 redo) — central-spine corridor plan
Envelope LOCKED unchanged: int 12.20 x 8.60, T 0.10, TW 0.20, CH 2.70, terrace 12.20x3.20 S.
Bands: south band y 0..4.20 (D 4.20) | BAND_S part y 4.20..4.30 (x 0..8.40 ONLY) |
CORRIDOR y 4.30..5.50 (clear 1.20 >= 1.10) x 0..8.40 | BAND_N part y 5.50..5.60 (x 0..12.20 full) |
north band y 5.60..8.60 (depth 3.00). Master-suite zone x 8.50..12.20 (3.70) FULL depth y 0..8.60,
separated by MST_W part x 8.40..8.50 (y 0..8.60).
Rooms (11; usable rects x0,y0,w,d):
  Living / Dining   0.00,0.00, 4.40,4.20 = 18.48  (S slider S1 + W window; D3 cased 2.40 to corridor)
  Kitchen           4.50,0.00, 2.30,4.20 =  9.66  (S window W6; D4 cased 1.20 to corridor)
  Laundry           6.90,0.00, 1.50,4.20 =  6.30  (S window W7; D5 door 0.80 to corridor)
  Foyer             0.00,5.60, 1.40,3.00 =  4.20  (N entry D1 0.90; D2 cased 1.31 to corridor)
  Bedroom 2         1.50,5.60, 2.70,3.00 =  8.10  (N window W1; D6 door 0.80 to corridor)
  Bedroom 3 / Study 4.30,5.60, 2.50,3.00 =  7.50  (N window W2; D7 door 0.80 to corridor)
  Bath 2            6.90,5.60, 1.50,3.00 =  4.50  (N window W3 sill 1.50; D8 door 0.70 to corridor)
  Corridor          0.00,4.30, 8.40,1.20 = 10.08  (W window W9; touches west ext wall)
  Master Bedroom    8.50,0.00, 3.70,5.50 = 20.35  (S slider S2 + E window W10; D9 door 0.90 to corridor)
  WIC               8.50,5.60, 1.70,3.00 =  5.10  (N window W4; D10 door 0.80 from MASTER only)
  Master Bath      10.30,5.60, 1.90,3.00 =  5.70  (N window W5 + E window W11 sill 1.50; D11 door 0.70 from MASTER only)
NET = 99.97 -> reported 100.0 (within 100.0 +/-0.5). GROSS = 104.92+39.04 = 143.96 -> 144.0. Terrace 39.04 -> 39.0.
Partitions (9): BAND_S x0..8.40 y4.20..4.30 | BAND_N x0..12.20 y5.50..5.60 | LIV_KIT x4.40..4.50 y0..4.20 |
KIT_LND x6.80..6.90 y0..4.20 | FOY_B2 x1.40..1.50 y5.60..8.60 | B2_B3 x4.20..4.30 y5.60..8.60 |
B3_BA2 x6.80..6.90 y5.60..8.60 | MST_W x8.40..8.50 y0..8.60 | WIC_MB x10.20..10.30 y5.60..8.60. Wall count 13.
Doors (D1..D11; head 2.10): D1 entry N wall x0.25..1.15 hinge W opens S (foyer); D2 cased foyer->corridor
x0.045..1.355 (BAND_N); D3 cased living->corridor x1.00..3.40 (BAND_S) [>=1.50 rule]; D4 cased
kitchen->corridor x5.05..6.25 (BAND_S); D5 laundry->corridor x7.25..8.05 hinge E opens S (BAND_S);
D6 bed2->corridor x2.45..3.25 hinge W opens N (BAND_N); D7 bed3->corridor x5.15..5.95 hinge E opens N
(BAND_N); D8 bath2->corridor x7.30..8.00 hinge E opens N (BAND_N); D9 master->corridor y4.50..5.40
hinge S opens E (MST_W); D10 WIC->master x8.95..9.75 hinge W opens N (BAND_N strip); D11 mbath->master
x10.90..11.60 hinge E opens N (BAND_N strip). Cased: D2 1.31, D3 2.40, D4 1.20. Doors: 8.
Windows: W1 bed2 N x2.15..3.55 (1.40, 0.90/2.40) | W2 bed3 N x4.95..6.15 (1.20) | W3 bath2 N
x7.20..8.10 (0.90, 1.50/2.40) | W4 WIC N x8.85..9.95 (1.10) | W5 mbath N x10.55..11.75 (1.20, 1.50/2.40) |
W6 kit S x5.05..6.25 (1.20) | W7 lndry S x7.05..7.95 (0.90) | W8 liv W y1.20..2.80 (1.60) |
W9 corr W y4.50..5.30 (0.80) | W10 mstr E y1.20..2.60 (1.40) | W11 mbath E y6.60..7.80 (1.20, 1.50/2.40).
Sliders: S1 x1.00..3.40 (2.40, living) | S2 x9.20..11.60 (2.40, master). Head 2.40.
Entry landing: x -0.30..1.70 y 8.80..10.30 pavers; step x -0.10..1.50 y 10.30..10.75.
Blueprint landing inset rect (-0.30, 9.80, 1.70, 11.11), stubs x -0.30/1.70 y 9.80->9.40, label (0.70,10.05).
Circulation graph: EXT -D1-> Foyer -D2-> Corridor -{D3,D4}-> Living, Kitchen; Corridor -D5-> Laundry;
Corridor -D6-> Bed2; Corridor -D7-> Bed3; Corridor -D8-> Bath2; Corridor -D9-> Master;
Master -D10-> WIC; Master -D11-> Master Bath. Every private room door opens on corridor; master bath +
WIC en-suite off master only; no enfilade; every room touches ext wall/terrace (corridor via west W9).
Fitout/decor placement constraints (door swings): D1 arc x0.25..1.15 y7.70..8.60 (foyer); D5 arc
x7.25..8.05 y3.50..4.30 (laundry); D6 arc x2.45..3.25 y5.60..6.40 (bed2); D7 arc x5.15..5.95 y5.60..6.40
(bed3); D8 arc x7.30..8.00 y5.60..6.30 (bath2); D9 arc x8.45..9.35 y4.50..5.40 (master); D10 arc
x8.95..9.75 y5.60..6.40 (WIC); D11 arc x10.90..11.60 y5.60..6.30 (mbath). Corridor keeps FULL 1.20
clear (no furniture). Master: bed head WEST wall x8.52..8.62 y1.40..3.20 (1.80 wide), bed x8.62..10.62,
NS y0.95..1.35/3.25..3.65, dresser SE x11.70..12.18 y0.10..0.70 (clear S2 x<=11.60, D9 arc, D10/11
approach y>=4.70). Bed2: bed head west x1.55..3.55 y6.50..8.10 (clear D6 arc y<=6.40), wardrobe east
x3.60..4.20 y5.70..7.30. Bed3: bed head north under W2 x4.90..6.20 y6.60..8.55 head z<=0.88 (W2 sill
0.90), desk west x4.35..4.95 y6.00..7.60 (clear D7 arc x>=5.15). Bath2: vanity west x6.92..7.52
y6.60..7.60, wc east x7.80..8.38 y6.40..7.00, shower NE x7.60..8.38 y7.80..8.60 (glass E+S gap 0.50 e).
Mbath: vanity west x10.32..10.92 y6.50..7.50, wc east x11.58..12.18 y6.40..7.00 (tank x11.98..12.18),
shower NE x11.40..12.18 y7.80..8.60 (glass W+S gap 0.60 w; W11 y6.60..7.80 clears glass y>=7.80).
WIC: shelving east x9.60..10.18 y6.60..8.40 + west x8.52..9.10 y6.60..8.40 (clear D10 arc).
Kitchen: south counter x4.50..6.80 y0..0.60 (sink under W6 x5.30..5.90), cooktop x6.20..6.70,
fridge column E x6.20..6.80 y1.00..2.20, D4 approach x5.05..6.25 y>=3.40 clear.
Laundry: W/D south wall y0..0.65 x6.95..8.15, shelf E x7.85..8.38 y0.70..2.50 (clear D5 arc y>=3.50).
Living: sofa E x3.60..4.35 y0.90..2.70, coffee x2.60..3.30 y1.40..2.20, dining table x0.50..1.70
y2.90..3.70 + 4 chairs (clear walk line x1.75..3.40 from D3), TV console S x0.10..0.90 y0.15..0.55,
pendant over table, plant NW.
CAM_INT new: (4.10, 3.70, 1.50) -> (1.00, 0.70, 1.10) lens 24 (living NE corner looking SW; S1+W8 light).
Audit constant updates: NET 99.97, net_reported 100.0, walls 13, W1..W11, win_z 11, S1 1.00-3.40,
S2 9.20-11.60, + circulation graph check. Elevations WALLS: EXT N (D1,W1..W5), EXT S (S1,W6,W7,S2),
EXT W (W8,W9), EXT E (W10,W11), BAND_S x0..8.40 (D3,D4,D5), BAND_N x0..12.20 (D2,D6,D7,D8,D10,D11),
narrow: LIV_KIT/KIT_LND/FOY_B2/B2_B3/B3_BA2/MST_W(D9)/WIC_MB.

## Work log
- [R16-0] Task spawned; goal_parity_notes + full A chain read (build = concat p1/p2a/p2b/p3/p3b/p4;
  p1 resets; p4 saves blend+JSON+renders 5 shots; geo dump separate; blueprint/elev generators
  hardcode per-plan tables; audit locks old constants). Design locked above (central corridor spine
  1.20 clear, master suite full-depth east, all private doors on corridor, en-suite mbath+WIC off
  master only, NET 99.97/100.0). Next: rewrite p1 layout + p2 openings + p3/p3b fitout-decor + p4
  camera/JSON, regen build concat, run chain, geo dump, gates, sheets, GLB, walktest, renders.
- [R16-1] ADDENDUM (binding): (1) usable NET >= 100.0 (was 99.97 @ 1.20 corridor -> retune:
  DS 4.20 | BAND_S 4.20..4.30 | CORRIDOR 4.30..5.60 = 1.30 | BAND_N 5.60..5.70 | NORTH 5.70..8.60
  = 2.90; MS_D derived = Y_BS1+DC = 5.60; strip y 5.70..8.60). New areas: Living 18.48, Kitchen
  9.66, Laundry 6.30, Foyer 4.06, Bed2 7.83, Bed3 7.25, Bath2 4.35, Corridor 10.92, Master 20.72,
  WIC 4.93, MB 5.51 -> NET 100.01 >= 100.0, reported 100.0. Exterior footprint incl walls
  12.60x9.00 = 113.40 m2. (2) cost doc/json A-column recompute on measured basis (see R16-3).
  (3) footprint-vs-plot check: 40 x 113.40 = 4536 m2 vs 1.2 ha = 37.8% > brief 35% cap -> FLAG
  (site agent owns re-layout; we own flag only). Doors D2/D6/D7/D8/D10/D11 now on BAND_N
  y 5.60..5.70 (auto via Y_BN0/Y_BN1); D9 y 4.50..5.40 inside corridor row 4.30..5.60 OK;
  north-band fitout y>=6.40 unchanged/clear (room start 5.70); B2 wardrobe (p3) y 5.70..7.30
  sits on wall face. p3b decor lock: bed2 bed x1.95..3.55 y6.60..8.50 head N under W1 (head
  z<=0.88 < sill 0.90), NS x1.53..1.90 y8.05..8.45, plant (1.80,6.05), NO decor wardrobe (p3
  owns HUA_B2_WARD x3.62..4.20 y5.70..7.30); bed3 bed x4.90..6.50 y6.60..8.50 head N under W2,
  desk x4.35..4.85 y6.00..7.50 + chair x4.40..4.80 y7.60..8.00, plant (6.45,6.05); foyer console
  x0.02..0.47 y6.00..7.30 + mirror + plant (1.05,7.05); master head W x8.52..8.62 y1.40..3.20,
  bed x8.62..10.62, NS x8.55..8.95 y0.95..1.35/3.25..3.65, dresser x11.70..12.18 y0.10..0.70,
  rug x9.00..11.40 y1.40..3.20 (under bed; NS clear), plant (11.90,4.95); living TV console x0.10..0.90 y0.15..0.55,
  sofa x3.60..4.35 y0.90..2.70 back E, coffee x2.60..3.30 y1.40..2.20, rug x2.30..4.35 y0.80..2.80,
  dining x0.50..1.70 y2.90..3.70 + chairs N(0.90..1.30,3.75..4.15)/S(0.90..1.30,2.45..2.85)/
  W(0.05..0.45,3.10..3.50)/E(1.75..2.15,3.10..3.50), pendant (1.10,3.30), plant (0.45,3.90);
  terrace loungers x4.60..5.30/5.60..6.30 y-2.60..-1.50, table x7.00..7.60 y-2.20..-1.60,
  chairs x6.65..6.95/7.75..8.05 y-2.05..-1.75. WIC shelving EAST ONLY (0.60 deep, aisle x8.50..
  9.60 = 1.10; both-side runs would leave 0.50 aisle - deviation from R16-0 note, deliberate).
  p4: CAM_INT (4.10,3.70,1.50)->(1.00,0.70,1.10) lens 24; legacy SVG data-driven; JSON +=
  openings/door-graph/footprint/wall-count. Audit constants: NET 100.01, reported 100.0, walls 13,
  W1..W11, win_z 11, S1 1.00-3.40, S2 9.20-11.60, + circulation graph + NET>=100.0 + footprint
  113.40 checks.
- [R16-2] Chain run GREEN (one session, --python; positional arg = blend file error first try):
  NET=100.01 corridor 1.30 terrace 39.04 gross 143.96; P2A doors 88 obj, P2B 176, P3 276,
  DECOR_A 72, P4 GPU 64 samples, blend pre-cut saved, schedule JSON written (door_graph
  proof rules_passed=true), CUTQA zmax OK, GRID 0, 5/5 renders saved (south/north elev,
  interior_living, plan, dollhouse). Geo dump OK. AUDIT_A PASS (constants retuned: NET 100.01,
  walls 13, W1..W11, win_z 11, S1 1.00-3.40 S2 9.20-11.60 + footprint 113.40 + circulation
  graph + NET>=100 checks added). Sheets: elevations WALLS rewritten to p2a/p2b EXACT spans
  (notes R16-1 spans were stale: D4 5.05-6.25, D5 7.25-8.05, D8 7.30-8.00, D10 8.95-9.75,
  D11 10.90-11.60, W3 7.20-8.10 sill 1.50, W4 8.85-9.95, W5 10.55-11.75 sill 1.50, W6 5.05-6.25,
  W7 7.05-7.95, W9 4.50-5.30, W11 6.60-7.80 sill 1.50; BAND_S/BAND_N/MST_W full-width rows,
  prun exclusion extended; redundant 'head' annotation dropped -> elev gate SILENT 0/171,
  matches opt_B baseline). Blueprint: DOOR list/bands/hinges -> p2a names, windows range 1..12
  (y-axis W8..W11), cuts_side maps, landing inset = entry landing+step rect (-0.30,8.80,1.70,10.75)
  label (0.70,10.42), BAND now built from partition crossings only (dropped hard-coded -0.2/12.4
  exterior ends -> phantom 3.90 label across master removed; BAND = {0,1.00,3.40,5.05,6.25,7.25,
  8.05,8.4,(8.5)}). Gate results: bp_text_overlap blueprint 8 = 7 intentional halo double-draw
  pairs (B baseline 110 incl. real overlaps) + 1 rotated-label artifact (S-chain 0.10/0.15 at
  X 908.5/922.25, real render 13.75px apart clean); elevations 0; LIVE dup census PASS 0/0;
  web_viewer/public/data/hero_a_plan.svg copied, hash equal TRUE.
- [R18-0] RULING (binding): (1) DELETE foyer/entry hall - front door opens DIRECTLY onto
  main corridor. (2) Freed foyer footprint -> enlarge bedrooms AND bathrooms (my choice which
  gain; envelope locked; NET >= 100.0). (3) SHRINK living modestly -> kitchen + laundry gain.
  Constraints unchanged (door graph, corridor >= 1.10, D20, gates/walktest/renders, cost A col).
  GEOMETRY DERIVATION: corridor spine y 4.30..5.60 touches exterior ONLY at west wall
  (x -0.20..0.00); north face is 3.00 m away behind the north band -> north-face entry would
  have to pass through Bedroom 2 (forbidden). => ENTRY MOVES TO WEST FACE at corridor level.
  NEW LOCK (R18): rooms (10, NET 100.30 reported 100.3):
    South band y 0..4.20: Living/Dining 0..4.10 (17.22, -0.30 w), P_KIT 4.10..4.20,
      Kitchen 4.20..6.60 (2.40 w, 10.08), P_LND 6.60..6.70, Laundry 6.70..8.40 (1.70 w, 7.14).
    BAND_S y 4.20..4.30 x 0..8.40: D3 cased 1.00..3.40, D4 cased 5.05..6.25, D5 door 7.25..8.05.
    Corridor y 4.30..5.60 x 0..8.40 (10.92, clear 1.30).
    BAND_N y 5.60..5.70 x 0..12.20: D6 2.45..3.25, D7 5.15..5.95, D8 7.30..8.00,
      D10 8.95..9.75, D11 10.90..11.60.  D2 RETIRED (foyer gone).
    North band y 5.70..8.60: Bed2 0..4.20 (4.20 w, 12.18 = foyer footprint absorbed, +4.35),
      P_B23 4.20..4.30, Bed3 4.30..6.60 (2.30 w, 6.67, -0.58), P_BA2 6.60..6.70,
      Bath2 6.70..8.40 (1.70 w, 4.93, +0.58).  P_F2 (foyer/Bed2) DELETED -> 8 partitions, 12 walls.
    MST_W x 8.40..8.50 y 0..8.60: D9 y 4.50..5.40.  Master suite UNCHANGED:
      Master y 0..5.60 (20.72), WIC 8.50..10.20 (4.93), P_WICMB 10.20..10.30, MB 10.30..12.20 (5.51).
    NET = 17.22+10.08+7.14+12.18+6.67+4.93+10.92+20.72+4.93+5.51 = 100.30 >= 100.0.
  DOORS (10 openings): D1 ENTRY west face ax='y' a 4.40..5.30 (0.90) t -0.20..0.00 hinged,
    opens E into corridor, Exterior->Corridor. D3/D4 cased, D5..D11 hinged (spans unchanged,
    all inside new room spans: D4 5.05..6.25 in Kitchen 4.20..6.60; D5 7.25..8.05 in Laundry
    6.70..8.40; D8 7.30..8.00 in Bath2 6.70..8.40; D7 5.15..5.95 in Bed3 4.30..6.60).
    W9 RETIRED (west wall corridor span y 4.30..5.60 now holds the door; corridor reaches
    exterior wall via D1 + wall returns). Windows 10: W1..W8, W10, W11 (all spans unchanged,
    all inside new room spans). Sliders S1 1.00..3.40 / S2 9.20..11.60 unchanged.
    Landing+step MOVE to west side: landing x -1.70..-0.20 y 4.10..5.60, step x -2.15..-1.70
    y 4.40..5.30 (mirror of old north landing). Threshold plate D1 on west wall band.
  DECOR (p3b) deltas: foyer console/mirror/plant DELETED; living sofa back-E now against
    P_KIT 4.10: sofa x 3.35..4.10 y 0.90..2.70, coffee x 2.35..3.05 y 1.40..2.20,
    rug x 2.05..4.10 y 0.80..2.80; dining/TV/pendant/plant unchanged (all <= 4.10);
    bed2/bed3/master/terrace decor unchanged (coords valid in new spans); bath2 p3 fitout
    shifts with west wall 6.90->6.70. CAM_INT: living east wall moved 4.40->4.10 - recheck
    camera (4.10,3.70) sits ON the wall; move to ~(3.85,3.80,1.50) target (1.00,0.70,1.10).
  SHEETS: blueprint X0W must widen to ~-2.30 for west landing; D1 becomes ax='y' band
    (-0.20,0.00); window loop skips W9; west chain cut map D1 for W9; BAND chain partition
    set changes (P_LND 6.60..6.70). Elevations: EXT W = W8 + D1(door 4.40..5.30); EXT N loses
    D1; BAND_N loses D2; P_LND/P_BA2 runs unchanged (y spans).
  AUDIT: NET 100.30, walls 12, win_z 10 (skip W9), entry Exterior->Corridor DIRECT (no foyer),
    footprint 113.40 unchanged, corridor 1.30, NET>=100 check unchanged.
  WALKTEST: server :8123 flaky today (networkidle0 0.5-28.6s variance; 30s timeout marginal);
    retry loop needed; user's 21 chrome procs = NOT headless = untouchable.
- [R18-1] WORK LOG (execution of the R18 lock above):
  - Chain: concat regenerated (77,445 B); blender --background hu_a_build.py EXIT=0 in ONE session.
    NET=100.30 corridor 1.30 terrace 39.04 GROSS 143.96; 10 rooms as locked; CUTQA 139/139 ok;
    GRID 0; schedule JSON rewritten by p4 (NET 100.3 -> 100.3, rules_passed true, 12 walls,
    footprint 113.40); 5/5 renders saved. hu_a_geo.json was STALE after the chain (p4 does not
    write it) -> reran hu_a_geo_dump.py headless (334 objects). LESSON: geo dump is a separate
    script; always rerun it after a build before auditing.
  - AUDIT: bp_audit_a.py updated (NET 100.30, walls 12, win_z 10 skip W9, door loop skips D2,
    entry Exterior->Corridor direct + no Foyer edge, net_reported 100.3) -> AUDIT_A PASS.
  - Sheets: hu_a_blueprint.py R18 edits (X0W -2.30 west landing margin; landing/step rects west;
    D1 ax='y' hinge S opens E band (-0.2,0.0); D2/W9 dropped from DOOR/window loops and cut maps;
    west chain gains D1 cut, north chain loses D1+P_FOY_B2 cuts; BAND chain UNCHANGED - P_KIT_LND
    y 0..4.20 does not cross y=4.25, so the earlier note's "P_LND set changes" prediction was
    wrong and no edit was needed). hu_a_elevations.py: EXT N loses D1, EXT W = W8+D1, BAND_N
    loses D2. Regenerated: blueprint doors=10 wins=10; elevations panels=11 rows=22.
  - Gates: bp_text_overlap blueprint 7 overlaps = the 7 intentional BAND halo double-draws
    (stroke-halo label drawn twice; same as R16 baseline), elevations 0; LIVE_DUP_CENSUS PASS
    0/0 both sheets. hero_a_plan.svg copied to web_viewer/public/data, hash equal TRUE.
  - RENDER VERDICTS (read tool, 5/5): south elev S1/W6/W7/S2 correct; north elev W1..W5 correct,
    no D1; plan shows 10 rooms, no foyer, west landing, 100.3 title; dollhouse clean; interior
    camera (3.85,3.80,1.50) inside living, S1/W8/TV/dining legible. OBSERVED: dark vertical band
    at the EAST roof-edge in both elevations (grazing-angle roof slab/soffit/end-cap shading at
    image margin; geo dump has NO object at x>12.4 z 1.0-2.8; present in R16 too) - accepted,
    not a defect; no opening obscured.
  - WALKTEST: root cause of the 30s/120s goto failures = networkidle0 never fires on page 2
    (single-threaded static server starved by the 2nd page's GLB fetch). Fix: both gotos
    waitUntil domcontentloaded (timeout 120s) + existing waitForFunction(contentMode==='glb',
    90s) as the app-level gate. Result: WALKTEST ALL PASS 8/8 (A GLB + 7 anchors, B GLB + 7
    anchors, FP walk 2.98 m, presets land, touch stick 3.18 m, touch look -0.324 rad, console
    clean). qa/scripts/wv_walktest.mjs edited (QA harness only).
  - GLB: export_viewport_glb.py -- A on master_opt_A_apartments.blend (appends fresh hu_a.blend
    at runtime; master NOT saved): GLB_EXPORTED opt_a.glb objects=1634 anchors=8 (R16 was 1662;
    delta = foyer decor/partition/W9/D2 removals). Walktest confirms the new GLB loads in the
    viewer with A mode + all 7 anchors.
  - COST A COLUMN RECOMPUTED (B untouched): net 40 x 100.3 = 4,012.0; gross 40 x 113.40 = 4,536
    @ 88.4% measured; built 7,366. BOQ A rows: 02.01/02/03 qty 4536; 02.04 1300; 02.05 820;
    02.06/07 4012; 02.08 524; 06.01 = 7.5% hard; 06.02 = 3/5/5% hard; 07.01 = 8/10/12% hard;
    TOTAL 2,401,139,700 / 3,322,557,900 / 4,634,976,360. Doc tables + prose + §0.1/§0.2/§0.5/
    A-2..A-10/§11 IVA/§12/§13 updated; cost_summary.json A block + comparison updated.
    Independent reconcile: CSV row sums == doc category table == JSON (25.0/38.3/57.2; 1,108.3/
    1,487.0/1,999.7; 163.5/234.8/349.2; 101.8/146.8/220.6; 615/785/1,060; 226.4/361.5/505.8;
    161.1/269.2/442.4; hard 2,013.6/2,691.9/3,686.7; total 2,401.1/3,322.6/4,635.0; USD 5.40/
    7.47/10.42; $1,014/m2 gross; $1,861/m2 net; ₡83.06M/unit). Base gap vs B: A -181.6M (-5%).
  - FOOTPRINT-VS-PLOT FLAG: 40 x 113.40 = 4,536 m2 = 37.8% of 12,000 m2 > 35% cap as at-grade
    plates; feasible only stacked (ground coverage 907-1,134 m2 = 7.6-9.5% at 4-5 storeys).
    Flagged in §0.1 of the cost doc; site agent owns the re-layout.
  - OPEN (not mine): boq_opt_B.csv line-level redo PENDING (flagged in doc); site re-layout
    to 40 units PENDING; parcel survey/geotech PENDING.
