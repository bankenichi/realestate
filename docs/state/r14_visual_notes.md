# R14 VISUAL QUALITY REVIEW — notes (single source of truth)

Role: subagent visual reviewer, independent confirmation pass. Do NOT fix; report findings only.
Context: R13 visual CLEAN (0/0/0). R14 change = GLB node-name byte patch (SHelf->SHELF, same length,
invisible geometry-wise) + no visual changes. Rasters byte-identical to R13 (sizes+mtimes match
r13_visual_notes L23 exactly: ha_bp 101680@07:26, ha_el 88474@07:50, hb_bp 215835@07:50,
hb_el 66863@07:50, renders ~1MB@06:36). Job: fresh-eyes confirmation + catch anything R13 crops missed.

Pre-declared accepted (verify-and-move-on, do NOT re-report):
N arrows; landing inset; halo language; brown treads; ring/stagger tags; ha_el 3-col grid + 70 inset;
schedules pitch 412 (ha_el) / 517 (hb_el); hb_el centred slots; end ticks all rules incl 12px W/E
dashes; ha_bp band 2-col/3-col + legend cols; hb band GF centred; GR nudge -0.45; arcs-rails
line-touch; site renders: B green/coverage, occluded veranda (teak), entry foreground crops, pool
sky/pergola, pool step-shadow speck, pool right-edge foliage vignette, site_b south vertex at edge,
aerial margins/pullback; B_el type compromise; schedule keys/runkeys.

Sheet dims (from R13 notes, reuse): ha_bp 2200x2543; ha_el 2200x4088; hb_bp 3000x3269;
hb_el 3000x1482; renders 1280x720.

## Notes log
- [init] notes created; goal_parity_notes R0-R13 + r13_visual_notes read; pre-declared list extracted
  above. R13 verdicts: all 8 clean, ship. R13 crops covered: grid inset, dedup census corners,
  ha_bp corners+band, all 4 full sheets, all 4 renders. Fresh-eyes plan: full reads + independent
  crops on areas R13 did NOT crop (ha_bp legend/openings rows, ha_el headers/titles, hb_bp legend
  row + UF band, hb_el header/sched col edges, render edge details).
- [full reads] all 8 read at full-sheet/plate zoom: composition, chains, panels, schedules, renders
  read clean at that zoom (no new defects at sheet scale).
- [MARGIN SCAN] PIL non-bg scan vs corner bg (140,152,162): a_aerial bbox (248,186,1238,719) ->
  bottom margin 0; b_aerial bbox (248,160,1214,719) -> bottom margin 0. Row profile 690-719:
  contiguous span at row 719 a: x802-878 (77 px), b: x773-904 (132 px); edges converge ~2.7 px/row
  -> top-face south vertex INTERSECTS at a ~(837,746), b ~(826,768) = BELOW frame (h=720).
  c9/c10 3x crops: visible convergence near bottom is the inner ROAD corner; plate top face +
  hedge/side bands run off the bottom edge. => both aerials: plot boundary exits frame bottom
  MID-RUN (R9 defect class; R9 accept condition "vertex point visible, not cut mid-run" and
  R9-verify "margin at all four corners" (a) NOT met by bytes). FINDING F1.
  a_entry/a_pool bbox fills frame = camera-in-scene framing by design (accepted), not a defect.
- [crops] c1/c2 ha_bp bottom sched L/R, c3/c4 ha_el header+sched, c5/c6 hb_bp GF/UF sched,
  c7/c8 hb_el sched table written to r14\ and read.
- [c1/c2] ha_bp bottom band CLEAN: sums N 12.60 / S 12.60 / W 9.00 / E 9.00 / BAND 12.60 all
  exact; 11 doors + 8 wins + 2 sliders all present; 3-col legend aligned; footnote full width;
  no overprint.
- [c3/c4] ha_el header+sched CLEAN: title/note lines clear; 21 rows (11 D + 8 W + 2 S) in 3 cols,
  gutters even; EXT N title+subline on separate lines; no overprint.
- [c5/c6] hb_bp scheds CLEAN: GF sums N/S 7.85, W/E 14.40, Y930 7.45, X550 4.80 exact; UF sums
  N/S 7.85, W/E 14.40 exact; 13 CHR rows keys all in accepted runkey set; 9.20 plot rule ticked;
  footnote clear; no overprint.
- [c7/c8] hb_el sched table CLEAN: 27 rows legible, cols uniform, no overprint. Apparent
  width-vs-opening mismatch W2-W6 = MY cross-crop misread; hu_b_elevations.py L159 derives
  width = a1-a0 from same parse as opening string -> internal consistency structural. No defect.
- [verdicts] F1 MAJOR: site_a_aerial + site_b_aerial south vertex off-frame (boundary exits
  bottom mid-run) - contradicts R9-verify recorded claims; accept-conditions unmet. All other 6
  artifacts CLEAN. 1 MAJOR / 0 MINOR / 0 BLOCKER.
