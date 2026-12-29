# Site B re-layout notes (task: 40 units, plot 172x76, hero slot clear)

Task: re-layout Option B site in `blender/orchestrator/site_b_build.py` ONLY. No other file may be
modified (hu_*, export_viewport_glb.py, web_viewer/, blueprints/, goal_parity_notes.md,
feasibility_brief.md, site_a_build.py read-only for parity).

## Read log (extract-on-read)

### site_b_build.py (v02, full read 2026-12-28)
- Old: PLOT 160x70; MW=7.85 MD=14.40 F2F=3.0 ROOF_Z=6.0; UNITS_PER_ROW=9 -> 36 units.
- Old Y bands: front=(64,70) lane1=(58,64) row1=(43.6,58) spine=(34.4,43.6) row2=(20,34.4)
  lane2=(14,20) rear=(0,14). BANDS x: (2,76),(84,158); CONN_ROAD (77,14,83,64).
- Row orientation logic: mirror=False (R1) garage faces +Y/north, entry faces south (spine);
  mirror=True (R2) rot pi -> garage faces south, entry faces north (spine). KEEP this logic.
- place_unit(row_x0,row_y0,i,mirror): ux=row_x0+i*MW; mirror -> loc=(ux+MW,row_y0+MD,0) rot pi.
- Row furniture: PARTY_* walls at boundaries i=0..UNITS_PER_ROW (x=wx-0.10..wx+0.10, z 0..ROOF_Z);
  ROOF_%s%d slab rx0..rx1 z[6.0,6.25]; PARA_* 4 parapets z[6.25,6.65]; ROOF_G gravel inset;
  per-bay APR_ (garage apron 0.8 deep) + WKW_ walkway (2.2 long) on garage side.
- Prototypes: U_N_* garage facade at y=MD (garage door x[0.8,3.5], entry x[4.6,5.5], win x[5.9,7.2]);
  U_S_* entry facade at y=0 (door x[5.6,6.5], win x[1.2,2.8]); balcony slab y[-1.2,0.05] z[3.05,3.2].
  NOTE: balcony sticks out 1.2 m from entry facade. R1 entry faces spine (-Y): balcony y 47.6-1.2..;
  R2 rot180: balcony sticks into spine (+Y) too. Balcony z 3.05..4.31 (above ground, no z-fight).
- pavilion(): 2-tuple loop `for sx, sy in (("S", y0 - 0.03), ("N", y1 + 0.01)):` — ALREADY matches
  site_a_build.py (lines 439-464 of A == lines 326-354 of B). Byte-identical confirmed by read.
- Metrics old: building_footprint 4219.4 (homes 4069.4 + pavilions 150), coverage 37.7%, green 27.4%.
- Landscape old: hedges W/E 0.6 wide full depth; tree spots 8; trunk proto cone r 0.14->0.09 d2.8;
  canopy uvsphere r1.6 loc z3.6; SPN_CAN uvsphere r1.5 scale (1,1,0.85).
- Cams old: AERIAL (250.4,-90.9,118.6)->(80,35,0) 35mm; STREET (80,82,6)->(80,50,2) 30;
  SPINE (40,38.5,2.2)->(74,38.5,1.6) 28; AMENITY (60,17,5)->(40,7,0.5) 32.

### site_a_build.py (read-only parity reference)
- pavilion() at lines 439-464: identical to B's (verified above). Do not touch.
- Tree clamp pattern (R18): filter spots to plot bounds minus canopy radius + hero-slot exclusion.

### docs/site_b_metrics.json (old state)
- 36 units, coverage 37.7%, green 27.4%, program_flag explains 36-vs-40 (needs 163 m > 160 plot).

### export_viewport_glb.py (read-only, lines 14-76)
- HERO_OFF B = (101.375, 20.0, 0.06) "band2 R2 unit 2, garage south to lane2" — matches task slot.
- Interim purge deletes: name.startswith("U_M_2_"), or exact PARTY_R21_02, PARTY_R21_03, ROOF_R21,
  ROOF_G_R21. => NEW NAMING MUST AVOID those prefixes or export would delete west-band bay-2 units:
  units named U_{M,N}_{R21-style tag}_{bay}, e.g. "U_M_R21_02" (does NOT start with "U_M_2_").
  Hero-row roof split named ROOF_R21_W/_E (exact-name purge no longer matches) — overlap gone at source.
- Brief lane lock (feasibility_brief.md L43,58-62): 6.0 m lanes, front street 6.0 m, connector >=8 m.
  Task's explicit bands use 5 m lanes / 6 m connector / 5 m street. Task invariants do NOT list lane
  width; task says its bands govern ("re-fit roads/lanes/... to the new bands"). DECISION: follow task
  bands exactly, flag deviation in metrics + notes for review.

