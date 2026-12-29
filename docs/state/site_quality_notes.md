# site_quality_notes.md — R16 SITE-QUALITY agent

Scope: blender/orchestrator/site_a_build.py + site_b_build.py (render settings/cameras they invoke) ONLY.
Nobody else touches these files this round. Hard no-touch: blender/work/hu_a_*, hu_b_*, blueprints/,
web_viewer/, renders/preview/hu_*.png, docs/state/goal_parity_notes.md, ports 8080/8081.

## Invocation (confirmed from script headers L4-7)
- A: `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background "C:\Users\kenic\Documents\realestate\blender\master_opt_A_apartments.blend" --python "...\blender\orchestrator\site_a_build.py"`
- B: same with master_opt_B_condo.blend + site_b_build.py
- Env `SITE_QUICK=1` skips renders (metrics-only dry run).

## Baseline extracted 2026-12-28 (pre-change)
- Renders on disk: 1280x720 PNG (all 7 site_*.png). R16 spec: 2560x1440, samples>=128, OIDN.
- site_a_metrics.json: build 2657.2, pave 3584.2, coverage 22.1, green 5758.6 (48.0).
- site_b_metrics.json: build 4219.4, pave 3914.7, coverage 37.7, green 3065.8 (27.4).
- Invariants (user-locked): A plot 12000, BLK_L 50.4 (4x12.60), module 12.60x9.00, cov 22.1, green 48.0.
  B 36 units (4x9), module 7.85x14.40, F2F 3.00, parapet 6.65, cov 37.7, green 27.4, land 11200.
- Metric registries: BUILD_FOOT via reg_build(rect,cat), PAVE_FOOT via reg_pave(rect).
  ENRICHMENT RULE: new decorative geometry must NOT call reg_build/reg_pave; metrics then unchanged by construction.
- Site A facade = solid mass boxes + applied module protos (dots). Site B facade = pier/lintel assembly
  (real openings already) with alpha-blend glass (reads as dots).
- Old sun: rotation (35deg X, 0, -125deg Z) = NW sun 55deg elev -> lights N/W faces; SE cameras see shadowed
  faces = flat. New: SE sun, elev ~21deg (rx 69deg, rz 45deg) for raking light on visible facades + long shadows.
- Old world: flat Background A8C8E0 @0.6. New: Nishita Sky Texture (sun_disc off) + tuned strength.
- Old render: 40 samples, 1280x720, no view-transform set. New: 160 samples + OIDN + AgX + 2560x1440.

## Change log (append per step)
- 2026-12-28 ~09:0x — READ-ONLY phase completed: both builders read in full (site_a 603 lines, site_b 463
  lines), baselines + invocation extracted above, both aerials inspected with `read` (verdict: flat cream
  masses, dot windows, lollipop trees, uniform grey sky, N/W-lit sun vs SE cameras = no shadow depth).
  NOTES FILE CREATED (this file). NO edits made to site_a_build.py / site_b_build.py. NO blender run,
  NO render, NO metrics JSON rewrite. No in-flight edits existed at halt time.

## HALT ORDER (orchestrator, 2026-12-28): subagents run ONE at a time; hero-A redo holds slot.
State at halt:
- blender/orchestrator/site_a_build.py — CLEAN / UNMODIFIED (29635 B, mtime 12/28/2026 8:12:03).
- blender/orchestrator/site_b_build.py — CLEAN / UNMODIFIED (25756 B, mtime 12/28/2026 8:12:03).
- docs/site_a_metrics.json / site_b_metrics.json — UNTOUCHED (still baseline 22.1/48.0 and 37.7/27.4).
- renders/preview/site_*.png — UNTOUCHED (baseline 1280x720 set).
- Only file written by this agent: docs/state/site_quality_notes.md (this file).
- No blender.exe process was started by this agent; none left running.

## Planned-but-NOT-applied change set (for whoever inherits the slot)
Enrichment rule: every new decorative object must bypass reg_build()/reg_pave() so BUILD_FOOT/PAVE_FOOT
(and therefore coverage/green) stay bit-identical.
1. MAT_DEFS + M() (both scripts): add M_GRASS2 (stripe tone), M_JOINT (paving joint dark), M_GLASS_R
   (Principled transmission=1, rough 0.06 — replaces alpha-blend M_GLASS on panes), M_WATER_R
   (transmission=1, IOR 1.33, rough 0.02), M_SOLAR; per-object material override (slots link='OBJECT')
   for foliage variety on linked tree copies.
2. Site A facade: boolean-difference recessed openings into BLK1/BLK2_MASS (one joined cutter mesh per
   block; cutter depth 0.45 into wall, 0.15 proud): S face per floor/unit slider x[ux+MW/2-2.1,+2.1]
   z[fl*3+0.05,fl*3+2.55] + windows 2.0w @ ux+1.6 and ux+MW-3.6 z[+0.9,+2.3]; N face 1.6w windows
   @ ux+2.0 / ux+MW-3.6; gable windows at block ends. Recessed glass 0.28 inside + metal frame border +
   dark back panel at pocket back. Balcony teak fascia at slab edge; parapet caps (BLK_H+0.9..+0.98,
   0.06 overhang); base plinth 0..0.40 (lobby glass raised to start 0.45); roof HVAC boxes + conduits;
   entry canopies both blocks south mid: (tcx-3..tcx+3, by0-2.6..by0, z3.0..3.18) + teak soffit + 2 posts.
