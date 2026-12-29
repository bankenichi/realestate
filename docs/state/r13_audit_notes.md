# R13 ADVERSARIAL DATA-LEVEL AUDIT — notes (single source of truth)

Role: subagent auditor. Do NOT fix; report findings with evidence only.
Attack CURRENT artifacts (R12-fix regen 7:50). Pre-declared accepted items: verify-and-move-on.

## Scope (dispatch)
1. Four sheets chains vs labels vs legend vs overall; REGRESSIONS:
   (a) ha_el grid inset 70 / slot 343.3333: all panel rects + z-axis labels (end-anchored ox-34)
       inside sheet x>=0, 3 full rows, height 2044, chains sum;
   (b) dedupe (hu_b_blueprint.py + hu_b_elevations.py, endpoint-normalised key incl dasharray):
       no missing DISTINCT geometry; witness/tick counts per rail == cumulative boundaries
       (tick x-set per rail vs legend cumulative sums); no rail lost its ticks;
   (c) hb band GF offset (17-6)*4.5 = 49.5 intact;
   (d) hb_el schedule keys ⊆ PANELS + floor match;
   (e) brief §5 4 bays;
   (f) halos paired, overlaps silent.
2. Tags vs hero_b_room_schedule.json (18 D incl HUB_GARAGE_DOOR, 9 W, crosswalk);
   rooms vs rect_m; legend keys vs panel titles.
3. Viewer: GLB case; /data hashes (1E1682B2 / 154C3613 re-verify); walktest vs :8123
   (restart background if dead, leave running; NEVER 8080/8081).
4. Metrics vs brief §2+§5.

## Facts extracted (generator reads, one read per file)
- mtimes: 4 sheets + /data copies 7:50:25/7:50:50 (R12-fix regen, NEWER than R12 audit).
  hero_b_room_schedule.json 6:36:18 (unchanged); site metrics 6:36 (unchanged);
  brief 7:26:45 (unchanged since R12); GLBs 4:54 (unchanged); hu_b_blueprint.py 7:50:46;
  hu_a_elevations.py grid R12 v1 (inset 70); hu_a_blueprint.py 7:02:48.
