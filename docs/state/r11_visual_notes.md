# R11 VISUAL QUALITY REVIEW — notes (single source of truth)

Role: subagent visual reviewer. Do NOT fix; report findings with evidence only.
Inputs (regenerated this round, 7:03 AM):
- Temp\opencode\ha_blueprint_qa.png 2200×2543 RGBA
- Temp\opencode\ha_elev_qa.png 2200×4992 RGB
- Temp\opencode\hb_blueprint_qa.png 3000×3269 RGB
- Temp\opencode\hb_elev_qa.png 3000×1482 RGB
- renders\preview\site_a_aerial.png / site_a_entry.png / site_a_pool.png / site_b_aerial.png (all 1280×720)

R10 fixes to verify read well at print scale:
1. ha_el per-run panels tile 2-col grid across sheet; full-width EXT rows centred; schedules ha_el 3-col 412 / hb_el 7-col 517.
2. ha_bp bottom band: segments 2-col + openings legend 3-col, pitch 617, spanning plan width.
3. hb end ticks on 4 horizontal + 2 vertical plot rules (R10-F3).

Pre-declared accepted (verify-and-move-on, do NOT re-report): N arrows above arrowheads; A_bp landing inset + stubs; halo under dim labels; brown treads; ring tags centred + white masking; staggered narrow tags; B_bp arc-vs-rail line-line class; site render items (B green/coverage, occluded veranda, hedge/tree crops, pool sky 21% + pergola over water, step-block shadows, site_b south vertex, full plate aerials); B_el r7.5/fs7.5 + teal fs8.5 print compromise.

R10 audit facts (from r10_audit_notes.md): A chain rails N y258.5 x133→1519; S y1300.5; W x107; E x1545; overall h@224.5 (12.60), v@73 (9.00); BAND y816.5; A landing rect stubs yEnd 218.5 < 224.5. B vertical 18.40 rules x34/x528.8 y90→899.6; hb rules @(268.7/763.5,959.6) 7.85, @(298.4/793.2,977.6) 9.20. B_el 16 frames ox=slot+(800−L)/2, title y38. (SVG units differ from raster px; mapping TBD on first crop.)

## Sheet-scale observations (full-raster reads)
- ha_bp 2200×2543: title TL; landing inset top-centre closed w/ tie stubs + 12.60 rule; N arrow TR; plan centred w/ chains 4 sides; terrace green band; bottom band 3 text cols (segments N/S/W | E/BAND | openings split?) — column pitch/legibility TBD native crops; terrace label centred.
- ha_el 2200×4992: title + 3-col schedule top; 5 full-width rows EXT N/S/W/E/BAND_S; then 2-col grid 9 panels (K_N3,N3_H,H_B2,B2_C1,C1_C2,C1_SUB,C2_SUB,LIV_MS,MB_NOOK) → LAST ROW HAS SINGLE PANEL (MB_NOOK) left col, right cell empty = orphan/half-empty row candidate; big white bottom margin below; chains under panels need collision check vs next-row titles.
- hb_bp 3000×3269: GF+UF side by side; N arrows; vertical 18.40 rules x≈93/1388 native; bottom 7.85/9.20 rules per plan; GF sched 6 lines vs UF sched 17 lines (height imbalance); footer centred; UF plan shorter than GF (white gap under UF before rules).
- hb_el 3000×1482: 27-row schedule 7 cols top; 16 panels 4×4 grid balanced; teal captions; bottom margin ~5%; col pitch even? head-z col gap looked wider — native check.
- site_a_aerial: plate diagonal, margins per accepted; pool+3 pergolas, 2 pavilions, ramp band mid-right; no obvious floats at scale.
- site_a_entry: canopy band mid; 3-storey block TR; foreground hedge crops per accepted; LEFT-edge pergola half-cropped (check if within accepted crop class); canopy plane seam x≈735 check z-fight; tree shadows consistent left-offset.
- site_a_pool: 3 pergolas fg-left w/ benches; step blocks in near water; RIGHT-edge tree cropped (not in accepted list — judge); coping/water joins clean at scale.
- site_b_aerial: 4 bars, pool+court TL, 2 pavilions mid-left; orange speck ≈(622,318) check; south vertex frame touch accepted; otherwise clean at scale.

