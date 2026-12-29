# R8 visual QA notes (post-R7-fix visual pass)

Task: judge regenerated rasters as picky presentation designer / senior architect. Findings only, no fixes.
R7 context: 21 findings, 16 fixed, 2 accepted misreads (panel heads flush; site_a_aerial brown chip = AM_*_VERANDA teak veranda half-occluded by neighbour roof, designed).
Accepted deviations: B site green 27.4% / coverage 37.7% flagged in brief §5; occluded veranda accepted.

## Current raster sizes (PIL)
- ha_blueprint_qa.png 2200x2543
- ha_elev_qa.png 2200x6680
- hb_blueprint_qa.png 3000x3269
- hb_elev_qa.png 3000x1482
- renders 1280x720: site_a_aerial, site_a_entry, site_a_pool, site_b_aerial

## ha_blueprint_qa.png (2200x2543)
Native anchors: title (130,48); top chain line y344, values y326-342; N wall band y378-408; interior wall y1038-1052; interior chain line y~1080, values y~1095-1110; south wall y~1620-1660; terrace top line y1667, bottom y2163; bottom chain line y1731, values 1741-1748; schedule text y2248-2448.
- Interior chain y1080: swing arcs + leaf lines cross it at ~native (547,1080),(675,1080),(1452,1080),(1570,1080),(1722,1080); value text clear. R7#1 remains (line/arc crossings, no knock-out). MINOR.
- Entry landing box: bottom edge y~349 merges with N chain line y344 (double-line band); corner extension lines drop onto chain at non-tick x~761 and x~1142; rotated narrow labels 0.40/0.10/0.40/0.10 (x785-870,y326-342) squeezed between box bottom and chain. MINOR.
- Top chain: rotated narrow labels convention OK; W2/D1/W4/W6 tags on opening lines OK (ring masks line).
- Sliders S1/S2 + W8: two offset leaf bars clean, no z-fight; tags ride leaf line - acceptable.
- Schedule: 3 cols start native x~124/590/1046; gap col1-col2 ~41px vs col2-col3 ~237px = uneven (R7#4 remains). Type ~10px/2200. MINOR.
- Right chain: rotated values + ticks clean; boxed 0.20 end labels on wall poché legible.
- Terrace field + centered label fine; north arrow top-right fine; poché corners clean.
VERDICT ha_blueprint: needs touch (3 MINOR).

## ha_elev_qa.png (2200x6680)
- MAJOR EXT W sub-line double-printed (two strings overprinted) native ~(420-565,1337-1352).
- MAJOR W1 opening box overhangs EXT W panel right outline: box jamb x~1544 vs panel edge x~1500, band y~1405-1588.
- MINOR orphaned aux-run fragments in inter-panel whitespace: K_N2 baseline+chain ~(842-1355,3015-3040); C1_SUB ~(973-1398,5190-5240); N3_H/C2_SUB/LIK_SWE same pattern.
- Schedule 2-col OK type ~12px; panels/tags/chains otherwise clean; blank-run panels now say "no openings on this run".
VERDICT needs touch.

## hb_blueprint_qa.png (3000x3269)
- R7 collisions fixed: rotated 0.80 clear of Great Room label (0.80 at x~757 vs label end x~737); D3 arc clear of vertical chain (chain x792, hinge x807); D17/D14 rings concentric on slider bars; heads flush; north arrows consistent.
- MINOR stair teal label over tread lines, no knock-out ~(335-367,1627-1740).
- MINOR stair tread linework brown = unique colour vs shared grey/red/teal language.
VERDICT needs touch.

## hb_elev_qa.png (3000x1482)
- MAJOR row-3 panel titles double-printed (conflicting codes): col1 ~(84-270,995-1005), col2 ~(806-1040,992-1004).
- MINOR schedule: dead gap between 'opening' and 'width' cols (native x~1100-1500); right ~27% of top band empty; type ~10px/3000 = smallest relative type on sheets.
- Grid/panels/chains/teal per-opening labels otherwise clean.
VERDICT needs touch.

## Renders (1280x720)
- site_a_aerial: R7 near-black fascia gone; veranda chip accepted. MINOR plate cropped right (y462-568) + bottom (x721-1087) frame edges (edge-touch counts 107/367).
- site_b_aerial: teal spill fixed. MINOR plate cropped right (y525-605) + bottom (x702-1124) (counts 81/423).
- site_a_pool: step cubes now on basin coping/in water, shimmer gone. MINOR flat empty sky ~y0-200 (~30%).
- site_a_entry: clean; foreground hedge bottom crop + edge trees = intentional framing; mid-frame canopies partially occlude pilotis but read as foreground layering.
VERDICTS: aerial A needs touch; entry ship; pool needs touch; aerial B needs touch.

## FINAL R8 FINDINGS (numbered, severity, artifact, coords, fix)
1 MINOR ha_blueprint (547/675/1452/1570/1722,1080) arcs+leaves cross interior dim chain, no knock-out -> break chain behind arcs.
2 MINOR ha_blueprint (761,344)+(1142,344)+band y344-349 entry-landing box merges N chain, extensions land non-tick, rotated labels squeezed -> lift box / stop extensions.
3 MINOR ha_blueprint schedule cols x124/590/1046 uneven pitch (41 vs 237px) -> equalise.
4 MAJOR ha_elev (420-565,1337-1352) EXT W sub-line double-printed -> dedupe.
5 MAJOR ha_elev (1500-1544,1405-1588) W1 box overhangs EXT W outline -> clip opening to run.
6 MINOR ha_elev aux-run fragments orphaned (842-1355,3015-3040; 973-1398,5190-5240) -> tie to parent panel.
7 MINOR hb_blueprint (335-367,1627-1740) stair label over treads, no knock-out -> knock out or move to empty bay.
8 MINOR hb_blueprint stair treads brown unique colour -> neutral grey.
9 MAJOR hb_elev row-3 titles double-printed (84-270,995-1005; 806-1040,992-1004) -> one title per panel.
10 MINOR hb_elev schedule dead gap x1100-1500 + right 27% empty + smallest type -> equalise columns.
11 MINOR site_a_aerial plate cropped right/bottom (y462-568; x721-1087) -> reframe with margin.
12 MINOR site_b_aerial plate cropped right/bottom (y525-605; x702-1124) -> reframe with margin.
13 MINOR site_a_pool flat sky ~y0-200 dead space -> tighter crop / lower camera.
0 BLOCKER.
