# R10 ADVERSARIAL DATA-LEVEL AUDIT — notes (single source of truth)

Role: subagent auditor. Do NOT fix; report findings with evidence only.
Pre-declared accepted items (do NOT re-report): see dispatch brief (opt_B split sheets dead; opt_B glb slide doors no LEAF; B_bp line-line crossings + arc 0.36px from BAND; brown treads; 0.10 GF labels; slide ring tag; A openings legend 3-col 340 pitch; staggered pier tags; N above arrowhead both sheets; A_bp landing inset rect; A_el 3-col 310 pitch; B_el centring/r7.5/fs8.5/fs7; hb rules end ticks; Site B green 27.4/coverage 37.7 program deviations; occluded teak veranda; site_b_aerial south vertex; /data hero_*_plan.svg byte-identical copies).

## Scope
1. Four sheets: chain arithmetic, D#/W# counts vs schedule JSON, room labels vs rooms[].rect_m, legend keys unique + match elevation titles, text-text overlap (halo dup excluded), door arcs vs chain lines, treads before labels, 1 north arrow/panel, R9 regressions (Y615 +43, halo pair rchain #667, landing rect y + stubs above 224.5, end ticks 4 hb rules, N above arrowhead, hb_el ox=slot+(COLW-L)/2 + title y38).
2. Viewer: opt_A.glb/opt_B.glb case-sensitive; /data hashes; walktest vs serve.js :8123.
3. Consistency: site_a/b_metrics.json vs feasibility_brief §2+§5; hero_b_room_schedule wall_key_crosswalk + JSON parses.

## Findings log

**R10-F1 (MINOR) — A_bp: all four perimeter dimension chains missing one endpoint tick each.**
Evidence (hero_a_blueprint.svg): N chain rail y=258.5 x133→1519 has 19 ticks at 133,386,397,430,562,606,617,661,771,815,826,874.4,1028.4,1079,1090,1138.4,1237.4,1288,1299 — legend N (19 vals, sum 12.60) cumulative needs a 20th at x=1519.0; no line of any stroke within ±7px of (1519,258.5). Same pattern: S y1300.5 missing tick @x1519 (orphan label "0.56"@1488.2,1313.5 = seg 1457.4→1519); W x107 missing tick @y284.5 (orphan "2.10"@~y400 = seg 284.5→515.5); E x1545 missing tick @y284.5 (orphan "1.00"@1555,339.5 = seg 284.5→394.5). All interior ticks match legend cumulative sums to 0.1px; every drawn segment label == tick spacing; rails span full extents; sums 12.60/12.60/9.00/9.00 == legend == overall rules (h@224.5, v@73). Only the 4 end tick strokes are absent.
Fix: add the 4 missing end ticks (N/S @x1519; W/E @y284.5).