## Findings log
1. MAJOR ha_el half-empty last grid row: MB_NOOK frame x297-802 (y~4420-4690) alone in left slot; right slot x1391-1908 empty. Fails R10 #1 "no orphaned bottom row". Fix: full-width centred row or pair with a 10th panel.
2. MINOR ha_bp W/E chain rails unticked at ends (x142 y379-1696; x2057 y379-1696) while N/S rails ticked ((177,344-360),(2022,344-360),(177,1725-1731),(2022,1725-1731)); ring reads truncated W/E. R10-F1 residual. Fix: add 4 horizontal end ticks.
3. MINOR hb_bp bottom band: GF sched 6 lines (x263,y2497-2864) vs UF 17 (x1623,y2497-3166); dead white quadrant under GF above footer y3210. Fix: 2-col UF sched or centre GF block.
4. MINOR hb_el schedule col gaps irregular: starts x86/480/985/1478/1905/2410/2895 → gaps 394/505/493/467/505/485. Fix: fixed pitch.
5. MINOR hb_el panel tiling drifts per row: row1 left edges ~200/960/1600/2360 vs row2 ~280/980/1640/2280 vs row3/4 ~280/1000/1640/2480 (drift ≤200px); ha_el uses fixed centred slots. Fix: fixed 4-col grid.
6. MINOR site_a_pool foreground tree hard-sliced at right frame edge (x1245-1280,y340-545), not in accepted crop list. Fix: nudge camera or drop tree.

## Verified clean (verify-and-move-on + fresh)
- N arrows above arrowheads both bp sheets; A_bp landing inset closed + stubs above rule; halo under dim labels; brown treads; ring tags centred; staggered narrow tags.
- hb end ticks: 4 h rules (y2648: 263-1214 GF / 1623-2575 UF; y2698: 263-1377 / 1623-2738) + 2 v rules (x93 y246-2474; x1454 y246-2474) all 2/2 ticks (pixel + crop verified). x1284 = UF west chain rail, x1200-1213 = UF west wall.
- ha_el grid: slots x291-808 / x1391-1908, margins 291/292; panels centred in slots (C2_SUB 441-658, MB_NOOK 297-802, LIV_MS 1397-1902); EXT rows centred 1099.5 (EXTN 343-1856, EXTW/E 559-1640, BANDS 367-1832); chain-to-next-title clearance ~55px, no collisions. Schedule 3 cols 7/7/7 rows aligned, pitch even.
- ha_bp bottom band: cols x133/954/1776 (pitch ~821px = 617 SVG), openings 7/7/7 rows, tops aligned; wall-thickness footnote ends x~802 before col2 (954); col1 aligns west chain rail x~131.
- hb_el schedule rows aligned across 7 cols; 16 panels 4x4 balanced rows.
- Renders zooms: entry canopy seam = roof fold not z-fight; entry left pergola fully in frame; tree shadows consistent; pool pergola posts on lawn/path, step-block shadows terminate at coping (accepted); site_b "speck" = tan bench on path; ramp joins path, pavilion bench attached, court fence clean, SE vertex fascia joins clean; no floats/gaps/z-fighting anywhere.
- Shared design language across 4 sheets + 4 renders: consistent title/chain/ring-tag/teal-caption/green-tint/footer + palette. Coherent.

## Steps
- [init] notes created; dims + R10 context extracted.
- [read1] all 8 artifacts read at sheet scale; observations above.
- [crops1] 37 zoom crops to r11/; ha_el sched/grid, ha_bp band, hb ticks/rules/sched, hb_el sched/grid, render artifact zooms read.
- [measure1] pixel scans: ha_el slot/margin coords; ha_bp band col starts + plan extent; hb rule/rail geometry (x93/x1454 v-rules; x1284 chain rail); hb_el sched col starts; A_bp rail end-tick probes (N/S ticked, W/E not).
- [final] 6 findings (1 MAJOR, 5 MINOR); verdicts: ha_el needs touch; all others ship.


