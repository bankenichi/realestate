# R9 Visual Quality Review — notes

Task: picky presentation-designer/senior-architect review of 8 artifacts (4 sheets, 4 renders).
Rules: inspect via `read` tool only; PIL crops to Temp\opencode then read. Do NOT fix.
Accepted (do NOT re-report): ha_elev W1 box jamb/roof return band; hb_elev row-3 titles single string;
hb_blueprint brown treads + slide ring tags; ha_blueprint legend 3-col ragged = string lengths;
site renders B green/coverage figures, occluded teak veranda, entry foreground hedge crops.

## Inventory (PIL, 2026-12-28)
- ha_blueprint_qa.png 2200x2543 RGBA
- ha_elev_qa.png 2200x6680 RGB (stacked elevations — read in bands)
- hb_blueprint_qa.png 3000x3269 RGB
- hb_elev_qa.png 3000x1482 RGB
- renders 1280x720 RGBA x4 (site_a_aerial/entry/pool, site_b_aerial)

## Findings log

### ha_blueprint_qa.png full-sheet pass (display 1688x1953, scale .767 -> actual = disp/.767)
- Title top-left "HERO A - OPTION A APARTMENT - PLAN (net 100.4 m2 + terrace 39.0 m2)".
- ORPHAN? isolated fragment top-center: vertical line + 2 horiz lines + "entry landing" label,
  disp ~(590,0)-(880,180) -> actual ~(770,0)-(1150,235). Lines run to sheet top edge (y=0). Suspect cropped/detached inset. VERIFY via crop.
- Dim chains: top (12.60 + segs), left (9.00 + segs, rotated text), right, bottom. Top chain has rotated 0.10/0.10/0.10 tags crowded at 3 spots.
- Plan: pale blue = wet rooms (Kitchen, Bath2, Master Bath, Laundry), cream = rest. Dark poché walls. Red door arcs + red ring tags D1-D11. Windows double-line w/ red W tags. S1/S2 sliders bottom (terrace).
- Terrace pale-green rect below plan w/ label; bottom dim chain sits INSIDE terrace green (disp y~1320) - check contrast/collision.
- Bottom: segment schedule (5 run lines) + 3-col openings legend (accepted raggedness).
- North arrow top-right.
- To verify: orphan fragment, dim-text vs wall proximity, corner joins, slider symbols, ring-tag collisions, legend contrast, terrace label placement.

### ha_blueprint verified (crops in Temp\opencode\ha_z_*.png)
- ORPHAN CONFIRMED: vert lines x=762-763 & 1143-1144, y=0..239; horiz tie y=137; label "entry landing" ~(923-983,190).
  Open rect clipped at sheet top, floats above 12.60 dim line (y~293); left vert passes title band (title dark y41-59 x134-832) through word gap.
- BAND end tags double-printed ghost: L ~(180-205,1093-1105), R ~(2003-2028,1093-1105): "0.20" overprinted w/ offset copy (white pill on poché).
- Cramped rotated narrow tags top chain: ~(528-560,315-362), (805-870,315-362), (1375-1385,..), (1705-1715,..); bottom (1680-1710,1717-1740).
- Legend col starts measured 134/587/1039 -> pitch 453/452 UNIFORM: accepted item verified, moved on.
- Slider S1 = two offset leaf rects + ring tag at junction: matches legend "2 leaves on offset tracks": clean.
- Door D9 swing: hinge dot on jamb, leaf+arc tangent, clean. NE corner joins clean. North arrow clean.
- verdict ha_blueprint: needs touch (orphan + ghost tags).

### ha_elev (bands 0-3) + hb sheets + renders: verified
- ha_elev: scale 121px/m consistent all runs; chains sum correct; ring-tag convention matches bp; caption #666 on #f6f4ef = ~5:1 OK; schedule gutter 573px (cols 180-467 / 1040-1315) = MINOR balance.
- hb_blueprint: D9/D14/D16 doors = two offset solid red bars, NO leaf/arc/hinge (red px scan: D16 bar x2061-2095, no arc px beyond) vs all other doors leaf+arc = MAJOR.
- hb rotated run dims over poché: "1.60" (2276-2290,497-527), "2.10" (2274-2288,816-851), "4.30" (1803-1810,1624-1658) = MAJOR.
- hb east chain staggered tag pairs (1270-1315, 1364-1389/1572-1609/1734-1754) MINOR; 7.85/9.20 rules tickless (262-1207,2646)+(262-1377,2696)+(1650-2597,2632-2693) MINOR.
- hb_elev: col gutters 224 vs 105 px; top margin 12px; in-panel teal dims ~9-10px = MINOR.
- renders: site_a_aerial parcel cropped R/B frame edges (x1280 y400-560; y720 x700-950) + brown chip (1005-1035,575-595) MINOR; site_a_entry CLEAN; site_a_pool composition MINOR; site_b_aerial same crop MINOR.
- cross: north arrow inversion ha (arrowhead over N) vs hb (N over arrowhead); elev templates stacked vs 4x4 grid.

## Verdicts
ha_blueprint needs touch; ha_elev ship; hb_blueprint needs touch; hb_elev ship;
site_a_aerial ship; site_a_entry ship (clean); site_a_pool ship; site_b_aerial ship.


