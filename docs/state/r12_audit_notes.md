# R12 ADVERSARIAL DATA-LEVEL AUDIT — notes (single source of truth)

Role: subagent auditor. Do NOT fix; report findings with evidence only.
Pre-declared accepted items: see dispatch brief (verify-and-move-on; do NOT re-report).
History read once: goal_parity_notes.md (L1-392) + r11_audit_notes.md (L1-85). Not re-logged there.

## Scope (dispatch)
1. Four sheets chains per run vs labels vs legend vs overall + R11-fix regressions:
   (a) ha_el 3-col grid: panels inside sheet (H 2044, 60 bottom margin), no panel-panel
       overlaps, x/z chains sum per panel, 9 per-run panels in 3 full rows;
   (b) hb band GF offset (17-6)*4.5 = 49.5 applied, GF block inside band, footer clear;
   (c) hb_el schedule: every wall-run key in PANELS {N1,S1,E1,Y930,X550,N2,S2,E2,Y990,
       Y480W,Y480E,Y830W,X370E,X370,X490,Y1190} + key floor == row z0 floor;
   (d) brief §5 "4 × 12.60 bays" vs site_a_metrics.json;
   (e) halo twins paired, text-text overlap classes respected.
2. D#/W# tags vs hero_b_room_schedule.json (18 doors incl HUB_GARAGE_DOOR, 9 windows,
   crosswalk); room labels vs rect_m; legend keys unique + panel titles.
3. Viewer: opt_A.glb/opt_B.glb case; /data hashes (1E1682B2 / 6F63F9EC re-verify);
   walktest vs serve.js :8123 (running; if dead restart background, leave running;
   NEVER touch 8080/8081).
4. Consistency: site metrics vs brief §2+§5 (A 936/22.1/48.0; B 1679/37.7/27.4/36).

## Facts extracted (from history + mtimes; one read per file)
- mtimes: 4 sheets + /data hero_*_plan.svg 7:26:58 (R11 fix regen); feasibility_brief.md
  7:26:45; hero_b_room_schedule.json 6:36:18; site_a_metrics 6:36:10; site_b_metrics
  6:36:24; hero_a_room_schedule.json 4:31:14; GLBs 4:54; viewer schedule JSONs 4:50.
- R11 fixes claimed (verify): brief §5 4×; hb_el keys all PANELS titles; ha_el 3-col grid
  slot 366.6667 height 2044 (c14_grid read 3-3-3); hb band GF centred (UF-GF)*4.5;
  /data re-copied 1E1682B2 / 6F63F9EC; walktest ALL PASS at R11 close.
- R11 geometry anchors (pre-fix, may have moved): A_bp N rail y258.5 x133->1519, S y1300.5,
  W x107, E x1545; overall h@224.5 v@73; hb vert rules x34/x528.8 y90->899.6 (44px/m);
  pitches ha_el sched 412 (cols 90/502/914), hb_el 517 (cols 96..3198), ha_bp band 617.
- Pre-declared accepted (verify-and-move-on): dead split sheets + stale hero_a_plan.svg;
  slide doors no LEAF mesh; arc/rail line-line touches; A_bp arc 0.36px from BAND label;
  brown stair treads; 0.10 GF diagonal-adjacent; slide ring tags on leaf junction; staggered
  pier tags; N above arrowhead both sheets; A_bp landing inset + stubs; ha_el 3-col tiling +
  hb_el centred slots + end ticks (all rails incl verticals); ha_bp band layout + hb GF
  centring deliberate; GR+Kitchen -0.45 nudge; site deviations/occlusions/framing; B_el ring
  r7.5/fs7.5 teal 8.5; B_el schedule keys now PANELS titles; /data hashes (re-verify only).
- Tools: py 3.14.4, node 24.15.0. NOT a git repo.

## Findings log
F1 MINOR — redundant duplicate line geometry (hb_bp + hb_el only).
  hb_bp: 68 dup <line> keys x2 (136 inst): N-rail witnesses (104.8,76)->(104.8,64) #444/0.7 x2,
  S witnesses (104.8,737.6)->(104.8,763.6) x2, E ticks (455.4,499.2)->(467.4,499.2) x2 etc.
  hb_el: 86 dup keys (32 x2 + 54 x3 = 226 inst): chain ticks e.g. (360.7,790.8)->(360.7,798.8)
  #444/0.5 x3. ha_bp/ha_el: 0 dup all tags. Boundary ticks drawn per adjacent segment (+1 at
  opening edges) -> invisible overdraw, no data/visual impact. Fix: dedupe by coord at emit.
FINAL: 0 BLOCKER / 0 MAJOR / 1 MINOR.

## Verified clean
- hb_bp chains: 8/8 rails ELEMWISE labels==segs (N GF 5/7.85, N UF 11/7.85, S GF 11/7.85,
  S UF 11/7.85, W GF 5/14.40, W UF 9/14.40, E GF 13/14.40, E UF 11/14.40), no orphans;
  band rows == rail lists; GF offset 1057.1-1007.6 = 49.5 = (17-6)*4.5 (R11 fix VERIFIED);
  footer y1177 clear; overall rails '7.85 built' (345.4px) + '9.20 plot' (404.8px) per floor,
  labels centred; plot rails x34/x528.8 '18.40 plot' ticks both ends; end ticks ALL rails
  (S ticks 26px (x,737.6->763.6) exist; earlier 16px-filter miss corrected).
- hb_bp rooms 21/21 usable == rect_m dims, centred (4px conv), halos 89/89 pairs;
  D/W tags 27/27 vs schedules (crosswalk X570->X550, X260->X370E; slide +29px accepted).
