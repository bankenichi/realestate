# R13 VISUAL QUALITY REVIEW — notes (single source of truth)

Role: subagent visual reviewer. Do NOT fix; report findings with evidence only.
Inputs (R12 fixes landed; regenerated rasters):
- Temp\opencode\ha_blueprint_qa.png / ha_elev_qa.png / hb_blueprint_qa.png / hb_elev_qa.png
- renders\preview\site_a_aerial.png / site_a_entry.png / site_a_pool.png / site_b_aerial.png

R12 fixes to verify read well:
1. ha_el grid inset: ox = 70 + col*343.3333 + (343.3333-L*S)/2. Verify col-1 z-axis labels
   ("head 2.70"/"FFL 0.00") fully on-sheet rows 1-2 + grid balance (gutters 85, right margin ~118).
2. B sheets line-dedup (hb_bp 68 / hb_el 86 redundant boundary-tick keys removed, endpoint-normalised
   key +dasharray). Verify nothing visible vanished: tick/witness presence per rail, corner joins.

Pre-declared accepted (verify-and-move-on, do NOT re-report): N arrows; landing inset; halo language;
brown treads; ring tags; staggered tags; ha_el 3-col grid w/ 70 inset + schedules 412/517; hb_el
centred slots; end ticks all rules (W/E = 12px dashes, zoom before reporting); ha_bp band 2-col/3-col;
hb band GF centred; Great Room nudge; arcs touching rails; all site-render accepts in goal_parity
notes R11-R12 triages (B green/coverage, occluded veranda, entry foreground crops, pool sky/pergola,
pool step shadows, pool right-edge foliage vignette, site_b south vertex, aerial margins); B_el type
compromise; schedule keys.

## Notes log
- [init] dims/rasters confirmed present (sizes: ha_bp 101680 B 07:26, ha_el 88474 07:50, hb_bp
  215835 07:50, hb_el 66863 07:50, renders ~1 MB 06:36). r12_visual_notes + goal_parity R11/R12
  triage read: R12 verdicts were "only ha_elev needs touch"; renders verified clean R11+R12.
- [dims] ha_bp 2200x2543 RGBA bbox x80-2131 y41-2426; ha_el 2200x4088 bbox x100-2115 y61-3888;
  hb_bp 3000x3269 bbox x64-2738 y7-3240; hb_el 3000x1482 bbox x86-2901 y25-1399; renders 1280x720.
- [rails] ha_bp: N rail y344 x177-2022, S y1731 x162-2037, W x97 y378-1697, E x2057 y379-1697;
  inner V groups x1715-1729 (y344-1731), x1993-2022 (y344-2400); band rows y1668-1697, band zone
  y1740-2426. ha_el grid zone y2380-3920: H rows y2500/2613/2936/2953/3065/3388/3405/3517/3840/3857
  (span x105-2115); single V x1428 y375-3420. hb_bp: frame top y175 x264-2673, bottom y2698-2700
  x263-2738; v-rules x92-94 y246-2474, x1453-5 y13-3234; right V groups x2550-2573 y175-2700,
  x2645-6 y247-2700; band zone y2700-3240. hb_el: H rows y582/689 x264-2752, y714 x290-2751,
  y807/913/914 x324-2889, y939 x351-2888; sched rows y1256/1364 x336-2652.
- [verify R12#1 ha_el inset] el_gridfull + el_gridL1/L2 read: 3-3-3 full rows; col-1 "head 2.70"/
  "FFL 0.00" fully on-sheet rows 1-2 (labels start x~98, margin ok); panel cols left edges ~223/912/
  1598 pitch 689/686, widths 518/515/516, gutters ~171 even; right margin 86 vs left 98 balanced;
  narrow C2_SUB centred in slot (centred-slot language intact). FIX READS WELL.
- [verify R12#2 dedup] census: hb_bp all 7 H rails + v-rules x93/x1454/x2645 end ticks BOTH ends
  (x1454 runs y246-2474, ticks 51/51 at both ends; earlier bottick=0 was probing y2700 = wrong end);
  bbp_NW/NE/SW/SE + midvT read: ticks/witnesses present, wall corners join clean L, N arrow ok.
  hb_el: dim-chain ticks once per boundary on all 4 corner crops (bel_railL1/L2/R1/R2); panel borders
  plain rects by language; dashed grey continuation right of panel edge consistent. NOTHING VANISHED.
- [ha_bp corners] bp_NW/NE/SW/SE read: W/E rail end ticks all 4 corners (12px dashes visible at 2.5x),
  wall corner joins clean, band dim chain ticks ok. bp_band read: Terrace label centred, teal usable
  dim, schedule 2-col segments + 3-col openings, margins ~130/130 balanced.
- [fresh full] ha_bp full: landing inset + 12.60 chain, all 4 chains ticked, party-wall 0.20 chips
  symmetric L/R, wet/dry fills consistent, terrace band + schedule balanced. hb_bp full: GF/UF plans,
  GF sched block centred vs UF extent, legend row full width, chains+witnesses per rail, corners clean.
  ha_el full: sched 3-col, EXT N/S/W/E + BAND_S run panels w/ z-chains + ticked chains, 3-3-3 grid;
  left rail aligned via axis/chain column, right edges vary by run length = accepted language.
  hb_el full: sched 7 cols x 27 rows, 4x4 centred panels, dim-chain ticks once per boundary, dashed
  continuation language consistent, titles/teal/ring type compromise as accepted.
  Renders: a_aerial composition/shadows clean; a_entry foreground framing accepted, no artifacts;
  a_pool coping/steps/pergola joins clean, speck = accepted step shadow; b_aerial south vertex at
  edge accepted, shadows consistent, no floats.
- [verdicts] R12#1 READS WELL (inset+balance); R12#2 nothing vanished (census + crops). 0 BLOCKER /
  0 MAJOR / 0 MINOR. Clean: ha_bp, ha_el, hb_bp, hb_el, site_a_aerial, site_a_entry, site_a_pool,
  site_b_aerial. All ship.