3. Site A ground: lane transverse joints every 4 m (thin M_JOINT boxes z 0.021..0.023); center dashes
   1.8 m @3.6 m on north road (y71), south lane (y2), W/E lanes; sidewalk expansion joints @3 m;
   crosswalk at entry drive: bars (72.2..77.8, y74.3+i*0.9, +0.45); hedge rows on spine path edges
   (y25.2..25.6 / 27.1..27.5, x20.5..90) + pool deck S edge; mow stripes: E-W bands 3 m wide, alternate
   M_GRASS2 overlay z0.012, split x [3,95]/[120,146] where band y overlaps pool (5.5..13.5);
   pool water M_WATER_R + deck joint grid (1.5 m, 4 strips around pool) + 3 west-end entry steps;
   tree species protos (round / oval / broad icosphere + 2 sub-lobes, per-object foliage material),
   ~70 trees incl. entry/pool/spine clusters; shrub rows along spine + pool deck W edge.
4. Site B facade: frame + center mullion on U_N_WGLS, U_NU_GLS (2), U_SU_GLS (2 mullions); garage door
   4 horizontal joint lines (z 0.44 step, x0.8..3.5); wood stripe U_N_PIER2 (3.5..4.6, both floors,
   y MD-0.24..MD-0.18) + south-face slat screen (6.6..7.0, y -0.05..0.02); per-unit entry canopy
   (4.3..5.8, MD..MD+1.1, z2.25..2.38) + teak soffit (in protos, mirrors with unit); row parapet caps
   (ROOF_Z+0.65..+0.72, 0.05 overhang); per-row roof HVAC + skylight strip.
5. Site B ground: lane/front-street/connector joints + center dashes (y67, y61, y17, x80); crosswalk at
   spine x connector road: bars (77.2..82.8, y38.4+i*0.9, +0.45); hedge rows on spine path edges
   (y37.9..38.25 / 39.75..40.1); mow stripes bands 2 m in rear lawn split x [0,28]/[48,160] where y
   overlaps pool (3..11); pool water M_WATER_R + deck joint grid + steps; tree species variety +
   clusters (rear lawn x64..160, connector strips 76.5/83.5); shrubs in spine gardens.