**R10-F2 (MINOR) — B_bp: six door-swing arcs intersect dimension-chain elements.**
Evidence (hero_b_blueprint.svg, red #c62828 polylines vs #444/#9aa chain rails/ticks):
- ord113 = D7 HUB_DOOR_LAUNDRY_YARD (JSON wall S a5.9 b6.8 → x355.6–395.2), outward south swing; arc tip (355.6,763.2) lands ON the GF S-chain tick at x355.6 (tick spans y757.6–769.6 on rail y763.6; tip clears rail by 0.4px).
- ord485 crosses X490 chain rail x822.6 @(822.6,382.7); ord488 crosses Y415-chain start tick @(810.8,257.2) AND X490 rail @(822.6,255.1); ord495 crosses X490 rail @(822.6,149.5) — UF doors near X490 wall (x806.4) swing east into the chain (rail = wall+16.2px, leaf 35–40px).
- ord498 crosses X370 chain rail x741.8 @(741.8,281.5); ord505 crosses Y830W chain rail y443.4 @(703.1,443.4).
Distinct from accepted "B_bp line-line crossings" (line-vs-line) and accepted "arc 0.36px from BAND" (A_bp near-miss, no contact). A_bp: 9 arcs, zero intersections.
Fix: shift the 5 affected chain rails to the non-swing side (or trim arcs); D7 tip needs the S tick moved/shortened.

**R10-F3 (MINOR) — B_bp: both vertical "18.40 plot" rules lack end ticks.**
Evidence: #111 vertical rules x=34 and x=528.8 (y90→899.6 = 18.40m @44px/m), rot-90 labels "18.40 plot" @(30,494.8) and @(524.8,494.8); no line elements within ±7px of any of the 4 rule ends. All four horizontal hb rules (7.85 built ×2 @(268.7/763.5,959.6), 9.20 plot ×2 @(298.4/793.2,977.6)) have 2/2 end ticks (R9 fix verified). Style inconsistency between vertical and horizontal dimension rules.
Fix: add end ticks to the two vertical rules (or declare them boundary lines exempt from ticks).

## Categories verified clean
- Overlaps: A_bp 0, A_el 0, B_el 0; B_bp 1 = accepted R8-F4 pair ("0.10"@477.4,501.4 vs @486.4,505.8). Halo pairs: A_bp 13 (all BAND labels, incl. fill-omitted twin style), B_bp 89, #667 census 47 texts / 0 solo.
- Chains: A BAND y816.5 = 14 ticks/13 segs, every label at exact midpoint+length (0.20/0.40/1.50/0.40/0.90/1.05/1.71/2.54/0.80/1.55/0.90/0.45/0.20), sum 12.60 == legend; rail fragments gap at 3 openings (style only). B: every legend run has a chain with matching seg count+sum (GF N5/S11/W5/E13/Y930-3/X550-9; UF N11/S11/W9/E11/Y990-3/X490-7/X370-3/Y480E-3/Y480W-3/X370E-5/Y1190-3/Y830W-3/Y830E-1/Y225-1/Y415-1/Y615-1/X125-1); X125 chain perfect (rail ord740, ticks ord743/744, "4.30"@620.2 = midpoint; the y601.8 "mid tick" was Y1190 rail fragment ord862 — artifact). A_el z-chains: 14/14 panels sum == stated top.
- Overall rules: A h@224.5 = 12.60 (2 ticks), v@73 = 9.00 (2 ticks); B hb 7.85/9.20/18.40 labels all present (see F3).
- Legend sums: A N/S 12.60, W/E 9.00, BAND 12.60; B GF/UF N/S 7.85, W/E 14.40 — all == overall dims. A legend keys 21 unique, 1:1 with A_el 21 rows; B runs w/o panels (W×2,X125,Y615,Y225,Y415,Y830E) = walls with no openings (not a defect); all 16 B_el panel titles have legend runs.
- Rooms: A 11/11, B 21/21 labels inside rooms[].rect_m + dims text present.
- Tags: A 21 = A_el 21 rows; B 18 D (incl D1 HUB_GARAGE_DOOR sec 5.75) + 9 W = B_el 27 rows; B_el schedule 27/27 == JSON width/sill/head/opening (run col = panel names N1/E1/S1/Y480E/Y480W, all exist); all 27 B plan tags on-opening (dAlong ≤2.5, dCross ≤7, slide b+0.25 convention).
- Arcs: A_bp 9 red arcs zero chain intersections. B_bp → F2.
- Stair: 14 brown #8d6e63 treads, all drawn before label (ord<71); JSON risers 15×200mm=3000 rise, 14 treads @11px=0.25m going, 3.25m span in rect y9.4–12.9 (3.5m) — consistent.
- North arrows: A_bp 1 (N y182.5 above tip y196.5), B_bp 2 (GF/UF, N y42 above tips y56).
- R9 regressions: Y615 "3.50" @(719.6,336.6) = 676.6+43 ✓ halo pair ✓ #667 ✓; landing stubs yEnd 218.5 < 224.5 ×2 ✓; hb end ticks 4/4 rules 2/2 ✓; N above arrowheads ✓; B_el 16 frames centring ox=slot+(800−L)/2 off=0 ✓; title y38 ✓.
- Viewer: opt_A.glb (818548) / opt_B.glb (1006320) case-correct; main.js refs lowercase /models/opt_${key}.glb; /data hashes identical (A 88E61D64…, B 054C15EE…); walktest vs live :8123 = ALL PASS (8/8: GLB modes A+B, 7 PRESET anchors, FP walk 2.97m, preset landing, touch stick 3.12m, touch look −0.324rad, console clean). serve.js left running.
- Consistency: site_a_metrics 936/22.1/48.0, site_b_metrics 1679/37.7/27.4/36 == feasibility_brief §2+§5 (v03 line 37.7/27.4 both flagged); hero_b_room_schedule wall_key_crosswalk {"X570":"X550","X260":"X370E"} present; both schedule JSONs parse.

## Steps
- [init] notes created.
- [v1-v3] full-battery audits; chain detector fixed (#9aa rails, tick cross-span filter), halo/rotated-label filters identified as needed.
- [dbg1-5] targeted dumps: A tick lists vs legend cumulatives; BAND rails/ticks/labels; X125 region; flagged arc raw points; stair JSON; 18.40 rule ends; B_el schedule clean; tag positions fixed. Walktest ALL PASS.
- [final] 3 MINOR findings (F1 missing A end ticks, F2 B arc-chain crossings, F3 vertical 18.40 rules unticked); zero BLOCKER/MAJOR. Report delivered.