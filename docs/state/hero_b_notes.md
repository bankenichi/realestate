# Hero Unit B — build notes (single source of truth per AGENTS.md read discipline)

Task: Option B hero unit, structure-only. Deliverables: `blender\work\hu_b.blend`,
`blueprints\opt_B\hero_b_room_schedule.json`, `hero_b_plan_ground.svg`, `hero_b_plan_upper.svg`,
7 PNGs in `renders\preview\` (hu_b_plan_ground/upper, north_street, south_patio,
interior_living, garage_integration, dollhouse). 2560x1440 16:9 target, Cycles OPTIX,
32-64 samples, denoise, PNG 16-bit. p2b (fitout) EXCLUDED from build — decorator agent later.

## Read log (one read per file; extract here, never re-read source)
- hu_b_p1.py (304 ln) — READ 2026-12-27: constants, materials, helpers, design data, structure.
- hu_b_p2a.py (236 ln) — READ 2026-12-27: walls/openings, doors/windows units, garage door,
  stair, guards, terrace/patio/site. `box_rot` DEFINED here line 5 (no NameError risk;
  concat order p1 -> p2a -> p2c -> p3 is safe).
- hu_b_p2c.py (13 ln) — READ 2026-12-27: 2 UF partitions + garage/foyer threshold seam.
- docs/state/hero_b_state.md — read earlier (104 ln): §5.1 line 70 camera list, §6 binding
  rounding/stair/void rules, deliverable names, reply contract. NOT re-read since.

## Extracted: p1 constants (locked, 0.1 m granularity per §6)
- F2F=3.00, CLR=2.70, SLAB2=(2.70,2.98) [top lowered so 20 mm UF finishes seat on slab],
  ROOF=(5.70,5.90), PAR_TOP=6.65, PAR_S=6.45, EAVE_S=-1.60, EAVE_N=11.40.
- Exterior 7.60 x 11.00; interior X[0,7.20] Y[0,10.60]; footprint X[-0.20,7.40] Y[-0.20,10.80].
- Origin (0,0,0) = interior SW corner @ GF FFL z=0; +X east, +Y north (street), +Z up.
- Output paths: BLEND_OUT=blender\work\hu_b.blend; SCHED_OUT=blueprints\opt_B\hero_b_room_schedule.json;
  SVG_G/SVG_U=blueprints\opt_B\hero_b_plan_ground.svg / hero_b_plan_upper.svg.
- QA list + qa(ok,msg) helper; collections C_HERO/C_LC/C_BLUE (05/06/07 suffixes).

## Extracted: rooms R (key: floor, name, rect, mat, net?, cat) — areas = w*h exact
GF: garage (0,5.00,5.90,10.60) 33.04 non-net; foyer (6.00,9.10,7.20,10.60) 1.32;
hall_g (6.00,5.00,7.20,9.10) 5.06; lobbyA (0,0,1.00,1.00) 1.00; lobbyB (1.10,0,2.10,3.20) 3.30;
stair_g (0,1.00,1.00,5.00) 4.00; bed1 (2.20,0,4.10,3.20) 6.08; bath1 (4.20,0,6.50,3.20) 6.90;
hall_m (1.10,3.30,4.60,4.90) 4.95; study (4.70,3.30,7.20,4.90) 4.50.
UF: living (0,0,7.20,4.90) 35.28 main rect (floor re-tiled minus voids; strip sum 23.02);
dining_ext (3.40,4.90,5.40,6.50) 3.20; living_strip (5.40,4.90,7.20,5.40) 1.08;
hall_u (0,5.00,3.40,6.70) 5.78; master (0,6.80,3.40,10.60) 14.44; mbath (3.50,8.50,5.30,10.60) 3.78;
wic (3.50,6.60,5.30,8.40) 3.24; bed2 (5.40,5.40,7.20,10.60) 9.36.
Outdoor: terrace (0,-1.60,7.20,-0.20) 10.08 -> 10.1; patio (0,-3.20,7.20,-0.20) 21.60 -> 21.6.
NET1=37.96, NET2=62.20, NET=100.16 -> report "100.2 m2" (+/-0.5 PASS). Checker v3 PASSED zero
ERR/WARN. Garage 33.04 -> "33.0". Living 27.12 checker (no soft warning).

## Extracted: stair + voids (§6 final, applied)
- ST_RISER_MS=[176]*9+[177]*8 = 3000 mm exact, delta 1 mm <= 10 legal. ST dict: x0=0,x1=1.00,
  y0=1.00,y1=5.00, risers=17, treads=16, tread_d=0.25, width=1.00. riser_h key REMOVED.
- ST_TOPS cumulative [m]: [0]=0.176 ... [15]=2.823 (tread 16 top), [16]=3.000 (FFL).
- Headroom: worst 2.172 m @ tread 3 (mixed-riser actual) / 2.171 (checker uniform model)
  -> state "2.2 m >= 2.0 m PASS". State-file literal example 16x176+1x177=2993 does not sum
  (deviation noted; ours sums exactly).
- Voids: STAIR_OPEN (0,1.70,1.00,5.00); VOID_V1 (4.70,3.30,7.20,4.90); VOID_V4 (4.20,0,6.50,2.20).
  VOIDS2F list. Guards re-butted: STAIR_E X[1.00,1.02], STAIR_S Y[1.68,1.70], V4_N Y[2.20,2.22].

## Extracted: openings data (for SVG + QA)
DOORS (name, kind, wall, a, b, z0, z1, mat): ENTRY_MAIN N 6.10-7.10 0-2.10 ipe;
GARAGE_FOYER X590 9.00-9.90 0-2.10 teak; PATIO Slob 1.20-2.00 0-2.10 teak; BED1 X210 2.10-3.00;
BATH1 Y320 4.60-5.50; MASTER Y670 2.30-3.20 z3.00-5.10; MBATH X340 9.00-9.90; WIC X340 6.90-7.80;
BED2 X530 5.50-6.30 (UF doors z3.00-5.10 teak).
GARAGE_OPEN: north sectional a=0.30 b=5.50 z0=0 z1=2.30 (4 panels + teak accent).
WINDOWS (name, wall, a0, a1, z0, z1, kind): S_BED1 2.40-3.90 0.90-2.40; S_BATH1 4.50-6.10
0.90-2.40; CLERESTORY_BATH1 S 4.50-6.20 3.80-5.30; SLIDER_S_LIVING S 1.20-4.10 3.00-5.50 slider;
N_MASTER 0.60-2.70 3.90-5.40; N_MBATH 3.80-4.80 4.60-5.40; N_BED2 5.70-6.90 3.90-5.40;
GLASS_GARAGE_SEAM X590 10.00-10.50 1.00-2.10 seam.
Wall thickness: ext S/N 0.20 (y -0.20..0 / 10.60..10.80); party W/E x -0.20..0 / 7.20..7.40;
partitions 0.10.

## Extracted: object-name inventory (hide rules / SVG source)
- Structure: HUB_SLAB_GROUND, HUB_FLOOR_G_*/INFILL_A..I, HUB_SLAB_MID(+_CUTn), HUB_FLOOR_U_*,
  HUB_FLOOR_U_LIV_A..K, HUB_FLOOR_U_INFILL_*, HUB_CEILING_G (2.68-2.70, cut over voids),
  HUB_CEILING_U (5.68-5.70), HUB_SLAB_ROOF*, PARAPET_N/S/E/W, HUB_PARTY_WALL_WEST/EAST.
- Walls: HUB_WALL_EXT_SOUTH/NORTH (z0-5.90, openings baked), HUB_PARTITION_G_* (0-2.70),
  HUB_PARTITION_G_STUDY_S/N, HUB_WALL_CHASE_G, HUB_WALL_G_MID_NORTH, HUB_PARTITION_U_* (3.00-5.70),
  p2c: HUB_PARTITION_U_WIC_S, HUB_PARTITION_U_BED2_S, HUB_FIX_THRESHOLD_GARAGE_FOYER.
- Doors: HUB_DOOR_<name>_{JAMB1,JAMB2,HEAD,LEAF}. Windows: HUB_WINDOW_*/HUB_SLIDER_*/
  HUB_CLERESTORY_*/HUB_GLASS_GARAGE_SEAM _{J1,J2,SILL,HEAD,GLASS,MULL}.
- Garage door: HUB_GARAGE_DOOR_FRAME_L/R/H, _PANEL_0..3, _ACCENT.
- Stair: HUB_FIX_STAIR_TREAD_01..16, _STRINGER, _HANDRAIL, _POST_*.
- Guards: HUB_FIX_GUARD_STAIR_E/S, _V1_S/W/N, _V4_N/W/E (z_base 3.00), HUB_TERRACE_GUARD_S.
- Terrace: HUB_TERRACE_SLAB (2.80-2.98), _FINISH (2.98-3.00), _POST_W/E, _GUARD_S.
- Patio: HUB_PATIO_PAVING (-0.15..-0.05), _LAWN, _LAWN_EDGE.
- Site: HUB_SITE_GROUND X[-6,13] Y[-7,16] top -0.25, _PLANTER_N/_PLANTER_EDGE, _DRIVE,
  _WALK_ENTRY, _STREET Y[13.60,16.0], _CURB, _SHRUB_0..5, _TREE_TRUNK/_TREE_CANOPY.

## Extracted: materials M keys (p1)
stucco, conc_l, conc_bf, teak, ipe(#4F3A2A), glass, glass_br, terr, paver, asphalt, soil, grass,
foliage_d/m/s, metal_b, metal_k, oak, quartz, cabinet, uph, uph2, teal, white_p, mirror, porcel,
epoxy, lamp(emit #FFD9A0 estr 6.0), screen, appl, linen, car. NO "amber". mkmat(name,hx,rough,
metal,trans,ior,alpha,emit,estr); _hex(h)->sRGB/255 tuple.

## Extracted: helper signatures
box(name,x0,y0,z0,x1,y1,z1,mat,coll=None); cyl(name,cx,cy,z0,z1,r,mat,coll=None,seg=20);
cut(target,cutter) [EXACT, removes cutter]; wall(name,x0,y0,x1,y1,z0,z1,mat,openings=(),coll=None)
[openings=(x0,y0,z0,x1,y1,z1)]; room(key,fl,name,x0,y0,x1,y1,mat,net,cat); rarea(k);
box_rot(name,cx,cy,cz,sx,sy,sz,mat,ang_x=0.0,coll=None) [p2a]; door_frame_leaf(name,axis,fixed,
a,b,z0,z1,t_wall,mat_leaf,coll=None); window_unit(name,axis,fixed,a0,a1,z0,z1,t_wall,kind,coll);
guard(name,x0,y0,x1,y1,z_base=3.00,h=1.05,glass_mat=None).

## p3 design decisions (LOCKED — write hu_b_p3.py from this, no re-reads)
1. Lighting (art_direction_spec crisp_daylight): Sun elev 58 deg, energy 4.0 W/m2, color #FFF3E0;
   azimuth keyed PER CAMERA: 40 deg clockwise from camera view dir (0 deg = sun behind camera;
   beam azimuth = cam_az + 40; sun.rotation_euler=(radians(32),0,radians(-beam_az)); never site
   north). Nishita sky: sun_disc OFF, sun_elevation 58 deg, air 1.0, dust 0.5, ozone 1.0.
   Fill: one 6x6 m area light camera-left 4 m out, energy = 0.3 x sun energy x light area (~43 W),
   #E9F0F4, aimed at cam target. Bounce card: 10x10 m thin box #F5EFE4 rough 0.9, ground level,
   8 m to camera RIGHT (out of frustum), exterior passes only (hidden: plans, interior, garage).
   Dollhouse exception: bg strength x1.6, sun energy 3.0.
   Recessed discs: M["lamp"] cylinders r=0.06, flush in ceilings, GF 6 + UF 6 (<=20% accents).
2. Color mgmt (shot-list footer): view_transform 'AgX' (guarded), exposure 0, gamma 1,
   sample_clamp_indirect 10.0, OIDN denoise (use_denoising=True, denoiser OPENIMAGEDENOISE,
   guarded quality attrs), PNG color_depth '16'. Samples 48 (32-64 band), 2560x1440;
   OPTIX GPU if available else CPU fallback 32 samples @ 960x540.
3. Cameras (all in C_LC, named HUB_CAM_*):
   - PLAN_G / PLAN_U: ORTHO top-down rot (0,0,0), z=60, centered on unit, ortho_scale fitted to
     context rect (ground: incl patio+drive+street edge; upper: unit+terrace+street).
   - NORTH_STREET (SH-B-EXT-01): 35 mm, loc ~ (24.8, 26.6, 1.6) [30 m from first garage bay
     (1.6,10.8), NE 3/4, garage door right third, east facade recedes left], look-at unit with
     +2 deg pitch up. SITE PLANE ENDS Y=16 -> add HUB_BG_CONTEXT_GROUND backdrop plane
     X[-60,60] Y[-60,80] top z=-0.26 (below site top -0.25, no z-fight), grass mat, in C_BLUE,
     visible all passes EXCEPT never in plan ortho frame (it is; fine, reads as lawn context).
     DEVIATION: row-rhythm/55-70% width framing assumes a row of units; single hero unit ->
     subject ~25-35% frame width at 30 m; rig distance kept per shot list, documented.
   - SOUTH_PATIO: 35 mm, SW 3/4, loc ~ (3.6-0.707*18, 5.4-0.707*18, 1.6) = (-9.1,-7.3,1.6),
     look-at (3.6,2.0,2.2) slight +1 deg; shows south+west facades, terrace over patio.
   - INTERIOR_LIVING: 24 mm, loc (0.35,0.40,4.50) [UF FFL 3.00 + 1.5 eye], look-at (4.2,3.4,4.1)
     toward slider/dining; kitchen run zone I x2.15-4.65 y3.3-4.0 (2F) informs aim (no fitout).
   - GARAGE_INTEGRATION: 28 mm, loc (0.80,5.80,1.55) inside garage, look-at (5.90,9.50,1.50)
     toward seam glass (X590 Y10.0-10.5) + foyer door (X590 Y9.0-9.9); garage door left of frame.
   - DOLLHOUSE (SH-DOLL-B-01): 50 mm, horiz dist 34 m from unit center (3.6,5.3), height 26 m,
     down-angle atan(26/34)=37.4 deg ~ 37 deg spec, azimuth SW (225 deg): loc (-20.4,-18.7,26),
     look-at (3.6,5.3,0.3). Cut walls at 1.30 m above GF FFL, cut faces ipe. GROUND FLOOR ONLY.
     DEVIATION: spec describes 2-3-unit row; single unit modeled (flag in report).
4. Hide rules (name substring + Z rule; skip CAMERA/LIGHT types and HUB_BG_/HUB_LIGHT_ names):
   - PLAN_G: hide if min_z >= 2.60 AND name has no "STAIR" (stair kept whole, seen from above);
     also hide TERRACE, GARAGE_DOOR (keep opening), windows z0>=2.6 (slider/clerestory/N UF wins).
   - PLAN_U: hide if name has ROOF/PARAPET/CEILING_U or min_z >= 5.60; keep SLAB_MID (UF floor),
     keep terrace, keep stair (arrival visible through STAIR_OPEN), keep site.
   - NORTH/SOUTH/GARAGE/INTERIOR: show all except HUB_BG excluded? (bg visible always); hide
     nothing else. PLAN passes hide HUB_BG? No — bg is ground; in top ortho it reads as lawn. Keep.
   - DOLLHOUSE: hide Z-rule (min_z>=2.60, skip STAIR) + TERRACE + WINDOWS + GARAGE_DOOR parts +
     guards; then CUT with ipe cutter box X[-0.30,7.50] Y[-0.30,10.90] Z[1.30,8.0] applied to
     HUB_WALL_*, HUB_PARTITION_*, HUB_DOOR_* (GF doors only: skip z0=3.0 names), HUB_GARAGE_DOOR_*,
     HUB_FIX_STAIR_* (keeps cutter, applies per object, delete after). Cut faces get ipe via
     EXACT boolean material transfer from cutter.
5. Order: build -> lights/cams/discs -> self-QA -> schedule JSON -> SVGs -> SAVE .blend (full
   model, nothing hidden/cut) -> renders (dollhouse LAST, destructive cut after save) -> rename
   frame-suffixed outputs to exact state-file names.
6. Self-QA: recompute NET from R rects (==100.16), garage==33.04, terrace==10.08, patio==21.60,
   stair sum==3000 mm, headroom>=2.0, object count, NaN scan (all mesh verts finite), zero-volume
   scan (bbox dims > 0), adjacency (garage-foyer door on X590 wall between rooms; entry on N;
   slider S; stair within STAIR_OPEN projection). Print PASS/FAIL via qa().
7. Schedule JSON: meta (project, option, units, orientation, net 100.2, gross?, garage 33.0,
   terrace 10.1, patio 21.6, levels, stair {risers_mm, tread_m, headroom_m "2.2"}, voids,
   deviations[], p2b_excluded note), rooms[] {key,floor,name,rect 0.1m,area_0.1m2,cat,net},
   openings summary, cameras list, renders list. Areas rounded 0.1 (garage 33.04->33.0 etc).
8. SVG: A3 landscape 420x297 mm sheets, white bg, 0.35 mm border inset 10 mm (#274B6D),
   5 mm light grid (#5B7A99 ~0.15 opacity) in plan area, plan 1:75 centered (>=15 mm margins),
   title block bottom-right (project/sheet/scale/date/net/STRUCTURE-ONLY note), north arrow,
   scale bar. Walls from scene bboxes (ext/party fill #274B6D cut w2; partitions #5B7A99 w1.25);
   door symbols (white gap + leaf + arc), window symbols (white gap + 2 lines), room labels
   name+area 0.1m2 + w x h dims, halo text (white stroke paint-order), overall dim lines with
   ticks + horizontal text, stair tread lines + UP arrow, terrace dashed on ground sheet,
   voids dashed + labels on upper sheet. Palette #274B6D/#5B7A99, dash 4-3, opacity 60-75%.
9. Render outputs: filepath base+"_rf", write_still, then os.replace(base+"_rf0001.png", final).
   Names EXACT: hu_b_plan_ground.png, hu_b_plan_upper.png, hu_b_north_street.png,
   hu_b_south_patio.png, hu_b_interior_living.png, hu_b_garage_integration.png, hu_b_dollhouse.png.

## Deviations register (for final report)
- D1 State-file stair example 16x176+1x177=2993 does not sum to 3000; used 9x176+8x177=3000 exact.
- D2 Living area vs soft 28-34 target: hard net cap + voids give checker living 27.12 (no soft warn).
- D3 bath1+laundry combined in one room; bed1 flex 6.08 m2.
- D4 garage->patio side door omitted (no legal exterior path).
- D5 SH-DOLL-B-01 spec row of 2-3 units vs single modeled unit.
- D6 EXT-01 row-rhythm/55-70% framing assumes row; single unit at 28-34 m rig -> smaller subject;
   camera moved per pairing rule "move camera and document" (backdrop ground added for horizon).
- D7 Kitchen-island deviation moot (structure only). p2b EXCLUDED entirely (never ran).
- D8 SVG sheet size/scale not specified in spec -> chose A3 1:75 (ASSUMPTION - VERIFY LOCALLY).
- D9 Bounce-card/fill placement "camera-left/right" interpreted literally per pass (ASSUMPTION).

## Status log
- 2026-12-27: §6 edits applied to p1/p2a; checker v3 PASSED (NET 100.16, zero ERR/WARN).
- 2026-12-27: p1/p2a/p2c re-read per orchestrator directive; box_rot confirmed defined (p2a:5).
- NEXT: write hu_b_p3.py -> concat p1+p2a+p2c+p3 -> hu_b_build.py -> headless run -> iterate
  (max ~6) -> view 7 renders (read tool) -> verify JSON/SVG -> state doc DONE -> final report.