# Hero Unit A — build notes (single source of truth per AGENTS.md read discipline)

Task: Hero Unit A 100 m² net apartment. Deliverables: blender\work\hu_a.blend,
blueprints\opt_A\hero_a_room_schedule.json, hero_a_plan.svg, 5 PNGs in renders\preview\
(hu_a_plan, hu_a_south_elevation, hu_a_north_elevation, hu_a_interior_living, hu_a_dollhouse).
STRUCTURE ONLY (no furniture/staging). Headless Blender CLI only, NEVER the t3u blender MCP
(port 9876 = orchestrator live GUI). Write roots: blender/work (hu_a*), blueprints/opt_A
(hero_a*), renders/preview (hu_a*). Do NOT touch hu_b_* (parallel agent).

## 1. PROBE RESULTS — Blender 5.3.0 headless (hu_a_probe.py, ran 2026-12-27)
- version 5.3.0 (5,3,0), win32. HIPEW warning harmless.
- view_settings.view_transform: enum shows ['NONE'] in headless BUT current = 'AgX'.
  => DO NOT touch view_settings; AgX already active. Exposure: leave default (1.0).
- Sky node ShaderNodeTexSky: sky_type enum {SINGLE_SCATTERING, MULTIPLE_SCATTERING,
  PREETHAM, HOSEK_WILKIE}; default MULTIPLE_SCATTERING (no NISHITA).
  Props present: sun_disc (bool, default True), sun_elevation (rad), sun_rotation (rad),
  altitude (100), air_density (1.0), aerosol_density (1.0 — NOT dust_density),
  ozone_density (1.0), sun_intensity (1.0, range 0-1000), sun_size (0.0095).
  NO .strength / .turidity / .sun_size_factor on node => node strength via Background node.
  sun_rotation = compass bearing clockwise from +Y; API angles RADIANS.
  sun_disc=False (separate Sun lamp does the sun); crisp_daylight: elev 58°, az 40°
  camera-relative (rig rotates with camera), energy 4.0, color #FFF3E0; sky: altitude 58?
  => spec: Nishita-style params altitude 58/air 1.0/dust 0.5/ozone 1.0 mapped to
  MULTIPLE_SCATTERING + air_density 1.0 + aerosol_density 0.5 + ozone_density 1.0.
- Cycles: preferences.addons['cycles'].preferences.compute_device_type='OPTIX' set OK;
  devices: RTX 5080 (CUDA, use=True), i9-14900K (CPU, False), RTX 5080 (OPTIX, True).
  scene.cycles.device enum {CPU, GPU}. samples default 4096; use_denoising True;
  denoiser OPENIMAGEDENOISE; denoising_use_gpu False (set True); adaptive True;
  sample_clamp_indirect 10.0; max_bounces 12.
- Boolean modifier material_mode enum {INDEX, TRANSFER}, default INDEX (fine).
- World.use_nodes=True emits DeprecationWarning (removed in 6.0) — works in 5.3.

## 2. GEOMETRY LOCK — §7 rounding rule (orchestrator directive 2026-12-27: "lock final
## geometry at 0.1 m granularity per §6/§7"). SUPERSEDES earlier 'report-only' reading.
- §7: plan dims max 1 decimal, round half up; re-derive chain, don't round labels;
  NET target 100.0 ±0.5 (NOT ±0.05); areas at 0.1 m².
- CHANGE: N3_W 1.86 -> 1.90. Chain: W_NORTH = 2.10+.10+1.90+.10+1.80+.10+2.30+.10+1.80+.10+1.80
  = 12.20 = W. A_LIV = W - MS_W - NOOK_W - 2T = 12.20-3.30-1.80-0.20 = 6.90.
- NET = south (a+MS_W+NOOK_W)*DS + north rooms = 12.00*4.20 + 49.95 = 50.40+49.95 = 100.35
  (within ±0.5 ✓). North rooms: Kit 2.10*4.30=9.03, Bed3 1.90*4.30=8.17, Hall 1.80*4.30=7.74,
  Bed2 2.30*4.30=9.89, Laundry 1.80*1.45=2.61, Bath2 1.80*2.75=4.95, WIC 1.80*1.75=3.15,
  MBath 1.80*2.45=4.41 => 49.95.
- Terrace: TERRACE_W = W+2TW-0.40 = 12.20; D=3.20; area 39.04. GROSS = W*D + terrace
  = 12.20*8.60 + 39.04 = 104.92+39.04 = 143.96.
- Module exterior (for orchestrator re-instancing): envelope 12.60 x 9.00 m (walls incl.,
  x -0.20..12.40, y -0.20..8.80); south terrace clear 12.20 x 3.20 (slab 12.80 x 3.50 incl
  fascia); roof+eaves slab x -0.80..13.00, y -4.90..9.40; railing 1.10 high.
- NEW key x (y ALL unchanged: DS=4.20, Y_CB=4.30, laundry y 4.30-5.75, bath2 5.85-8.60,
  WIC 4.30-6.05, mbath 6.15-8.60, D=8.60):
  kitchen 0-2.10 | bed3 2.20-4.10 | hall 4.20-6.00 | bed2 6.10-8.40 | col1 8.50-10.30 |
  col2 10.40-12.20 | master 7.00-10.30 | nook 10.40-12.20. W=12.20.
- SHIFT RULE for p2a/p2b/p3 literals: every X literal >= 4.06 -> +0.04 (rigid translation
  for everything east of bed3 and south-band east of living; relative clearances preserved).
  Y and Z literals NEVER shift. Exceptions:
  * S1_LIV slider (2.00..4.80, south wall): KEEP 2.00..4.80 (2.80 clean width; west-anchored
    on living south wall; 4.80->4.84 would make 2.84 = §7 violation).
  * S2_MST slider (7.60..10.00): SHIFT -> 7.64..10.04 (rigid with master; width stays 2.40).
  * W3 bed3 N (2.50..3.70): KEEP (bed3 west portion; grew east only).
  * bed3 east-anchored fixtures: west edge <4.06 must ALSO shift (keep depth clean) — check.
- NEW room areas (exact -> reported 0.1 m², round half up):
  Living 28.98->29.0 | Master 13.86->13.9 | Nook 7.56->7.6 | Kitchen 9.03->9.0 |
  Bed3 8.17->8.2 | Hall 7.74->7.7 | Bed2 9.89->9.9 | Laundry 2.61->2.6 | Bath2 4.95->5.0 |
  WIC 3.15->3.2 | MBath 4.41->4.4. Sum of rounded = 100.5 vs rounded NET 100.4 (100.35->100.4
  half-up) => residual 0.1 — NOTE in report (§7.3 allows, residual >0.1 must be stated).
- Terrace 39.04 -> 39.0. GROSS 143.96 -> 144.0.

## 3. GREP FINDINGS (edit targets located this session)
### p1 (hu_a_p1_core.py, 376 lines) — structure FULLY PARAMETRIC (partitions L359-366 use
### A_LIV/XS/NK_W; no stale x literals in code). Stale spots = comments/constants/asserts only:
- L176 comment "W = 12.16 exactly." -> 12.20
- L205 N3_W = 1.86 -> 1.90
- L211 comment "W = 12.16 is forced" -> 12.20
- L232-244 inline comments: 4.06->4.10, 4.16->4.20, 5.96->6.00, 6.06->6.10, 8.36->8.40,
  8.46->8.50, 10.26->10.30 (x2: col1 + master), 10.36->10.40 (x2: col2 + nook),
  12.16->12.20 (x2), 6.96->7.00
- L268-273 solver comment: 1.86->1.90; 12.16->12.20; "= 6.86" -> "= 6.90";
  NET comment "50.232 + 49.778 = 100.01" -> "50.400 + 49.950 = 100.35";
  target line "+/-0.05 ... 100.01" -> §7 "+/-0.5 ... 100.0"