## Decisions / locked dims (task-governed)
- PLOT_W=172 (extend east), PLOT_D=76 (extend north). Plot area 13,072 m2.
- 40 units = 2 bands x 10 bays x 2 floors. Homes footprint 40*7.85*14.4 = 4,521.6 m2 -> 34.6% of plot.
- HERO slot FIXED world (101.375, 20) footprint x[101.375,109.225] y[20,34.4]: east band, row2, bay 2.
  Must exclude: U_M_* protos bay2, PARTY at boundaries 2 and 3, ROOF/PARA split around slot.
  APR_/WKW_ (paths) allowed to continue through hero bay (gate: only U_M/PARTY/PARA/ROOF excluded).
- Y bands (task proposal, south->north): rear (0,11) | lane2 (11,16) | strip2 (16,20) |
  row2 (20,34.4) | spine (34.4,47.6) | row1 (47.6,62) | strip1 (62,66) | lane1 (66,71) | street (71,76).
- X bands: W hedge (0,1.175) | W band (1.175,79.675) 10 bays | connector (79.675,85.675) 6m |
  E band (85.675,164.175) 10 bays (bay2=hero) | E side strip (164.175,172).
- Pavilion rects stay inside rear strip with roof/fascia overhang (+1.05) inside plot:
  GYM (90,2.1,100,9.9), COWORK (106,2.1,116,9.9) [veranda y0-2=0.1 >= 0].
- Coverage metric: task arithmetic = homes-only 34.6% (pavilions reported separately).

## User ruling (follow-up, 2026-12-28): no plain whites
Apply EXACTLY in MAT_DEFS (site_b_build.py), every other hex as-is, no geometry changes:
- "M_STUCCO":   ("E8DCC8", 0.85, 0.0, 1.0)   (was F2EDE4) — walls off-white
- "M_CONCRETE": ("CFC9BC", 0.80, 0.0, 1.0)   (was D8D3C8)
- "M_PAVING":   ("A39B8D", 0.85, 0.0, 1.0)   (was A8A296)

## Build plan v03 (locked dims, all inside plot 172x76)
- Bands: BANDS x (1.175,79.675),(85.675,164.175); connector (79.675,11,85.675,71);
  street (0,71,172,76); lane1 y(66,71); lane2 y(11,16); strips y(16,20)/(62,66).
- Rear strip y(0,11): VISITOR (4,2,14,7) 4 stalls; ADA (14,2,19,7) 2 stalls; POOL (26,2.4,46,10.4)
  20x8; DECK (22,0.6,50,11); ranchos (56,5.5),(64,5.5); DOG (68,1,78,11); GYM (90,2.1,100,9.9);
  COWORK (106,2.1,116,9.9) veranda y(0.1,2.1) — pavilion fascias/roof (+1.05) all inside y[0,11].
- Spine y(34.4,47.6): paths y(40.3,41.8) W/E + crossing over connector; trees y=44.0 (canopy r1.5
  -> y 42.5..45.5, clear of path 41.8 and R1 balcony 46.4); benches y(37.5,38.0).
- Rows: rx0=bx0 (band==row length). Hero row R2 band1: skip U bay2, skip PARTY boundaries 2+3,
  roof/parapet/gravel split _W x[85.675,101.375] / _E x[109.225,164.175]. APR/WKW/GDN continue
  through hero bay (paths allowed). Naming: U_{M,N}_{R<tag><bi>}_{bay} (clears export purge
  prefixes U_M_2_*/exact PARTY_R21_02/03/ROOF_R21/ROOF_G_R21); PARTY_<tag>_%02d; ROOF_<tag>{_W,_E}.
- Garages vs strips: R1 apron x[gx+0.8,3.5] y[62,62.8] (door world x aligned, non-mirror);
  R2 apron x[gx+4.35,7.05] y[19.2,20] (mirror door world x = gx+[4.35,7.05] — FIXES old misalign).
  GDN garden patch 2.6 wide on gravel z[0.02,0.045]; WKW entry-side walks 1.4x2.2 z=0.03.
- Landscape: hedges W (0,0,0.6,71) E (171.4,0,172,71); west path (0.6,0,1.175,71) z0.03;
  east strip gravel (164.175,0,171.4,71) z0.02; trees: spine row + (167.7,12/34/58) + connector
  pits (82.675,18/64); species B = cone canopy M_FOLIAGE2 3F7349 (i%2==1); clamp CAN_R=1.95.
- Cams: AERIAL (277,-103,133)->(86,38,0) 35; STREET (86,88,6)->(86,56,2) 30;
  SPINE (8,41.05,2.2)->(78,41.05,1.6) 28; AMENITY (58,15,5)->(34,6,0.5) 32.
- Metrics: coverage = residential 4521.6/13072 = 34.6%; pavilions (156) + paved (~5800) reported;
  green ~19.8% -> deviation flag (task requires report only). Lane-width deviation vs brief flagged.
