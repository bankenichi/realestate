# R8 adversarial data-level audit notes

Task: attack CURRENT artifacts with data; report findings only (no fixes).
Prior: R6 data 8 findings fixed; R7 visual 21 found (16 fixed, 2 misreads).

## Files in scope (mtime as observed)
- blueprints/opt_A/hero_a_blueprint.svg (38789 B, 05:36)
- blueprints/opt_A/hero_a_elevations.svg (39847 B, 05:36)
- blueprints/opt_A/hero_a_room_schedule.json (2953 B, 04:31)
- blueprints/opt_B/hero_b_blueprint.svg (93931 B, 05:38)
- blueprints/opt_B/hero_b_elevations.svg (76446 B, 05:36)
- blueprints/opt_B/hero_b_room_schedule.json (13078 B, 05:26)
- generators: blender/work/hu_a_blueprint.py, hu_a_elevations.py, hu_b_blueprint.py, hu_b_elevations.py
- viewer: web_viewer/public/{models,opt_A,opt_B}.glb, public/data/*.json, scripts/serve.js, qa/scripts/wv_walktest.mjs
- docs: feasibility_brief.md §5, site_a_metrics.json, site_b_metrics.json (objects_total 936/1679; coverage 22.1/37.7; green 48.0/27.4)

## Generator conventions (read 12/28, for byte interpretation only; verdicts from SVG bytes)
- A blueprint: S=110, X(wx)=100+(wx+0.5)*110, Y(wy)=70+(10.75-wy)*110. Sheet 1783x1783-ish.
- B blueprint: S=44, px(x,y,ox,oy)=(ox+x*44, oy+y*44); GF origin (96,90); UF origin (590.8,90); sheet ~3191x1139.
- A elevations: S=60, panels centered ox=(1100-L*60)/2, 13 runs, stacked.
- B elevations: S=44, PLX=96, COLW=800, NCOL=4, ROWH=250, PLY=40, SCHED_Y=100, EY0=588; panel oy=588+row*250+60; 16 panels.
- B blueprint CHR entries: (floor, axis, fixed, along0, along1, cuts, sgn, legend_name). axis "Y" => horizontal wall at fixed y, cuts along x. axis "X" => vertical wall at fixed x, cuts along y.
- SUSPECT (from generator read, verify in bytes): CHR ("1","Y",1.25, 9.90,14.20,...,"Y120") => rchain draws horizontal line at plan y=1.25 from x=9.90 to x=14.20 = px (531.6,145)->(720.8,145) SVG, i.e. starts east of GF plot (plot ends x=500.8) and runs INTO the UF panel (starts 590.8) crossing UF west wall band + bedroom 3 floor; label "4.30" at ~(626,121) inside UF plan. Also legend key Y120 = wall removed by D21.
- R7 fixes to verify: GR nudge -0.45 + X550 chain offset 52 (B bp); GF stair treads before labels; 1 north arrow/panel; B elev NCOL=4; B elev openings white outline+ring tag+offset-leaf sliders; A legend single column fs 9.
- B door_schedule 18 (D1=HUB_GARAGE_DOOR sec N 0.85-6.60 + D2..D18 p1 order), window_schedule 9 (W1..W9).
- A plan tags: D1..D11 (door/cased), W1..W8, S1/S2 sliders = 21 tags; elev schedule 21 rows.
- serve.js: ROOT=web_viewer/, /data/* and /models/* -> public/, port 8123 default, HEAD support.
- walktest: expects #btn-costs, __showcase.state.contentMode.{A,B}=='glb', glbAnchors 7 ids, FP walk >1.0 m, touch stick/look, console clean.

## A blueprint (hero_a_blueprint.svg) results
- Chains: N 12.60 (19 segs), S 12.60 (11), W 9.00 (7), E 9.00 (9), BAND 12.60 (13) — drawn labels == legend == overall 12.60/9.00. (Earlier N=25.20/W=18.00 were overall-label contamination in my classifier; clean sums correct.)
- Tags 21 (D1-D11, W1-W8, S1-S2) == elevations schedule 21 rows == blueprint OP. Room labels 11/11 name+dims present.
- BAND chain vs swings: 0 arc-vs-chain-LINE crossings (chain broken at D4/D10/D7 door zones via _brk); arc radius == leaf length 9/9 (r_ok). R7 ha#1 line-crossings FIXED.
- F6 (A bp, MINOR): one swing arc (hinge (919.5,922.5) r99, 0.90m door wx~6.95 wy~3.0) passes 0.36px from BAND label "2.54" centre (950,828), inside ink box — BUT BAND labels carry white halo (stroke #ffffff 2.4) so digits stay readable, arc interrupted behind. Cosmetic, mitigated.
- F7 (A bp, discrepancy): openings legend is 3 COLUMNS (x=100/440/780, uniform 340px), fs 9; segment schedule 1 column (x=100) fs 9. Task claims "A legend single column fs 9" — fs 9 ✓ but openings legend is 3-col, NOT single. R7 ha#4 "uneven column widths" now uniform 340 spacing but still 3 columns.
- A bp text overlaps: 22 pairs ALL are legend rows at 9px leading fs 9 (conservative bbox 1.1*fs=9.9px > 9px leading). Actual ink (cap-height ~6.5px, digits no descender) leaves ~2.5px gap -> no real collision. Tight leading (1.0 line-height) = legibility risk R7 already flagged, not a new defect.

## A elevations (hero_a_elevations.svg) results
- 14 panels (EXT N/S/W/E, BAND_S, K_N3, N3_H, H_B2, B2_C1, C1_C2, C1_SUB, C2_SUB, LIV_MS, MB_NOOK); single-column stack (labels all x=210). Sheet 1100x3340.
- Openings: 21 white outline boxes (fill #ffffff stroke #3a3a3a) == 21 ring tags (r6 #c62828 white-fill) == 21 schedule rows (D1-D11, W1-W8, S1-S2). 0 filled boxes, 0 teal leaders. Slide doors: 2 offset-leaf rects (fill none #333) per slide. Convention OK.
- X-chains ALL close: EXT N 12.60 (9 segs), EXT S 12.60 (7), EXT W 9.00 (5), EXT E 9.00 (5), BAND_S 12.20 (11), K_N3/N3_H/H_B2/B2_C1/C1_C2 4.30 each, C1_SUB/C2_SUB 1.80, LIV_MS/MB_NOOK 4.20. Narrow segments labelled at fs 5.5 (line 117: fs7 if >=0.40 else 5.5) — earlier "unlabeled 0.30/0.40 pier" was a FALSE POSITIVE (fs==7 filter missed fs5.5). All segment sums == "run" subline == panel wall width. Z-chains present (head/FFL).
- F8 (A elev, MAJOR regression): panel bg rect (#f6f4ef "wall face") + panel label drawn at ox=PLX+60=210 (lines 64-67), THEN ox re-centred to (1100-L*S)/2 (line 70) for openings/FFL/z-chain/x-chain. Bytes: bg.x=210 for all 14 panels; FFL(elevation).x = centred ox. Offset (bg−FFL): EXT N/S +38, EXT W/E −70, BAND_S +26, K_N3/N3_H/H_B2/B2_C1/C1_C2 −211, C1_SUB/C2_SUB −286, LIV_MS/MB_NOOK −214. 10/14 panels |offset|>=211px => the beige wall-face rect (dark #3a3a3a border) is detached from the elevation it should sit behind (e.g. C1_SUB bg 210..318 vs elevation 496..604, zero overlap). Regression from R7 centre-align fix (moved elevation, not bg/label). Fix: draw bg rect + label at centred ox (move lines 64-68 after line 70).

## B elevations (hero_b_elevations.svg) results
- 16 panels, NCOL=4 grid confirmed: title x cols {96,896,1696,2496}, y rows {614,864,1114,1364}. 27 openings (18 D + 9 W) = 27 white outline boxes + 27 ring tags (r6 #c62828 fill #ffffff) + 8 offset-leaf rects (4 slide doors). 0 filled #3a3a3a boxes, 0 teal leaders inside panels (leaders only for above-FFL captions). Convention OK.
- Ring tag at opening centre (cx=(x0+x1)/2, fill #ffffff) masks the slide-leaf junction; leaves vertically staggered (y0+4 vs y0+8). Tag-leaf centre-distance 0.00 is INTENDED (white-fill masking), NOT the B-bp F3 regression. Verified clean.
- X-chains: schedule IDs 27 == tags 27. Per-panel X-chain sums ALL close (16/16) and match B bp interior chain sums: N1 7.85, S1 7.85, E1 14.40, Y930 7.45, X550 4.80, N2 7.85, S2 7.85, E2 14.40, Y990 6.35, Y480W 3.50, Y480E 2.75, Y830W 3.60, X370E 4.20, X370 8.10, X490 8.10, Y1190 2.40. Narrow segs at fs5.5 (line 222). Verified clean.

## Legend-key ↔ elevation-title cross-check
- A: legend keys N/S/W/E/BAND all match elev panels (EXT N/S/W/E, BAND_S). No phantom keys. CLEAN.
- B: legend keys unique per floor (GF: N,S,W,E,Y930,X550,Y120,X610,X220; UF: N,S,W,E,Y990,X490,X370,Y480E,Y415,Y480W,X370E,Y1190,Y830W,Y830E). Phantom GF keys Y120/X610/X220 (F1/F2) have NO elevation panel => corroborates they are phantom (no real wall run). Interior real chains Y415/Y830E also lack panels (short partitions, likely intentional). WEST FACE (W) has perimeter chain in legend but NO W1/W2 elevation panel (N/S/E have panels) — MINOR observation, possibly intentional (boundary/garage side).

## Docs/metrics consistency
- site_a_metrics.json: objects_total 936, coverage_pct 22.1 (=2657.2/12000), green_pct 48.0 (=5758.6/12000). Internally consistent (coverage+green+paved 29.9 = 100). Matches ground truth.
- site_b_metrics.json: objects_total 1679, coverage_pct 37.7 (=4219.4/11200), green_pct 27.4 (=3065.8/11200). Internally consistent (37.7+27.4+34.95 ≈ 100). Matches ground truth.
- feasibility_brief §5 (2026-12-28): A "936 objects, coverage 22.1% ✓, green 48% ✓"; B "footprint 4219.4, coverage 37.7% [FLAG], green 27.4% [FLAG]"; viewer "opt_A.glb/opt_B.glb case-sensitive, 7 anchors, walktest 8/8". ALL match metrics JSON + ground truth. CLEAN.
- F9 (brief, MINOR): §2 line 66 "v02 actuals: coverage 34.4% ✓; green 30.2%" CONFLICTS with §5 + site_b_metrics.json (coverage 37.7%, green 27.4%) for the current build. §2 v02 numbers are stale (pre module-lock/36-unit re-instance); §5 is authoritative. Also §1 line 40 (A coverage ≈23.5%) vs §5 (22.1%) — §1 explicitly a target/placeholder. Fix: update §2 v02 line to current 37.7/27.4 or label superseded.
- objects_total (936/1679) NOT independently re-derivable from repo: hu_a_geo.json/hu_b_geo.json count only HUA_/HUB_ MESH subset (269/355), a different scope (full scene incl. site/amenities/instances = objects_total). Not a contradiction; metrics JSON is the record and matches ground truth.

## Viewer contract (runtime)
- public/models: opt_A.glb (818548 B), opt_B.glb (1006320 B) — exact case-sensitive names confirmed via listdir. public/data: cost_summary.json, hero_a_plan.svg, hero_a_schedule.json, hero_b_plan.svg, hero_b_schedule.json.
- serve.js UP on :8123 (status 200). wv_walktest.mjs run: 8/8 ALL PASS (A+B GLB mode contentMode=='glb', 7 mandated PRESET anchors both options, FP keyboard walk 2.97m >1.0, all presets land on B GLB anchors pos+target, touch stick visible + walks 2.88m >0.8, touch look yaw -0.324 rad, no unexpected console errors). serve.js left running.

## Findings log (append as discovered)
- F1 (B bp, MAJOR): stray GF rchain "Y120" — bytes line (531.6,131.0)->(720.8,131.0) #9aa + ticks (531.6,128-134)/(720.8,128-134) + label "4.30" ~(626,121). Plan y=1.25 x=9.90-14.20: starts 30.8px EAST of GF plot edge (500.8), crosses panel gap, runs INTO UF panel (starts 590.8) over UF west poché band (590.8-599.6) + Bedroom 3 floor to plan-x 2.95. Legend "Y120: 4.30" at (96,1062). Wall does not exist in BANDS (D21 removed stair wall); tuple axis "Y" with cuts 9.90-14.20 places it outside the plot. Generator line 52.
- F2 (B bp, MAJOR): two more phantom GF chains: X610 line x=352.6 y 98.8-252.8 (inside garage, plan x5.83 y0.2-3.7) + label "3.50" (342.6,175.8); X220 line x=209.0 y 305.6-426.6 (inside garage) + label "2.75" (219,366.1). No walls at those coords in BANDS; legend keys X610/X220 at (96,1071)/(96,1080).
- F3 (B bp, MINOR — dead code, visual mitigated): slide-door tag offset fix is DEAD CODE — line 304 computes m=b+0.25 for slides ("tag clear of slider leaves") but line 305 unconditionally overwrites m=(a+b)/2. Bytes: D14 tag (854.8,303.4) r6 vs CLOSET4 leaf rects x[837.2,853.0]y[301.4,303.2] & x[856.2,872.4]y[303.6,305.4]; leaf corners (853.0,303.2)/(856.2,303.6) at dist 1.8/1.4 < 6. BUT z-order: tag circle char 60268 drawn ON TOP of leaf rects (chars 55863/56018) + ring fill=#ffffff (line 297) => white disc masks leaf inner ends, bars emerge from behind ring. Visual "ring abuts leaf bars" largely MITIGATED (matches B-elev convention: tag at centre, white-fill masks). Dead code should still be removed; tag centred not offset. Same geometry D9 (755.8,560.8) & D17 (687.6,303.4). RE-CLASSIFIED from earlier MAJOR after z-order + white-fill check.
- F4 (B bp, MINOR borderline): two adjacent GF E-chain narrow labels "0.10" at (477,501)+(486,506) fs6.5 — conservative bbox overlap 3.6x2.7px, but diagonal neighbours (9px x-row stagger, 5px y); digit ink (cap-height, no descender) does NOT collide (0.3px gap). Not a real defect; noting for completeness.
- F5 (B bp, MINOR): door swing arcs/leaves cross dimension chain lines — GF: LAUNDRY_YARD swing tip (355.6,763.2) crosses own S-chain tick (x355.6 y737.6-763.6) by 0.4px (off=40 nearly clears). UF: 6 swing/leaf crossings of interior rchains X490 (x822.6 @y382.7/255.1/149.5), X370E (x741.8 @y281.5/248.4), Y1190? (x810.8 tick @y257.2), Y830W? (670.0,443.4). All line-line (no text hit). R7 flagged the GF X550 instance (now fixed: offset 52, no GF #9aa crossing); UF instances remain. Radius check: 14/14 polylines on circle(hinge, leaf length), 0 mismatches.
- CORRECTION: earlier 5 "rotated room label overlaps" (Stair/GreenCorridor/Hall/Hall-stem/Closet3) were FALSE POSITIVES — rotation center is the ROOM CENTER (transform rotate(-90 cx cy)), not the text anchor; name/dim sit 10px apart in X after rotation, side-by-side, no overlap. B bp text-text overlap effectively CLEAN.
- VERIFIED CLEAN (B bp): perimeter chains GF/UF N/S/W/E sums 7.85/7.85/14.40/14.40 == drawn labels == legend; overall 7.85 built/9.20 plot/18.40 plot; interior chains Y930 7.45, X550 4.80, Y990 6.35, X490 8.10, X370 8.10, Y480E 2.75, Y415 2.65, Y480W 3.50, X370E 4.20, Y1190 2.40, Y830W 3.60, Y830E 2.75 all close on run length; tags 27 = 18 doors (D1 garage sec at (259.9,94.4)=mid 3.725 x 0.10) + 9 windows, ALL positions match schedule-derived expectation (0 mismatches); room labels 21/21 name+dims+center-in-rect; GR label x=228.0 (nudged -0.45 -> 3.00m) bbox right 270.4 vs X550 chain line 288.2 (clear 17.8) + rotated chain labels bbox left 272.2 (clear 1.8, halo 271.7 clear); stair treads orders 51-64 BEFORE footprint rect 70 + labels 71-72; north arrows 2 (474.4,56)+(969.2,56) one per panel outside top-right, clear of N chains.

## Categories verified clean
- B bp: perimeter chains GF/UF N/S/W/E (7.85/7.85/14.40/14.40 == labels == legend); 12 interior chains close on run; 27/27 tag positions match schedule; 21/21 room labels centered-in-rect; GR nudge −0.45 clearance (17.8px to X550 chain); stair treads (orders 51-64) before footprint/labels (70-72); 2 north arrows (1/panel); text-text overlap CLEAN (rotated-label "overlaps" were rotation-center false positives).
- B elev: 16 panels NCOL=4 grid; 27 openings = 27 white outline boxes + 27 ring tags (white-fill) + 8 offset-leaf rects; 0 filled boxes / 0 leaders; 16/16 per-panel X-chains close & match B bp sums; ring-tag-on-leaf-junction is intended (white-fill masks staggered leaves).
- A bp: perimeter N/S/W/E + BAND chains (12.60/9.00/12.60) == labels == legend == overall; 21 tags == schedule == elev; 11/11 room labels; BAND arc-vs-chain 0 line crossings + radius 9/9 == leaf length (R7 ha#1 FIXED).
- A elev: 14 panels; 21 white outline boxes + 21 ring tags == 21 schedule rows; all X-chains close (narrow segs fs5.5) == run subline == wall width; z-chains present. (BG-RECT misalignment = F8, the only A-elev defect.)
- Viewer: opt_A.glb/opt_B.glb case-sensitive; data/*.json present; walktest 8/8 ALL PASS; serve.js :8123 left running.
- Docs/metrics: both metrics JSON internally consistent (footprint/plot=coverage, green/plot=green); §5 == JSON == ground truth (936/1679, 22.1/37.7, 48.0/27.4). (§2 v02 stale line = F9.)
- Legend-key ↔ elevation-title: A perimeter all match; B phantom Y120/X610/X220 confirmed panel-less (corroborates F1/F2).

## FINDINGS SUMMARY (numbered, for report)
- F1 B-bp MAJOR — stray GF chain Y120 (531.6,131)->(720.8,131) crosses into UF panel; no wall; no elev panel.
- F2 B-bp MAJOR — phantom GF chains X610 (x352.6,y98.8-252.8) + X220 (x209.0,y305.6-426.6) inside garage; no walls; no elev panels.
- F3 B-bp MINOR (dead code, visual mitigated) — slide-door tag offset fix dead code (line 305 overwrites line 304 b+0.25); tag centred on leaf junction (D14 854.8,303.4 / D9 755.8,560.8 / D17 687.6,303.4) BUT white-filled ring (r6) drawn ON TOP of leaves (z-order char 60268 > 55863/56018) masks leaf ends => "ring abuts leaf bars" largely mitigated. Remove dead code.
- F4 B-bp MINOR (borderline, not a real defect) — two "0.10" GF E-chain labels (477,501)+(486,506): conservative-bbox overlap but digit ink clear (0.3px).
- F5 B-bp MINOR — swing arcs/leaves cross interior chain LINES: GF LAUNDRY_YARD tip 0.4px over own S-tick; UF 6 crossings (X490 x822.6, X370E x741.8, Y1190 tick x810.8, Y830W 670,443.4). Line-line only, no text hit. Radius 14/14 ok.
- F6 A-bp MINOR — swing arc (hinge 919.5,922.5 r99) passes 0.36px from BAND label "2.54" centre (950,828), inside ink; white halo (stroke 2.4) keeps digits readable. Cosmetic, mitigated.
- F7 A-bp discrepancy — openings legend is 3 COLUMNS (x=100/440/780 uniform 340px) fs9, not single-column as claimed; segment schedule 1-col fs9. R7 ha#4 uneven widths now uniform but still 3-col.
- F8 A-elev MAJOR regression — panel bg rect (#f6f4ef wall face) + label drawn at ox=210 (lines 64-67), then ox re-centred (line 70) for elevation. bg-vs-elevation offset 26-286px; 10/14 panels >=211px => wall-face rect detached from elevation (C1_SUB bg 210..318 vs elev 496..604, zero overlap). Fix: draw bg+label at centred ox.
- F9 brief MINOR — §2 line 66 "v02 actuals coverage 34.4%/green 30.2%" conflicts with §5 + site_b_metrics.json (37.7/27.4); §2 stale. Also §1 line 40 A ≈23.5% vs §5 22.1% (§1 is target/placeholder).
- F10 A-elev MINOR — text-text overlap (2 pairs): EXT W subline '9.00 run, top 2.82' (x210 anchor start, line 65 at stale ox) collides with z-chain 'head 2.82' (x246=centred ox-34 anchor end, line 99) on same baseline y=674 (EXT W) & y=900 (EXT E). Root cause = F8 re-centre (subline/label at ox=210, z-chain at centred ox=280 for L=9.00). B elev: 0 overlaps. Fix: same as F8.