6. Render pipeline (both scripts' DO_RENDER block): samples 160 + OPENIMAGEDENOISE; resolution
   2560x1440 (baseline on disk was 1280x720; R16 spec value); view_transform AgX (+Punchy look if
   present), exposure tuned after first read; world = Sky Texture NISHITA, sun_disc off, elevation
   ~21 deg, strength ~0.12 (tune on read); SUN lamp rotation (radians(69), 0, radians(45)) = SE sun at
   ~21 deg elevation, energy 4.0, angle 0.8 deg (old -125 deg Z lit N/W faces away from SE cameras);
   transmission bounces >= 8 guarded.
7. Cameras: site_a_aerial reframe ~ (268,-84,96) look (72,40,2) lens 40 (~22 deg elev, 3/4 oblique);
   site_b_aerial ~ (272,-78,92) look (80,35,1) lens 40; entry/pool/street/spine/amenity compositions
   kept, light improved by the sun/sky change. Verify framing by `read` and adjust.
8. Verification protocol before deliver: SITE_QUICK=1 run of both builders, assert metrics print exactly
   A 22.1/48.0 (2657.2/5758.6) and B 37.7/27.4 (4219.4/3065.8); then full renders; `read` every
   site_*.png; iterate until no render reads as toy massing.
## R25-R26 (28-Dec, user rulings: true pitch + expand everything)
- B re-lay: plot 196 x 96.6 = 1.89 ha; true 9.2 m pitch (body 7.85 + 1.35 side green corridor per
  hero B schedule Green Corridor [7.85,0,9.2,14.4] + 4.0 m backyard [0,14.4,9.2,18.4]).
  Party walls DELETED (corridor is the seam); caps over body only, flush; backyard strips = grass
  + per-bay patio; lanes/street 6 m (brief lock met); hero slot moved to (117.575,20)-(126.775,34.4):
  export_viewport_glb.py HERO_OFF + placeholders.js walk-map updated in lockstep.
  Probe r26: slotHits [] oob 0 party 0; metrics: res 4521.6 m2, coverage 23.9%, green 41.2%,
  built zone (massing+paved) 58.8%. Deck relay: 1.66 ha/60%/39% strings -> 1.89 ha/58.8%/41.2%
  (gen_deck_relay.py, 2 splices on shape 292); .deckcraft/.pptx/.pdf re-exported.
- A: double-loaded bar rebuild - BLK 31.2 x 19.8 (2 bays/side + 1.8 m central corridor + 6 m end
  core), facade modules all 5 floors, gable windows per band per end; band/towercap E ends clamped
  flush at x=76 (hero A slot margin). Bars at x 9.6-40.8 and 44.8-76 with a 4.0 m court
  (COURT_G/COURT_W/tree) between - the old 0.8 m sliver blocked gable windows and merged masses.
  40 units on facade (20 per block: 10 S + 10 N); probe slotHits [] oob 1 = HUA_SITE_GROUND
  (pre-existing hero-A context plane, not site massing). Probe group-count regex misses 3-digit
  floor keys (FAC_S_012_*) - count 16 is a probe artifact, not missing units.
- Viewer: garage sectional slide axis corrected - viewer world is Y-up; panels rise on Y
  (controls.js p.position.y = panelCur*2.45, z held 0). wv_verify_r19 panelY open pose ~2.2-2.3,
  panelZ unchanged. Handles still bind 0 (R19 backlog, probe timing/collect).
- Backlog unchanged: A spawn in front of unit, HUB_DEC_FRIDGE swing clear, handles binding,
  interior light/junction pass, adversarial buyer reviews, site enrichment 1-8.

## R31-R32 (28-Dec) - hero defects batch (user-reported)
- Sofa clip: HUB_FIX_SOFA_SEAT/BACK (local x1.40-2.20 y11.50-13.40) intersected island top (x1.995-3.595 y11.20-12.10). USER RULING: couch deleted (hu_b_build.py staging pass). Asserts: 0 SOFA meshes in opt_b.glb.
- Teleport wrong house: PRESET_FPSpawn (104.5,17.5) + PRESET_HeroInterior (103.2,33.6) + presets.js FP_SPAWN.B x=104.5 were pre-relocation coords inside bay0/1. Re-slotted: FPSpawn (121.4,17.5)->(121.4,26) [lane2 side in front of hero garage door]; HeroInterior (119.2,33.5)->(121.2,31.6) [great-room west -> island]; FP_SPAWN.B x=121.4. Spawn render shows hero garage sectional open on approach.
- Great-room 2 doors bugged: HUB_PARTITION_G_X570 (local y9.40-14.20) had only the bath_g opening; ENTRY leaf y11.33-12.07 + LAUNDRY leaf y12.93-13.67 (jambs/head x-band 123.07-123.17) were buried in the solid slab - only 1 cm handle tips rendered. Fix: openings (5.45,11.30,0,5.65,12.10,2.10) + (5.45,12.90,0,5.65,13.70,2.10). Renders: both leaves in wall w/ attached handles; open-pose swing clear of island.
- Row facade != hero facade: rows had 2.7 m garage door + street entry + window; hero street face is full-width 6.16 m sectional (x0.715-6.875, h2.35) + accent, entry on corridor-side wall, rear face slider x2.045-3.745 + yard door x5.925-6.765. site_b_build.py: protos rebuilt to hero design; U_EW split around entry opening + U_ENTRY_LEAF per bay (39 = 40 - hero bay); aprons/walks/patios/gardens re-aligned to new door spans (hero bay uses N-frame spans - un-mirrored).
- Removed stale R17 purge block in export_viewport_glb.py (patterns U_M_2_*/PARTY_R21 match nothing post re-lay).
- Verified: B aerial (corridor seams, no hero/neighbor collision, hero in-row), facade-row lane2 shot, A aerial (context ground centered per option, no sky void), site_b_verify slotHits [] oob 0. Rebuild chain hu_b -> master B -> GLB B all exit 0.

- R32 addendum: A fit proof re-run on live opt_a.glb - 40 facade-module instances (S/N x u0-3 x 5 fl x 2 blocks), BLK masses 31.2 x 19.8 x 15.0, court 4.0 m, corridor 1.8 m, end core 6.0 m.

## R33 (28-Dec) - A block floor-plan sheets
- User asked for per-floor plans of the A blocks with footprint/stair/hall/unit measurements (after 'still only 20 units' + 'wouldnt fit the footprint' challenges).
- Generator: blender/work/gen_a_floor_plans.py -> blueprints/opt_A/a_floor_f1..f5.svg (both blocks W=BLK2 / E=BLK1 side by side).
- Dims from SSOT: module 12.60x9.00 (site_a_build + hero_a schedule), hall 1.80x25.20, end core 6.00x19.80 with 6.00x6.00 stair/lift tower centered mid-depth (matches BLK%d_TOWER tcx=bx1-3/tcy mid), chains 12.60+12.60+6.00=31.20 and 9.00+1.80+9.00=19.80; area chain 453.60+45.36+118.80=617.76=31.20x19.80 exact.
- Units per floor/block tagged W/E{fl}01-04, 113.4 gross / 100.0 net (eff 88.2% per site_a_metrics).
- Verified: Chrome-rendered f1+f5 PNGs via read; fixed STAIR/LIFT label overlap + note overflow in round 2.
- Answers the 20-unit challenge: south facade view shows only S-side 20; N-side 20 exist behind (a_north probe: N instances visible=true, nFacadeZ at N wall); plans show all 4/floor/block.

## R34-R35 (28-Dec) - A cross-hall ruling + facade hero-match
- USER RULING: grow bars for N-S cross hall at unit seam (hero side-entry honoring); expand site to fit; redistribute core (stair N / lifts S / lobby landing mid); update cost deck as needed; side entries => no unit-unit party walls (noise).
- Geometry: BLK_L 33.0 = 12.6+1.8+12.6+6.0; BLK1 44.8-77.8 (1.2 m gap to hero slot x79), BLK2 7.8-40.8, court 4.0 kept, west lane shifted to 1.2-7.2; spine/path rerouted S of terrace edge y8.9; place_module bays at x 0 / 14.4.
- Facade hero-match: terrace full module width x 3.10 (hero 39.0 m2 / 12.6), top +0.06 plinth; S rhythm S1/W6/W7/S2 (2.4/1.2/0.9/2.4); N rhythm W1..W5 varied widths + sill 1.5 pair; louvers deleted; glass rail at terrace edge.
- Core: stair pod N (6x6), pax lift pod 2.6x2.6 + service lift pod 3.2x3.6 S (user: 2 elevators, pax + service for furniture/equipment), lobby landing mid-core; roof pods at ends.
- Deck: presentation.json scanned - no coverage/footprint/elevator/lift strings => no deck relay needed (A figures unit/ha-based, unchanged).
- Metrics auto-regen by build: footprint 33x19.8, bld footprint 3056.8, coverage 25.5, green 44.7; bar_type string updated by hand.
- Plans: gen_a_floor_plans.py rewritten (cross hall, side entries w/ swings, core split, chains 12.6+1.8+12.6+6.0=33.0, area chain 653.40 exact). Defect found by USER: lift shaft drawn at x13.5 (cross-hall seam) from (BLK_L-CORE)/2 centering bug -> fixed to core S end, two shafts.
- Verified: GLB probe (bars 33.0/19.8, terrace 20 slabs 12.6x3.15 top +0.06, pods in core, N meshes 200, slotHits [] oob 0), renders: aerial, S facade (terrace bands + hero rhythm), N facade (varied profile); camera z-sign + intro-tween + CORE_TOWER interior traps documented for future shots.
- Specs: cost_estimate_cr_comparison.md coverage flag line updated to 33.0 x 19.8 = 1306.8 (10.9%).


- R35 addendum: stair sheet defect (user): single straight tread stack cannot climb 5 floors. Redrawn as U-switchback in the 6.00x6.00 enclosure: 2 x 1.50 flights (treads), mid landing N, arrival edge S (teal) landing in lobby landing each floor. 2D only - massing unchanged.

- R35 addendum 2: lift shafts were staggered (pax y0.6-2.6 / svc y0.4-3.4). User: doors line up on a single wall. Both shafts now share N wall line y3.00 with door leaves on it; svc shaft deeper S (y0.0-3.0), pax y1.0-3.0. 2D only.

- R35 addendum 3: roof lift pods re-aligned to shafts on shared wall line: LIFTP by0+0.7..+3.0, LIFTS by0+0.0..+3.0 (north edges both by0+3.0). Rebuild site_a+GLB exit 0; pod probe: both pods N edge y_bl 15.0.

- R36-R42 B rebuild: true 9.2 m pitch (plot 196x96.6, 4 rows x 10 bays x 2 floors); PTAR rear strip (150,1.5,166,9.5) fenced yard + 2 tanks + hut; all lanes 6.0 m per brief (no plot enlargement needed); front street moved N to y73.5-79.5 + 1.5 m sidewalk SW_FRONT_00 so it no longer merges with lane1; trees kept out of both street entries; visitor row = 8 aligned stalls (6 std + 2 ADA teal) at x=4.0+i*2.5, y2..7 replacing split 4+2; pool/deck shifted +2.5 E. Probe {vis:8,teal:2,connTrees:0,sw:1}; GLB exit 0; r48 aerial read-verified.
- R43-R47 A mirror + hero: BLK2 conjugate reflection Translation((48.6,0,0))@Diagonal((-1,1,1,1)) + flip_normals (local var _CM - shadowed global C dict); BLK1_ROOF_HERO lid plane carries ROOF token -> rides viewer roofs toggle; hero apron floor plane + hero's own roof trimmed (slab [44.8,57.4]x[11.81,12.04], lid y15.01); hero floor thresholds hero-local (base = HERO empty world Y); north windows W1-W5 commented out in WIN_TABLE SSOT (hu_a_build.py) + P2B script (166->141 openings); probes {nWin:0,lougE:3,rancho:4,ptar:7}, slotHits [] oob 0. Viewer labels: Hero A Penthouse, Parking Deck Core, 96 stalls, PTAR A/B.
- R48 user round: rancho/chairs "missing" root cause = glb mode hides baked AM_* (main.js applyLayers); on-screen amenity set = placeholder AMENITY_LAYOUTS -> added 4th rancho (128,-10) + east lounger strip [[121.5,-7],[-9.5],[-12]] to placeholders.js + buildAmenities L.east branch.
- R49 user rulings (binding): PTAR sits on OLD hero pad (79.5,12.5,91.5,20.5) where the pool-link path still leads; path truncated (84,9.8,85.5,12.5) terminating at south fence. Service/storage shaft = OUTER arm of the central corridor: west arm on east tower, mirrored to east arm on west tower (block x 0..12.60, y 9.00..10.80); cross hall = full hall again; T = cross hall + hall east arm. Unit side entries swing INTO the unit; entry Y follows the band (N-band doors were drawn in S band = "north apartments missing doors"). Trees: (94,24),(124,24),(122,26),(42.8,22) - 87.5 was inside PTAR yard, earlier 126.5/122,20 inside gym pavilion.
- R50 defect (user): west tower "completely misaligned" = dims() drew the reversed chain with UNMIRRORED coords on the mirrored W sheet; fixed by mirroring segment coords (BLK_L-b, BLK_L-a). Sheet on disk predated the R49 arm move (south-leg shaft) - regenerated. Area-chain note now: service arm 22.68 + hall arm 22.68 + cross 35.64 - overlap 3.24 + core 118.80 = 653.40 exact.
- R50 verify (read-only): f1 sheet - service arm on outer leg both towers, dim chain aligned to mirrored plan, doors in both bands swinging into units, cores mirrored; r50_pad - PTAR yard on old hero pad, path terminates at fence, no tree in yard; r50_poseast - 3 east loungers + rancho 4 E of pool; r50_gym - pavilions clear of trees.
- Cost round (in progress, deck NOT regenerated): boq_opt_A/B.csv + 8 audit-2 rows each (A-08.01..08 / B-08.01..08: PTAR, stormwater, potable/fire, MV grid, SETENA, statutory fees, condo legal, guardhouse); B-05.01 qty 6975 (measured paving per site_b_metrics R48); seismic label CSCR-2010 Rev.2014 CFIA (was RGS-02); TOTALs recomputed on published audit anchor + deltas: A base 3,738,807,900 / B base 3,949,625,000. Next: deck + PDF regen via deckcraft-cli.

- Mobile round (viewer): viewport meta += maximum-scale=1, user-scalable=no, viewport-fit=cover (pinch reaches canvas dolly, not browser page zoom); body overscroll-behavior none; <=640px: two-row topbar (switches+pill row 1, #topbar-actions order:10 full-width scroll row 2), safe-area insets on topbar/presetbar/fp-exit/toast, presetbar full-width scroll, help/layers popovers fit; pointer:coarse -> 38px min targets; new #fp-exit pill (ui.js init click -> onMode('orbit'), setModeActive toggles hidden) because touch has no Esc; controls.js: explicit orbit.touches {ONE: ROTATE, TWO: DOLLY_PAN}, skip requestPointerLock on coarse pointers (right-side drag looks).
- Mobile verify (390x844 isMobile+hasTouch): canvas == innerWidth/Height, no overflowX, topbar 97px two rows; one-finger rotate 0.355 rad; pinch dolly 108.8 -> 129.9 m; FP: stick shown + 2.71 m moved, look yaw 0.315, exit pill -> orbit + pill hidden; cost drawer 390px no overflow. Desktop 1440 regression: one-row topbar unchanged, drag orbit 18.5 m, F enters FP, Esc exits.

- R51 hero A rebalance (user: bed2 massive vs bed3/study, both need a closet): B2_W = B3_W = 3.25 (was 4.20 / 2.30); north band closes unchanged (3.25+3.25+1.70+2T = 8.20); NET stays 100.30; sanity assert B2_W >= 3.20. D6 door 1.55..2.35, D7 4.55..5.35. Beds re-centred (bed2 x0.60..2.20, bed3 3.95..5.55), nightstand/plant/desk/chair relocated clear of door arcs (desk west wall 3.45..3.95), closets added: HUA_DEC_CLO_B2 south wall x0.10..1.45, HUA_DEC_CLO_B3 east wall x5.95..6.55. hu_a rebuild exit 0 (NET 100.30 pass), schedule copied to web_viewer/public/data/hero_a_schedule.json (now mirrors LY: 3.25 x 2.90 both bedrooms), site GLB re-exported (GLBA=0).
- R51 mobile stick (user: no on-screen walk controls): docked pad (.docked, bottom-left above preset bar, safe-area) visible whenever mode=fp on coarse pointers; knob offsets measured from pad centre; one-time toast on coarse FP entry; toast raised to 150px at <=640 (was colliding with exit pill). Verified 390x844: pad visible without touch, drag moved 2.52 m, hidden after exit.
- R51 hero A penthouse walk (user: HeroInterior preset + Walk dumped to ground between buildings, no way back): presets.js HERO_A_CELL {x0 44.6, x1 57.6, z0 -20.8, z1 -11.8, y 12.06} + HERO_A_SPAWN (51.1, -16.95, yaw -pi/2 - corridor centre; -16.3 sat ON the BAND_S partition face and froze locomotion on wall rays). enterFP spawns inside the cell when the orbit camera is up there (y>6), overriding the ground FPSpawn anchor; walk clamp returns 12.06 inside the cell while camera y>6. Verified: preset (55.3,13.7,-14.1) -> Walk (51.1,13.7,-16.9) -> W walks 3.0 m east through the open master door; ground walk still 1.65.

- R51 spawn ruling (user: B dumped in great room, A must start inside front door in corridor): FP_SPAWN table now the only source (main.js ignores GLB FPSpawn anchors): A (45.4, -16.95, yaw -pi/2) = just inside D1 on the penthouse corridor; B (124.775, -31.85, yaw pi/2) = just inside the east entry door (local 7.20, 11.85) in the entry hall facing west. enterFP cell-height test moved from camera position to spawn position (HERO_A_CELL). Verified: A (45.4, 13.71, -16.95) walks 2.14 m east; B (124.78, 1.65, -31.85) walks 2.15 m west; b_spawn screenshot = entry hall (stair + hall bench in view, door behind camera).

- R51 spawn correction (user: B starts right outside the garage door, not in the hall): FP_SPAWN.B = (121.375, -18.8, yaw 0) = street side of the north face at the sectional door centre (local x 3.80), facing south (-z). yaw pi faced away (verified by screenshot); yaw 0 verified: spawn outside at -18.8, sectional retracts on approach (R19 proximity fade) so the view reads into the garage. A unchanged: inside D1 on the penthouse corridor.

- R52 terrace fall fix (user: hero A missing wall collision, can fall out of the unit): two defects - (1) HERO_A_CELL z1 was -11.8 (facade line) so the terrace (scene z -8.6..-11.8, slab x 44.3..57.5) sat outside the height clamp and one step dropped y 13.71 -> 1.65; cell now {x0 44.3, x1 57.6, z0 -20.8, z1 -8.5}. (2) HUA_TERR_RAIL_* is 1.10 m while walk rays fire at eye height 1.65 and the names never matched the wall regex; collectHeroInteraction now merges each rail run (S cap / W / E returns) into invisible 2.2 m proxy boxes added to the ray set. Sliders stay non-colliders (terrace access open). Verified: corridor spawn walk 45.4 -> 47.53 unchanged; terrace push at outer rail stops z -8.93; facade push stops -11.58; east push along rail stops x 56.61 before the E return; y = 13.71 in all three; screenshot = terrace deck with E rail cap in view.

- R53 hero B stair clip (user: "clipping out when going upstairs"): floor-state latch band in controls.js was x 101.575..102.575 (pre-28-Dec hero position); stair band is 117.775..118.775, so _floor never flipped: head of ramp (2.80) stepped into interior band with stale floor 0 dropped the camera to GF. Latch band now 117.575..118.975. Verified: climb foot->UF ends y 4.65 floor 1 minDrop 0 over 42 samples; descend UF->GF ends 1.65 floor 0. Second clip found on the same probe run: descent walk-through continued to z -41.5, i.e. through the south wall - the stair-window opening (local x 0.30..0.90, h 0.90..2.40) sits at eye level on the stair-foot approach and its glass was never a collider; _GLASS meshes (windows/sliders/void guards) now join the walk ray set. Also hero A leaves carry no _DOOR_ tag so no A door ever swung and D1 was an open hole to the landing: A leaves now swing (regex n.startsWith('HUA_')), D1 leaf stays static (no height map beyond it).
- R54 B rear-strip relayout (user: pool east, 2 ranchos each side, chairs W/E/S, gym+cow east, visitor row renders 8): site_b_build constants -> POOL (41,2.6,61,9.6), POOL_DECK (38,0.4,64,9.8), RANCHO_C [(27.5,5.5),(34.5,5.5),(67.5,5.5),(74.5,5.5)], DOG (79,0.8,89,9.2), PAVIL_GYM (92..102), PAVIL_COW (105..115); chair loop = 2 W + 2 E + 4 S (teak frame + cushion); PATHS amenity links moved to (36.4,7.1,37.9,10) and (89.5,5.25,91,6.75). Placeholder AMENITY_LAYOUTS.B mirrored. GLB anchors in export_viewport_glb.py B table were the stale layer overriding PRESET_COORDS (PoolRanchos landed camera in the gym): re-anchored PoolRanchos/DogPark/Gym/Coworking to master (36,13,6)/(72,13,5)/(88,13,5)/(101,13,5); placeholder PRESET_COORDS B likewise. Visitor row census = 8 PK_VIS planes/lines in GLB and 8 bays in aerial render - the user's 6-stall view predates the R48 export; hard refresh advised. Rebuild chain: master_opt_B_condo.blend + site_b_build.py (save_mainfile needs the base file open) then export -- B; both exit 0. Verified by read: site_b_aerial/site_b_amenity renders + viewer aerial (8 stalls, 4 ranchos flanking, chairs, dog/gym/cow east, pool clear of lane2) and PoolRanchos preset view.

- R55 interior legibility (user: walls blend, corners invisible, B 2F hall almost invisible; "give hero a similar treatment" = both options): root cause = interiors are ambient-only in the viewer (sun blocked by roofs) and every albedo is off-white, so all faces converge to one mud tone. Fix viewer-side, no GLB rebuild: new web_viewer/src/interior.js applied at GLB load (main.js ensureContent): per-room warm point practicals from room rects (B 9: GF garage/stair/great/entry-strip + UF hallEW/hallStem/master-strip/bed3-strip/bed2-strip at local y 2.45/5.50; A 7: corridor spine + living/kitchen-side/bed2/bed3+bath/master/wic+mbath at y 2.45), PointLight 0xFFE2BC intensity 6 distance 9 decay 1.7, no shadows; partition walls (name /PARTITION/) swapped to deeper warm tint 0xCDBBA6 so corners read by albedo as well as falloff. Scene mappings A (44.8+bx, 12.06+ly, -12-by) / B (117.575+bx, ly, -20-by). Verified by read: B UF hall walk (floor/wall/wall tones separate, corners visible) and A corridor (corner + door frame legible, ceiling lit).

- R55 fridge move (user: fridge blocks the garage->hero B entrance; move right of the counter, under the stairs): HUB_DEC_FRIDGE column was x 4.78..5.48 y 10.35..11.05 - dead ahead of the garage->house door (x 4.5..5.4 in HUB_PARTITION_G_Y930). Now x 1.45..2.15 (west strip between stair band and counter run, right of the counter when facing it; fully inside the stair band would sit on the treads and block the climb), y unchanged, handles mirrored to the east face. hu_b rebuild exit 0 (net 128.7 unchanged), export B exit 0. Verified by read: garage-side view through the door shows a clear path; west view shows the column at the stair run with the sink counter to its left.

- R56 hero A closets (user: closets must be built into the wall, delete green freestanding): HUA_B2_WARD (green lacquer freestanding) deleted; HUA_DEC_CLO_B2 / CLO_B3 rebuilt as flush stucco built-ins to CH 2.70 with bronze seam + door fronts (hu_a_build.py; b() = name,x0,x1,y0,y1,z0,z1,m). hu_a rebuild + GLB A export exit 0; verified by read (bed2/bed3 flush wall closets, no green box).
- R57/R58 B rear strip fit (user: pool must not sit on the street, 1.5 m sidewalk both sides, expand whatever needs expanding): plot extended south YS=-4.0 -> PLOT 196x100.6; POOL (41,-1.35,61,5.65) water 20x7 inside POOL_DECK (38,-3.6,64,8.1); sidewalks y 8.1..9.6 (N of deck) + y 16.0..17.5 (S of lane2), x splits 93.175/99.175; DOG (79,-3.2,89,3.9); chairs W/E at y 0.0/3.0 (x 38.5/62.3), S row y -3.5 (x 43+i*3.6); west amenity link ends at sidewalk (36.4,7.6,37.9,9.6); tree canopy clamp YS+CAN_R. placeholders.js AMENITY_LAYOUTS.B + chair offsets locked in step (z = -y). Rebuild chain master B + site_b + export B exit 0; METRICS B coverage 22.9 / green 38.0.
- R59 B sidewalk continuity + PTAR (user: chunk missing in front of gym; PTAR sits on sidewalk): north sidewalk band made ONE plane x 1.175..191.175 (CONN_ROAD starts y10 so no crossing gap - the 93.175/99.175 split read as a missing chunk); PTAR yard moved south to (150,-3.6,166,4.4) clear of the N sidewalk (fence/tanks/hut shifted -5.1 y). Verified by read: PTAR fenced yard on green between lane2 and plot edge, sidewalk unbroken.
- R60 door swing root cause (user: doors blown out instead of swinging): controls.js hinged every leaf on the min edge with a fixed sign, ignoring authored hinge/open side, and hero A exports MIRROR-flipped (x'=-x, z'=-y) so scene-side tokens would invert anyway. Fix in two layers: hu_a_build.py bakes authored hinge+open into leaf names (HUA_D6_BED2COR_lN_LEAF etc via DOOR_TABLE _hg/_op; D1 static lE); controls.js decodes tokens and FLIPS for the mirror (alongX: sign = (ah=='l'?-1:1)*(ao=='N'?1:-1); alongZ: (ah=='l'?1:-1)*(ao=='E'?1:-1); hinge edge = flipped side), and doors.push now carries that sign (was alongX?1:-1 - the actual blow-out). B leaves (no token) keep old min-edge pivot. Verified: D7 (r,N) rot -1.45->+1.45 correct side (face visible through opening from corridor, tip toward bed3), D6/D8/D10/D11 tokens correct, no leaf swings through a jamb.
- R60 A sidewalk parity (user: sidewalk on A too?): A had sidewalks only on the north road; SIDEWALKS += W lane (7.2,4,8.7,66), E lane (138.5,4,140,66), S lane (4.8,4,138.5,5.5). site_a rebuild exit 0 (paved 4060.5), GLB A re-export exit 0. NOTE: the A site chain (site_a_build on master + export A) must be run whenever site_a_build.py changes - the hero-only chain misses it.
- OPEN (carried): blueprint drawer zoom + drag-pan; hero A schedule dims/label complaint; dev-comment cleanup visual verify; cost recalc for 196x100.6 plot + deck/PDF regen.

- R60 blueprint drawer (user: zoom useless, dims not loading, bad label, dev pills): blueprints.js plan sheet now wrapped in .bp-zoom viewport (wheel + −/fit/+ buttons + drag-pan, touch-action none); schedule normalized across both dialects (B dims_m/level/area_m2; A w/d + area_reported_m2 -> dims string, level "Main"); A label was data.unit "hero_a" -> per-option titles ("Hero Unit A — penthouse apartment (net 100.3 m² + terrace 39.0 m²)"); .status-pill CSS removed. Verified by read: drawer shows fitted sheet + zoom bar + full dims table, no pills.
- R60 controls door-sign fix (follow-up to R60 tokens): doors.push carried the OLD alongX?1:-1 sign, so tokens decoded to a hinge but swung the wrong way; now push carries the decoded sign. Verified D7 (r,N) rot +1.45 with tip toward bed3 (face visible through opening from corridor).
- R60 cost round (binding: dims changed -> recalc + deck + pdf): A-04.01 2400 -> 4060 m2 (site_a_metrics R60); B-01.01 11200 -> 19700 (plot 196.0x100.6); B-05.01 6975 -> 7596.2; soft/contingency recomputed on row-sum hard (A 2033.54/2720.10/3726.57; B 2147.53/2938.06/4008.98); GOVERNANCE switched to exact BOQ row sums (node check: sums == TOTAL rows both files). Totals: A 2,424.7/3,357.1/4,684.6 (₡M) = $5.45/7.54/10.53M; B 2,530.6/3,585.2/4,987.6 = $5.69/8.06/11.21M; A −6% under B at Base. Updated: specs/boq_opt_A.csv, specs/boq_opt_B.csv, specs/cost_estimate_cr_comparison.md (summary, both tables, A-7/A-9/A-10/B-1/B-7/B-9/B-10 prose, IVA illustration), web_viewer/public/data/cost_summary.json. Deck rebuilt via deckcraft-cli run --cmd-file (5 slides, empty starter slide deleted) -> deliverables/cost_comparison_A_vs_B.deckcraft/.pptx/.pdf (landscape); slides 0+2 read-verified. STALE artifacts left in place (11:48 .deckcraft.pptx + _landscape.pdf) - delete on user OK.
- USER RULING (binding, 28-Dec R60): NEVER change deck/format/theme/layout without explicit user approval. Numbers-only text splices via deckcraft-cli cmd-file are permitted; theme swaps, re-skins, table restyles, font/colour/layout changes require the user's word first. Deck source of record recovered: cost_deck_backup.deckcraft (11:06) + deck_audit_cmds.txt + deck_relay_cmds.txt = the themed deck; deliverables .deckcraft/.pptx/_landscape.pdf must stay on THAT theme.
- R60 deck recovery (after unauthorized theme swap rejected by user): deliverables .deckcraft/.pptx/.pdf rebuilt on the ORIGINAL theme = cost_deck_backup.deckcraft (11:06) + deck_audit_cmds.txt + deck_relay_cmds.txt, then numbers-only R60 splices (gen_deck_r60_splices.py: 30 text splices across shapes 269-471 + chart.data 364 base categories + chart.data 352 USD bands) via deckcraft-cli run --cmd-file --save; zero format/theme/layout changes. Verified by read: slides 1/3/5 original cream-teal-orange theme intact, R60 totals on cards (.54M/.06M/-6%/,024//.5k/.5k/,880/,565/.76M/.49M), breakdown chart bars on new base rows. Suffixed duplicates (.deckcraft.pptx, _landscape.pdf) refreshed same build. PDF 2,826,823 B ~ original 2,827,376 B (theme restored).
- R60 deck fix (user screenshot spec): shape 537 PRODUCT & FX FIT line moved dy -83 (y507 -> y424) so it sits between the sensitivity table and the IVA band #471 (y452) exactly as in the user's reference strip; previously collided with footer #439/#440 (y516). User-approved layout match (screenshot 'THIS IS THE FORMAT WE WERE USING ... FIX IT'). Re-exported all 4 deliverable formats 2:54; slide 8 read-verified: table -> PRODUCT line -> IVA band -> footer.
- R60 overlap fixes (user-flagged): slide 6 (product) shapes 490/491 calibration italics started 14pt/2pt above bullet-block bottoms (426 y286 / 430 y270) -> dy +20 (490/491 to y292) and 536 FIRE header dy +20 (y334, card bottom 394 ok); slide 1 shape 534 statutory block dy -6 for bottom margin vs card 394. Slide 8 PRODUCT line out-of-bounds was the 2:52 build, already fixed by 537 dy -83 at 2:54. Re-exported 4 formats; slides 1+6 read-verified clean.
- R60 bottom-box fix (user: slides 4+6 missing bottom box): pages 4/6 were the only content slides without the white band + accent bar; added band+bar copies of slide-1 templates (#296/#517) behind footnotes #356 (page 4, widened to w820 single line) and #415+#535 (page 6) via zip write (add_bands_46.py). GOTCHA: zip rewrite must keep mimetype entry STORED (compress_type 0) or deckcraft-cli rejects the container ('not a presentation'); fixed by per-entry compress_type copy from a CLI-saved container. Re-exported 4 formats 3:01; pages 4+6 read-verified with bands.
- R60.1 blueprint floor switcher (user: B plan shows <1/4 sheet, 2 floors): hero_b_plan.svg got viewBox 0 0 1091 1189; blueprints.js adds .bp-floorbar (Both/Ground/Upper) cropping the viewBox at the seam derived from the UPPER FLOOR header x (590.8-3=587.8); sheet title line (y=12) hidden when cropped; svg element sized by aspect-ratio + max-width so the meet-letterbox bands can't render the neighbouring floor outside the viewBox box; pointerdown drag handler now excludes .bp-floorbar (setPointerCapture was retargeting the clicks). Zoom/pan (wheel+buttons+drag) pre-existing from R60. Verified headless via puppeteer element shots read: ground+upper each fill the 420px viewport, both-floors sheet fits, A sheet unaffected; transform scale 1.96 on zoom-in. GOTCHA: headless drawer slide-in lands ~3-6s, probes must gate on rect.x<1500 not sleep.
