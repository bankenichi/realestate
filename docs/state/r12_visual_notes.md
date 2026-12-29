# R12 VISUAL QUALITY REVIEW — notes (single source of truth)

Role: subagent visual reviewer. Do NOT fix; report findings with evidence only.
Inputs (R11 fixes landed; regenerated rasters):
- Temp\opencode\ha_blueprint_qa.png 2200x2543 RGBA
- Temp\opencode\ha_elev_qa.png 2200x4088 RGB (was 4992 tall in R11)
- Temp\opencode\hb_blueprint_qa.png 3000x3269 RGB
- Temp\opencode\hb_elev_qa.png 3000x1482 RGB
- renders\preview\site_a_aerial.png / site_a_entry.png / site_a_pool.png / site_b_aerial.png (all 1280x720)

R11 fixes to verify read well at print scale:
1. ha_el per-run 3-col grid (9 panels, 3 full rows) — was MAJOR half-empty last row.
2. Schedules at pitch 412 (ha_el) / 517 (hb_el) closing at right margin — was MINOR irregular col gaps.
3. hb_el panels centred in fixed slots — was MINOR per-row tiling drift.
4. End ticks on all rules both sheets incl. W/E rails (12px dashes) — was MINOR ha_bp W/E unticked.
5. hb band GF block vertically centred vs UF — was MINOR dead white quadrant under GF.
6. ha_bp band 2-col segments + 3-col openings legend — language confirmed.

Pre-declared accepted (verify-and-move-on, do NOT re-report):
N arrows above arrowheads; A_bp landing inset + stubs; halo-under-label; brown treads; centred ring
tags; staggered narrow tags; slide two-leaf glyphs; hb_el panels edges vary by run length (shared
language); hb band GF/UF vertical centring; ha_bp band 2-col/3-col; Great Room label -0.45 m nudge;
B_bp arcs touching chain rails; site renders B green/coverage, occluded veranda, entry foreground
crops, pool sky/pergola, pool step shadows, pool right-edge foliage band = framing vignette,
site_b south vertex at edge, aerial margins; B_el ring/teal type compromise.

## Notes log
- [init] dims confirmed; r11 notes read for context (prior findings 1 MAJOR + 5 MINOR, all claimed fixed).
- [reads] ha_bp + ha_el + hb_bp full-sheet reads; hb_el via sched crop + 2 half crops; 4 renders full reads; 20 crops in r12/.
- [verify R11 fixes] ha_bp W/E rail end ticks present all 4 corners (bp_WN/EN/WS/ES 3x); hb_bp v-rule T-ticks x93/x1454 top+bottom (bp2_* 3x); ha_bp band cols 133/954/1776 pitch 821/822 even (2-col segments + 3-col openings); ha_el sched cols 180/1004/1828 pitch 824/824 even; ha_el grid 3-3-3 full rows, row gutters 96/96/95/96/96/112/112, frame heights equal per row type, slots 108-624/842-1357/1575-2091 centred (margins 108/109 symmetric); hb_el sched starts 87/551/1016/1481/1946/2411/2876 pitch 465 even, closes x2902 (margin 98); hb_el 16 panels 4x4, slot centres constant per column within ±10px (one narrow panel +36px, within accepted centring language); hb_bp band GF text block y2620-3034 centre 2947 vs UF y2620-3240 centre 2930 = centred balance reads well.
- [fresh] hb_bp: GF plot rules cross garden green band on both plans, chains on green legible, teal rotated hall captions legible, void dashed box ok. Renders: shadows consistent, joins clean, no floats; pool/b aerial composition balanced.
- [finding 1] MAJOR ha_el grid col-1 axis labels clipped at left trim: rows 1-2 "head 2.70"->"ad 2.70" (x0-30, y2600-2632 / y3052-3084), "FFL 0.00"->"L 0.00" (x0-30, y2930-2938 / y3382-3390). Row 3 fine (axis x198). Cause: slot-1 left edge 108 leaves 48px axis, label needs ~55px.
- [verdicts] ha_bp ship; ha_el needs touch; hb_bp ship; hb_el ship; 4 renders ship. Clean: hb_bp, hb_el, site_a_aerial, site_a_entry, site_a_pool, site_b_aerial.