- ha_el generator (hu_a_elevations.py): S=60, PLX=150, PTOP=70; 14 WALLS (5 full-width
  EXT N/S/W/E + BAND_S centred, ox=(1100-L*60)/2; 9 narrow runs 3-col grid:
  ox = 70 + col*343.3333 + (343.3333-L*60)/2, oy0 = GRID0 + row*226, ROWG=226;
  GRID0 = oy at first narrow run = 1306.8 (computed: sy=80, 21 sched rows -> oy=188,
  +5 full runs each H+56: EXT N/S/W/E H=169.2, BAND_S H=162 -> 188+4*225.2+218 = 1306.8);
  H_SHEET = int(GRID0 + 3*226 + 60) = int(2044.8) = 2044. Grid rows y0: 1306.8/1532.8/1758.8.
  Narrow lengths: 4.3 x5 (K_N3,N3_H,H_B2,B2_C1,C1_C2), 1.8 x2 (C1_SUB,C2_SUB), 4.2 x2 (LIV_MS,MB_NOOK).
  col0 ox: 4.3-run 112.667, 1.8-run 187.667; z-labels at ox-34 anchor end; z-chain line ox-30.
  x-chain: cuts merged, fragments <0.10 absorbed (pop branch); verify no run triggers pop
  (hand-check: H_B2 first frag 0.05 skipped at FRONT, not last -> safe; last-frag <0.1 never occurs).
  zc = {0, zt} u opening z0/z1 clamped.
- hb_bp generator: S=44, ML/MT/MR/MB=96/90/96/290; CH perimeter cuts per floor/side;
  CHR 15 interior runs; chain() draws per-segment rail line + witness ticks at BOTH ends of
  every segment (shared cuts drawn 2x pre-dedupe); rchain() one tick per cut; dedupe key =
  (sorted endpoint pairs, stroke, stroke-width, stroke-dasharray); writes hero_b_blueprint.svg.
  Expected post-dedupe witness ticks per perimeter rail == len(set(cuts)) == ncuts.
  DOORS parsed from hu_b_p1.py regex; DID = D(i+2); D1 = garage sectional (elevations).
  WID = W(i+1) over WINS regex.
- hb_el generator: COLW=800, ROWH=250, PLX/PLY=96/40; PANELS list; sched cols pitch 517;
  dedupe same key fn; ticks per segment both ends (lines 225-226) -> dedupe to distinct cuts.
- R12 anchors (may have moved): hb_bp N rail y258.5 x133->1519 etc; hb_el cols 96..3198.

- hb_bp generator (hu_b_blueprint.py L201-430 read): panel origins gO=(96,90), uO=(590.8,90);
  sheet 1091x1189 (int(1091.6)/int(1189.6)). Segment schedule (legend): _n = 4+CHR_f rows
  (GF 6, UF 17); ly = yb+96+49.5 for GF (yb=oy+18.40*44=899.6) -> GF title y1045.1, UF y995.6,
  delta 49.5 = (17-6)*4.5. UF last row y1151.6 < footer ~1177.6. Door tags: D1 hardcoded
  tag(3.725,0.10) on GF + DID D2..D18 (17 p1 doors) + W1..W9 = 27 tags per sheet set.
  Rooms: name + "W x H m usable" from rect_m, halo pairs (white stroke 2.6 + fill), NUDGE GR -0.45.
  Perimeter ticks: N y64-76, S y737.6-763.6 (off 40), W x70-82, E x455.4-467.4 (panel1);
  panel2 E xbase 936.2 ticks 950.2-962.2. Overall: built yb+64, plot yb+82, vert rule ox-62,
  end ticks both. rchain: one tick/cut (#9aa 0.4). Dashed lines: GF garage sec dasharray "4 2"
  at y94.4 x133.4-386.4; hb_el FFL dashed "3 2" per panel (16).
- hb_el generator (hu_b_elevations.py full read): S=44; DOORS = p1 17 + garage inserted = 18
  (D1=HUB_GARAGE_DOOR), WINS 9; PANELS 16 keys (N1,S1,E1,Y930,X550,N2,S2,E2,Y990,Y480W,Y480E,
  Y830W,X370E,X370,X490,Y1190); RUNS floors: GF {N1,S1,E1,Y930,X550}, UF rest; sched 28 rows
  (1 hdr + 18 D + 9 W) pitch 16, cols 96+517j (7 cols); SCHED_Y=100, EY0=588, NROWS=4,
  sheet 3336x1648. Panel ox = 96+col*800+(800-L)/2; x-chain: cuts=[a0,a1]+openings sorted set,
  ticks drawn TWICE (line 221 per cut + lines 225-226 per seg ends) -> dedupe to len(set(cuts));
  labels per seg sum == a1-a0. z-chain zcuts={zf,zh}+clamped, ticks ox-4..ox-30, labels ox-34.
  runkey_for: N/S/E -> 1/2 by z0==0; Y480 z!=0 -> W/E by a<3.70; Y830->Y830W; X260->X370E;
  X570->X550; others passthrough. Windows: wall + ("2" if z0>=3 else "1").
  OPEN assign: doors z0==0 -> {N1,S1,E1,Y930,X570->X550}; z!=0 -> {Y990,Y1190,X370E,X490,X370,
  Y830->Y830W}, Y480 split. Risk key: GF door on Y480/Y830 -> bare key not in PANELS (check none).
- JSON: door_schedule 18 (HUB_GARAGE_DOOR first), window_schedule 9, crosswalk {X570:X550,
  X260:X370E}, 21 rooms w/ rect_m [x0,y0,x1,y1]; metrics A {936 obj, 22.1/48.0, upfb 4,
  module 12.6x9.0, block 50.4x9.0}, B {1679 obj, 37.7/27.4, rows 4 x 9 = 36, module 7.85x14.4,
  row_length 70.65, homes_fp 4069.4}.

## Findings log
F1 MINOR — GLB decor-node casing outlier (missed R6-R12; artifacts unchanged since 4:54,
  pre-date R12 "case correct" verdict which covered brief §5 FILENAME/anchor case, not
  token casing). opt_B.glb node "HUB_DEC_SHelf_ST" vs 67 sibling HUB_DEC_* all-caps tokens;
  opt_A.glb "HUA_WIC_SHelf0..4" (5). Source: hu_b_p3b_decor.py L70 + hu_b_build.py L806,
  hu_a_p3_fitout.py L105 + hu_a_build.py L755 (systematic style, both options). PRESET_FPSpawn
  is intentional (walktest-mandated, both GLBs). Viewer references none of these names
  (grep web_viewer: 0 hits); walktest 8/8 PASS unaffected. Cosmetic only.
  Fix: normalise SHelf->SHELF in the 4 source scripts + re-export GLBs (no viewer impact).
FINAL: 0 BLOCKER / 0 MAJOR / 1 MINOR.

## Verified clean
- ha_el grid (R12 fix inset 70/slot 343.3333): sheet 1100x2044; 14/14 panel rects at
  expected pos, all x>=0 (min element x 78.667 = col0 4.3-run z-label ox-34 anchor end;
  z-chain line ox-30 >= 82.667); 3 full grid rows oy0 1306.8/1532.8/1758.8; grid col ox
  112.7/187.7 (col0), 456/459 (col1), 799.3/802.3/874.3 (col2), max panel edge 1057.3 < 1100;
  z-chain sums == tops (2.82x4, 2.70x10), x-chain sums == runs (12.60x2, 9.00x2, 12.20,
  4.30x5, 1.80x2, 4.20x2); H_B2 0.05 front fragment absorbed (2 labels sum 4.30);
  sched 21 rows + header, cols 90/502/914 pitch 412; dupkeys 0; overlaps 0 (probe5).
- dedupe (hu_b_blueprint L451-467 + hu_b_elevations L231-247, key = sorted endpoint pairs +
  stroke + width + dasharray): live dupkeys hb_bp 0 / hb_el 0 / ha_el 0; zero-length lines 0
  in all 4 sheets; NO missing distinct geometry: hb_bp witness ticks per rail == CH cuts
  (N1 6/6, S1 12/12, W1 6/6, E1 14/14, N2 12/12, S2 12/12, W2 10/10, E2 12/12), rchains
  15/15 tick sets == cuts (min count 2, none lost), all segment labels exact-position ==
  diffs, sums == run lengths; hb_el 16/16 panels x-ticks == sorted(set(cuts)) (4-12 each),
  labels sum == a1-a0, z-ticks == zcuts, sums == zh-zf; dashed lines survive (hb_bp garage
  "4 2" 1/1 @ y94.4 x133.4-386.4; hb_el FFL "3 2" 16/16); category counts vs JSON: jambs
  54/54, win lines 16/16, sec dash 1/1, slide tracks 6/6, hinge lines 14/14, treads 14/14,
  opening rects 27/27.
- hb band GF offset: titles y995.6 (UF) / 1045.1 (GF), delta 49.5 = (17-6)*4.5; GF block
  6 rows / UF 17 rows; legend keys+values+order == CH/CHR (N,S,W,E + runs); UF last row
  y1151.6 < footer 1177.0 clear; overall rails 7.85 built / 9.20 plot / 18.40 vert x2 panels,
  end ticks 10/10 + vert-rule end ticks OK.
- hb_el schedule: 28 rows (hdr + D1..D18 + W1..W9), cols 96+517j (7), pitch 16; every key
  == runkey_for (crosswalk X570->X550, X260->X370E, Y480 W/E by a<3.70, Y830->Y830W);
  keys ⊆ PANELS(16) == panel titles 16/16 unique at expected pos; floor(key) == floor(z0)
  for all 27 rows; spans/widths/sills/heads == JSON.
- Tags: hb_bp 27/27 (D1 hardcoded @3.725,0.10 GF + D2..D18 + W1..W9) positions == computed
  from JSON + WALL_T (slides tag at b+0.25); hb_el ring tags 27/27 at opening centres +
  captions (in-box z0<=zf / leader+stagger rows_z) + leaders present.
- Rooms vs rect_m: hb_bp GF 8 + UF 13 usable-dim labels == rect_m dims (floor-split by x);
  42 name texts (21 halo pairs).
- Halos/overlaps: hb_bp 89/89 white-stroke fill=none pairs, 0 unpaired; ha_bp 13 stroke-
  below-fill outline texts (byte-identical to R12-verified 1E1682B2); ha_el/hb_el overlaps
  0; hb_bp 9 overlap classes all rotation-blind/0.6-factor artifacts or R12-adjudicated
  (0.10/0.10 @(477,501)/(486,506) corner touch; GR nudge zone; stagger pairs) — realistic
  glyph metrics give no true intersections; ha_bp 22 hits all legend-row pitch band
  y1706-1812 (cap height 5.8 < pitch 8 → clear).
- Pre-declared accepted verify-and-move-on: /data hashes sha256[:8] 1E1682B2 (hero_a) /
  154C3613 (hero_b) == sources == expected (stale blueprints/opt_A/hero_a_plan.svg CA33E9EB
  untouched); ha_bp W/E end-tick spot-check present @y284.5/1274.5 (W 3 / E 3 hits incl rule
  line); brown treads present; end ticks all rules; hb_el centred slots; schedules pitch
  412/517; GR -0.45 nudge in place; slide ring tags; B_el ring r7.5/fs7.5 + teal 8.5.
- Viewer: :8123 ALIVE (left running, never touched 8080/8081); walktest 8/8 ALL PASS
  (7 PRESET anchors both GLBs, FP walk 3.00 m, presets land, stick/look, no console errors);
  viewer scheds hero_a_schedule 11 rooms net 100.4 / hero_b_schedule 21 rooms net 128.7
  == sources; GLB filenames case-correct.
- Brief §2+§5 vs metrics: A 936 obj / 22.1% / green 48% / 4 x 12.60 bays == upfb 4 x 50.4
  block / module 12.60x9.00 / land 2657.2+3584.2+5758.6 = 12000.0; B 36 units (§5 PROGRAM
  FLAG supersedes §2 40-unit placeholder) = rows 4 x 9 / row_length 70.65 = 9x7.85 /
  coverage 37.7 + green 27.4 both FLAGGED == metrics deviation flag / footprint 4219.4 /
  homes_fp 4069.4 = 36x113.04 / module 7.85x14.40 / F2F 3.0 / parapet 6.65 / plot 160x70
  = 11200 = 1.12 ha; B land components sum 11199.9 (0.1 component rounding, R12-closed
  class); §2 massing/parking placeholder text superseded by §5 locks (brief states so).
- False alarms corrected during audit (not findings): probe1 zt loop-var leak (4 spurious
  MISMATCH); probe2 greedy-rows fed metres not pixels (spurious perim-lab misses); W/E tick
  tuple unpack swap; rchain round() broke exact float match; legend title min/max inverted +
  band cut UF rows; probe3 x-tick range leaked neighbour panels; probe5/6 overlap scan
  rotation-blind + 0.6 factor (all classes adjudicated above); CRC32 vs sha256[:8] method
  mismatch (R12 used sha256 prefix).

## Steps
- [init] notes created; r12_audit_notes read; generator reads done (hu_a_elevations full,
  hu_b_blueprint L1-200 + dedupe L451-467, hu_b_elevations dedupe L231-247).
- [probe1] ha_el grid/chains/sched/dups — clean (after zt leak fix).
- [probe2] hb_bp rails/rchains/legend/band/tags/rooms/categories — clean after 5 probe fixes.
- [probe3] hb_el sched/titles/16 panels/rings/captions/dups — clean after range fix.
- [probe4] hashes (sha256[:8] == 1E1682B2/154C3613), /data listing, viewer scheds, GLB nodes,
  brief greps; :8123 ALIVE; walktest 8/8 ALL PASS (server left running).
- [probe5-7] halos paired (hb_bp 89/89, ha_bp 13 outline), overlaps: ha_el/hb_el 0;
  hb_bp/ha_bp hits = adjudicated artifact classes.
- [probe8-9] HUB_DEC_SHelf_ST outlier survey; ha_bp W/E end ticks present; SHelf-style token
  scan both GLBs (SHelf x1 B / x5 A; FPSpawn intentional).
- [close] report delivered: 0 BLOCKER / 0 MAJOR / 1 MINOR.