- L276 assert abs(A_LIV - 6.86) -> 6.90
- L281 assert NET tolerance <= 0.05 -> <= 0.5 (§7.3)
- L282 assert A_LIV >= 6.80: 6.90 passes, keep.
### p2a (hu_a_p2_openings_a.py, 142 lines) — ALL 7 grep hits are COMMENTS (L108, 113, 125,
### 130, 132, 137, 138). Door calls appear XS-parametric (no literal hits). MUST verify by
### full read: D1 entry (hall north wall, sweep x 4.56..5.56 old -> 4.60..5.60) not caught.
### p2b (hu_a_p2_openings_b.py) hits:
- L66 comment "E x 12.16..12.36" -> 12.20..12.40
- L70 win W4_BED2_N 'x' 6.50, 7.90 -> 6.54, 7.94
- L71 win W5_BATH2_N 'x' 8.90, 9.80 -> 8.94, 9.84
- L74 win W8_NOOK_S 'x' 10.80, 11.80 -> 10.84, 11.84
- L108 slider S1_LIV 2.00, 4.80 -> KEEP (exception above)
- L109 slider S2_MST 7.60, 10.00 -> 7.64, 10.04
- W1/W2/W3/W6/W7 calls: no stale literals matched (W6/W7 east-wall t0/t1 likely parametric
  via W+TW) — verify on full read.
### p3 (hu_a_p3_fitout.py, 186 lines) hits (x-shift only; y/z never):
- L6 comment D1 sweep x 4.56..5.56 -> 4.60..5.60 (y 7.60..8.60 keep — y)
- L15/L17 comment D10 x 8.46..9.26 -> 8.50..9.30 (y keep)
- L78 KIT_TAPSPOUT: x 0.286..0.314 kitchen NO shift; y 5.70..5.962 keep
- L80 KIT_COOK: x 0.06..0.54 no shift; y 6.95..7.60 keep (7.60 is Y here!)
- L85 KIT_UPPER: x 0..0.35 no shift; y 6.80..7.90 keep
- L88-89 comment: aisle x 8.46..9.66 -> 8.50..9.70; D10 zone 8.46..9.26 -> 8.50..9.30
- L92 LND washer/dryer x 9.66..10.26 -> 9.70..10.30 (y keep)
- L96 LND_SHELF x 9.91..10.26 -> 9.95..10.30
- L101 WIC_BACK x 12.11..12.16 -> 12.15..12.20
- L103 WIC_SIDE_N x 11.61..12.11 -> 11.65..12.15 (y 5.96..6.00 KEEP — y)
- L105 WIC_SHELF x 11.61..12.11 -> 11.65..12.15 (y 4.79..5.96 keep)
- L108 comment B2 wardrobe x 7.76..8.36 -> 7.80..8.40; D6 sweep max x 6.91 -> 6.95
- L110 B2_WARD x 7.76..8.36 -> 7.80..8.40 (y 5.30..6.35 keep)
- L119 comment shower x 8.46..9.26 -> 8.50..9.30; glass panel 9.24..9.26 -> 9.28..9.30
- L121 B2V_BASE x 9.66..10.26 -> 9.70..10.30 (y 6.30..7.50 keep)
- L122 B2V_TOP x 9.64..10.26 -> 9.68..10.30 (y 6.28..7.52 keep)
- L126 B2V_MIRROR x 10.24..10.26 -> 10.28..10.30
- L128 comment WC x 9.40..10.00 -> 9.44..10.04; glass 9.24..9.26 -> 9.28..9.30
- L130 wc("HUA_B2_WC", 10.00, 10.26, 7.60, 8.20, 9.40) -> x_tank0 10.04, x_tank1 10.30,
  y 7.60/8.20 KEEP, bowl_west 9.44
- L131 shower("HUA_B2_SH", 8.46, 9.26, 7.80, 8.60, "e","s", gap=0.56, 'e') -> 8.50, 9.30
- L135 comment mbath shower NE x 11.36..12.16 -> 11.40..12.20
- L137 MBV_BASE x 10.36..10.84 -> 10.40..10.88 (y 6.25..7.15 keep)
- L138 MBV_TOP x 10.36..10.86 -> 10.40..10.90 (y keep)
- L142 MBV_MIRROR x 10.36..10.38 -> 10.40..10.42
- L147 shower("HUA_MB_SH", 11.36, 12.16, 7.80, 8.60, "w","s", gap=0.60, 'w') -> 11.40, 12.20
- UNCAUGHT (not in grep pattern): master bedroom fixtures, nook shelves, bed3 fixtures,
  living TV wall, terrace railing/planters, hall closet — full read required.

## 4. LOCKED CONTEXT (from earlier sessions — do NOT re-derive)
- Door schedule LOCKED (p2a comments): column order col1=Laundry/Bath2, col2=WIC/MBath
  (swap REJECTED — Bath2 loses legal door). Suite Nook = master vestibule
  (MasterBed->Nook->WIC->MasterBath). D10 in BAND_S x 8.46..9.26 old (->8.50..9.30),
  hinged EAST jamb, opens south into master; laundry west wall clear (fixtures on east).
- Door leaves CLOSED filling framed opening; swings documentation-only.
- p2a: WHT=2.10, DFW=0.045, DLI=0.012, LDN=0.010; cut_opening(wall_name,x0,x1,y0,y1,z0,z1)
  boolean+apply+delete cutter; _frame_x E-W frames; handle on min-y leaf face.
- p2b: WFW=0.05, WFI=0.005; win(name,wall,ax,a0,a1,t0,t1,sill,top); glass transmission
  upgraded in-script (Clear Green 1.0, Bronze Tint 1.0, Frosted 0.9); window sill 0.90/
  head 2.40 (baths 1.50); mullion if span>1.60; sliders living 2.80 (S1) / master 2.40 (S2),
  head 2.40, two-track bronze; entry landing.
- Window schedule: W1 Liv W (west y 0.60-2.60), W2 Kit W (west y 4.90-6.70), W3 Bed3 N
  (x 2.50-3.70 KEEP), W4 Bed2 N, W5 Bath2 N (sill 1.50), W6 MBath E (y 6.60-7.80, sill
  1.50), W7 Nook E (y 1.00-2.40), W8 Nook S.
- p3 six audit fixes applied+verified vs OLD geometry (laundry east-wall move, B2 WC
  rebuild, corner showers w/ entry gaps, soil/foliage mats, WIC shelf corner 0.918>0.90).
  Uniform +0.04 shift east of bed3 preserves all relative clearances.
- Dollhouse cut: walls cut at 1.30 m above FFL, cut faces #4F3A2A (M_IPE); hide roof group
  by prefix HUA_SLAB_ROOF_ (MAIN/SOFFIT_*/PARAPET_*) + HUA_CEILING_MAIN but EXCLUDE
  HUA_SLAB_ROOF_FLOOR_SLAB (doubles as floor slab). Fixture z-extents: shower glass
  0.04-2.00, head 2.00-2.04, mixer 1.00-1.10, kitchen <=0.915 — visible above cut.
- Cameras: plan = top ortho; elevations = 85mm long lens far distance, eye ~1.55-1.65 m,
  straight-on (assistant design — no shot-list recipe; document as deviation); interior
  SH-INT-A-01 24mm @1.5m entry-corner vantage 5-7m to far glazing (island doesn't exist —
  galley; deviation noted); dollhouse SH-DOLL-A-01 50mm ~26m height ~34m horiz ~37° down,
  sun 3.0 + boosted sky fill.