- hb_el: sched 27 rows keys subset PANELS(16) + floor==z0 + pitch 16 + cols 96/613/1130/
  1647/2164/2681/3198 uniform; 16 titles unique == PANELS; widths == band sums x44 (16/16);
  chains+door positions match band segs (X370E D9/D11, X490 D15/D13/D12, X370 D16, Y1190 D10);
  end ticks on chain rules; overlaps 0.
- ha_bp: 110px/m, plan 12.60x9.00 (x133-1519, y284.5-1274.5); chains == segment-schedule rows
  (N 19 vals 12.60, S 11/12.60, W 7/9.00, E 9/9.00); BAND row 13 vals == strip boundaries
  (cumulative x133..1519), gaps at D4/D7/D10 only (cased D2/D3 continuous), band wall drawn
  y779.5-790.5 == y4.20-4.30 (strip y816.5 = offset dim line, legitimate); 11/11 room labels
  at rect centres (Y-flip: sheet_y = 306.5+(8.6-y)*110; x_sheet = 133+(x+0.2)*110), usable ==
  a_sched wxd; terrace 12.20x3.20 label in strip (39.04->39.0); end ticks: 4 perimeter rails
  + N overall (133/1519 @y220.5-228.5) + W overall (69-77 @y284.5/1274.5) ALL present;
  overlaps: 1 artifact (N sched row ends x~595-690 < E x717; 0.60 factor overest); dups 0.
- ha_el: 1100x2044; sched 21 rows == ha_bp openings 21 (id/w/sill/head/kind/wall all match);
  14 titles at zone/panel top-14 (EXT N@174, EXT S@399.2 [earlier 339.2 = misread], EXT W@624.4,
  EXT E@849.6, BAND_S@1074.8, 9 runs @1292.8/1518.8/1744.8); 9 panels 3x3 grid, slot 366.67,
  all centred in slots (narrow 108 panels centred too), max content y1944.8 -> margin 99.2 >= 60,
  no overlaps (columns disjoint); chains == run annotations (12.60x2, 9.00x2, 12.20, 4.30x5,
  1.80x2, 4.20x2 == 9 a_sched partitions); door->panel assignments correct (D6 H_B2, D9 B2_C1,
  D5 LIV_MS, D11 MB_NOOK, D8 C2_SUB @1398,583.5); dups 0; overlaps 0.
- a_sched math: net_exact 100.35 == sum rooms; sum rounded 100.5, residual 0.1 documented;
  reported 100.4 half-up; gross 144.0 == 104.92+39.04; width 12.2+0.4 walls == 12.60 rail.
- brief/metrics: A 936 obj/22.1%/48.0% (2657.2+3584.2+5758.6 = 12000.0); B 1679/37.7%/27.4%/
  36 units (4219.4+3065.8+3914.7 = 11200.0; 9x7.85 = 70.65; 36x113.04 = 4069.4); brief §5
  '4 x 12.60 m bays' == units_per_floor_per_block 4 x 50.4 block (R11 fix VERIFIED); modules
  12.60x9.00 / 7.85x14.40 == rails.
- Viewer: opt_A.glb/opt_B.glb case correct; /data hero_a_plan.svg == 1E1682B2, hero_b_plan.svg
  == 6F63F9EC (re-verified == sources); walktest 8/8 ALL PASS vs :8123 (server left running);
  viewer scheds 11/21 rooms + net 100.4/128.7 == sources.
- Halos/overlaps: ha_bp 13 pairs, hb_bp 89 pairs, all stroke-below-fill; rotated name/usable
  pairs share one rotate centre -> 10px horizontal separation after rotation (no overlap);
  '0.10'@(477,501)/(486,506) corner touch 3.6x2px = staggered halo'd tags (accepted class).
- Pre-declared accepted items hit: verified-and-moved-on (/data hashes, slide ring tags, site
  deviation flags, GR nudge not re-encountered as defect, dead split sheets untouched).
- False alarms corrected during audit (not findings): N UF '0.20 missing label' (exists:
  rotated @815.2,45.0 staggered above row); 'EXT S title 60px off' (misread, @399.2 correct);
  'W overall rail no ticks' (truncated read; x69-77 ticks @y284.5/1274.5 exist);
  'S rail no end ticks' (16px filter; 26px ticks exist); '#111 mystery ticks' = built/plot
  overall rails (7.85/9.20, correct); band 'misplaced y' = offset dim strip, wall correct.

## Steps
- [init] notes created; history read once (goal_parity L1-392, r11_audit L1-85); mtimes checked.
- [dump] r12_dump.py: 4 sheets (373/424/902/811 els) + 6 JSONs + brief + 7 hashes -> scratch.
- [probes 1-5] structure: ha_el grid, hb band, sched rows, D/W tags 27/27, rooms.
- [chains/chains2] hb rails vs labels vs band; N UF label found at y45 (stagger).
- [final1] A-NUF region scan (label exists), dup census, tick detail, band geometry (offset
  49.5 verified), ha_bp rails/labels, ha_el rects/texts, hb_el rects/lines, rooms, brief,
  metrics, GLB case, viewer scheds.
- [final2] ha_bp rooms Y-flip mapping (11/11 exact), band strip resolved, end ticks, hb 8
  rails ELEMWISE OK, ha_el titles (EXT S @399.2), sched==openings 21/21, overlap scan.
- [final3] overlap transforms (rotate-centre separation), #111 = built/plot rails, S-rail
  ticks exist, dupall: lines only (hb_bp 68x2, hb_el 32x2+54x3).
- [walktest] node qa/scripts/wv_walktest.mjs -> 8/8 ALL PASS; :8123 left running.
- [close] report delivered: 0 BLOCKER / 0 MAJOR / 1 MINOR.