- Dog fence z0 raised 0.0 -> 0.02 (amenity base rule). Pavilion body z0=0.0 is INSIDE byte-locked
  pavilion() — left as-is (bottom face hidden, no visible z-fight; site A shipped identical).
- Expected paved breakdown: roads 2790 + paths ~259 + strips 1570 + Wpath 40.8 + Estrip 555.6 +
  aprons 86.4 + walks 114.4 + vis/ADA 75 + deck 291.2 + ranchos 20.5 ≈ 5802 -> green ≈ 2592 (19.8%).

## Gate results
### Gate 1 — SITE_QUICK dry run + probe (2026-12-28)
- Build: no Python errors; METRICS_B coverage 34.6% (<=35) green 23.4% (reported, deviation flag set);
  UNITS 40; PLOT 172x76; saved master; objects=1888. Paved actual 5331.5 (est was high: aprons/walks
  partly inside strips not double-reg... actual breakdown moot; green 3062.9).
- Probe (%TEMP%\opencode\site_b_probe.py, blender --background --python):
  PROBE_MESHES 1883; BAYS_INSTANCED 39 (R21_02 absent = hero slot); OUT_OF_PLOT 0; HERO_HITS 0; PASS.
- Note: first run's harness "Exit code 1" was a pipeline artifact (Select-Object -First); clean re-run
  EXIT=0 (site_b_quick.log).

### Gate 2 — full build + renders (5 build passes; camera iterations)
- Final renders (renders/preview/, 1280x720, Cycles OPTIX 40spl): site_b_aerial.png, site_b_street.png,
  site_b_spine.png, site_b_amenity.png. All read with `read` tool + 3 zoom crops (aerial x3, amenity x3).
- Aerial: 4 rows + spine + rear amenity core + street all read; backyard strips = gravel with per-bay
  green garden squares; east side strip + hedges visible; nothing floating/intersecting. ACCEPT.
- Street: garage facades onto private strips, garden squares, connector tree pit + cone species. ACCEPT.
- Spine cam iterations: (8,41.05,2.2)/28 -> canopy blob; (12,..)/28 blob edge; (12,..)/24 still edge
  (canopy is a radius-1.4 sphere: nearest edge at atan(1.54/5)=17 deg < half-FOV at 24mm 36.9 deg);
  FINAL (12,41.05,2.4)/32: near pit out, corner canopy = edge framing (accepted as photographic framing).
- Amenity cam iterations: v02-style NE angle showed visitor stalls as confusing slats at grazing angle;
  (66,-6,7.5)/26 rancho roof = "table" foreground; (58,-10,8)/22 rancho corner bottom-right;
  FINAL (70,-10,10)/24: both ranchos = mid-ground pergolas (posts+roof+shadow), pool centered,
  loungers near side, stalls + row2 facade context. LOCKED after 4 passes (diminishing returns).
- Palette ruling applied: M_STUCCO E8DCC8 / M_CONCRETE CFC9BC / M_PAVING A39B8D; all other hexes as-is.

### Gate 3 — hero slot free of row massing
- Probe on final master: PROBE_HERO_HITS 0 (U_M_/U_N_/PARTY_/PARA_/ROOF* vs x[101.375,109.225] y[20,34.4]).
- Gapchk probe: ROOF_R21_W x[85.675,101.375], ROOF_R21_E x[109.225,164.175], parapets split to match;
  gap = 7.85 m exactly at slot. Throwaway top-down ortho render (%TEMP%\opencode\hero_topdown.png):
  empty slot ground, hero WKW apron + GDN square present, spine path/benches/trees aligned. PASS.
- Bays instanced 39 (R21_02 absent) + hero slot = 40 units. PROBE_OUT_OF_PLOT 0. PROBE_RESULT PASS.

## Final figures (docs/site_b_metrics.json)
- Plot 172 x 76 = 13,072 m2 (1.31 ha). Units 40 (2 bands x 10 bays x 2 floors). Homes footprint
  4,521.6 m2 -> coverage 34.6% (<= 35 target). Pavilions 156 m2 reported separately. Paved 5,331.5 m2.
  Green 3,062.9 m2 = 23.4% (deviation flag vs 35% target reported, per task "report only").
- Files touched: blender/orchestrator/site_b_build.py (only source file), docs/state/site_b_notes.md,
  build outputs (master_opt_B_condo.blend, docs/site_b_metrics.json, renders/preview/site_b_*.png).
  No-touch list respected (hu_*, export script, web_viewer/, blueprints/, briefs, site_a_build.py read-only).
- Known deviations (flagged in metrics, not fixable without renegotiating locks): 5 m lanes / 6 m
  connector / 5 m street vs brief 6 m / >=8 m; green 23.4% < 35% target; pavilion body z0=0.0 inside
  byte-locked pavilion() (bottom face hidden, no visible z-fight; site A identical).