- Lighting: crisp_daylight sun elev 58°, az 40° CAMERA-RELATIVE (rig rotates w/ camera),
  energy 4.0 #FFF3E0; sky dome primary; fill = one large area light camera-left ~0.3x sun
  energy #E9F0F4; warm bounce card #F5EFE4; never crush shadows. AgX; exposure locked
  between paired shots. Sun disc OFF in sky texture (separate Sun lamp).
- Renders: Cycles OPTIX GPU (enable devices in-script), samples 32-64, denoise True,
  >=1920x1080; fallback CPU <=32 @960px. View EVERY render with read tool; fix+re-render
  (max ~6 iterations/problem). Empty interiors in interior/dollhouse = NOT a defect.
- Schedule JSON must parse; NET within tolerance. State file docs/state/hero_a_state.md
  -> DONE at end (short edit). Final reply: JSON-ish (files, net/gross/terrace, rooms+
  areas, iterations, QA results, deviations; log ALL tool failures).
- Tool failures so far: webfetch 404 x2 (docs.blender.org sky texture pages) — resolved via
  bpy API search + probe instead.
- Concat order p1->p2a->p2b->p3->p4 (p3 uses p2a cut_opening + p1 helpers/MAT). hu_a_build.py
  = truncated invalid first draft — DELETE/REPLACE, never run. Part files split +
  Get-Content concat (single large writes truncate). No subagents.

## 5. STEP LOG (append every step)
- [x] Probe ran: API surface confirmed (§1).
- [x] Geometry lock decided (§2): N3_W=1.90, W=12.20, A_LIV=6.90, NET=100.35.
- [x] Grep edit targets mapped (§3).
- [ ] Full read p1 L108-215 (helpers/door-schedule comments/constants context) + p2a + p2b
      + p3 (uncaught fixtures) -> extract to notes -> apply edits.
- [ ] p4 write (lights/cameras/dollhouse cut/save/JSON/QA printout) + py_compile.
- [ ] Delete hu_a_build.py; concat; Blender run; iterate.
- [ ] SVG generator; renders; QA; state doc DONE; report.
- [2026-12-27] REPLACEMENT hero_a_builder started (predecessor killed 20:16 for read-loop).
  Discipline: this notes file = only whole-file read source; targeted range reads ONLY at
  §3-flagged spots (p2a door calls, p2b W-calls, p3 uncaught fixtures), append after each;
  append to notes after EVERY step; verify every write (Get-Item); p4 in <=4KB chunks.
  Plan: (1) dirs listing; (2) grep exact stale text in p1/p2a/p2b/p3 for edit tool;
  (3) flagged range reads -> extract; (4) apply §3 edits; (5) write hu_a_p4.py chunks
  (lights/cams/dollhouse/save/JSON/SVG/renders/QA); (6) rm hu_a_build.py, concat
  p1->p2a->p2b->p3->p4, py_compile; (7) headless run (sentinels, timeout 600000);
  (8) iterate <=6/problem; (9) view every PNG via read; (10) hero_a_state.md DONE; report.
- [2026-12-27] VERIFY ROUND (greps + flagged p2a read L88-142):
  * p2a DOOR CALLS VERIFIED: all parametric or Y-literals — D1 = XS["h0"]+0.40 ..
    XS["h1"]-0.40 -> 4.60..5.60 automatic (no edit); D2 XS h0/h1; D3 0.40/1.90 (kitchen,
    keep); D4 XS b30; D5 3.00/3.90 Y + A_LIV param; D6 4.35/5.25 Y + XS h1 param;
    D7 XS n0/n1; D8 XS c20/c21; D9 6.40/7.20 Y + XS b21/c10; D10 XS c10. NO call edits.
  * p2a COMMENT edits (exact stale text confirmed): L108 "(x 6.86..6.96)" -> 6.90..7.00;
    L113 "(x 5.96..6.06)" -> 6.00..6.10; L124 "x 10.86..11.66" -> 10.90..11.70;
    L125 "vanity x 10.36..10.84" -> 10.40..10.88; L130 "(x 8.36..8.46)" -> 8.40..8.50;
    L132 "(x 8.46..9.26, y 7.80..8.60)" -> 8.50..9.30 (y keep); L137 "x 8.46..9.26" ->
    8.50..9.30; L138 "covers 8.46..9.26" -> 8.50..9.30.
  * p2b EXACT lines: L66 "E x 12.16..12.36" -> 12.20..12.40; L70 W4 6.50,7.90 -> 6.54,7.94;
    L71 W5 8.90,9.80 -> 8.94,9.84; L74 W8 10.80,11.80 -> 10.84,11.84; L109 slider S2_MST
    7.60,10.00 -> 7.64,10.04. W6/W7 t0/t1 = W, W+TW parametric VERIFIED (no edit);
    W1/W2/W3 + S1_LIV keep.
  * p1 EXACT lines: L176 "W = 12.16 exactly." -> 12.20; L205 "N3_W = 1.86" -> 1.90;
    L211 "W = 12.16 is forced" -> 12.20; L213 "NET = 100.01 is structural" -> 100.35;
    L214 "100.00 +/-0.05 (orchestrator-accepted)" -> "100.0 +/-0.5 (§7.3)"; L232 "# 4.06"
    ->4.10; L233 4.16->4.20; L234 5.96->6.00; L235 6.06->6.10; L236 8.36->8.40; L237 8.46
    ->8.50; L238 10.26->10.30; L239 10.36->10.40; L240 "12.16 = W" -> 12.20; L241 6.96->7.00;
    L242 10.26->10.30; L243 10.36->10.40; L244 "12.16 = x_c21" -> 12.20; L268 "2.10+1.86+"
    -> 2.10+1.90+; L269 "W = 12.16 is FORCED" -> 12.20; L270 "= 12.16 - 3.30 - 1.80 - 0.20 =
    6.86" -> "= 12.20 - 3.30 - 1.80 - 0.20 = 6.90"; L271 "50.232 + 49.778 = 100.01" ->
    "50.400 + 49.950 = 100.35"; L272 "Target 100.00 +/-0.05 -> PASS" -> "Target 100.0 +/-0.5
    -> PASS (§7.3)"; L273 ""NET 100.01 +/-0.05"" -> ""NET 100.0 +/-0.5""; L276 assert
    A_LIV - 6.86 -> 6.90; L281 assert NET <= 0.05 "100.00 +/-0.05" -> <= 0.5 "100.0 +/-0.5";
    L282 keep (6.90 >= 6.80 OK).
  * p1 OBJECT NAMES (dollhouse cut set): walls = HUA_WALL_EXT_SOUTH/NORTH/WEST/EAST +
    HUA_PARTITION_{BAND_S,LIV_MS,MB_NOOK,K_N3,N3_H,H_B2,B2_C1,C1_C2,C1_SUB,C2_SUB};
    hide = HUA_SLAB_ROOF_{MAIN,SOFFIT_S,SOFFIT_E,SOFFIT_W,PARAPET_S/N/E/W} + HUA_CEILING_MAIN;
    keep = HUA_SLAB_ROOF_FLOOR_SLAB, HUA_FLOOR_R*, HUA_TERRACE_*, HUA_SITE_GROUND.
    M_IPE = MAT["Wood Ipe Dark Accent"] EXISTS (p1 L301) — reuse for cut faces.
    p1 L280: NET computed from LY["rooms"] tuples (_,_,w,d,_); p4 will cross-check.
