# R7 visual QA notes (visual-only pass; data/geometry covered by R6)

Task: visual review of QA rasters (2026-12-28). Findings only, no fixes.
Rasters: ha_blueprint_qa.png, ha_elev_qa.png, hb_blueprint_qa.png, hb_elev_qa.png (Temp\opencode),
renders: renders\preview\site_a_aerial.png, site_a_entry.png, site_a_pool.png (+ site_b_* if present).

## ha_blueprint_qa.png (HERO A plan, ~1783x1783 raster)
- Title top-left (100,33). North arrow (1475,185). Plan centered; terrace pale-green block y~1165-1490.
- Dim chains: top (y~210-230), left (x~70-95), right (x~1420-1440), bottom terrace (y~1200), interior (y~765-778).
- Observed (to verify with crops):
  1. Interior dim chain (y~765-778) runs full width; door swing arcs (D2 ~x400-485, D3 ~x940-1010, D6 ~x1215-1290) sweep across it -> line/arc crossings + possible text hits ("0.50" @x440, "2.54" @x848?, "0.50" @x1225).
  2. Top chain mixes horizontal + rotated 0.10 labels (conventional, check consistency).
  3. "entry landing" thin-grey outline floats above plan with 12.60 dim; gap to plan reads as orphaned context box (minor).
  4. Bottom schedule type very small (~7px/1783); 3 columns + 2-line segment schedule; left column block x85-560 vs right x745-1000 uneven column widths.
  5. Window/door tag circles (red) sit ON wall lines (e.g. W1 @265,855; D2 @440,735) - check tag vs arc overlap.
  6. Sliders (Living/Dining S, Master S) drawn as thin double-line rects in wall gap - check leaf overlap/z-order.
  7. Wall poché solid dark; corners look clean at this zoom.
  8. Terrace label centered in big empty green field - fine.

## ha_elev_qa.png (HERO A openings sheet, ~612x1783 raster, portrait)
- 13 stacked elevation panels left-aligned x~115-405 (widths vary), ragged right edge; big empty right margin on narrow panels (EXT E, C1_SUB, C2_SUB).
- Panels: EXT N, EXT S, EXT W, EXT E, BAND_S, K_N2, N3_H, H_R2, B2_C1, C1_C2, C1_SUB, C2_SUB, LIK_SWE, MB_NOOK.
- Observed:
  1. K_N2 / N3_H / C1_C2 panels are fully blank (no openings, no tags) - read as empty/orphaned panels; verify these walls truly have no openings (data = R6, visual = looks unfinished).
  2. EXT S sliders: rect with single centre vertical mullion + tag circle on mullion; check leaf convention vs plan (2 leaves on offset tracks).
  3. Dim chains under each panel align to opening edges (spot check EXT N: 2.30/0.50/0.80/1.05/1.45/0.34/0.80/1.20/2.70).
  4. Schedule text 2 columns top, ~4-5px type - smallest type on any sheet; check print legibility vs blueprint schedule.
  5. Panel label block: bold name + 2 tiny sub-lines; sub-line ~4px.
  6. Bottom whitespace after MB_NOOK (~50px) fine; top schedule dense.

## hb_blueprint_qa.png (native 3000x3269)
- Crops confirmed: rotated chain value "0.80" native ~(785-800,1630-1675) overlaps "Great Room + Kitchen" label native ~(671-796,1637-1662). MAJOR.
- D3 swing arc crosses GF interior vertical chain line native ~(826,1477).
- D17 tag ring (centre ~(1890,835), r~18) abuts slider leaf bars native (1842-1940,825-840).
- Stair rotated labels "Stair footprint" + teal dims native (330-370,1604-1742) print over tread lines, no knock-out.
- Heads: GROUND FLOOR native x 271-501 vs UPPER FLOOR x 1326-1556 (UF plan west ~1414): inconsistent alignment + ~2px baseline offset.
- North arrows: GF inside plan bottom-right ~native (1086,1921); UF outside top-right ~native (2286,86); HERO A outside top-right ~(1820,230). Inconsistent.
- GF north wall D1 sectional door: dashed centreline, tag masks dashes mid-symbol (accepted convention, not a defect).

## hb_elev_qa.png (native 2600x2202)
- Schedule table native x 104-897 (34% width); top-right ~65% dead. Type ~8px native = smallest on any sheet.
- 16 panels 3-col grid; Y1190 orphaned bottom-left, right/below empty.
- Door sill teal label sits on opening base line: e.g. native (1031-1066,778-786) over line y~786; N1 (250-283,778-784).
- Convention drift vs HERO A elev sheet: filled pink/blue openings + inline IDs vs outline + red ring tags; slider centre mullion (native (1048,756-786)) vs plan offset-track leaves.

## Renders (1280x720)
- site_a_aerial: ramp fascia near-black native (830-940,350-420); stray brown chip on paving (947-965,478-491); plot cropped at right edge.
- site_a_entry: hedge cropped at bottom edge; cut pergola/ramp wedge at left edge; tree canopies occlude pilotis mid-frame.
- site_a_pool: step cubes on grass/coping seam outside basin native (767-797,339-359),(850-902,356-379),(970-1027,376-399),(1114-1179,399-424); rectangular light shimmer patches on water under cubes; top ~40% empty sky.
- site_b_aerial: bottom-right row + paving cropped at frame edge; teal bands at south end of grey pad native (227-275,272-295) read as water spilling onto pad.
- site_b_entry.png does NOT exist (checked glob of renders/preview).

## VERDICTS (all needs touch; 0 blockers, 1 major)
ha_blueprint / ha_elev / hb_blueprint / hb_elev / site_a_aerial / site_a_entry / site_a_pool / site_b_aerial.

