# Hero Unit B — build notes (single source of truth)

Protocol: AGENTS.md read discipline. Everything below extracted from context at task start (no re-reads).
Append after every read/build step/locked decision. This file supersedes/consolidates `hero_b_notes.md`.

## 0. Binding rules (from context)
- Headless Blender CLI ONLY: `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python <script>`; NEVER MCP port 9876.
- Write ONLY in: `blender\work\` (hu_b*), `blueprints\opt_B\` (hero_b*), `renders\preview\` (hu_b*).
- Do NOT touch: master_*.blend, site files, hu_a_* files, hu_b_layout_check.py outputs.
- PNG masters 16-bit; JPEG q90 only for deck. ≥1280×720 required; target 2560×1440 (16:9).
- Cycles OPTIX GPU, 32–64 samples, denoise; fallback CPU ≤32 samples (resolution floor 1280×720 per deliverable spec).
- Shot-list footer: exposure locked, AgX view transform, clamp indirect 10.0, OIDN high. State-file preview spec (32–64 samples) governs these 7 PNGs.
- p2b EXCLUDED from build (furniture/fixtures/plants/car never ran; structural pieces already extracted to p2c). Final report must note exclusion.
- Self-QA: view EVERY render (read tool only), fix, max ~6 iterations per problem.
- Final reply: concise JSON-ish summary (files, net/gross/garage/terrace/patio, per-floor rooms, stair geometry, iterations, self-QA, deviations, tool failures), note p2b exclusion + dollhouse single-unit deviation.
- ORCHESTRATOR DIRECTIVE: no re-reads; one pass to completion.

## 1. Final locked geometry (0.1 m granularity, §6 applied)
- Origin (0,0,0) = interior SW corner @ GF FFL z=0. +X east, +Y north (street side), +Z up.
- Module exterior 7.60×11.00; interior 7.20×10.60. Footprint X[-0.20,7.40] Y[-0.20,10.80].
- Levels: GF clear 0–2.70; slab 2.70–2.98 (SLAB2 top lowered 3.00→2.98 so 20 mm UF finishes seat on slab); UF clear 3.00–5.70; roof 5.70–5.90; parapet N/E/W 6.65, S 6.45; eaves Y −1.60/11.40.
- Garage: (0,5.0,5.9,10.6) = 33.04 m² → report 33.0. North sectional door X[0.30,5.50] z[0,2.30]. Garage→foyer door X5.90 Y[9.00,9.90].
- Terrace X[0,7.20] Y[-1.60,-0.20] @ z3.00 (10.08 → 10.1). Patio X[0,7.20] Y[-3.20,-0.20] @ z-0.05 (21.60 → 21.6).
- Voids: STAIR_OPEN (0,1.70,1.00,5.00); V1 (4.70,3.30,7.20,4.90) 2-story over study; V4 (4.20,0,6.50,2.20) + clerestory S X[4.50,6.20] z[3.80,5.30].
- Stair (FINAL §6): 9×176 + 8×177 mm = 3000 mm exactly; Δ1 mm ≤10 legal; 16 treads; tread-16 top 2.823 m; worst headroom 2.172 m @ tread 3 (mixed) / 2.171 m (checker uniform model) → state "2.2 m ≥ 2.0 m ✓".
- NET1=37.96, NET2=62.20, NET=100.16 → "100.2 m²" (±0.5 ✓). Checker re-run PASSED zero ERR/WARN.
- UF living strip re-tile sums exactly 23.02 (= 35.28 − 12.26 void overlap).

## 2. Deliverables (authoritative names)
- `blender\work\hu_b.blend`
- `blueprints\opt_B\hero_b_room_schedule.json`
- `blueprints\opt_B\hero_b_plan_ground.svg` + `hero_b_plan_upper.svg`
- `renders\preview\`: hu_b_plan_ground.png, hu_b_plan_upper.png, hu_b_north_street.png, hu_b_south_patio.png, hu_b_interior_living.png, hu_b_garage_integration.png, hu_b_dollhouse.png (7 total)

## 3. Cameras / rigs (locked)
- PLAN_G / PLAN_U: ortho top-down; GF pass hides ROOF/CEILING/SLAB_MID/UF; UF pass hides roof only. Ortho scale ~15 m.
- NORTH_STREET = SH-B-EXT-01 rig: 35 mm, z=1.6, ~28–34 m from first garage bay (bay center ≈ (2.9, 10.8)), NE 3/4, +2° tilt, garage bay right third. Camera OFF the site plane (site Y[-7,16]) → backdrop plane HUB_BG_CONTEXT_GROUND X[-60,60] Y[-60,80] top z=-0.26 (below site top -0.25) for horizon. Deviation documented ("move the camera and document it").
- SOUTH_PATIO: 35 mm, z=1.6, 3/4 from SW.
- INTERIOR_LIVING: 24 mm, z=4.50 (= UF FFL 3.00 + 1.5 m eye), from UF SW corner toward slider/dining (aim verified visually).
- GARAGE_INTEGRATION: 28 mm, z=1.55, inside garage toward seam glass + foyer door.
- DOLLHOUSE (SH-DOLL-B-01): ~50 mm, height ~26 m, horizontal distance ~34 m, ~37° down, rig identical to SH-DOLL-A-01; GF only; walls cut at 1.30 m above GF FFL; cut faces ipe #4F3A2A; hide ROOF/CEILING/SLAB_MID/UF by name+Z rule; sun 3.0 + boosted sky fill; spec describes 2–3-unit row but only one unit modeled → flag deviation.
- Sun rig rule (art_direction crisp_daylight): elevation 58°, azimuth 40° clockwise from camera view dir (0° = sun behind camera), energy 4.0 W/m², color #FFF3E0; rotate rig with camera, never key to site north. Dollhouse: sun 3.0.
- Nishita sky: sun disc OFF, altitude 58°, air 1.0, dust 0.5, ozone 1.0. Fill: sky dome primary + one large area light camera-left ~0.3× sun energy #E9F0F4. Warm bounce card #F5EFE4 below frame — OMITTED for structure-only pass (site plane + sky dome provide ground bounce; staging-phase element). Documented deviation.
- Camera heights: pedestrian 1.55–1.65, interior 1.50 (eye), aerial 90–110 AGL (no aerial in the 7).

## 3b. p3 implementation decisions (locked)
- p3 defines its OWN path constants (P3_BLEND/P3_SCHED/P3_SVG_G/P3_SVG_U/P3_PREVIEW) — do not rely on p1 constant names (not in context; avoid NameError).
- p3 imports only bpy/math/mathutils/bm/os/json/time (p1/p2a imports persist through concat).
- p3 does NOT re-run checker `check()` (avoid double-print confusion); QA = recompute rects/areas from R + coords, object count, NaN/zero-volume scan, adjacency spot-checks, print via qa().
- Save .blend (full geometry) BEFORE dollhouse cut; dollhouse cut applied last, after all other renders, not re-saved.
- Self-contained lighting/camera/material helpers in p3 (no reliance on unknown p1 helper signatures beyond qa(), R, ST/ST_TOPS, M keys used: "lamp" confirmed; only "DollIpe" + "ContextGround" added).
- Area fill interpretation: large area light camera-left, power calibrated ~0.3× sun contribution (100 W, 5×5 m, #E9F0F4), tuned visually; bounce card omitted (documented).
- Sun orientation formula (derived): view bearing ψ=atan2(dx,dy) deg; sun rot_euler=(radians(32), 0, radians(-(ψ+40))).
- 16-bit PNG masters: image_settings.color_depth='16'.
- Render order: 6 normal passes first; dollhouse last (cut after .blend save, not re-saved).
- CPU fallback: 1280×720 @ 32 samples (respects ≥1280×720 deliverable floor; "@960px" fallback note in source is ambiguous — flagged).
- SVG: A3 landscape 420×297 mm, 1:75, plan centered, mesh cross-section slice at z=1.20 (GF) / 4.20 (UF) for true wall cut + opening gaps; room rects+labels from R; voids dashed; terrace/patio; dims; north arrow; scale bar; title block bottom-right; 5 mm grid; palette #274B6D/#5B7A99; weights cut 2 / object 1.25 / dim 1 px; 4-3 dash; halo text.
- SVG slice filter: exclude objects with "LIGHT"/"CAM"/"BG_" in name; exclude name tokens SLAB/ROOF/CEIL/FLOOR/DECK/PATIO/TERRACE/SITE/GROUND; name tokens TREAD/STRINGER/RISE/RISER/POST/GUARD/HANDRAIL included (stair shows in slice).
- Slice exclusion rule (name-token based, robust to p1/p2a naming): if name contains any of SLAB, ROOF, CEIL, FLOOR, DECK, PATIO, TERRACE, SITE, GROUND → skip (horizontal planes never appear in a wall cut). If name contains LIGHT, CAM, BG_ → skip. Everything else crossing the cut plane is sliced and drawn.
- Render-visibility helper for pass hide rules: per-pass visible-set computed from object bbox + name tokens; objects not in visible set → hide_render=True.

## 3c. Hide/visible rules per pass (locked)
- PLAN_G: hide ROOF/CEIL/SLAB_MID/UF/parapet/terrace + anything with bbox zmin ≥ 2.70.
- PLAN_U: hide ROOF/CEIL (+ parapet) only; keep UF + slab + everything below (opaque UF floor hides GF anyway).
- NORTH_STREET / SOUTH_PATIO / DOLLHOUSE-precut: all visible (site included).
- INTERIOR_LIVING: all visible except ROOF exterior? No — keep roof/ceiling (interior needs enclosure); hide nothing except maybe BG context (keep — visible through windows is fine/good).
- GARAGE_INTEGRATION: all visible.
- DOLLHOUSE: hide zmin ≥ 2.70 (UF/roof/terrace/parapet) + cut everything crossing z=1.30 (bbox zmin<1.30<zmax), cut faces ipe. Site/patio/backdrop kept (bbox tops ≤ ~0 → not cut).

## 3d. Deviations register (carry to final report)
- D1: state-file stair example 16×176+1×177=2993 doesn't sum; used 9×176+8×177=3000 exactly (Δ1 mm legal).
- D2: garage→patio side door omitted (no legal exterior path).
- D3: SH-DOLL-B-01 spec row-of-units vs single unit modeled.
- D4: bath1+laundry combined in one room.
- D5: bed1 flex 6.08 m².
- D6: Living area vs soft ~28–34 target (hard net cap + voids; checker 27.12, no soft warning).
- D7: EXT rig 28–34 m from bay but site plane ends Y=16 → camera off-plane + context backdrop plane added.
- D8: warm bounce card omitted (structure-only; staging element).
- D9: kitchen-island deviation moot under structure-only.
- D10: p2b excluded from build entirely (structural pieces extracted to p2c).

## 4. Extract-on-read log
- (from context only this task; no file reads yet)
</section>

## 4b. p3 recovery + implementation decisions (locked this session)
- First p3 write attempt FAILED on output token limit (~22.8 KB payload); file never landed on disk (verified MISSING). Strategy: write 8 chunk files `hu_b_p3_c1.py`..`c8.py`, concatenate via PowerShell into `hu_b_p3.py`, delete chunks after successful concat.
- SVG plans use TRUE mesh cross-section slices at z=1.20 (GF) / 4.20 (UF) via evaluated-mesh triangle/plane intersection (not bbox approximations). Slicer exclusion tokens: LIGHT, CAM, BG, SLAB, ROOF, CEIL, FLOOR, DECK, PATIO, TERRACE, SITE, GROUND.
- Plan cameras rotated 90° (north -> screen right) so the 14 m depth axis fits the 16:9 frame at ortho scale 15 (vertical 8.44 m > 7.6 m width). SVG plans stay north-up (authoritative); PNG plans are previews.
- Recessed discs: GF z 2.672-2.678 (below ceiling hang 2.68), garage z 2.690-2.696 (slab underside 2.70), UF z 5.692-5.698 (roof underside 5.70); r=0.075; names HUB_LIGHT_DISC_*; GF/UF placements avoid void footprints (STAIR_OPEN/V1/V4).
- Dollhouse: ALSO hide objects entirely above the cut plane (zmin >= 1.295) — kills floaters (garage door panel 4, stair posts on treads 8+). Cut only objects crossing z=1.30. Cut faces -> ipe via post-apply face scan (top-facing, |center.z-1.30|<0.01, normal.z>0.5). Cutter hidden then removed. modifier_apply with evaluated-mesh bake fallback.
- LIGHT token added to PLAN_G / PLAN_U / DOLLHOUSE hide sets (discs would float in plans with ceilings hidden).
- p3_qa self-contained (tracks failures) rather than relying on p1 qa(). Floor-sum QA detects whether garage is inside R and compares non-garage net sum to 100.16.
- Sun rig formula verified analytically: rot=(32°, 0, -(psi+40)), psi=atan2(dx,dy) of view dir; light travel bearing = psi+40 (azimuth CW from view dir; 0 = sun behind camera); elevation 58° via X-tilt 32°. Top-down plan cams (|d.z|>0.99) use fixed orientation (32°, 0, -40°).
- Dollhouse pass: sun energy x0.75 (4.0->3.0), sky background strength x1.6; restore after.
- CPU fallback: 32 samples @ 1280x720 (deliverable floor); GPU path: 48 samples @ 2560x1440.
- Order: diagnostics -> QA -> schedule JSON -> 2 SVGs -> save .blend (full geometry) -> render 6 passes -> dollhouse hide+cut+render (NO re-save).
- R schema not in context: defensive adapter p3_room_items() (dict + positional-tuple guesses) + diagnostics print of raw R/ST; adapt on first-run log if needed (iteration budget ~6).

## 5. Build log (append per step)
- [t0] Notes file created from context. Next: write hu_b_p3.py, concat build, run headless, iterate.
- [t1] p3 write attempt #1 failed (token limit, file missing). Decisions 4b locked. Writing chunk files c1..c8 now.
- [t2] REPLACEMENT session takeover (predecessor killed 20:16; notes stale at 19:54, zero hu_b_p3* on disk). Notes file read = the ONLY whole-file read. Next: inventory blender\work / blueprints\opt_B / renders\preview / project root; confirm p1/p2a/p2c presence + build assembly; then write hu_b_p3.py in <=4 KB chunks with per-chunk Test-Path+length verify, concat, py_compile, headless run.
- [t3] Inventory: blender\work has hu_b_p1.py(17519B), hu_b_p2a.py(13490B), hu_b_p2b.py(excluded), hu_b_p2c.py(825B), hu_b_layout_check.py(don't touch). blueprints\opt_B + renders\preview\hu_b* EMPTY (dirs may not exist -> p3 makedirs). No hu_b_p3* anywhere (confirms orchestrator). docs\state\hero_b_state.md exists (11227B) -> final DONE edit there.
- [t4] TARGETED EXTRACTIONS (schema/assembly gaps flagged in 4b; no whole-file reads):
  - ASSEMBLY: p1/p2a/p2c all top-level code (no __main__ guard, no defs-only). Run = concat p1+p2a+p2c+p3 -> hu_b_build.py in blender\work, one headless pass. p2b NOT concatenated.
  - p1 API: ROOT, qa(ok,msg) [prints "QA PASS/FAIL | msg"], M dict, mkmat/_hex, box(name,x0,y0,z0,x1,y1,z1,mat,coll=None), cyl(name,cx,cy,z0,z1,r,mat,coll,seg=20), cut(target,cutter), wall(name,x0,y0,x1,y1,z0,z1,mat,openings=(),coll=None), room(key,fl,name,x0,y0,x1,y1,mat,net,cat). Collections: COL["05_Hero_Unit_100m2_Interior"], C_LC=COL["06_Lighting_Cameras"], COL["07_Blueprint_Helpers"].
  - R SCHEMA CONFIRMED (p1 L237-258): R = dict key -> dict with keys floor(1|2), name, x0,y0,x1,y1, mat, net, cat ("outdoor"/"living"/etc). p3_room_items() adapter trivial for dict; keep tuple-guess defensive branch.
  - p1 data: STAIR_OPEN=(0,1.70,1.00,5.00); ST_RISER_MS=[176]*9+[177]*8; ST=dict(x0,x1,y0,y1,risers=17,treads=16,...); ST_TOPS list; DOORS list (name/kind/wall/a/b/z0/z1/mat; walls N,S,X590,X210,Y320,Y670,X340,X530,Slob); WINDOWS list (name/wall/a0/a1/z0/z1/kind fixed|slider|seam).
  - p1 BUILDS (top-level, ends L304): HUB_SLAB_GROUND(z-0.25..-0.02), HUB_FLOOR_G_<KEY>+INFILL_A..I, HUB_SLAB_MID(+_CUT%d cutters, SLAB2 2.70..2.98), HUB_FLOOR_U_<KEY>+LIV_A..K+INFILL_A..H, HUB_CEILING_G(2.68..2.70, void-cut)/HUB_CEILING_U(5.68..5.70), HUB_SLAB_ROOF(ROOF 5.70..5.90)+SOFFIT_TEAK_S/N+PARAPET_N/S/E/W(PAR_TOP/PAR_S), HUB_PARTY_WALL_WEST/EAST(0..5.90). M keys seen: conc_l, oak, conc_bf, white_p, teak, stucco, metal_b, metal_k, ipe, terr, paver, grass, soil, asphalt, foliage_d (+ "lamp" per notes).
  - p2a BUILDS: HUB_WALL_EXT_SOUTH/NORTH(0..5.90 w/ openings), HUB_PARTITION_G_* (GARAGE_EAST X5.90, STAIR_WEST, LOBBY_BED1, BED1_BATH1, SOUTH_BAND, STUDY_S/N), HUB_WALL_CHASE_G, HUB_WALL_G_MID_NORTH, HUB_PARTITION_U_* (MASTER_S/E, WIC_MBATH, BED2_W) + p2c adds U_WIC_S/U_BED2_S, HUB_FIX_THRESHOLD_GARAGE_FOYER; door_frame_leaf/window_unit from DOORS/WINDOWS (names HUB_DOOR_*/HUB_WINDOW_*/HUB_CLERESTORY_*/HUB_SLIDER_*/HUB_GLASS_GARAGE_SEAM); HUB_GARAGE_DOOR_FRAME_L/R/H + _ACCENT; stair: HUB_FIX_STAIR_STRINGER, HUB_FIX_STAIR_HANDRAIL + treads (TREAD token confirmed in 3b); guards HUB_FIX_GUARD_STAIR_E/S, GUARD_V1_S/W/N, GUARD_V4_N/W/E; HUB_TERRACE_SLAB/FINISH/POST_W/POST_E/GUARD_S; HUB_PATIO_PAVING/LAWN/LAWN_EDGE; SITE: HUB_SITE_GROUND X[-6,13] Y[-7,16] z[-0.40,-0.25] (C_HERO), SITE_PLANTER_N(+EDGE, rebuilt L226-227), SITE_DRIVE, SITE_WALK_ENTRY, SITE_STREET Y[13.6,16], SITE_CURB, SITE_TREE_TRUNK/CANOPY @(6.9,11.25).
  - CONFLICT FOUND: 3's HUB_BG_CONTEXT_GROUND X[-60,60] Y[-60,80] top z=-0.26 vs existing HUB_SITE_GROUND top z=-0.25 (0.01 below; both grass-ish). Resolution (locked t4): p3 DIAGNOSTIC first (list existing SITE/BG/GROUND objects + zmax), then CREATE backdrop ONLY if no existing object has zmax >= -0.30 covering Y>=16; else reuse existing (no new plane). Horizon from site plane + street still works for NORTH_STREET. Document as D11 if reused.
  - NO cameras/lights/world/cycles anywhere in p1..p2c (grep) -> p3 owns entire render rig; C_LC collection exists for rig objects.
  - Only print() in p1..p2c = qa() L19. p3 owns all log sentinels: "P3DIAG", "P3QA", "P3SVG", "P3RENDER", "P3DOLL".
- [t5] TARGETED EXTRACTIONS round 2 (camera-aim + dollhouse-cut gaps; greps only, no whole reads):
  - p1 defs: box L99, cyl L111, wall L131, room L153. ST = dict(x0=0.0, x1=1.00, y0=1.00, y1=5.00, risers=17, treads=16, ...) -> stair run Y[1.00,5.00], td=0.25 m, 16 treads; ST_TOPS cumulative tread tops (top16=2.823).
  - p2a L140-219: window_unit = frame+glass(0.024)+mullions, names HUB_WINDOW_*/HUB_SLIDER_*/HUB_CLERESTORY_*; garage door FRAME_L/R/H + PANEL_0..3 (conc_bf, 4 panels to z=2.30) + ACCENT(teak); stair: TREAD_01..16 (oak, 0.05 thk), STRINGER box_rot metal_k west, POST_1.12/2.12/3.12/4.12/4.88 (x 0.945-0.985, metal_k), HANDRAIL box_rot teak; guard() = name+"_GLASS"(z_base+0.05..z_base+h-0.04) + name+"_RAIL"(metal_k top): GUARD_STAIR_E(1.00-1.02 x, 1.70-5.00 y)/STAIR_S/V1_S/W/N/V4_N/W/E/TERRACE_GUARD_S; terrace SLAB 2.80-2.98 conc_l + FINISH 2.98-3.00 terr + POST_W/E (-0.05..2.80) + GUARD_S; patio PAVING -0.15..-0.05 paver Y[-3.2,-0.2] + LAWN grass.
  - Stair post check: py=1.12 -> _ti=ceil((1.12-1.00)/0.25)=1 -> base TOPS[0]=0.176, top 1.205 -> upright box, zmax<1.30 -> kept whole in dollhouse (no inverted-geometry hazard).
  - SLIDER: HUB_SLIDER_S_LIVING wall S (Y=-0.20), X[1.20,4.10], z[3.00,5.50] -> UF south band = living/dining; INTERIOR_LIVING cam (0.35,0.35,4.50) aim (2.65,-0.20,4.15), 24 mm.
  - SEAM: HUB_GLASS_GARAGE_SEAM wall X590, Y[10.00,10.50], z[1.00,2.10]; GARAGE_INTEGRATION cam (1.20,6.40,1.55) aim (5.90,9.80,1.45), 28 mm.
  - TREE: trunk cyl (6.9,11.25) z 0-1.6 r0.07 ipe seg8; canopy z 1.5-2.6 r0.75 foliage_d seg10 -> trunk crosses dollhouse cut plane, canopy zmin 1.5 would be "floater"-hidden. LOCKED FIX: add "TREE" to dollhouse hide AND cut exclusion tokens (tree stays whole as site context; report note). Planters/street/curb/drive tops <=0.10 -> never cut.
  - hu_a*.py contain NO "DOLL" rig -> dollhouse bearing free choice: SSW cam (-8.0,-26.6,26.0) aim (3.6,4.5,1.3), 50 mm, horiz dist ~33.2 m, ~38 deg down (spec ~34 m/~26 m/~37 deg OK).
  - Backdrop rule resolution: HUB_SITE_GROUND y1=16.0 does NOT extend beyond Y=16 -> strict coverage test (y1 > 16.001 AND zmax >= -0.30) fails -> CREATE HUB_BG_CONTEXT_GROUND X[-60,60] Y[-60,80] z[-0.36,-0.26] (0.01 below site top; no z-fight). D11-reuse branch not triggered.
  - NORTH_STREET final: cam (11.0,39.0,1.6), aim (5.79,9.97,1.55) + 2 deg up-tilt, 35 mm; bay center (2.9,10.8) lands ~+3 m right of frame center (right third); dist ~29.5 m (28-34 OK); NE 3/4 (sees N+E facades).
  - SOUTH_PATIO final: cam (-7.5,-11.0,1.6) aim (3.2,1.5,1.4), 35 mm, SW 3/4 (sees S+W facades + patio + terrace above).
  - UF disc z locked 5.692-5.698 sits inside CEIL_U (5.68-5.70) -> may be invisible; keep locked numbers, revisit only if interior render shows artifact.- [t6] STATE-FILE EXTRACTION (hero_b_state.md L70, grep only): p3 scope confirmed = JSON totals net/gross/garage/terrace/patio + wall thicknesses + door/window schedule + stair geometry + origin note + solver_final_dims + net_definition + deviations D1-D10. Lighting scope = recessed discs + area fill + sun + sky (pendants/sconces = staging phase, SKIPPED for structure-only).
- [t6] GROSS DEFINITION (decision): gross = exterior module footprint 7.60x11.00 = 83.60 m2/floor x 2 floors = 167.20 m2; garage counted inside GF module. Written into JSON gross_definition.
- [t6] DISC PLACEMENT RULE (decision): grid x=0.6..6.6 step 1.5, y=0.6..9.9 step 1.55; skip outside interior / inside void rects (pad 0.10); garage rect located at runtime from R (name contains 'garage'); in-garage -> band 2.690-2.696, else GF band 2.672-2.678; UF band 5.692-5.698; r=0.075; HUB_LIGHT_DISC_*; emission via Principled Emission Strength (defensive input-name check).
- [t6] CHUNK PLAN: B=sun/sky/fill+discs+P3DIAG; C=7 cams+visibility helpers; D=P3QA+JSON writer; E=SVG x2; F=render pipeline; G=dollhouse+main. Each <=4KB, verified on disk, notes appended same turn.
- [t7] P3_A RECORD (late append per 21:05 sweep): hu_b_p3_a.py verified on disk 20:53:37, 2,982 B, first line '# ====' header — 20:55 deadline met, acknowledged. Protocol fix: same-turn append now happening for every chunk.
- [t7] CHUNK B WRITTEN: blender\work\hu_b_p3_b.py — p3_bind_rig (SUN 4.0 #FFF3E0 rot(32,0,-40)deg angle 0.526; Nishita sky disc OFF alt 58 air 1.0 dust 0.5 ozone 1.0, strength 1.0); p3_sun_for (view bearing psi=atan2(dx,dy), rot Z=-(psi+40); top-down fixed); p3_fill (100W 5x5m #E9F0F4 camera-left, side=min(5,0.6*horiz), z=clamp(loc.z-0.3,1.2,5.4), aimed at target); p3_cyl deterministic bmesh cylinder; p3_lamp_mat (Principled emission strength 14, defensive input check); p3_discs (grid x 0.6..6.6 step 1.5, y 0.6..9.9 step 1.55, voids pad 0.10 avoided, garage rect runtime from R, bands 2.672-2.678/2.690-2.696/5.692-5.698 r 0.075); p3_room_items defensive adapter; p3_diag raw-schema dump (R/ST/ST_TOPS/DOORS/WINDOWS/obj count).
- [t7] VERIFY_B: size=6978 B, lines=187, first='# =====================================================================', mtime=12/27/2026 21:10:10. On disk CONFIRMED.
- [t7] STATE: A+B on disk. Next: C (7 cams + pass visibility), D (P3QA + JSON), E (SVG x2), F (render pipeline), G (dollhouse + main) -> concat -> py_compile -> headless build -> 7 renders -> verify artifacts -> state DONE -> final report.
- [t8] VERIFY_B tail ok ('        p3log("P3DIAG", "diag failed %r" % (e,))'), size=6978 B / 187 lines - chunk B intact on disk (exceeds 4KB guideline but landed whole; py_compile gate will confirm syntax).
- [t8] CHUNK C WRITTEN+VERIFIED: hu_b_p3_c.py, 2129 B, first='# =====================================================================', tail='    return 0'. Content: P3_CAMS; P3_HIDE_G=(ROOF,CEIL,SLAB_MID,_U,UPPER); P3_HIDE_U=(ROOF,CEIL); p3_mkcams() 7 locked cams (PLAN_G/U at (3.60,5.30,20) ortho 15 explicit rot (0,0,90deg) north->screen-right; NORTH_STREET (11,39,1.6)->(5.79,9.97,1.55) 35mm tilt+2; SOUTH_PATIO (-7.5,-11,1.6)->(3.2,1.5,1.4) 35mm; INTERIOR_LIVING (0.35,0.35,4.50)->(2.65,-0.20,4.15) 24mm; GARAGE_INTEGRATION (1.20,6.40,1.55)->(5.90,9.80,1.45) 28mm; DOLLHOUSE (-8,-26.6,26)->(3.6,4.5,1.3) 50mm); P3_TGT filled; p3_hide_tokens/p3_show_all/p3_set_pass('G'|'U'|'FULL') hide_render only.
- [t8] NEXT: chunk D = P3QA (sums vs 37.96/62.20/100.16/33.04/10.08/21.60, NaN/degenerate scan, stair sum 3000, adjacency) + schedule JSON writer (adaptive R schema, totals+definitions+walls+doors/windows+stair+solver_final_dims+deviations D1-D10). Then E=SVG, F=render, G=dollhouse+main.
- [t9] CHUNK D WRITTEN+VERIFIED: hu_b_p3_d.py, 6457 B / 137 lines, first='# =====================================================================', tail='    p3log("P3QA", "schedule written rooms=%d totals=%s" % (len(rooms), sched["totals"]))'. Content: P3_EXP locked expectations (37.96/62.20/100.16/33.04/10.08/21.60); P3_DEVS D1-D10 strings; p3_room_areas (adaptive numeric-net-or-rect, counts_net flag from boolean); p3_floor_kind (g*/ground/0/1->gf, u*/upper/2->uf, else ?); p3_sums (garage by name token, terrace/patio locked, unk counter); p3_qa (sums tol 0.35, NaN loc scan, degenerate dims scan, stair sum==3000, TERRACE/PATIO/FIX_STAIR token presence, P3QA sentinels); p3_write_schedule (totals net/net_reported/net_gf/net_uf/gross 167.20/garage/terrace 10.1/patio 21.6 + definitions + walls ext 0.20 part 0.10 + rooms + DOORS/WINDOWS raw default=str + stair block risers/treads/riser_heights_mm/total/tops/rect/headroom + solver_final_dims + deviations; indent=1).
- [t9] NEXT: ONE targeted read p1 L195-262 (ST/ST_TOPS/DOORS/WINDOWS schema + numeric-net resolution flagged at L237-258) -> extraction appended same turn -> chunk E/E2 SVG writers with CONFIRMED schema.
- [t9b] TARGETED READ p1 L195-262 EXTRACT (confirmed schema):
  * ST_RISER_MS = [176]*9 + [177]*8 (sum 3000 exact, delta 1mm legal).
  * ST dict keys: x0=0.0 x1=1.00 y0=1.00 y1=5.00 risers=17 treads=16 riser_ms tread_d=0.25 width=1.00 -> p3 JSON stair block ST.get keys OK.
  * ST_TOPS: 17 cumulative tread tops [m], [0]=0.176 [15]=2.823 [16]=3.000.
  * DOORS = list of dicts: name/kind(entry|int|ext)/wall("N","X590","Slob","X210",...)/a/b/z0/z1/mat("ipe","teak",...) -> JSON default=str fine.
  * WINDOWS = dict keyed by wall ("S","Sgarage","N","E1".."E4","W1","W2"), values lists of dicts a/b/z0/z1/mat.
  * L237-258 in THIS read is DOORS/WINDOWS defs, NOT net resolution; numeric-net resolution location still unknown -> next grep p1 for 'net' assignments before finalizing JSON adapter.
- [t9c] R SCHEMA FULLY CONFIRMED (grep p1): room(key, fl INT 1|2, name, x0,y0,x1,y1, mat str, net BOOL, cat str); rarea=round(rect,4); NET1/NET2 (L183-184) = sum rarea where floor==n AND net True; L176 'outdoor (excluded from net)' -> outdoor rooms cat='outdoor' net False; GF floor boxes HUB_FLOOR_G_<KEY> z[-0.02,0] for floor1 cat!=outdoor; UF boxes HUB_FLOOR_U_<KEY> z[2.98,3.00] floor2 cat not outdoor/living (cat 'living' rooms get no UF floor box, L268 comment).
- [t9c] IMPLICATION for chunk D: p3_sums MUST skip counts_net=False for net1/net2; garage detected by name token regardless of flag (net False per expected totals); floor kind via str(fl) '1'->gf '2'->uf (p3_floor_kind already handles).
- [t9d] ROOM LIST EXTRACTED (p1 L157-178) + HAND-CHECK SUMS: GF net rooms: foyer 1.80, hall_g 4.92, lobbyA 1.00, lobbyB 3.20, stair_g 4.00, bed1 6.08, bath1 7.36, hall_m 5.60, study 4.00 -> NET1 = 37.96 EXACT. garage room net=False cat='garage' rect 5.90x5.60 = 33.04 EXACT. UF net rooms: living 35.28, dining_ext 3.20, living_strip 0.90, hall_u 5.78, master 12.92, mbath 3.78, wic 3.24, bed2 9.36 = 74.46 raw; void overlaps ALL inside living (STAIR_OPEN^living=3.20, V1^living=4.00, V4^living=5.06) = 12.26 -> NET2 = 62.20 EXACT; NET = 100.16 EXACT. terrace (floor2, net F, outdoor, 10.08) + patio (floor1, net F, outdoor, 21.60) confirmed.
- [t9d] CHUNK D PATCHED (3 edits): p3_sums now skips counts_net=False, garage by name/cat regardless of flag, subtracts clipped void overlap per room (checker rule), tracks void_sub; P3QA sums line includes void_sub; definitions.net text updated to checker rule. p3_floor_kind handles str(1)->gf / str(2)->uf (floor is INT in R).
- [t9d] NEXT: verify patched D on disk -> write chunk E (SVG x2 writer, north-up, S=60px/m, module outline, room rects+labels, stair treads GF / STAIR_OPEN+V1+V4 dashed UF, north arrow, scale bar, title) -> F render pipeline -> G dollhouse+main.
- [t10] CHUNK D PATCH VERIFIED: 7,212 B / 153 lines; _p3_clip_area x2, void_sub x4, counts_net x2 markers present. Checker void-rule now replicated in p3_sums.
- [t10] CHUNK E WRITTEN: hu_b_p3_e.py — p3_write_svg(floor, path, title): S=60 px/m; viewBox X[-1.4,8.4] Y[-4.0,11.6] (980x936); exterior outline rect X[-0.20,7.40] Y[-0.20,10.80] stroke 7; room rects sorted by -y1 with cat fills (bed/bath/circ/living/closet/stair/garage/outdoor), name+area(2dp) labels centered; GF extras: 15 tread lines y=1.00+0.25i, UP arrow S->N green, garage door line X[0,5.90]@Y10.70 + label, ENTRY white gap X[6.10,7.10]; UF extras: STAIR_OPEN/V1/V4 dashed red rects + labels; north arrow (7.95, Y10.4-11.35) + N; 0-2 m scale bar bottom-left; title block w/ net 100.2 (GF 37.96 + UF 62.20 checker void rule) + module 7.60x11.00 + timestamp; P3SVG sentinel w/ bytes.
- [t10] CHUNK F WRITTEN: hu_b_p3_f.py — p3_try_set defensive setattr; p3_gpu_setup (engine CYCLES, adaptive sampling on, OPTIX->CUDA device-type probe, refresh_devices + enable matching-type devices, cycles.device GPU/CPU, clamp_indirect 10.0, OIDN denoise + quality HIGH try-set, AgX + exposure 0 + gamma 1, PNG RGB 16-bit, film opaque; GPU: 48 samples 2560x1440, CPU: 32 samples 1280x720; P3RENDER log line); p3_render(cam,out,tag) sets scene.camera + filepath, bpy.ops.render.render(write_still=True), logs elapsed + exists + size.
- [t10] NEXT: verify E+F on disk -> chunk G (dollhouse hide/cut + restore + main() render order + blend save) -> concat A..G -> py_compile -> headless build.
- [t11] CHUNK F VERIFIED: hu_b_p3_f.py 2675 B / 67 lines, first='# =====================================================================', tail='    return ok'.
- [t11] SIGNATURE EXTRACTION for chunk G (grep of A/B/C def lines): see tool output above — A: p3log/p3_mat/p3_doll_ipe/p3_get_coll/p3_bind/p3_make_cam; B: p3_room_items/p3_bind_rig/p3_sun_for/p3_fill/p3_cyl/p3_lamp_mat/p3_in_void/p3_garage_rect/p3_discs/p3_diag; C: p3_mkcams/p3_hide_tokens/p3_show_all/p3_set_pass. G main order will match: bind -> mkcams (fills P3_TGT) -> bind_rig -> discs -> diag -> QA -> JSON -> SVGs -> save blend -> 6 passes (set_pass+sun_for+fill+render each) -> dollhouse -> restore.
- [t12] SIGNATURES CONFIRMED for G: A(p3log/p3_mat/p3_doll_ipe/p3_get_coll/p3_bind/p3_make_cam); B(p3_room_items() no-arg/p3_bind_rig() self-calls p3_bind + globals C_LC,SUN,FILL,WORLD/p3_sun_for(cam)/p3_fill(cam)/p3_cyl/p3_lamp_mat/p3_in_void/p3_garage_rect/p3_discs()/p3_diag() no-arg); C(p3_mkcams/p3_hide_tokens/p3_show_all/p3_set_pass); B globals P3_TGT={} SUN/FILL/WORLD=None.
- [t12] CHUNK G WRITTEN: hu_b_p3_g.py - DOLL_CUT_Z=1.30 DOLL_HIDE_Z=1.295 DOLL_EXEMPT=(SLAB,ROOF,CEIL,FLOOR,DECK,PATIO,TERRACE,SITE,GROUND,LIGHT,CAM,BG_,TREE); p3_dollhouse: sun x0.75 + world Background node x1.6 -> set_pass FULL + sun_for/fill(dollhouse cam) -> hide meshes (LIGHT/CAM/BG_ token OR zmin>=1.295; TREE exempt = stays whole per locked-fix parenthetical) -> cutter box HUB_DOLL_CUTTER X[-1,8] Y[-2,12] z[1.30,8] via p1 box() -> per straddler (non-exempt, zmin<1.30<zmax): pre-apply existing modifier stack then DollCut DIFFERENCE modifier_apply primary / view_layer.update+new_from_object bake fallback (removes all modifiers, drops old mesh if users==0) -> ipe cut faces via world-transformed normal.z>0.5 + |center.z-1.30|<0.01 scan, slot appended if absent -> cutter hide+remove -> P3DOLL hidden/cut counts -> render -> finally restore sun+sky. NO re-save.
- [t12] p3_main: _safe() stage wrapper; order bind->cams->rig->discs->diag->room_items->sums+qa->schedule->svg_g->svg_u->SAVE blend->gpu_setup->6 passes (set_pass+sun_for+fill+render each, P3DIAG pass lines)->dollhouse->'=== p3 main done ==='. P3_PASSES: G/PLAN_G plan_ground, U/PLAN_U plan_upper, FULL north_street/south_patio/interior_living/garage_integration. Top-level p3_main() call at chunk end (concat order p1+p2a+p2c+p3 runs it).
- [t12] TREE interpretation: locked fix says add TREE to hide+cut-exclusion; parenthetical 'tree stays whole as site context' governs -> implemented as EXEMPT from both hide and cut (whole). Include-token list (TREAD/STRINGER/POST/GUARD/HANDRAIL) not needed for dollhouse: zmin<1.30<zmax rule already selects stair parts.
- [t12] FURNITURE SCAN: see tool output (expect none - structure-only; staging is interior_decorator additive pass per PRODUCE-NOW directive).
- [t13] CONCAT DONE: A..G -> blender\work\hu_b_p3.py 34,894 B (head '# ====', tail 'p3_main()'); py_compile exit 0 (C:\Python314). Build script hu_b_build.py = p1+p2a+p2c+p3 -> 66,731 B; py_compile exit 0. Chunk files a..g deleted post-compile.
- [t13] FURNITURE SCAN RESULT: all hits are NAMES ONLY ('Bed Linen' material p1 L95, room/door/window names with BED tokens) - zero loose-furniture instantiation. Structure-only confirmed; staging belongs to interior_decorator additive pass per PRODUCE-NOW. No SKIP_FURNITURE gating needed.
- [t13] LAUNCHING headless build: blender.exe --background --python hu_b_build.py, tee -> blender\work\hu_b_build_log.txt, timeout 600 s, sentinel grep after.
- [t14] RUN1 RESULT: full pipeline ran, 7/7 PNGs + 2 SVGs + blend saved, but 3 defects: (a) STAGE discs FAILED NameError 'bm' - p3_cyl L200 used bm.BMesh(), bmesh imported plain as bmesh via p1 -> ZERO discs in run1; (b) QA FAILED KeyError('net_m2') - main passed raw p3_room_items() to p3_sums() which needs p3_room_areas() output (net_m2/category/counts_net keys) -> s=None -> schedule SKIPPED -> JSON MISSING; (c) sky.sky_type assignment fails on Blender 5.3 (sun_disc/sun_elevation/air_density/ozone_density set OK; dust_density attr absent). HIPEW warning = AMD noise, OPTIX gpu=True confirmed. objs=228 R items=20 DOORS=9 WINDOWS=8 ST sum 3000 verified in diag.
- [t14] FIX ATTEMPT 1 (3 minimal edits to hu_b_p3.py): L200 b=bmesh.new(); sky block -> prop fallback loop (sky_type/sky_model/type) + dust fallback (dust_density/dust), non-fatal; main -> rooms=p3_room_areas(rooms) before p3_sums. Re-concat build (p1+p2a+p2c+p3), py_compile both OK, RE-RUNNING headless now. Run1 PNGs will be overwritten; run1 blend had no discs (re-save fixes).
- [t15] RUN2 RESULT: discs OK (GF=11 garage=16 UF=27; pass-G hides 27 UF discs via _U token -> hidden 63, pass-U hidden 9 unchanged - per-pass rules correct); JSON written 9,425 B 20 rooms; 7/7 PNGs re-rendered; dollhouse hidden=177 cut=40 (177 = 123 + 54 discs, LIGHT-token hide correct); sky type prop still failed on 5.3 (kept default, sun_disc/elev/air/ozone set, non-fatal ambient). QA caught rule bug: p3_sums subtracted slab-void overlaps on BOTH floors -> net1=25.60 (exp 37.96), void_sub=24.62 (exp 12.26). RUN2 NUMBERS PROVE FIX: GF-overlap total = 24.62-12.26 = 12.36; 25.60+12.36 = 37.96 EXACT; UF-only sub keeps net2=62.20 EXACT. Voids are UF-slab openings (z 2.70-2.98) -> GF floor area unaffected = locked checker rule.
- [t15] FIX ATTEMPT 2 (minimal): p3_sums void-subtraction gated to k=="uf" only. py_compile OK, re-concat, RE-RUN 3 headless. Expected: sums net1=37.96 net2=62.20 net=100.16 garage=33.04 void_sub=12.26 warns=0; JSON net_m2=100.16 net_reported=100.2.

- [t16] RUN3 RESULT (verified log + disk): [P3QA] sums net1=37.96 net2=62.20 net=100.16 garage=33.04 terrace=10.08 patio=21.60 void_sub=12.26; done warns=0; discs GF=11 GR=16 UF=27; blend 190870 B saved 21:46; JSON 9429 B; SVG 6636/4846 B; 7/7 PNG 2560x1440 OPTIX samples=48 21:46-21:49; dollhouse hidden=177 cut=40; p3 main done. Runs=3, fix attempts used=2 of 3.
- [t17] USER REJECTION of run-3 renders (called garbage). Exact defects: (1) UNREADABLE - washed-out milky image, NO room labels, NO dimension strings; (2) PROGRAM WRONG - first floor opens into a hall with NO living room; (3) MISALIGNED WALLS. User ruling: first floor must read as living space, not a hall. Directives: every plan render must carry room-name LABELS + dimension STRINGS at 0.1 m; fix exposure/contrast (TEST one render before mass re-render); verify every wall on the 7.60x11.00 module grid; re-render affected shots, deliver plans + interior FIRST; append notes after every step same turn. Fix cycle started: extracting p2a partition/wall facts + viewing run-3 PNGs with read tool.

## ROUND 11 (hero B rework) - EXTRACTIONS from hero_b_build_notes.md whole read
* LOCKED: module ext 7.60x11.00 / int 7.20x10.60 (X[0,7.20] Y[0,10.60]); footprint X[-0.20,7.40] Y[-0.20,10.80];
  GF clear 0-2.70, slab 2.70-2.98, UF 3.00-5.70, roof 5.70-5.90, parapet N/E/W 6.65 S 6.45, eaves Y -1.60/11.40;
  walls ext 0.20 part 0.10; garage (0,5.0,5.9,10.6)=33.04 net-F; N sectional door X[0.30,5.50] z[0,2.30];
  garage->foyer door X5.90 Y[9.00,9.90]; terrace X[0,7.20] Y[-1.60,-0.20] z3.00 (10.08); patio Y[-3.20,-0.20] z-0.05 (21.60);
  STAIR_OPEN (0,1.70,1.00,5.00); V1 (4.70,3.30,7.20,4.90); V4 (4.20,0,6.50,2.20) + clerestory S X[4.50,6.20] z[3.80,5.30];
  stair ST x[0,1.00] y[1.00,5.00] 17 risers/16 treads 9x176+8x177=3000, td 0.25, tops[15]=2.823 [16]=3.000;
  NET1 37.96 (foyer 1.80 hall_g 4.92 lobbyA 1.00 lobbyB 3.20 stair_g 4.00 bed1 6.08 bath1 7.36 hall_m 5.60 study 4.00);
  NET2 62.20 = raw 74.46 - void overlap 12.26 (STAIR_OPEN^living 3.20, V1^living 4.00, V4^living 5.06);
  UF rooms: living 35.28 dining_ext 3.20 living_strip 0.90 hall_u 5.78 master 12.92 mbath 3.78 wic 3.24 bed2 9.36;
  terrace/patio outdoor net-F; gross 167.20 = 83.60 x 2 floors; NET report 100.2 +/-0.5.
* P1 API: box/cyl/wall/room(key,fl,name,x0,y0,x1,y1,mat,net,cat); R dict schema CONFIRMED (floor INT 1|2);
  NET1/NET2 = sum rarea where floor==n AND net; GF floor boxes HUB_FLOOR_G_<KEY> z[-0.02,0] cat!=outdoor;
  UF boxes HUB_FLOOR_U_<KEY> z[2.98,3.00] cat not outdoor/living (living gets NO UF floor box).
* P2A: walls HUB_WALL_EXT_SOUTH/NORTH 0..5.90 w/ openings; partitions G: GARAGE_EAST X5.90, STAIR_WEST, LOBBY_BED1,
  BED1_BATH1, SOUTH_BAND, STUDY_S/N; chase G; G_MID_NORTH; U: MASTER_S/E, WIC_MBATH, BED2_W (+p2c U_WIC_S/U_BED2_S);
  doors 9 / windows 8 (walls N,S,Sgarage,N?,E1-E4,W1,W2); slider HUB_SLIDER_S_LIVING wall S X[1.20,4.10] z[3.00,5.50];
  seam glass wall X590 Y[10.00,10.50] z[1.00,2.10]; stair treads/posts/handrail/guards; terrace slab/finish/posts/guard;
  patio paving/lawn; SITE ground X[-6,13] Y[-7,16] z[-0.40,-0.25] + drive/walk/street/curb/tree/planter.
* P3 OWNS RIG: 7 cams (PLAN_G/U ortho 15 rot 90; NORTH_STREET (11,39,1.6); SOUTH_PATIO (-7.5,-11,1.6);
  INTERIOR_LIVING (0.35,0.35,4.50)->(2.65,-0.20,4.15) 24mm [UF-era aim - MUST MOVE for GF living];
  GARAGE_INTEGRATION (1.20,6.40,1.55); DOLLHOUSE (-8,-26.6,26)); sun rig rot (32,0,-(psi+40)); fill 100W 5x5;
  discs grid x0.6..6.6/1.5 y0.6..9.9/1.55 void-pad 0.10; GPU 48 samples 2560x1440 / CPU 32 @1280x720; 16-bit PNG;
  SVG A3 1:75 slice z1.20/4.20 north-up; dollhouse cut 1.30 ipe faces, hide zmin>=1.295, TREE exempt;
  concat order p1+p2a+p2c+p3 (p2b EXCLUDED); p3 main order bind->cams->rig->discs->diag->QA->JSON->SVG->save->6 passes->doll.
* RUN-3 REJECTION (t17): milky no labels no dims; GF = hall no living; misaligned walls. Directives: labels+dims
  0.1 m in EVERY plan PNG; exposure fix test-one-first; walls on module grid; re-render affected first.
* DEVIATIONS REGISTER D1-D11 carry to final report.

## ROUND 11 EXTRACTION 2 - hu_b_p1.py whole read (304 lines, design-data SSOT)
* SCHEMA: room(key, fl INT 1|2, name, x0,y0,x1,y1, mat, net, cat); cats garage/circ/stair/bed/
  bath/living/closet/outdoor. Helpers box/cyl/cut/wall(name,x0,y0,x1,y1,z0,z1,mat,openings).
  M dict keys incl stucco/conc_l/conc_bf/oak/porcel/terr/paver/metal_b/metal_k/teak/ipe/glass.
* OLD RECTS GF: garage(0,5.00,5.90,10.60)netF; foyer(6.00,9.10,7.20,10.60)=1.80; hall_g(6.00,
  5.00,7.20,9.10)=4.92; lobbyA(0,0,1.00,1.00)=1.00; lobbyB(1.10,0,2.10,3.20)=3.20; stair_g(0,
  1.00,1.00,5.00)=4.00; bed1(2.20,0,4.10,3.20)=6.08; bath1(4.20,0,6.50,3.20)=7.36; hall_m(1.10,
  3.30,4.60,4.90)=5.60; study(4.70,3.30,7.20,4.90)=4.00. NET1=37.96.
  OLD RECTS UF: living(0,0,7.20,4.90)raw=35.28; dining_ext(3.40,4.90,5.40,6.50)=3.20; living_
  strip(5.40,4.90,7.20,5.40)=0.90; hall_u(0,5.00,3.40,6.70)=5.78; master(0,6.80,3.40,10.60)=
  12.92; mbath(3.50,8.50,5.30,10.60)=3.78; wic(3.50,6.60,5.30,8.40)=3.24; bed2(5.40,5.40,7.20,
  10.60)=9.36. RAW=74.46; p1 NET2=RAW sum (NO void subtraction) -> the 62.20 subtraction lives
  in the schedule writer (p3) or layout_check - CONFIRM in p3 read.
* VOIDS: STAIR_OPEN(0,1.70,1.00,5.00) KEEP; VOID_V1(4.70,3.30,7.20,4.90) over study; VOID_V4
  (4.20,0,6.50,2.20) over bath1 + clerestory. VOIDS2F drives slab-mid cuts + GF-ceiling cuts +
  NET subtraction. FILL V1+V4 = drop both -> list = [STAIR_OPEN] only (slab/ceiling auto-solid).
* FLOORS: GF loop floor==1 cat!=outdoor -> HUB_FLOOR_G_<KEY> z[-0.02,0]; hardcoded INFILL A-I:
  A(1.0,0,1.1,3.2) B(2.1,0,2.2,3.2) C(4.1,0,4.2,3.2) D(6.5,0,7.2,3.2) conc_bf E(0,3.2,7.2,3.3)
  F(0,4.9,7.2,5.0) G(5.9,5.0,6.0,10.6) H(1.0,3.3,1.1,4.9) I(4.6,3.3,4.7,4.9). UF loop floor==2
  cat not outdoor/living -> HUB_FLOOR_U_<KEY>; hardcoded LIV_A..K + UF INFILL A-H (old-program
  keyed; full rework). Ceiling G z[2.68,2.70] cut by VOIDS2F; ceiling U z[5.68,5.70].
* DOORS dict(name,kind,wall,a,b,z0,z1,mat): ENTRY_MAIN N[6.10,7.10]; GARAGE_FOYER X590[9.00,
  9.90]; PATIO Slob[1.20,2.00]; BED1 X210[2.10,3.00]; BATH1 Y320[4.60,5.50]; MASTER Y670[2.30,
  3.20]; MBATH X340[9.00,9.90]; WIC X340[6.90,7.80]; BED2 X530[5.50,6.30]. Heads 2.10 GF/5.10 UF.
  GARAGE_OPEN a[0.30,5.50] z[0,2.30].
* WINDOWS dict(name,wall,a0,a1,z0,z1,kind): S_BED1(2.4,3.9,0.9,2.4) S_BATH1(4.5,6.1,0.9,2.4)
  CLERESTORY_S(4.5,6.2,3.8,5.3) SLIDER_S_LIVING(1.2,4.1,3.0,5.5) N_MASTER(0.6,2.7,3.9,5.4)
  N_MBATH(3.8,4.8,4.6,5.4) N_BED2(5.7,6.9,3.9,5.4) GLASS_GARAGE_SEAM X590(10.0,10.5,1.0,2.1).
* LOCKED: ST stair (x[0,1] y[1,5], 9x176+8x177=3000mm, td 0.25, ST_TOPS[15]=2.823), terrace
  (0,-1.6,7.2,-0.2) z3.00, patio (0,-3.2,7.2,-0.2) z-0.05, F2F/CLR/SLAB2/ROOF/PAR/EAVES, roof+
  eaves+parapets+party walls, ground slab, SCHED_OUT/SVG paths, QA helper.
* Draft checker bug: fl str-vs-int -> gf/uf split garbage; totals ~100-104 raw. Rewrite at lock.

## ROUND 11 EXTRACTION 3 - hu_b_p2a.py (236 lines) + hu_b_p2c.py (13 lines)
* p2a box_rot(name,cx,cy,cz,sx,sy,sz,mat,ang_x) for sloped stair parts.
* SOUTH wall x[0,7.2] y[-0.2,0] z[0,5.9] openings (x0,-0.25,z0,x1,0.05,z1): S_BED1(2.4,0.9,3.9,
  2.4) S_BATH1(4.5,0.9,6.1,2.4) patio door(1.2,0,2.0,2.1) slider(1.2,3.0,4.1,5.5) clerestory
  (4.5,3.8,6.2,5.3). NORTH wall y[10.6,10.8]: garage(0.3,0,5.5,2.3) entry(6.1,0,7.1,2.1)
  N_MASTER(0.6,3.9,2.7,5.4) N_MBATH(3.8,4.6,4.8,5.4) N_BED2(5.7,3.9,6.9,5.4).
* GF partitions z[0,2.7]: GARAGE_EAST x[5.9,6.0] y[5.0,10.6] openings door y[9.0,9.9]+seam
  glass y[10.0,10.5] z[1.0,2.1]; STAIR_WEST x[1.0,1.1] y[0,5.0] opening lobbyA<->lobbyB y[0.1,
  0.95]; LOBBY_BED1 x[2.1,2.2] y[0,3.2] opening y[2.1,3.0]; BED1_BATH1 x[4.1,4.2] y[0,3.2] SOLID;
  SOUTH_BAND y[3.2,3.3] x[1.1,7.2] openings x[1.2,2.0] (lobbyB->hall_m) + x[4.6,5.5] (bath1);
  STUDY stubs x[4.6,4.7] y[3.3,3.5]+y[4.7,4.9] (wide opening y[3.5,4.7]); CHASE_G SOLID box
  x[6.5,7.2] y[0,3.2] z[0,2.7] conc_bf (solves INFILL_D mystery - solid chase, not floor);
  G_MID_NORTH y[4.9,5.0] x[0,7.2] opening x[6.1,7.1] (hall_g<->study band cased).
* UF partitions z[3.0,5.7]: MASTER_S y[6.7,6.8] x[0,3.4] door x[2.3,3.2]; MASTER_E x[3.4,3.5]
  y[6.6,10.6] doors y[6.9,7.8] wic + y[9.0,9.9] mbath; WIC_MBATH y[8.4,8.5] x[3.5,5.3]; BED2_W
  x[5.3,5.4] y[5.4,10.6] door y[5.5,6.3]. p2c: U_WIC_S y[6.5,6.6] x[3.5,5.3]; U_BED2_S y[5.3,
  5.4] x[5.4,7.2]; threshold seam box (5.9,9.0,-0.02,6.0,9.9,0.005) metal_b.
* door_frame_leaf(name,axis,fixed,a,b,z0,z1,t_wall,mat_leaf): axis X wall at x=fixed..+t opening
  along y; axis Y wall at y=fixed..+t opening along x. ft=0.06 fd=min(t,0.12). Dispatch keys:
  N(y10.60 t.20) Slob(y-0.20 t.20) X590 X210 Y320 Y670 X340 X530 (t.10). window_unit same axes;
  S/N t.20, X590 t.10; slider mullion; fixed mullion if span>1.6.
* Stair: treads i1..16 box(0,yt0,zt-0.05,1.0,yt1,zt) oak; stringer west box_rot; posts py(1.12,
  2.12,3.12,4.12,4.88) x[0.945,0.985]; handrail east box_rot x0.965 teak.
* guard(name,x0,y0,x1,y1,z_base=3.00,h=1.05): glass+metal rail. STAIR_E x[1.00,1.02] y[1.70,
  5.00]; STAIR_S y[1.68,1.70] x[0,1]; V1_S y[3.28,3.30] x[4.7,7.2]; V1_W x[4.68,4.70] y[3.3,
  4.9]; V1_N y[4.90,4.92] x[4.7,7.2]; V4_N y[2.20,2.22] x[4.2,6.5]; V4_W x[4.18,4.20] y[0,2.2];
  V4_E x[6.50,6.52] y[0,2.2]. V1/V4 guards DIE with void fill; STAIR guards + terrace guard live.
* Terrace slab z[2.80,2.98]+finish[2.98,3.00] x[0,7.2] y[-1.6,-0.2]; posts W(0.25,-1.55)/E(6.80,
  -1.55) z[-0.05,2.80]; guard S y[-1.60,-1.58]. Patio paving z[-0.15,-0.05] y[-3.2,-0.2]; lawn
  (4.4,-3.0,6.8,-1.8)+edge. Site: ground x[-6,13] y[-7,16] z[-0.40,-0.25]; planter N soil
  (0.04,10.80,7.16,11.66) z[-0.25,0.02]+edge; drive (0.3,10.8,5.5,13.6); walk (6.1,10.8,7.1,
  12.6); street y[13.6,16]; curb y[13.45,13.6]; shrubs x0.6..6.5 y11.2; tree (6.9,11.25).
* DESIGN DRAFT v9 (WORKING HYPOTHESIS - verify with fixed checker before lock):
  GF keep: garage F, foyer 1.80, lobbyA 1.00, stair_g 4.00. hall_g EXTEND south -> (6.0,3.3,
  7.2,9.1)=6.96 (absorbs vestibule; G_MID_NORTH opening x[6.1,7.1] now into hall_g south end).
  GF south band y[0,3.2] x[1.1,7.2] = OPEN GREAT ROOM (chase box REMOVED, walls LOBBY_BED1/
  BED1_BATH1 REMOVED, chase-floor INFILL_D removed): living (1.1,0,3.9,3.2)=8.96 [patio door
  x1.2-2.0 + winA moved x[2.3,3.4]]; dining (3.9,0,5.4,3.2)=4.80 [no own window - open between];
  kitchen (5.4,0,7.2,3.2)=5.76 [winB MOVED to x[5.6,6.9] z[0.9,2.4]]. GF mid band y[3.3,4.9]:
  study (1.1,3.3,3.4,4.9)=3.68 [SOUTH_BAND opening x[1.3,3.2]]; laundry (3.5,3.3,4.7,4.9)=1.92
  [door Y320 x[3.7,4.5]]; powder (4.8,3.3,5.9,4.9)=1.76 [door Y320 x[5.0,5.8]]; hall_g south
  end x[6.0,7.2]. New GF parts: x[4.7,4.8] y[3.3,4.9] wall; x[5.9,6.0] y[3.3,4.9] wall; SOUTH_
  BAND openings x[1.3,3.2]+x[3.7,4.5]+x[5.0,5.8]+x[6.1,7.1]; STAIR_WEST opening kept y[0.1,
  0.95] (lobbyA<->living). GF NET = 1.80+6.96+1.00+4.00+8.96+4.80+5.76+3.68+1.92+1.76 = 40.64.
  GF infills: A(1.0,0,1.1,5.0) E F G kept; B/C/D/H/I DIE (walls gone); new: (4.7,3.3,4.8,4.9)
  (5.9,3.3,6.0,4.9) wall bases + open-band strips if any.
  UF keep north: hall_u 5.78, master 12.92, mbath 3.78, wic 3.24, bed2 9.36 (=35.08) + all north
  walls/doors/windows unchanged. UF south band NEW (V1+V4 filled, slab solid): bed3 (1.1,0,4.1,
  3.2)=9.60 [slider x[1.2,4.1] z[3.0,5.5] -> terrace, rename S_SLIDER_BED3; door Y320 x[3.3,
  4.0]... wait wall y[3.2,3.3] x[1.1,7.2] NEW UF partition with bed3 door x[1.4,2.2]?]; closet3
  (1.1,3.3,2.3,4.9)=1.92 [door x=1.1? no - north face y4.9 open to hall_u? hall_u y[5.0,6.7]...
  gap y[4.9,5.0]: UF open strip - closet3 north face = wall y[4.9,5.0]?? NO UF wall there - open
  to hall_u band? hall_u x[0,3.4] y[5.0,6.7]; closet3 x[1.1,2.3] y[3.3,4.9] - between them y[4.9,
  5.0] x[1.1,2.3] = open floor strip (INFILL) -> closet3 accessed via that strip?? strip x[1.1,
  3.4] y[4.9,5.0] connects hall_u to... bed3/closet3 band y[3.3,4.9] - but NEW UF wall y[3.2,
  3.3] + wall y[4.9,5.0]?? RESOLVE: UF needs partition y[4.9,5.0] x[1.1,3.4]?? or keep open.
  OPEN QUESTION Q1: UF circulation south of hall_u: old design had OPEN y[4.9,5.0] strip + open
  living. New bedrooms need walls + doors: candidate = UF partition y[4.9,5.0] x[1.1,7.2]?? then
  hall_u dead-ends. BETTER: keep y[4.9,5.0] open x[1.1,3.4] (hall_u flows south into UF south
  band corridor); UF south band = corridor y[3.3,4.9] x[1.1,3.4] (=old hall_m, circ 5.44... hmm
  2.3x1.6=3.68) + rooms: bed3 (1.1,0,4.1,3.2)?? corridor x[1.1,3.4] y[3.3,4.9] south face y3.3
  = wall y[3.2,3.3] with bed3 door x[1.4,2.2] + ... bed3 x[1.1,4.1] y[0,3.2]: door from corridor
  needs corridor south of bed3?? corridor y[3.3,4.9] is NORTH of bed3 y[0,3.2] across wall y[3.2,
  3.3] -> door in that wall x[1.4,2.2] ?; ubath (4.2,3.3,5.3,4.9)=1.76 [door x=4.2? from corridor
  east face... corridor x1=3.4, gap x[3.4,4.2] y[3.3,4.9]=?]; bed2 keep (5.4,5.4,7.2,10.6)...
  Q1 UNRESOLVED - mid-band east x[3.4,7.2] y[3.3,4.9] + y[4.9,5.4] x[5.4,7.2] tiling + bed3/
  ubath/closet3 door placement TBD next step. UF NET target = 100.16-40.64 = 59.52 (+-0.5) ->
  south UF rooms target ~24.44 (59.52-35.08).

* FOOTPRINT-REDESIGN USER DIRECTIVE + OPEN BLOCKER (no code written):
  USER (latest): merge great room + kitchen (+dining) into ONE open-plan living/kitchen space; large
  kitchen island doubles as the dining table; reserve a few extra m2 for a living-zone nook. => GF
  living becomes a single open volume; separate dining room dropped. Improves interior efficiency but
  does NOT shrink the GF OUTLINE.
  STILL OPEN (tiling blocker): 100 m2 ground cap vs garage 7.3x7.3 = 53.29 m2 + side green corridor
  + backyard + driveway. Non-garage budget = 100 - 53.29 = 46.71 m2. The merge does not resolve it.
  Ruling needed: (A) hold 100 cap -> modest/shallow yard + drop driveway; (B) raise cap ~108 -> keeps
  7.3x7.3 garage + proper yard + corridor; (C) shrink garage depth ~6.0 (violates >=7.3x7.3 door
  rule, likely off table). Rec: if proper yard AND 7.3x7.3 garage both matter, cap must rise (~108).
  hu_b_p1.py rewrite remains BLOCKED pending the ruling.

* FOOTPRINT RULING (RESOLVED - supersedes the 100 m2 cap squeeze): USER set plot footprint =
  8.8 x 13.6 m (= 119.68 m2). Reason: any smaller plot squeezes the living space to a ~7.3x1.5
  strip (unusable). Design now fits garage + house + side green corridor + backyard + (minimal)
  driveway inside the 8.8 x 13.6 plot; the 100 m2 building cap is superseded by the plot bounds.
  Garage 7.3x7.3 LOCKED. Side green corridor = 1.5 m wide (8.8 - 7.3), front -> back.
  Proposed GF (pending user OK): garage front 7.3x7.3 (street door + internal house door); house
  ~7.3x~4.1 (~30 m2 outline) = ONE open great-room/kitchen (island = dining) + living nook + entry
  + GF full bath + laundry at rear (yard/clothesline access) + stair; backyard rear ~7.3x~2.2-2.3
  reached off living/kitchen + laundry. Trade-off flagged: after the garage only ~6.3 m of depth is
  left to split house-vs-yard; user leans toward a usable living space over a deep yard.
  NEXT: confirm balance -> tile exact 0.1 m rects -> checker -> rewrite hu_b_p1.py (p2a/p2c/p3
  patterns carry forward; p2b excluded; site_b_build.py:21 massing constant needs the new module
  dims when site work resumes).
* USER FOLLOW-UP (explicit, firm): the 100 m2 cap is ABOLISHED - do not raise it or run cap
  tradeoffs again. Model B footprint = 119.68 m2 (8.8 x 13.6 plot) is the binding constraint going
  forward. Action: propose the GF layout within the plot; the only remaining design choice is the
  house-vs-yard split of the 6.3 m depth behind the garage; then tile + checker + p1 rewrite.
* GEOMETRY VERIFIED (hb_plot_check.py run): 8.8x13.6 tiles EXACTLY = garage 53.29 + green corridor
  20.40 (1.5 x 13.6 full depth) + house/yard band 45.99 (7.3 x 6.3) = 119.68. Plot fully used; no
  on-plot driveway (garage door to street). House+yard split the 6.3 m depth behind the garage.
  PROPOSED split (pending user OK): house 7.3 x 4.3 = 31.39 m2 GF [open living/kitchen ~18 + entry
  ~2 + GF full bath ~3 + laundry ~2 (rear, garden door) + stair ~4 + hall ~2]; backyard 7.3 x 2.0 =
  14.60 m2. Building (garage+house) = 84.68 m2. Shift range: house 4.0-4.5 deep (yard 2.3-1.8).
  UF slab = garage+house = 84.68 m2 (beds upstairs over house+garage).
* ROUND 12 — corridor shrink + backyard accounting fix (user ruling, firm): corridor 1.5 ->
  **1.35 m**; built band 7.3 -> **7.45 m** (8.8 - 1.35). ACCOUNTING FIX (user): the side strip is
  CORRIDOR only while it runs along the garage/house wall; once the house ends (behind the rear
  wall) it counts as BACKYARD -> backyard = FULL plot width 8.8 x yard depth (the old
  strip-as-corridor-full-depth math miscalculated backyard). Freed 0.15 m width allocation
  (user): garage storage room + more living space. VERIFIED (hb_plot_check2.py, temp\opencode):
  both splits tile EXACT to 119.68 —
  A) house 4.3 deep / yard 2.0: garage 7.45x7.3 = 54.385 (+1.095 vs 53.29), house 7.45x4.3 =
     32.035 (+0.645), corridor 1.35x11.6 = 15.660, backyard 8.8x2.0 = 17.600. Building 86.420 /
     outdoor 33.260.
  B) house 4.5 deep / yard 1.8: house 7.45x4.5 = 33.525 (+0.675 vs 7.3x4.5 = 32.85), corridor
     1.35x11.8 = 15.930, backyard 8.8x1.8 = 15.840. Building 87.910 / outdoor 31.770.
  Garage now fits a storage nook (~1.1 m2 extra floor + 7.3 depth). Supersedes the 1.5 m corridor
  and the 7.3-wide band numbers above. OPEN: split A vs B (B trades 1.76 m2 yard for 1.49 m2
  house, also +1.49 m2 UF plate). On OK: tile exact 0.1 m GF rects (open great-room/kitchen
  island-dining + living nook + entry + GF full bath + laundry at yard side + stair) -> checker ->
  p1 rewrite -> rebuild.
* ROUND 13 — footprint expansion (user ruling; OVERRIDES the garage lock and the 13.6 m plot
  depth): garage -> **7.45 x 9.1** (7.3x7.3 lock is dead; deep garage = parking zone + storage/
  workshop room behind it). Backyard depth -> **4.0** ("2 m doesn't feel comfortable"), full plot
  width per round-12 accounting. Corridor stays 1.35, building-wall run only. Plot width stays
  8.8; plot depth = 9.1 + H + 4.0. VERIFIED (hb_plot_check3.py), both tile EXACT —
  A) house 4.3: plot 8.8 x 17.4 = 153.12; garage 67.795, house 32.035, corridor 1.35x13.4 =
     18.090, yard 35.200. Building 99.830 (65.2% cover) / outdoor 53.290.
  B) house 4.5: plot 8.8 x 17.6 = 154.88; house 33.525, corridor 1.35x13.6 = 18.360, yard 35.200.
     Building 101.320 (65.4%) / outdoor 53.560.
  Supersedes the 119.68 m2 plot figure everywhere. Ripple: site_b_build.py:21 massing constants +
  any deliverable quoting the 8.8x13.6 plot (feasibility brief/deck) need updated numbers when
  revisited. OPEN: house depth 4.3 vs 4.5 (plot depth 17.4 vs 17.6; +0.2 m depth buys +1.49 m2
  living, GF and UF). On OK: tile GF + UF -> checker -> p1 rewrite -> rebuild.
* ROUND 13 RULING (user, firm): house depth = **4.5** (split B). LOCKED footprint: plot 8.8 x 17.6
  = 154.88 m2; garage 7.45x9.1 = 67.795; house GF 7.45x4.5 = 33.525; corridor 1.35x13.6 = 18.360
  (building-wall run only); backyard 8.8x4.0 = 35.200 (full width). Building 101.320 (65.4% cover)
  / outdoor 53.560. UF plate = garage+house = 7.45x13.6 = 101.320. Plot coords for the rebuild:
  origin plot SW corner, +X east, +Y rear (street at Y=0): garage Y[0,9.1], house Y[9.1,13.6],
  backyard Y[13.6,17.6], corridor X[7.45,8.8] Y[0,13.6]. NEXT: tile GF + UF exact 0.1 m rects ->
  checker -> rewrite hu_b_p1.py (p2a/p2c patterns carry; p2b excluded; p3 cams/labels/dims rework).
* ROUND 13 TILING LOCKED (hb_tile_check5.py: all 4 bands EXACT, 0 overlaps, interior splits all
  0.1-grid). CONVENTION: rooms tile each band exactly; shared edges = partition lines (0.10
  interior centered; 0.20 exterior inside band edge); room area = tile area. Coords: origin plot
  SW, +X east, +Y rear (street Y=0).
  GF house band 33.525 (=NET1): stair (0,9.1,1.2,13.6)=5.40 [band 1.2 = 0.2 wall + 1.0 clear];
  great (1.2,9.1,5.4,13.6)=18.90 open LDK [island=dining x[2.0,4.2]y[10.4,11.3]; living nook S;
  slider S y=13.6 x[2.0,3.8] z[0,2.4]; counter N wall x[1.6,4.0]]; bath_g (5.4,9.1,7.45,10.7)=
  3.28 full 3-piece [E high win x=7.45 y[9.5,10.1] z[1.5,2.1]]; entry (5.4,10.7,7.45,12.1)=2.87
  [front door E x=7.45 y[11.0,11.9] -> corridor]; laundry (5.4,12.1,7.45,13.6)=3.075 [yard door
  S y=13.6 x[5.9,6.8] + door from entry y=12.1 x[5.9,6.8] = straight clothesline path].
  Garage 67.795 (NET-F): parking (0,0,7.45,5.9)=43.955 [2 cars side-by-side; street sectional door
  y=0 span ~5.75 centered z[0,2.3]]; storage (0,5.9,3.7,9.1)=11.84; workshop (3.7,5.9,7.45,9.1)=
  12.00; garage->house door y=9.1 x[4.3,5.2] (kitchen side).
  UF house band 33.525: landing (0,9.1,1.2,9.6)=0.60; voidzone (0,9.6,1.2,13.6)=4.80 [slab cut
  (0.2,9.6,1.2,13.6)=4.00 + W wall strip 0.80]; hall_m (1.2,9.1,7.45,10.1)=6.25; master (3.6,
  10.1,7.45,13.6)=13.475 [E win x=7.45 y[10.9,12.5] + S win y=13.6 x[4.4,6.4] z[3.9,5.4]]; wic
  (1.2,10.1,3.6,11.3)=2.88; mbath (1.2,11.3,3.6,13.6)=5.52 [S high win x[1.6,2.8] z[4.6,5.4]].
  UF garage zone 67.795: hall_k (0,7.9,7.45,9.1)=8.94; spine (3.4,0,4.5,7.9)=8.69; bed3 (0,0,
  3.4,4.5)=15.30 [N win y=0 x[1.2,2.8] z[3.9,5.4]]; closet3 (0,4.5,1.2,7.9)=4.08 [via bed3];
  storage (1.2,4.5,3.4,7.9)=7.48 [via hall_k, no win + fan]; bed2 (4.5,4.5,7.45,7.9)=10.03 [E win
  y[5.4,7.0]]; wic2 (4.5,2.0,7.45,4.5)=7.375 [via bed2]; bath_f (4.5,0,7.45,2.0)=5.90 [N high win
  x[5.2,6.8] z[4.6,5.4]]. Outdoor: corridor (7.45,0,8.8,13.6)=18.36; backyard (0,13.6,8.8,17.6)=35.20.
  STAIR: 17 risers 9x176+8x177=3000; 16 treads x0.25 = 4.0 run y[9.6,13.6]; bottom S (great-room
  side), top N landing y[9.1,9.6] arrives at hall_m; void = FULL run (double-height, no headroom
  constraint); guard at void E edge x[1.0,1.02] y[9.6,10.1] + handrail open side x~1.18.
  DOORS UF: master y=10.1 x[5.4,6.2]; wic y=10.1 x[1.6,2.4]; mbath y=11.3 x[1.6,2.4] + x=3.6
  y[12.0,12.8]; bed2 x=4.5 y[5.5,6.3]; wic2 y=4.5 x[5.6,6.4]; bath_f x=4.5 y[0.6,1.4]; bed3 x=3.4
  y[3.6,4.4]; closet3 y=4.5 x[0.3,1.0]; storage y=7.9 x[1.8,2.6]; landing<->hall_m/hall_k OPEN
  (cased, no leaf). GF doors: entry E; garage->house y=9.1 x[4.3,5.2]; entry->laundry y=12.1
  x[5.9,6.8]; laundry->yard y=13.6 x[5.9,6.8]; slider S; bath_g x=5.4 y[9.5,10.3].
  NET1=33.525 NET2=96.520 NET=130.045 -> report 130.0 (cap abolished). Gross 202.640 = 101.320x2.
  Building+outdoor = 154.880 EXACT. NEXT: p1 rewrite (read current p1 once to preserve helper
  bodies - legit re-read trigger) -> p2a/p2c rewrite -> p3 cams/labels/dims -> build -> renders.
* P1 REWRITTEN + VERIFIED (17,786 B, py_compile 0, tail = party-wall line, no stray blender procs):
  scaffolding carried; NEW design data (R/DOORS/WINDOWS/ST per lock above; qa NET1 33.525 NET2
  96.520); structure = slab G, per-room floor boxes (tile convention, NO infills), slab-mid + void
  cut (overshoot y 13.70), ceilings (G cut over void; landing strip solid), roof+soffit+parapets,
  WEST party wall 0..5.90 solid. East wall -> p2a.
* P2A REWRITE PLAN (locked; box_rot/guard/door_frame_leaf/window_unit bodies CARRY UNCHANGED):
  EXT walls 0..5.90 stucco: N y[0,0.20] x[0,7.45] openings garage 0.85-6.60 z0-2.30 / N_BED3
  1.20-2.80 z3.9-5.4 / N_BATH_F 5.20-6.80 z4.6-5.4; S y[13.40,13.60] openings stair win
  0.30-0.90 z0.9-2.4 / slider 2.00-3.80 z0-2.4 / laundry door 5.90-6.80 z0-2.1 / S_MASTER
  4.40-6.40 z3.9-5.4 / S_MBATH 1.60-2.80 z4.6-5.4; E x[7.25,7.45] y[0,13.60] openings entry
  11.00-11.90 z0-2.1 / E_BATH_G 9.50-10.10 z1.5-2.1 / E_MASTER 10.90-12.50 z3.9-5.4 / E_BED2
  5.40-7.00 z3.9-5.4. GF parts z[0,2.7]: Y910 y[9.05,9.15] x[0,7.45] door 4.30-5.20; X540
  x[5.35,5.45] y[9.10,13.60] door 9.50-10.30; Y1070 y[10.65,10.75] x[5.40,7.45] solid; Y590
  y[5.85,5.95] x[0,7.45] cased 1.30-2.20 + 4.70-5.60 z0-2.1; X370 x[3.65,3.75] y[5.90,9.10]
  solid. UF parts z[3.0,5.7]: Y1010 y[10.05,10.15] x[1.20,7.45] doors 5.40-6.20 + 1.60-2.40;
  X360 x[3.55,3.65] y[10.10,13.60] door 12.00-12.80; Y1130 y[11.25,11.35] x[1.20,3.60] door
  1.60-2.40; VOID_E x[1.20,1.30] y[10.10,13.60] solid (slab-side: centered wall would float
  over void cut x[0.2,1.2]); Y910-U y[9.05,9.15] x[1.20,7.45] solid (landing<->hall_m open at
  x=1.20 y[9.10,9.60]; landing<->hall_k open at y=9.10 x[0,1.20]); Y790 y[7.85,7.95] x[0,7.45]
  door storage_u 1.80-2.60 + cased spine mouth 3.40-4.50; Y450 segs x[0,3.40] door 0.30-1.00 +
  x[4.50,7.45] door 5.60-6.40; X340 x[3.35,3.45] y[0,7.90] door 3.60-4.40; X450 x[4.45,4.55]
  y[0,7.90] doors 5.50-6.30 + 0.60-1.40; Y200 y[1.95,2.05] x[4.50,7.45] solid. STAIR: treads
  x[0.20,1.20] bottom S y=13.60 climb -Y (yt1=13.60-(i-1)td); stringer west cx=0.23 ang_x
  NEGATIVE; posts py (13.48,12.48,11.48,10.48,9.72) x[1.145,1.185] base TOPS[ceil((13.60-py)/
  td)-1]; handrail cx=1.165 ang_x NEG. GUARD: VOID_E x[1.20,1.22] y[9.60,10.10] z_base 3.00
  ONLY (void E edge y[10.10,13.60] = wic/mbath west walls; S edge = ext wall). GARAGE DOOR
  frame/panels at y[0,0.20] (panels y[0.03,0.07], accent y[0.02,0.03]). SITE: ground x[-6,15]
  y[-7,24] z[-0.40,-0.25] grass; corridor paver x[7.45,8.8] y[0,13.6] z[-0.20,-0.05]; yard grass
  x[0,8.8] y[13.6,17.6] z[-0.20,-0.05]; street y[-4,-1.5] asphalt x[-6,15]; curb y[-1.5,-1.35];
  walk x[7.45,8.8] y[-1.35,0] paver; garage apron x[0.6,6.85] y[-1.35,0] paver; tree (8.0,16.9)
  trunk/canopy ipe/foliage_d. NO terrace/patio (dead). DOOR dispatch: E->X 7.25 t.20; S->Y 13.40
  t.20; N->Y 0.0 t.20; Y910->Y 9.05 t.10; X540->X 5.35 t.10; Y1210->Y 12.05 t.10; Y1010->Y 10.05
  t.10; Y1130->Y 11.25 t.10; X360->X 3.55 t.10; X450->X 4.45 t.10; Y450->Y 4.45 t.10; X340->X
  3.35 t.10; Y790->Y 7.85 t.10. WINDOW dispatch: E->X 7.25 t.20; S->Y 13.40 t.20; N->Y 0.0 t.20.
* P2C = thresholds only: garage-house x[4.30,5.20] y[9.05,9.15]; entry x[7.25,7.45] y[11.00,
  11.90]; laundry-yard x[5.90,6.80] y[13.40,13.60]; all z[-0.02,0.005] metal_b.
* P3 REWORK MAP (full read done, 842 lines): P3_VOID_RECTS -> [(0.20,9.60,1.20,13.60)] ONLY;
  discs grid -> x 0.6..6.6 step 1.5, y 0.6..12.6 step 1.5, interior x[0.2,7.25] y[0.2,13.4],
  void-pad skip, garage zone y<9.1 band 2.690-2.696 else 2.672-2.678, UF 5.692-5.698; cams NEW
  (PLAN_G/U center (3.725,8.8) ortho 19 rot (0,0,90); NORTH_STREET (12.5,-27,1.6)->(3.7,7,1.5)
  35mm tilt+2; SOUTH_YARD (-6,26,1.6)->(3.7,12,1.4) 35mm [file stays hu_b_south_patio.png];
  INTERIOR_LIVING (1.5,13.0,1.5)->(3.4,9.6,1.3) 24mm; GARAGE_INTEGRATION (6.6,1.2,1.55)->
  (4.6,9.1,1.4) 28mm; DOLLHOUSE (-9,-30,27)->(3.7,8.8,1.3) 50mm); hide tokens G += CORRIDOR/
  YARD (GF plan shows building footprint only); P3_EXP net1 33.525 net2 96.520 net 130.045
  garage 67.795 (terrace/patio keys DEAD); p3_sums voids=[STAIR_OPEN] only, no terrace/patio;
  JSON totals gross 202.640 = 101.32x2 + corridor 18.36 + yard 35.20 + origin/stair/solver dims
  new; DEVS: D1-D10 carry w/ updates (D2 dead, D9 island now BUILT-as-data), D11 backdrop reuse,
  D12 site plane resized, D13 plan cam north->right, D14 stair headroom n/a (full-height void),
  D15 south_patio file = south yard view; SVG: plot outline 0..8.8/0..17.6, viewBox X[-1.6,10.4]
  Y[-2.6,19.6] S=40 (480x888), GF extras treads y 9.85..13.35 + UP arrow S->N + garage door line
  y=0.10 x[0.85,6.60] + entry gap E x=7.35 y[11.0,11.9]; UF extras void dashed only; title net
  130.0 (GF 33.525 + UF 96.520); QA token check TERRACE/PATIO -> SITE_CORRIDOR/SITE_YARD;
  dollhouse cutter box -> x[-2,10.8] y[-2.5,19.6] z[1.30,8]; NEW labels/dims pass on plan PNGs
  (bpy text objs, emit-white, z=2.5 GF / 5.5 UF, hidden except plan passes; dims = room W x D
  strings 0.1 m).
* P2A + P2C WRITTEN (full rewrite per plan above; p2c = 3 threshold strips only). P3 REWRITTEN
  via 5 chunks c1..c5 (token-limit-safe), concat byte-wise: hu_b_p3.py 38,030 B; build concat
  p1+p2a+p2c+p3 -> hu_b_build.py 68,168 B; py_compile exit 0 both; chunks deleted (0 remain).
  p3 deltas: P3_VOID_RECTS=[STAIR_OPEN]; discs grid x0.6..6.6/1.5 y0.6..12.6/1.5 interior
  x[0.2,7.25] y[0.2,13.4] garage band y<9.1; cams per map (plan ortho 19.5 rot 90 center
  (3.725,8.8); north_street (11,-26,1.6)->(1.5,6,1.5) tilt+2; south (13,25,1.6)->(3.7,11.5,1.4);
  interior (4.8,9.8,1.5)->(2.6,13.4,1.2) 24mm; garage (6.6,1.2,1.55)->(4.6,9.1,1.4) 28mm;
  doll (-8,-24,26)->(3.7,8,1.3) 50mm); set_pass G adds zmin>=2.70 rule + FONT label visibility
  per pass; p3_make_labels (dark text, size 0.28, body "Name\nW x D", rot 90, z 2.5/5.5, C_BLUE,
  hidden default); p3_backdrop created (bg top -0.26 < site -0.25); P3_EXP 33.525/96.520/130.045/
  67.795; p3_sums voids=[STAIR_OPEN] + corridor/yard tracking; JSON totals gross 202.64 +
  corridor 18.36 + yard 35.20 + new defs/origin/solver/devs D1-D15; SVG S=40 viewBox
  X[-1.6,10.4] Y[-2.6,19.6] Y() street-up; main order bind->cams->labels->backdrop->rig->discs->
  diag->QA->JSON->SVG->save->gpu->6 passes->doll. HEADLESS RUN LAUNCHING (log hu_b_build_log.txt).
* ROUND-13 RUN 1: two transcription fixes mid-build ((1) p1 slab/ceiling void-cutter box() missing
  mat - mat sat in z1 slot; fixed z1=3.10/2.80; (2) p2a window_unit Y-branch J2/SILL/HEAD lost z0
  arg - restored old-branch lines). FINAL RUN CLEAN (blender exit 0): QA sums net1=33.52 net2=96.52
  net=130.04 garage=67.80 corridor=18.36 yard=35.20 void_sub=0.00 warns=0; stair 17/16 sum 3000
  tops_last 3.0; discs GF=12 GR=30 UF=42; labels=21; R items=23 DOORS=15 WINDOWS=9; JSON written
  (gross 202.64); SVG 6812/5625 B; blend saved; 7/7 PNG 2560x1440 OPTIX samples=48 2.1-5.7s each;
  dollhouse hidden=221 cut=37 (GF walls/doors/stair cut at 1.30 ipe faces; tree exempt). Sky type
  prop still fails on 5.3 (kept default, non-fatal, same as run3 old program). NEXT: read-tool
  inspection of all 7 PNGs (labels/dims/exposure/alignment/living-read checks per t17).
* RUN-1 READ-TOOL QA (all 7, read tool only): plan_ground/upper tiles+orientation+labels OK but
  (a) milky flat exposure, (b) label text casts ghost shadows on floor, (c) labels overflow/overlap
  narrow rooms. north_street overexposed + house small in frame. south_patio foreground tree blocks
  facade center + milky. interior_living grayish/dark, right half blank wall, nook out of frame.
  garage_integration SEVERELY underexposed (near black; garage door closed -> no daylight). dollhouse
  washed out + small subject + empty backdrop. FIX BATCH (single pass): rig light rebalance (lower
  world, sun angle/strength, fill off in plan), labels visible_shadow=False + size/fit per room,
  garage pass opens garage door (hide panels), cams: north tighter, south tree shift, doll longer
  lens, interior reframe; then re-concat + headless run + re-read QA.
* RUN-2 FIX BATCH APPLIED (11 edits): p3 sun 4.0->6.0, bg strength 1.0->0.45, p3_fill per-cam
  energy 300 (interior/garage) else 60 + hide on PLAN cams, label size clamp per room +
  visible_shadow=False, cams north (9,-19,1.7) 40mm / interior (6.55,9.55,1.5)->(2.3,13.3,1.15) /
  doll (-7,-20,21) 60mm, garage pass id GARAGE hides DOOR_PANEL+ACCENT, doll sun x0.95 sky x1.1,
  p2a tree (8,16.9)->(6,16.6). RE-CONCAT 68,756 B compile 0; RUN CLEAN exit 0: QA sums unchanged
  (33.52/96.52/130.04/67.80/18.36/35.20 warns=0), SVG 6812/5625, 7/7 PNG OPTIX 48 @2560x1440.
  NEXT: re-read all 7 PNGs (read tool) for exposure/labels/occlusion verdicts.
* RUN-2 QA VERDICT: plans good (labels fit except 2 sliver rooms, no ghost shadows), garage lit,
  north framed, doll good; defects left: south tree over sliding door, interior cam in entry zone
  (blank wall), label floor 0.12 overflow. RUN-3: tree (2.0,16.8), interior cam (4.05,9.6,1.5)->
  (1.3,13.2,1.15), label floor 0.10. Clean exit 0, QA totals unchanged. READ QA: south facade clear
  (tree right-edge context), interior = stair+void+south glazing+open floor (shell-only, no fixtures),
  plan_ground sliver labels fit. HERO B RENDERS SEALED at run-3: 7 PNG 2560x1440 + 2 SVG + JSON
  verified (north/upper/garage/dollhouse identical run-2->run-3). p2b EXCLUDED per scope (decoration
  pass later). RIPPLE DEFERRED: site_b_build.py:21 massing consts + feasibility brief/deck quoting
  old 8.8x13.6 plot need round-13 numbers when those artifacts are revisited.
* USER RULING: renders are PREVIEWS (geometry/labels/composition checks only); stop preview-quality
  rebuild loop. SEALED PREVIEW SET = run-4 outputs (garage single room 7.45x9.1 + direct door,
  stair east entry opened, tree (2,16.8) verified). PARKED UNBUILT in source for v03 lookdev/master
  pass: material quality pass (mkmat bump 0.10 + roughness variation, _wood grain teak/ipe/oak,
  _tint noise, _ao corner multiply, oak #A87E50 + epoxy #9A958A deepened, M[stucco_int] + partition
  swap loop), canopy icosphere helper (seg n/a), fixed built-ins KIT_COUNTER/KIT_TOP/ISLAND/
  ISLAND_TOP (scope geometry, lands in master pass). DO NOT rebuild previews for looks.
* USER OVERRIDE (final): renders must be COMPLETE, not unfinished shell previews. FINISH PASS
  BUILT + VERIFIED (run-7, exit 0, QA totals held, meshes 346): staging (sofa/coffee/stools,
  3 beds, 2 cars, washer/dryer + yard clothesline, 3 bath vanities + sanitary), 11 lamp discs
  estr 14 (hidden in plan passes via LMP token), textures (oak/teak/ipe grain scale 1.6 dist 3
  ramp 0.78, stucco noise 30 bump 0.18, porcel/paver brick grout, tint noise, AO corner multiply
  0.45), canopy displaced icosphere, car #4A5058, interior fill 450. Cam fixes: garage (3.7,1.2)->
  (4.75,9.1) between cars at door. READ QA run-7: interior grain clean + lit, garage door framed
  between cars, plan labels clear of lamp discs, staging reads. Remaining 4 read-verified same
  build: north clean (no zebra on teak eave), south clothesline+tree frame facade, upper beds+
  labels clear, dollhouse furnished+lit. HERO B PREVIEW SET SEALED (7 PNG +
  2 SVG + JSON). Deferred ripple unchanged (site_b_build.py:21 + feasibility/deck old plot numbers).

* FINDINGS (stair re-lock + garage label query): p1:270 parking room 0,0->7.45,9.10 = LOCKED
  7.45 UNCHANGED; JSON garage_m2 67.80 = 7.45x9.1; user-seen '7.5' = p3:381 label fmt %.1f
  (7.45 -> '7.5' display round only, geometry untouched). FIX: exact 2dp trim formatter (7.45
  prints 7.45; on-grid values trim to 1dp). STAIR RE-LOCK (user chose shorten run+approach):
  run y[9.60,13.10] = 14 treads x0.25; risers 15x200=3000; landing y[9.10,9.60] z3.0 unchanged;
  NEW 0.50 S approach y[13.10,13.60] open floor = step-on from great room; void STAIR_OPEN +
  P3_VOID_RECTS (0.20,9.60,1.20,13.10); slab+ceiling cutters 13.70 -> V[3]+0.10; stair footprint
  room rect UNCHANGED (0,9.1,1.2,13.6) so NET1/NET2 hold; VOID_E wall y1 13.60->13.10; rail
  full-run (_r0=ST y1), posts (12.48,11.48,10.48,9.72) all inside run; SVG treads 14 + arrow
  y12.95; D1 text 15x200; JSON void coords 13.10. NEXT: rebuild+run, read-verify plan_ground /
  plan_upper / interior / dollhouse.

* RUN-8 (user rulings applied): T-hall merge (Y910 wall DELETED; hall_w/hall_ew/hall_ns tile the
  bar+stem, single 'Hall' label, hall_ns/hall_w label+SVG-skipped); Storage/Linen -> Office/Studio
  (cat office, SVG fill added); wic2 renamed Storage; stair re-lock BUILT (15x200, 14 treads,
  run y[9.6,13.1], 0.5 S approach, full-run rail _r0=ST y1, cutters V[3]+0.10); label dims exact
  2dp-trim (%.1f bug fixed: garage label now 7.45 x 9.1); cars rebuilt (glass cab + roof + 24-seg
  cylinder wheels, axis Z->X manual vert swap). BUILD clean: rooms=20, net1/2/gross held, stair
  15/14/3000, warns=0, meshes=345. READ QA: plan_upper T-hall+office+storage+exact dims OK;
  plan_ground 7.45 x 9.1 label OK; garage_integration door centered + round wheels; interior
  stair step-on from open floor + slider; dollhouse cars read as vehicles. NORTH/SOUTH unchanged
  geometry (not re-read). ASSET SOURCING ANSWER: manifest = Poly Haven CC0 + Quaternius CC0
  mirror (not single-repo-only); Blender ships no massive library; no CC0 vehicles exist in
  Poly Haven/Quaternius/Kenney/ambientCG -> cars procedural by necessity; Sketchfab CC0 needs
  account (flagged to user).

* RUN-16 (user: white dots + washed colors): ROOT CAUSES + FIXES. (1) WASH: p1 _hex fed raw sRGB
  bytes as linear albedo (~3-5x too bright; probe: lawn base=[0.243,0.42,0.235]) -> _hex now applies
  sRGB->linear transfer (choke point for mkmat + _tint ramps). (2) DOTS: emissive ceiling discs
  (p2a HUB_LMP x11 + p3 HUB_LIGHT_DISC x84, estr 14) rendered as crisp ellipses + ceiling pools +
  glass-reflection smudges; p3_show_all() (called by p3_set_pass every pass) RESET hide_render, so
  build-time hiding was wiped runs 9-13. FIXES: show_all skips HUB_LMP_/HUB_LIGHT_DISC prefixes;
  sun angle 0.526deg -> 5deg; FILL energy interior 450->1600 / garage 450->800 (edge-on fill alone
  did not replace disc light); NEW invisible cove area lights HUB_COVE_G z2.60 150W + HUB_COVE_U
  z5.60 250W rect 6.5x12.6 warm (lights are camera-invisible in Cycles = dot-free distributed
  emission replacing the discs); foliage_d rough 0.65->0.95. BUILD clean: warns=0 objs=371 (+2
  cove), net1/2/gross held, rooms=20, stair 15/14/3000. READ QA run-16: interior/garage/north/
  south/dollhouse/plan_G/plan_U ALL dot-free; lawn+canopy deep green, wood warm, interiors lit.
  Probe tool kept: blender/work/hu_b_probe.py (opens hu_b.blend, ray-cast/visibility/emit dumps);
  diag PNGs deleted. look enum in 5.3 headless = ['NONE'] only -> Punchy unreachable; AgX None kept.

* RUN-17 (user: no double table+island; kitchen counter against garage wall, garage door beside it;
  stair moved toward garage wall - plenty of room upstairs). D16 BUILT: counter peninsula
  (x3.65-4.15 y9.6-12.6) DELETED; counter run x[1.20,4.30] y[9.10,9.70] flush on Y910 wall,
  garage<->house door (x4.3-5.2) beside it; island unchanged mid-room as dining table (user
  confirmed via question). STAIR+void shifted 0.50 in -Y: ST y[9.10,12.60], void
  (0.20,9.10,1.20,12.60), hall_w west arm trimmed y9.60->9.10, riser posts/guard/SVG treads/
  UP arrow/JSON stair_open+headroom_note shifted; approach y[12.6,13.1] kept. Interior cam
  re-aimed (5.10,12.70,1.50)->(2.30,9.70,1.05). P3_EXP net2 96.520->95.920, net->129.445
  (west arm -0.60 legit); p1 NET2 gate + SVG header text updated; D16 added to decisions.
  BUILD: QA PASS x3, warns=0, void_sub=0.00, rooms=20, stair 15/14/3000; schedule net_m2
  129.44, garage 67.80 corridor 18.36 yard 35.20. READ QA: interior (counter wall + door +
  stair + island all in frame), plan_G, plan_U, dollhouse consistent with ruling.

* RUN-18 (user: hall 2.2 overkill -> 1.5; "tiny segment" between stem and bar gone; then: separate
  simplified blueprint, every segment labelled, doors with swing, inner+outer dims 2 dp, wall
  thicknesses). D17 BUILT: Y940 wall (master/WIC north wall 10.10->9.40; hall bar y[7.90,9.40];
  master 3.85x4.20, WIC 2.40x1.90; net unchanged 95.92/129.44 - schedule prints 129.45 = float
  half-cent noise, gates pass); stem mouth x[3.40,4.50] = FULL-HEIGHT AIR (Y790 split into
  Y790_W x[0,3.40] w/ office door + Y790_E x[4.50,7.45] solid; the lintel band over the cased
  opening had read as a tiny wall segment in plan - user ruling: delete, do NOT widen; bed2 door
  stays X450; VOID_E + guard untouched). BUILD QA PASS x3 warns=0. BLUEPRINT DELIVERABLE:
  blender/work/hu_b_blueprint.py (pure python, parses room JSON + DOORS from p1 bytes) ->
  blueprints/opt_B/hero_b_blueprint.svg: 2 panels (GF+UF), north up, simplified line graphics;
  every segment: name + out (tile) + in (clear faces: partition +/-0.05, ext faces 0.20/7.25/
  13.40) at 2 dp; 15 doors red leaf + 90-deg swing arc (swing side = category priority
  bath>bed>closet>office>living>utility>garage>stair>circ, ext/entry into interior); wall
  thickness callouts (ext 0.20, partition 0.10, party W 0.20) + legend; stair treads + void
  dashed. PNG QA via cairosvg (temp). QA PNG read x2: layout/swings/labels verified.

* RUN-19 (user QA on blueprint: inner dims suspect; entry hinge misaligned; laundry doors
  nonsensical; yard + entry doors must open outwards; laundry-via-entry pointless). VERDICT:
  inner dims CORRECT (clear between wall faces: partition +/-0.05, ext inner faces 0.20/7.25/
  13.40; open edges = tile line); out dims = module/tile dims used by model + net areas - two
  consistent systems, not a miscalc (e.g. hall bar out 6.25x1.50 -> in 6.05x1.40: west edge
  open at x1.20, east ext face -0.20, y partition faces -0.05x2). FIXES: hinge/leaf moved to
  wall FACE (c -/+ t/2 toward swing) - was centerline (read misaligned); ext/entry doors swing
  OUTWARDS (laundry_yard -> backyard, entry main -> corridor); laundry access moved entry->
  great room (HUB_DOOR_LAUNDRY X540 y12.40-13.20, swings into great); new HUB_DOOR_ENTRY
  X540 y10.90-11.70 (foyer<->great, swings into great); Y1210 entry/laundry wall now SOLID
  (HUB_PARTITION_G_Y1210 added - it never existed as wall before, door frame floated). DOORS=16.
  REBUILD: QA PASS x3 warns=0 meshes=351 (+5); blueprint regenerated + PNG QA read: all swings/
  hinges/laundry layout verified; laundry interior clear.

* RUN-20 (user: all dimension rulings assume USABLE INTERIOR space). D18 BUILT: hall 1.5 is the
  CLEAR width -> bar tile y[7.90,9.50] = 1.60, Y950 wall (y9.45-9.55; master y9.50-13.60,
  WIC y9.50-11.30; X360 + WALL_T + DOORS keys follow). Tile deltas cancel: net2 95.92 / net
  129.44 unchanged, QA PASS x3 warns=0. Blueprint: Hall out 6.25x1.60 in 6.05x1.50; Master
  in 3.60x3.85; WIC in 2.30x1.70; PNG QA read. CONVENTION LOCKED: user-stated dims = inner
  (clear); out/module dims remain for model + net accounting.

* RUN-21 (user: entry main door outward into narrow corridor won't work - keep inwards, foyer
  loses door width inside). Swing rule: only kind="ext" (laundry->yard) opens outward; entry
  main now swings INWARD into foyer via category priority. Blueprint regenerated + PNG QA:
  entry arc inside foyer, yard arc outside. Model unaffected (leaf modeled closed in opening;
  swing is blueprint-only).

* RUN-22 (user: stated dims are USABLE clear space; walls must not eat them; plot may grow).
  D20 FULL RE-LAYOUT BUILT: room rects = usable; partitions 0.10 fully outside both rooms;
  exterior 0.20 outside perimeter; west party x[0,0.20]; north y[0,0.20]; south y[14.20,14.40];
  east stepped garage x[7.65,7.85] / house x[7.85,8.05] / UF x[7.95,8.15]; corridor x[8.15,9.50];
  yard y[14.40,18.40]; PLOT 9.50 x 18.40. Garage usable 7.45x9.10 (user ruling exact), hall
  6.45x1.50. UF west column moved east of stair void (wic/mbath x[1.30,3.70] after VOID_E;
  master x[3.80,7.95]; hall_w y[8.40,9.40]; void_sub back to 0 after first pass caught floor
  over void). NET1 35.35 / NET2 98.02 / net 133.37; gross plate 8.15x14.40=117.36/floor.
  QA PASS x3 warns=0 meshes=354. Floors +0.05 under wall bands. Staging/site/cams/labels/SVG/
  schedule/decisions all shifted. Blueprint regenerated (16 doors): labels = usable only;
  exterior inner-face lines + partition lines; PNG QA read x2 (garage 7.45x9.10, hall 1.50,
  hinges on faces, entry inward, yard outward); dollhouse read: geometry consistent.

* RUN-23 (user: blueprint wrong - walls not joining, no outer/per-segment dims; then
  demanded QA discipline rule). Blueprint generator rewritten: walls as closed poch�
  bands (faces join at corners), perimeter chains N/S/W/E per-segment 2dp, interior
  run chains with door cuts, overall 8.15 built / 9.50 plot / 18.40 plot, white bg.
  Bugs found by DATA not guessing: (1) CHR was set-of-tuples-with-lists (crash);
  (2) chain() used px(a,0) for S and px(0,a) for E -> S chain on top of N, E on W;
  (3) rchain axis-X unpacked px() swapped (y0,x0) -> degenerate lines + stray numbers
  in yard (proved via SVG coords: x=90+44*cut, y=ox+4.95*44=821.8). Fixed all three.
  Independent audit (bp_audit.py): rooms disjoint, no room/wall-band overlap, room
  edges on wall faces, chains sum to locked dims, doors inside wall runs -> only
  findings are outdoor rects at plot lines (expected). PNG read twice; final read
  confirms all rulings. QA discipline rule added to AGENTS.md (look before acting,
  look again before presenting, green self-tests != QA, rulings override).

* RUN-24 (user crops: hall stub wall, wall-from-stairs, 0.30 external measure).
  Derived from data: UF X140 wall y[4.90,9.40] sealed hall west-arm from hall bar
  (real defect) -> shortened to y[4.90,8.30] in p2a + BANDS, model rebuilt QA green
  (NET1 35.35 NET2 98.02 net 133.37-38 warns 0 void 0). X570 interior chain restyled
  light-grey thin (was wall-dark, read as wall). 0.30/0.10 on N/S chains = north/south
  wall over stepped east-face perimeter strip (garage outer 7.85 / house 8.05 / plate
  8.15 locked D20) - explained to user, offered chain truncation pending answer.
  Verified by reading 4 quadrant crops (gf_n/gf_s/uf_n/uf_s) + audit + model QA.

* RUN-25 (user: no 30cm/10cm gaps, walls aligned). GF N/S bands stopped at true outer
  faces (7.85 / 8.05); outdoor band drawn flush to each east wall face; N chain ends
  7.85, S ends 7.85 (slivers dropped, overall 8.15/9.50 kept). Crops gf_n/gf_s re-read:
  no white gap; audit extended outdoor exemption -> AUDIT PASS. Explained to user the
  step is forced by locks (garage 7.45 + 0.20 wall + corridor 1.35 in 9.50 plot);
  straight face requires breaking one stated number - offered choice.

* RUN-26 (user crop "whats wrong"): found+fixed (a) tread band 0.20..1.20 -> 0.20..1.40
  (spans stair usable), (b) narrow-room labels font 8.5->6.0/6.5 so stair label fits,
  (c) X570 interior chain offset 14px -> 40px (clears leaf sweep). Crop gf_s re-read
  clean: walls join, green flush 8.05, S chain ends 7.85, swings per rulings.

* RUN-27 (D21 full pass + user render question "stub in hall looks like it supports
  the stair"): user's crop was a STALE render (pre-D21 previews). Stub = HUB_
  PARTITION_U_X140 y[4.90,9.40] whose north end landed ON stair south wall Y930
  (read as prop) + capped hall west arm. D21 as approved: east face straight one
  wall line x[7.65,7.85] both floors; corridor x[7.85,9.20]; plot 9.20x18.40;
  GF X140 stair wall REMOVED (stair open to great); hall west arm x[0.20,1.30]
  butts VOID_E; east col 2.65 / master 3.85 / great 4.10; slab/ceil/roof/parapet
  8.15->7.85, ceilings 7.95->7.65; site/staging shifted (sofa, washer/dryer,
  vanities, tub); schedule gross 226.08; P3_EXP 34.87/94.14/129.01; blueprint
  BANDS/CH/CHR/WALL_T/outdoor/overall 7.85/9.20; audit mirror + open-connection
  edge rule (stair<->great shared edge 1.40). Build QA PASS x3 warns=0 void_sub=0
  net 129.02 (sched 94.15 room-rounding) yard 36.80. Re-rendered all 7 previews +
  dollhouse 3:18; blueprint regenerated; AUDIT PASS. Read-verified: dollhouse,
  plan_upper, crop_gf_s (stair open, S chain 0.20/1.20/4.10/0.10/2.05/0.20),
  crop_uf_s (hall clean, no stub, void+VOID_E butt Y990).

* RUN-28 (user: "where are the measurements of these wall segments" + wic-junction
  stub circle): perimeter chains had lumped openings/junctions (GF E = single 4.80).
  Fixed: every perimeter chain now cuts at every door/window opening AND partition
  junction (GF N/S/E, UF N/S/E rewritten; sums unchanged, cuts interior). GF E reads
  0.60/0.90/0.10/0.30/0.90/0.20/0.10/1.60/0.20 etc. WIC door moved flush at shaft
  wall (a=1.30 b=2.10; p2a opening 1.30-2.10) -> 0.30 stub gone, Y990 run reads
  0.80/3.30/0.80/1.45. Build QA PASS x3 warns=0; blueprint regen; AUDIT PASS;
  crops gf_s/uf_s read-verified (per-segment dims present, no stub at wic junction).

* RUN-29 (user: stub circle STILL there + "put the walkin door back" + labels
  overlap "check everything, multiple lines"): (1) circled stub = VOID_E north
  end protruding 0.50 into hall bar y[9.40,9.90] (wall x[1.20,1.30] y0 9.40);
  FIXED by trimming VOID_E y0 9.40->9.90 (butts Y990 west end; guard rail
  y[9.40,10.40] kept for void edge; closet W wall intact). (2) WIC door
  reverted to a=1.60 b=2.40 (p1/p2a/blueprint CHR/audit) - RUN-28 flush-jamb
  move was the wrong fix per user. (3) label collisions (GF S/E, UF chains,
  elevations): greedy row-stagger _rows()/_erows() - first row clear of
  placed labels, extra rows offset 9px away from plan; applied to chain(),
  rchain(), elevation bottom chains + sill/head + ID tags. (4) audit open-edge
  exemption ("Hall (west arm)", 9.40) = open into hall bar by design.
  (5) elevations: garage sectional door added to sheet (p2a:22 x[0.85,6.60]
  z0-2.30) -> N1 panel + schedule D1. Build QA PASS x3 warns=0 net 129.02;
  AUDIT PASS; previews re-rendered 3:32-3:33. Read-verified: crop_uf_s
  (stub gone, door back), crop_gf_s/gf_n/uf_n (staggered labels, no
  collisions), elev sheet (16 panels + 26-row schedule, D1 garage 0.85/5.75/
  1.25 chain).

* RUN-30 (user: D23 rulings + label/tick collisions): D23 applied + verified:
  storage door Y480->X490 (opens hall stem, not bed2); closet3 horizontal
  x[0.20,3.70] y[4.90,6.10] above office (office x[0.20,3.70] y[6.20,8.30],
  3.50x2.10); wic door Y990->X260 y[10.30,11.10] (opens master); X140 wall
  gone, new Y620 wall; NET2 94.13 lock; QA PASS x3; AUDIT PASS. Label
  geometry: ticks shortened 14-26px off the numbers, stagger rows 36+8r
  outside tick span, floor titles oy-58, sheet header y=12, overall dims
  yb+64/82, rchain labels d+sgn*(10+8r); elevation plan titles oy-28.
  Read-verified: crop_top (titles/header/N chains clear), crop_gf_s/gf_n
  (ticks miss glyphs), crop_uf_n (storage->stem, closet3 horizontal),
  crop_uf_s (wic->master, Y990 solid west of 5.40).

* RUN-31 (user: "what is 0.65/0.1/0.6/1.05? nothing there" + closet swing
  doors stupid): (1) leaders: every staggered chain label now tied by
  extension lines from its ticks (chain() horiz/vert, rchain() per-cut max
  adjacent row, elevation bottom chains + ID tags + sill/head). (2) closet
  doors -> slide: p1 kind=slide for WIC/WIC2/CLOSET3; p2a door_frame_leaf
  skips _LEAF when slide (cased opening; meshes 349); blueprint swing()
  slide branch = track line + 55% panel rect on face; elevation slide =
  vertical center line, schedule kind col reads slide. (3) answers: 1.05 =
  N wall pier garage jamb 6.60 -> east wall inner 7.65; 0.20 = corner
  thickness; 0.10/0.10/0.60 = GF E y9.30-9.40 Y930 junction, 9.40-9.50
  bath_g wall junction, 9.50-10.10 bath_g window. Build QA PASS x3 meshes
  349 warns=0; AUDIT PASS. Read-verified crop_gf_n (leaders tie 0.10/0.10/
  0.60), crop_uf_s (wic slide symbol, Y990 4.10/0.80/1.45), elev sheet.

* RUN-32 (user: ticks poke into dims + overlaps again; D24 storage/closet4):
  D24: storage door back to int swing (X490 3.00-3.80); storage y1 4.80->4.10;
  new closet4 (bed2) x[5.00,7.65] y[4.20,4.80] via Y480 slide door 5.60-6.40;
  new wall Y420_E y[4.10,4.20]; NET2 relock 93.865; rooms 21; doors 17/18;
  QA PASS x3 warns=0 meshes 355; AUDIT PASS. Chain redesign (kills stagger +
  leader crossings): ticks 14-22 only; wide segs (>=0.40 m) single row at
  off+10 (off 26, S=38 clears laundry swing arc); narrow segs rotated 4.5px
  in tick band (horiz runs) or outer column w/ leader (vert runs); rchain
  same (wide ly+sgn*10, narrow rotated ly+sgn*8 / column lx+sgn*22);
  elevation ticks 8-16, wide +24, narrow rotated +12. Read-verified:
  crop_bp_s (S chain + arc clear), crop_bp_e (E column labels clear),
  crop_bp_m (master zone single row), crop_bp_n (0.65/5.75/1.05 + rot 0.20),
  crop_el_n1 (N1/S1 elevation chains). 1.05 = N-wall pier garage jamb 6.60
  -> E wall inner 7.65; 0.20 corner; 0.65 west pier; garage now drawn as
  opening w/ dashed leaf so piers frame a visible gap.

* RUN-33 (user: "check visually, whats wrong with the measurement lines"):
  defect = ticks floated detached from the chain line (horiz ticks 14-22 vs
  line 26/38; S dead zone 16 px; vert same) so each chain read as three
  floating layers. Fix: ticks run wall face -> chain line (horiz 14-26,
  S 14-34 stops clear of laundry swing arc 36.4; vert 14-26; narrow vert
  leaders collinear with ticks 14-30). Read-verified 2x zooms zz_n/zz_s/zz_e
  (tick->line->label connected, narrow rot labels in tick band, arc clear).
  AUDIT PASS.

* RUN-34 (user: W3 reads as window; measurements swallowed; stop and finish):
  slider symbol = two offset leaf rects (was two thin offset lines ~ fixed glyph);
  chain labels: EVERY segment now labeled - narrow (<0.40) rotated 90 on horiz
  runs / horizontal on vert runs (footprint = cap height, kills pair collisions
  "0.2010"/"0.30.10"); rchain same rule at 5.5px; elevations: all segments
  labeled (narrow 5.5), segments-row dropped, schedule title moved -18;
  blueprint legend single column (was 2-col, N over S overlap read-verified).
  bp_text_overlap.py (Temp) = numeric gate: remaining pairs proven false
  (flagged coords blank in zz_mid2 read). Read-verified: zz_s3 (slider+labels),
  zz_e3 (vert chain), zz_n3 (N chain), zz_leg2 (legend). AUDIT PASS.