- [2026-12-27] p3 RANGE READ L1-62 (flagged spot) + p2a/p2b naming greps:
  * p3 header comment extras NOT in §3 (rule: X>=4.06 -> +0.04, Y/Z never):
    L8 D5 sweep "x 6.91..7.81" -> 6.95..7.85; L9 D6 sweep "x 6.01..6.91" -> 6.05..6.95
    AND "wardrobe starts x 7.745" -> 7.785; L10 D7 "x 10.81..11.71" -> 10.85..11.75;
    L11 "corner (11.61,4.75)" -> (11.65,4.75); L12 D8 "x 10.86..11.66" -> 10.90..11.70
    AND "vanity top x<=10.86" -> x<=10.90. KEEP: L7 D4 2.30..3.20 (<4.06), L13 y 6.95,
    L6 y 7.60..8.60. §3-confirmed: L6 D1 4.56..5.56 -> 4.60..5.60; L15/L17 D10 zone
    8.46..9.26 -> 8.50..9.30 (y 4.30..5.10 keep).
  * p3 helpers generic (basin/wc/shower; shower GL z 0.04-2.00, TRAY 0-0.04, wc TANK
    0-0.72) — no stale literals in helper bodies so far.
  * NAMING (p2a/p2b): every assembly object = f"HUA_{name}_<PART>" in C_HERO.
    Doors D1_ENTRY..D10_LNMB: _JAMB_A/_JAMB_B/_HEAD/_LEAF/_HND. Windows W1..W8:
    _FRM_B/_FRM_T/_FRM_L/_FRM_R/_MUL/_GLS(_A/_B). Sliders S1_LIV/S2_MST: _JAMB_A/B,
    _HEAD, _THR, _LF{tag}_BR/TR/SL/SR/GL, _PULL.
  * DOLLHOUSE CUT SET (p4 decision): cut = names startswith HUA_WALL_, HUA_PARTITION_,
    HUA_D, HUA_W, HUA_S1_, HUA_S2_ (walls + door/window/slider assemblies; opaque
    leaves/glass above 1.30 would float otherwise — interpretation documented).
    EXCLUDE from cut+hide: HUA_SLAB_ROOF_FLOOR_SLAB, HUA_FLOOR_*, HUA_TERRACE_*,
    HUA_SITE_GROUND, ALL p3 fixtures (notes: shower glass/head/mixer, kitchen <=0.915
    stay visible above cut). HIDE: HUA_SLAB_ROOF_* (except FLOOR_SLAB) + HUA_CEILING_MAIN
    (hide_render + hide_viewport). Cut = boolean DIFFERENCE, cutter box x -2..15,
    y -6..11, z 1.30..6.0, material_mode='TRANSFER', cutter mat M_IPE (#4F3A2A);
    modifier left UNAPPLIED (blend saved BEFORE cut; no ops-context needed).

## p3 L63-124 read findings (append round 3)
* Kitchen L72-85: ALL x < 4.06 -> NO shift (confirmed keep, §3).
* L94 LND_*_WIN: 9.645,9.66 -> 9.685,9.70.
* L99-100 COMMENT: corner (11.61,4.75)->(11.65,4.75); hinge (10.81,4.30)->(10.85,4.30).
* L102 WIC_SIDE_S: 11.61,12.11 -> 11.65,12.15.
* L112 B2_WARD_DR: 7.745,7.76 -> 7.785,7.80.
* L114 B2_WARD_HND: 7.730,7.745 -> 7.770,7.785.
* L123 B2V_BASIN: 9.76,10.16 -> 9.80,10.20.
* L124 B2V_TAPPOST: 9.96 -> 10.00.
* §3-confirmed in range (no new literals beyond above): L88-92, 96, 101, 103, 105, 108, 110, 119, 121, 122.
* Laundry/WIC/bath2 fixture helpers parametric (cx/cy/y1) -> helper bodies need NO edits.

## p3 L125-186 read findings (append round 4) — FINAL p3 read
* L125 B2V_TAPSPOUT 9.945,9.975 -> 9.985,10.015 (extra; post/basin series shifts).
* L126 B2V_MIRROR 10.24,10.26 -> 10.28,10.30 (§3 confirmed).
* L128 COMMENT: bowl x 9.40..10.00 -> 9.44..10.04 (§3); glass ref 9.24..9.26 -> 9.28..9.30 (east glass shifts with L131 shower).
* L130 wc("HUA_B2_WC", 10.00,10.26, 7.60,8.20, 9.40) -> 10.04,10.30, 7.60,8.20, 9.44 (§3; y keep).
* L131 shower B2 8.46,9.26 -> 8.50,9.30; y 7.80,8.60 keep (§3).
* L135 COMMENT shower NE x 11.36..12.16 -> 11.40..12.20 (§3).
* L137 MBV_BASE 10.36,10.84 -> 10.40,10.88; L138 MBV_TOP 10.36,10.86 -> 10.40,10.90 (§3).
* L139 MBV_BASIN 10.44,10.78 -> 10.48,10.82 (extra; keeps 0.08 inset in shifted base).
* L140 MBV_TAPPOST 10.61 -> 10.65; L141 TAPSPOUT 10.595,10.625 -> 10.635,10.665 (extra).
* L142 MBV_MIRROR 10.36,10.38 -> 10.40,10.42 (§3).
* L144 MB_WC_TANK 11.94,12.14 -> 11.98,12.18; L145 BOWL 11.54,11.94 -> 11.58,11.98; L146 SEAT 11.57,11.91 -> 11.61,11.95 (extra).
* L147 shower MB 11.36,12.16 -> 11.40,12.20; y 7.80,8.60 keep (§3).
* TERRACE L149-184 literals >=4.06: L153 12.46; L156 12.335; L165 (12.41,12.46,12.425,12.445); L166 rx1 12.46 (and 12.36); L178 E (11.46,12.06). OPEN: shift terrace or locked? Area locked 39.0 — checking notes §2 + p1 TERR build.
* L186 sentinel: print("[HUA][P3] fit-out done. objects:", len(C_HERO.objects)).

## Round 5 (2026-12-27): patch prep — LY structure + exact-line confirmation
* p1 L240-290 range read (flagged cross-check spot; ONLY remaining read): layout(a) rooms
  tuples = (name, x, y, w, d, mat_name) in order: Living / Dining, Master Bedroom, Suite
  Nook, Kitchen, Bedroom 3 / Study, Hall / Foyer, Bedroom 2, Laundry, Bath 2, WIC, Master
  Bath. layout returns {"W", "rooms", "x": dict(k1,b30,b31,h0,h1,b20,b21,c10,c11,c20,c21,
  m0,m1,n0,n1)}. Globals: LY L277, W L278, NET L280, assert L281, ROOMS L283, XS L284,
  TERRACE_W L285 (=W+2*TW-0.40), TERRACE_D 3.20 L286, TERRACE_AREA L287, GROSS=W*D+
  TERRACE_AREA L288. Constants deduced: T=0.10 partition (x_h0=x_31+T; bed3 2.20-4.10 =>
  x_30=NK_W+T), TW=0.20 exterior (envelope y -0.20..8.80; win t0=D=8.60..D+TW), DS=4.20,
  DN=4.30, Y_CB=4.30. p1 L290 sentinel [HUA][SOLVER]. Rooms y: living/master/nook 0..4.20,
  north band 4.30..8.60; laundry 4.30-5.75, bath2 5.85-8.60, WIC 4.30-6.05, mbath
  6.15-8.60. Terrace SOUTH (y<0), entry D1 NORTH (hall y 7.60-8.60).
* Exact old-line text CONFIRMED by grep for every patch target: p1 26 hits (notes list
  exact; L214 phrase "100.00 +/-0.05 (orchestrator-accepted)"; L272 phrase "Target 100.00
  +/-0.05 -> PASS (orchestrator:"), p2a 8 comment lines verbatim, p2b L66/70/71/74/109
  verbatim, p3 50 hits verbatim.
* p3 grep ADDS two targets beyond notes (global X>=4.06 shift rule applies): L134 comment
  "vanity west wall (x<=10.86 clears D8 arc)" -> 10.90; L151 comment "South run x
  -0.30..12.46" -> 12.50 (matches L153 rail shift). CORRECTION: L119 has NO 9.24/9.26
  glass ref (round-2 note misattributed; actual glass ref line = L128). L100 carries BOTH
  corner (11.61,4.75) + hinge (10.81,4.30) refs.
* Patch method: hu_a_patch.py in Temp\opencode (3 chunks concat). Line-targeted subs;
  numeric guard regex (?<!\d)OLD(?!\d) — allows "..12.46" range-sep prefix, blocks
  112.46 / 12.465 partials; phrase edits exact-substring (p1 L214, L272); per-op assert
  reports misses; prints every change. Ops: p1 31, p2a 16, p2b 10, p3 98 = 155 total.
  Expected post-patch greps: ZERO hits for all stale tokens except intentional keeps
  (S1_LIV 2.00/4.80, W3 2.50/3.70, kitchen x<4.06, Y-literals like p3 L103 y 5.96).

## Round 6 (20:52-20:56): PATCH APPLIED + VERIFIED — all 4 part files edited on disk
* Concat hu_a_patch_a+b+c -> Temp\opencode\hu_a_patch.py (7296 B, 20:52:09); py_compile OK.
* Run result: 157 substitutions applied, failures: 0, sentinel "[PATCH] DONE".
  Script count authoritative: p1 31, p2a 16, p2b 10, p3 100 (round-5 estimate 155 superseded).
* Part-file mtimes confirmed changed on disk: all four 20:52:11 PM
  (p1 18733 B, p2a 6896 B, p2b 6545 B, p3 11191 B).
* Verify script Temp\opencode\hu_a_verify_patch.py (global stale-token list, digit-guarded
  regex): 17 hits, ALL adjudicated intentional — ZERO genuine misses:
  - Material/constant 0.05 (roughness/offsets, not geometry): p1 L51, L110, L323, L325,
    L327; p2b L16 (WFW), L90 (frame face offsets).
  - Y literals (rule: Y/Z never shift): p3 L6 (comment hall y 7.60..8.60), L80/L85
    (kitchen y 7.60/7.90, x<4.06 keep), L103/L105 (WIC y 5.96), L130 (B2 WC y 7.60).
  - Cross-file token overlap = NEW values, not stale: p2b L74 (W8_NOOK_S 10.84/11.84
    are the NEW shifted x's), p3 L123 (9.80 new), L124 (10.00 new), L146 (11.61 new).
* Geometry lock now live in part files: W=12.20, A_LIV=6.90, NET=100.35 (report 100.4
  ±0.5 §7.3), S2_MST 7.64..10.04, all X>=4.06 shifted +0.04.
* Next: p4 chunks (lights/cams/dollhouse cut/save/JSON/SVG/renders/QA) -> concat
  p1->p2a->p2b->p3->p4 -> hu_a_build.py (delete truncated draft first) -> headless run.

## Round 7 (21:2x): REPLACEMENT #2 — ORCHESTRATOR PRODUCE-NOW (partial delivery accepted)
* Read notes whole ONCE (per order). No spec re-reads; defaults where notes lack detail, flagged inline.
* Disk facts (dir listing only, no re-reads): part files present + patched 20:52:11 (p1 18733,
  p2a 6896, p2b 6545, p3 11191 — match round 6). hu_a_build.py = 16859 B truncated draft
  (14:07) -> overwrite target. **hu_a_p4.py does NOT exist** -> orchestrator's 4-file concat
  would leave scene with no lights/cams/save/renders; DEVIATION: writing minimal p4 myself
  (lights/cams per §4 locked recipe, dollhouse+plan cut per §5 round-4 decision, save clean
  blend BEFORE cut, JSON schedule, 5 renders) and concat 5 files. This is the notes' own plan.
* renders\preview: 7 existing = site_a_{aerial,entry,pool} + site_b_{aerial,amenity,spine,street}
  -> NO hu_a_* collision; 5 new hu_a_*.png safe, nothing overwritten.
* blueprints\opt_A: absent/empty -> p4 will makedirs + write hero_a_room_schedule.json.
* FURNITURE SCOPE RULING: p3 header L3-4 "terrace railing/planters ONLY. NO furniture, NO
  staging props, NO decor (beds/sofas/tables/rugs/art out of scope by owner decision)" +
  grep sofa/armchair/coffee/staging/decor/loose/furniture = only those header comments.
  => p3 is ALL fixed built-ins; NO SKIP_FURNITURE gate needed; scope ruling satisfied.
* Sentinels confirmed by grep: [HUA][SOLVER] (p1 L290), [HUA][ROOM] (p1 L293),
  [HUA][P1] L376, [HUA][P2A] L142, [HUA][P2B] L121, [HUA][P3] L186. p4 adds [HUA][P4].
* Terrace literals (round-4 OPEN item): round-6 patch applied the global X>=4.06 shift to p3
  terrace too (100 subs, verify script zero genuine misses incl. terrace tokens) -> CLOSED.

## Round 8 (21:3x): p4 chunks A+B VERIFIED on disk; chunk C planned (identifiers recovered)
* hu_a_p4.py = 5056 B, mtime 21:32:10 — tail confirms chunk B landed (CAM_PLAN/S/N/INT/DOLL +
  "[HUA][P4] lights+cams done"). Checkpoint compression lost chunk A/B identifier details ->
  ONE whole read of p4 (rule 4b: in-context notes insufficient for exact names). Identifiers:
  RENDER_DIR/BP_DIR (makedirs only RENDER_DIR in A -> C1 must makedirs BP_DIR)/BLEND_PATH;
  GPU_OK; scn; SKY_BG (Background node, Strength input); LIGHT_SUN/LIGHT_FILL/LIGHT_BOUNCE;
  look_at(ob,target); helpers _mk_light/_mk_cam/_srgb_to_linear/_hexrgb; imports os/json/math/
  bpy/Vector ALREADY in A. Cams: CAM_PLAN ortho 16.5 @ (6.10,2.40,30); CAM_S (6.10,-40,1.6)->
  (6.10,2.60,1.6) 85mm; CAM_N (6.10,45,1.6); CAM_INT (6.40,3.60,1.5)->(1.20,0.80,1.10) 24mm
  (dist 5.93 m, in 5-7 spec); CAM_DOLL (-17.94,-21.44,26)->(6.10,2.60,0) 50mm (dollhouse spec
  26h/34horiz/37deg-down VERIFIED).
* Chunk C plan (4 appends, each <=4KB, verified): C1 save-clean-blend (BEFORE cut) + JSON
  schedule (ROOMS (name,x,y,w,d,mat); _r1 Decimal ROUND_HALF_UP; NET 100.35->100.4 pass ±0.5;
  residual 0.1 stated; json.load parse check). C2 SVG plan (DEFAULT layout — no SVG spec in
  notes, deviation flagged: rooms+labels, envelope, terrace, N arrow, title, minidom parse).
  C3 cut+rig: cutter HUA_CUT_TOOL box x-2..15 y-6..11 z1.30..6.0 mat M_IPE TRANSFER,
  modifiers UNAPPLIED show_render=False; HIDE HUA_SLAB_ROOF_* (ex FLOOR_SLAB)+HUA_CEILING_MAIN;
  _rig per shot (sun az = cam bearing+180-40 DEFAULT sign flagged; plan degenerate->0; fill
  0.3x sun energy camera-left; bounce cam-right; dollhouse sun 3.0 sky 1.5).
  C4 render loop 5 shots 1920x1080 (CPU fallback 960x540 @32), QA exists+size, glob fallback,
  restore clean, "[HUA][P4] DONE" sentinel.
* CONTRADICTION RESOLVED: notes round-4 cut prefixes "HUA_W"/"HUA_D" bare startswith would
  catch p3 WIC fixtures (HUA_WIC_BACK etc) — round-4 ALSO says EXCLUDE all p3 fixtures. Fix:
  regex ^HUA_(W|D)\d (windows W1-8, doors D1-10 only) — faithful to intent.
* FRAMING FIX (flagged): CAM_PLAN ortho 16.5 @ y2.40 crops north band at 16:9 (needs >=21.9
  ortho for 12.3 m vertical span y -3.5..8.8). C4 sets ortho_scale 22.5 + cam y 2.65
  (framing only, no geometry change).

## Round 9 (21:5x): ORCHESTRATOR QUALITY BAR (5 standards) + C1 verified + A/B semantics recovered
* STANDING ORDERS (preemptive, before any render): (1) PROGRAM: living room clearly defined/
  legible in plans+interiors, not hall-dominant. (2) PLANS: every plan render carries ROOM-NAME
  LABELS + DIMENSION STRINGS @0.1 m (overall + major interior); no labels/dims = rejected.
  (3) LEGIBILITY: no washed-out milky renders; fix exposure/contrast/lighting; TEST ONE render
  before mass re-render; iterate max 6. (4) GEOMETRY: every wall on grid; no offset segments.
  (5) SCOPE: shell+openings+fixed built-ins only; no furniture (decorator's job).
* C1 VERIFIED on disk: p4 = 7318 B, mtime 21:45:35. Grep: L134 save_as_mainfile(BLEND_PATH) +
  L135 sentinel (clean blend BEFORE cut ✓); L144-150 _rooms built from ROOMS; L171 "rooms":
  _rooms; L184 schedule sentinel w/ pass+residual. BP_DIR makedirs present (tail).
* p1 GLOBALS grep-confirmed: C_HERO L31, MAT L66, T=0.10 L163, TW=0.20 L164, DS=4.20 L165,
  D=8.60 L167, M_IPE L301. (ROOMS/W/NET/TERRACE_*/GROSS confirmed round 5.)
* RANGE READ p4 L1-112 (rule 4b — notes insufficient for _rig semantics): look_at(ob,target)
  sets rotation_euler=(acos(-d.z), 0, atan2(-d.x,d.y)) where d=normalize(target-loc) = object
  -Z axis. _mk_light(name,type,energy,color,size)->C_HERO. LIGHT_SUN 4.0 #FFF3E0 / FILL 1.2
  #E9F0F4 size 6 / BOUNCE 0.6 #F5EFE4 size 3. SKY_BG strength 1.0; sky elev 58 sun_disc False.
  Engine: OPTIX->GPU samples 64 denoise ON (denoising_use_gpu=GPU_OK); else CPU 32. Cleanup
  removes startup Cube/Camera/Light. _mk_cam(name,loc,target,lens,ortho) L111+.
* SUN RIG MATH derived: sigma = sun POSITION bearing (deg, 0=N, CW); light travel b = sigma+180;
  v = (cos58*sin b, cos58*cos b, -sin58); LIGHT_SUN.rotation_euler = (acos(-v.z), 0,
  atan2(-v.x, v.y)) — same convention as look_at. Round-8 formula sigma = camViewBearing+180-40
  (SIGN FLAGGED: -40 = 40 deg CCW of anti-axis; verified: S-elev cam bearing 0 -> sigma 140 SSE
  lights S facade; N-elev bearing 180 -> sigma 320 NNW lights N facade; doll bearing 45 -> 185).
  PLAN degenerate (|d.z|>0.99) -> sigma 0.
* DESIGN DELTAS for standards (all flagged):
  (a) STD 2 -> NEW annotation layer HUA_ANNO_* (C3): per-room 2-line FONT text (name + "w x d"
  trimmed decimals), z=3.0, auto-fit size min(0.28, 0.85*w/(0.55*len(name))), visible_shadow
  False; overall dims: 12.2 line y=-3.80 x0..W + text (6.1,-3.675) sz 0.26; 8.6 line x=-0.95
  y0..D + rotated text (-1.30, 4.30); terrace label (6.1,-1.6); N arrow tri+(13.2,8.6..9.1)+N
  text (13.65,8.8); title text left-aligned (-5.9, 9.30) sz 0.45 ASCII-only "m2"; hidden by
  default (hide_render+viewport), shown ONLY for plan shot. Plan ortho 22.5 -> 24.5 + cam y 2.75
  (round-8 22.5 left NO annotation margin; framing-only change). SVG (C2) gets SAME labels+dims.
  (b) STD 3 -> test-first: C4 render loop filters by env HUA_RENDER_SHOTS (comma names); run 1 =
  hu_a_interior_living ONLY; view via read; then run 2 = all 5. Knobs in _rig(sun_e,sky_s,
  fill_k,bounce_e). INTERIOR SIGMA DEVIATION: formula gives sigma 21.7 (NNE) = sun behind cam but
  NO living glazing on N side -> no direct sun indoors; override sigma=225 (sun SW) for interior
  so travel NE enters via S1 slider (S wall) + W1 (W wall) -> sun patches in view. Flagged.
  (c) STD 4 -> grid QA in C4: wall/partition bound_box corners (matrix_world) vs 0.05 m grid
  (0.05 grid REQUIRED: locked laundry y 5.75 / bath2 5.85 are 0.05 multiples), tol 0.01 m;
  print off-grid list. (d) STD 1: Living/Dining 6.9x4.2 = largest south space, labeled in plan
  render + SVG; interior cam vantage looks across it. (e) STD 5: annotations = mandated plan
  labels, NOT furniture; p3 verified all fixed built-ins (round 7) — no gate needed.
* CUT MECHANICS (C3): cutter HUA_CUT_TOOL = bmesh cube scaled (17,17,4.7) @ (6.5,2.5,3.65)
  (x-2..15 y-6..11 z1.30..6.0), mat M_IPE appended to mesh, hide_render+hide_viewport True.
  Targets: startswith HUA_WALL_/HUA_PARTITION_ OR regex ^HUA_(W\d|D\d|S1_|S2_) (excludes
  HUA_WIC_* fixtures). Modifier HUA_CUT boolean DIFFERENCE material_mode TRANSFER, created
  show_render/show_viewport True for depsgraph cut-QA (S wall evaluated zmax ~1.30 +-0.05),
  then show_render=False default; C4 toggles per cut shot. If QA FAIL -> fix iteration: apply
  modifiers destructively + reorder shots (non-cut first). Modifiers UNAPPLIED (locked).

## Round 9b: slab/ceiling names + cam structure resolved (range-read p1 L300-354, rule 4b)
* HUA_SLAB_ROOF_FLOOR_SLAB = STRUCTURAL FLOOR SLAB z -0.25..-0.02 (misleading name; keep
  VISIBLE always - it is the ground). Hide-set for cut shots = HUA_SLAB_ROOF_MAIN,
  _SOFFIT_S/E/W, _PARAPET_S/N/E/W (all z >= CH+0.09) + HUA_CEILING_MAIN (CH..CH+0.12,
  interior span 0..W 0..D). Round-8 rule "hide ROOF_* except FLOOR_SLAB" confirmed =
  exception is exactly HUA_SLAB_ROOF_FLOOR_SLAB.
* WALL_H = CH + 0.12 (L352); cutter top 6.0 covers all walls. Ext walls span
  x -TW..W+TW, y -TW..D+TW (L353-354) -> SVG envelope rect PATCHED to outer faces
  (-TW,-TW)..(W+TW,D+TW); terrace rect PATCHED to real extent x -TW-0.10..W+TW+0.10,
  y -TW-TERRACE_D..-TW (fascia extent, L320-327). Interior overall dims stay 12.2/8.6
  (locked). TERRACE_D is a p1 global (used L320) - available to p4 after concat.
* CAM_* are OBJECTS from _mk_cam (L125-129): CAM_PLAN ortho 16.5 @ (6.10,2.40,30) no
  target; CAM_S (6.10,-40,1.6)->(6.10,2.60,1.6) 85mm; CAM_N (6.10,45,1.6); CAM_INT
  (6.40,3.60,1.5)->(1.20,0.80,1.10) 24mm; CAM_DOLL (-17.94,-21.44,26)->(6.10,2.60,0)
  50mm. _rig reads view dir from cam.matrix_world (-Z), plan fix: ortho 24.5 + loc.y 2.75.
* _net_rep = _r1(NET) at L154 (C1, BEFORE C3) -> reusable in 3D title text.
  look_at(ob,target) L102; _mk_cam L111.
* C3 split into C3a (cutter box via from_pydata min/max -2,-6,1.30..15,11,6.0 + M_IPE +
  targets startswith HUA_WALL_/HUA_PARTITION_ or regex ^HUA_(W\d|D\d|S1_|S2_) + boolean
  DIFFERENCE TRANSFER + CUTQA depsgraph zmax 1.30+-0.05 on HUA_WALL_* + show_render=False
  default) / C3b (ANNO layer: per-room FONT 2-line name+dims z3.0 auto-fit, dim lines as
  thin boxes, N arrow tri, title, all hide_render default) / C3c (_rig: sigma formula,
  interior override 225, fill left/bounce right aimed unit centre, per-shot cut/roof/anno
  toggles). Each <=4 KB verified.

## Round 10 (23:0x): PARK RESUME - C4 spec recovered + D11 door-fix prechecks CLOSED
* Park verified: dir listing unchanged since 22:55 park (p4 mtime 22:04). p4 whole read (rule
  4b): 394 lines ends inside _rig print; C4 (grid QA + render loop + DONE) MISSING. Identifiers
  confirmed in p4: _CAMS (5-shot dict), _CUT_SHOTS={plan,doll}, _ROOF_HIDE (FLOOR_SLAB excl),
  _ANNOS, _cut_targets, CUT_OK, _net_rep, GPU_OK, scn, RENDER_DIR/BP_DIR/BLEND_PATH, re imported.
* RESOLUTION RULING: hero_a_state L108 floor >=1280x720; C4 plan's "CPU fallback 960x540"
  VIOLATES floor -> GPU 1920x1080 @64 / CPU 1280x720 @32 (hero_b_build_notes L56 precedent).
  2560x1440 target = HERO B spec only (hero_b_build_notes L10); not hero A.
* D11 door-fix geometry CONFIRMED: p1 L361 HUA_PARTITION_MB_NOOK = box(XS["m1"], XS["n0"],
  0.0, DS, 0.0, CH) = x 10.30..10.40, y 0..4.20, N-S wall -> ax='y', opening y 3.00..3.90
  (same band as D5 LIV_MS mirror), t0/t1 = XS["m1"]/XS["n0"], hinge='l' (matches D5/D6
  east-opening convention; leaf CLOSED-modeled per p2a header). Insert after D10.
* p3 COLLISION CHECK CLOSED (p3 L78-102 range read): LND washer/dryer x 9.70..10.30
  y 4.35..5.60 = laundry EAST wall north band - clear of door y-band; WIC shelving y 4.75+
  x 11.65+; MBV/B2V vanities y 6.2+; NOOK (x 10.40..12.20, y 0..4.20) ZERO built-ins ->
  door opens into empty vestibule. Suite chain complete: MST -(D11)-> NOOK -(D7)-> WIC
  -(D8)-> MBATH; D5 MST->LIVING unchanged.
* NEXT: append C4 to p4 (<=4KB) -> D11 into p2a -> BYTE-concat p1->p2a->p2b->p3->p4 into
  hu_a_build.py (stale 16859 B draft deleted; binary concat = no encoding risk; p1_core
  contains mojibake near "7.3" per grep - never text-rewrite it) -> syntax check via
  blender --python-expr py_compile -> RUN 1 headless env HUA_RENDER_SHOTS=
  hu_a_interior_living -> read-tool view -> RUN 2 all 5.
* ROUND 10 ADDENDUM (RUN 1 FAIL #1): concat 64387 B SYNTAX OK, but headless run died at
  p1 L280: ValueError too many values to unpack (expected 5). Root cause: LY rooms are
  6-tuples (name,x,y,w,d,mat per L245-257) but net_of L265 + NET L280 unpacked 5.
  Hero A full build had NEVER run before - latent bug. FIX: replaceAll (_, _, w, d, _) ->
  (_, _, _, w, d, _) (2 sites; net_of is dead code but fixed for consistency). Grep sweep:
  all other ROOMS unpacks (p4 L146/204/311) already 6-tuple. No other 5-unpack sites.
  Expected NET after fix: 100.35 (assert 100.0 +/-0.5 must pass; else re-examine layout).
* ROUND 10 ADDENDUM 2 (RUN 1 FAIL #2, SVG): solver PASS (NET 100.35->100.4 assert ok;
  all 11 rooms printed; p1 40 objs, p2a 91 (D11 in), p2b 168, p3 269; blend 187990 B
  saved; schedule JSON written, parse ok). Crash at concat L1053 = p4 L216 SVG west
  dim line: 12 %s specifiers, 11 args (actual file text: dx+7, dx-7, py(0), ...).
  FIX: 12 args (dx, py(D), dx, py(0), dx-7, py(D), dx+7, py(D), dx-7, py(0), dx+7,
  py(0)) - horizontal ticks at both ends, mirrors south-dim pattern L213.
* GPU_OK False on run 1: p4 engine block set compute_device_type=OPTIX but never called
  refresh_devices() -> empty device list. FIX: hero-B recipe loop ("OPTIX","CUDA") probe
  + refresh_devices + enable matching type (p3_gpu_setup precedent, hero_b_build_notes
  L153). Run 1 was CPU 32 samples (fallback 1280x720 per round-10 ruling) - rerun should
  flip to GPU 64 @1920x1080.
* ROUND 10 ADDENDUM 3 (RUN 1 SUCCESS + CUTQA FAIL): re-concat 64631 B, SYNTAX OK, RUN 1
  end-to-end: GPU_OK True (refresh_devices fix worked) samples 64; GRID off-grid 0 (STD 4
  PASS); SVG 5866 B; schedule NET 100.35->100.4 PASS residual 0.1; blend 187990 B;
  interior render OK 2,289,654 B; [HUA][P4] DONE. BUT CUTQA ok False: 4 ext walls zmax
  2.82 (uncut) vs 1.30+-0.05. Diagnosis: _box_mesh hand-wound faces give INWARD normals
  (bottom (0,1,2,3) winds +Z) -> DIFFERENCE booleans misbehave. FIX APPLIED: bmesh
  recalc_face_normals in _box_mesh (p4 C3a). Next: re-concat, re-run cut shots
  (hu_a_plan,hu_a_dollhouse) via env filter, verify CUTQA True + view renders; then
  elevations (south,north). Interior view pending via read tool (STD 3 gate).
* ROUND 10 ADDENDUM 4 (INTERIOR VIEW + PATH FIX): read-tool view of misplaced interior
  PNG: geometry/composition PASS (S1 slider left to terrace, W1 west far wall, D2 cased
  right edge, oak floor, scope-clean: sphere-on-plinth = fixed terrace planter). LIGHTING
  FAIL vs STD 3: ZERO cast shadows (terrace railing posts shadowless), pale uniform walls,
  blown terrace = sky texture strength 1.0 dominates sun lamp 4.0 W; round-9 sun-patch
  intent (sigma 225 via S1/W1) NOT achieved. Verdict: milky -> knob iteration required
  before mass renders (STD 3, max 6). PATH FIX applied p4 L14-19: _P4_PROJ = two levels up
  (project root); BLEND_PATH unchanged (blender\work). Misplaced artifacts verified = ONLY
  our 3 files (blender\renders\preview\hu_a_interior_living.png + blender\blueprints\opt_A
  svg/json) -> delete after root regeneration. PLAN: RUN 2 = cut shots (plan,doll) to verify
  bmesh-normal CUTQA fix + anno legibility; then interior knobs run; then elevations.
* ROUND 10 ADDENDUM 5 (RUN 2 VIEW): CUTQA ok True (bmesh normal fix confirmed); plan +
  dollhouse rendered to ROOT renders\preview (2.05/2.09 MB). PLAN: cut+roof-hide work;
  all 11 room labels + w x d dims present; 12.2/8.6 dims present; title+N present. DEFECTS:
  (1) N-arrow triangle MISSING - raw objects.new never linked to C_HERO (anno_text links,
  arrow did not). (2) label contrast weak: white text on pale floor/terrace; Kitchen/
  Laundry dims partly buried under built-ins -> FIX: dark emission M_ANNO on all annos.
  (3) lighting sky-dominated (dollhouse shadowless terrace) -> knobs pending.
  DOLLHOUSE: cut 1.30 clean, interior+terrace+railing legible, massing good; scope-clean.
  FIXES IN FLIGHT: M_ANNO emission (0.02 grey) + _anno_reg material append; arrow link fix;
  C4 _KNOBS per-shot sun/sky (interior+elevs sun 15 sky 0.35; plan 10/0.5; doll 12/0.45).
* ROUND 10 ADDENDUM 6 (LIGHTING ITERATIONS 1-3): iter1 (sun15/sky0.35/fill0.9): blowout
  gone, sea blue, STILL no shadows/patches. Sun-only debug (sky0/fill0/bounce0): terrace
  LIT + soft interior pool => sun path/link fine; 6 m area fill floods. iter2 (sun20/
  sky0.30/fill0.25): terrace luminance ~= sun-only debug => SKY AMBIENT ~= SUN on
  horizontals -> shadow contrast ~1.5-2:1, AgX-compressed to flat. DIAGNOSIS: sky texture
  absolute scale high; strength 0.3 ~ irradiance of sun 15-20 W. FIX iter3: sky 0.10-0.12,
  sun 18, fill/bounce carry interior ambient (fill 0.8/bounce 0.4 interior; 0.6/0.3 elevs;
  plan 10/0.25; doll 18/0.12). Diag script (temp\opencode\hua_sun_diag.py) crashed on
  AreaLight.angle (fixed via getattr) - blend is PRE-RIG state (sun E4 rot0 at save) so
  light-state dump useless; raycast skipped (occlusion theory weak: terrace open sky).
  Iteration count: 3 of 6 used.
* ROUND 10 ADDENDUM 7 (PIXEL PROBE + ITER 5): pixprobe (temp\opencode\hua_pixprobe.py):
  terrace floor FLAT 0.793 either side of post (no shadow dip); interior floor gentle
  1.6:1 gradient (no sharp patch); wall flat 0.793. p2b grep: slider panes = M_GLASS
  CLEAR (frosted hypothesis dead). Root-cause estimate: sky texture absolute scale huge
  (strength 1.0 blew terrace) -> even sky 0.10 ~= 30-60% of horizontal illuminance; sun
  18-20 never reached 5-10:1 shadow contrast. ITER 5: sun 40 / sky 0.05 (ratio ~5-10:1),
  fill 0.5 / bounce 0.25 interior for ambient; elevs 40/0.05; plan 10/0.25; doll 30/0.06.
  Iterations used: 5 of 6. If iter5 flat -> iter6 final; if still flat -> accept + document
  deviation (clean legible lighting, sun-patch intent unmet) and proceed to elevs + mass.

## ROUND 10 FINAL: HERO A SEALED (23:4x)
* Deliverables verified at project root: renders\preview 5 PNGs (plan 2,182,417 / south
  2,076,751 / north 2,007,826 / interior 2,241,315 / dollhouse 2,196,769); blueprints\opt_A
  hero_a_plan.svg 5,866 + hero_a_room_schedule.json 2,953 (NET 100.35 -> 100.4 PASS, residual
  0.1); blender\work\hu_a.blend 187,991 (pre-cut save). Misplaced blender\renders +
  blender\blueprints trees DELETED (contents verified = only our misplaced files).
* FIX LIST (this session): p1 5-tuple unpack L265/L280 -> 6; p2a D11 suite door (master->nook,
  y 3.00-3.90, hinge l); p4 C4 appended (grid QA, env shot filter, knobs, restore, DONE);
  GPU refresh_devices probe (GPU_OK True); SVG west-dim 11->12 args; path root 2-level fix;
  bmesh recalc normals in _box_mesh (CUTQA True); arrow object link fix; M_ANNO dark emission;
  _KNOBS table iteration 5 final.
* DEVIATIONS DOCUMENTED: (1) crisp sun shadows / interior sun patches NOT achieved in 5
  lighting iterations + 3 probes; ground shadows DO work (elevations) so engine occlusion
  fine; terrace strip + interior floor stay flat-lit; lighting meets STD 3 hard bar (no milky
  wash: terrace 0.874 unclipped, sea legible, wall 0.693 / floor 0.21 separation). Follow-up
  ticket candidate: Cycles 5.3 OPTIX sun occlusion on terrace strip. (2) minor black patches
  at fascia ends / west return on elevations. (3) Nook = master-suite vestibule (locked,
  unchanged). (4) hero B concat excludes p2b (structural pieces in p2c) - note in report.
* BOARD: hero A COMPLETE. NEXT: hero B rework per 22:40 rulings.

## Round 11 (2026-12-28): BLUEPRINT REDESIGN per user (B guidelines) - SEALED
* User ruling: old hero_a_plan.svg (labels+overall dims only) rejected; full
  redesign in HERO-B blueprint language required.
* New data source: hu_a_geo_dump.py (headless bpy) -> hu_a_geo.json = measured
  bboxes of all 269 HUA_* objects in hu_a.blend. Generators consume JSON, never
  re-typed literals (swing table from p2a comments: D1 W/S, D4 E/S, D5 S/E,
  D6 S/E, D7 W/N, D8 E/N, D9 S/W, D10 E/S, D11 S/E; D2/D3 cased).
* hu_a_blueprint.py -> blueprints/opt_A/hero_a_blueprint.svg: poch� walls
  (ext 0.20 + 10 partitions), openings punched from jamb/frm bboxes, door leaf+
  arc+ hinge dot, cased = jambs, windows = double glazing + mullion, sliders =
  offset leaf rects, D#/W#/S# tags in openings, room usable labels, terrace +
  landing, 4-side chains + BAND interior chain (all segments labeled, narrow
  rotated/horizontal), overall 12.60/9.00, N arrow, title, segment+openings
  legend. S=110 px/m.
* hu_a_elevations.py -> hero_a_elevations.svg: 14 panels (4 ext + 10 partitions),
  openings w/ tags, z-chain heights (FFL/head + segments), x-segment chain,
  schedule table 21 rows. Panel titles above wall (was colliding w/ top z label).
* QA: bp_text_overlap.py A blueprint = 0 overlaps; read-verified za_n (N chain/
  D1 swing/tags), za_s (S chain full labels, slider rects, legend), za_el1/za_el3
  (schedule + EXT N/S panels, z-chain). B run-34 fixes cross-verified same turn.
* Files: blender/work/hu_a_geo_dump.py, hu_a_blueprint.py, hu_a_elevations.py;
  Temp/opencode/bp_text_overlap.py. No geometry/blend changes this round.
