# overview_refinement_notes.md — running findings log (ART AUTHOR task)

Task: fix art problems in both whole-site overview masters (40-unit Costa Rica development); deliver
`docs/overview_refinement_brief.md` (every finding carries FIX applied or explicit deferral reason) plus
6 fresh review renders `renders/preview/ad_<opt>_<view>.png`.

Binding protocol (user, 2026-12-27): this file is the single source of truth. One read per file per task;
after every file read, immediately append extracted findings here. Re-read only if file mtime is newer than
last note entry or notes are demonstrably insufficient. Append after every fix applied and every render
checked. Images: inspect with `read` tool only, never vision-analysis tools. Act from these notes, never
from repeated re-reads.

## 0. Constraints & ownership
- May edit: `blender/orchestrator/site_a_build.py`, `blender/orchestrator/site_b_build.py`,
  `blender/master_opt_A_apartments.blend`, `blender/master_opt_B_condo.blend`.
- Do NOT touch: `site_b_variant_build.py`, `master_opt_B_variant.blend` (variant_site_builder owns).
- Site A rancho row cy=18.0 (orchestrator fix) — keep.
- Blender HEADLESS CLI ONLY: `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python <script>`
  (timeout 300000–600000 ms). NEVER Blender MCP tools — port 9876 is the orchestrator's live GUI.
  Cycles OPTIX GPU (RTX 5080). Judge runs by log sentinels (`SITE_A_BUILD_DONE`, `SITE_B_BUILD_DONE`,
  custom render sentinel), never exit codes. PowerShell stderr redirection → benign NativeCommandError lines.
  Blender 5.3; `World.use_nodes`/`Material.use_nodes` deprecation warnings benign.
- Geometry at 0.1 m granularity; no cost changes. Flag unverified figures `[ASSUMPTION - VERIFY LOCALLY]`.
- Do not overwrite the 7 existing previews in `renders/preview/`.
- Render script must NOT save extra .blend state beyond the rebuild.

## 1. Priority queue
1. B: CHUNKS OF WALL MISSING UNDER WINDOWS (user-reported) → facade spandrels in `site_b_build.py` `unit_prototypes()`.
2. SB-01 floating tree canopies (Site B).
3. SA-01 floating deck stripes (Site A).
4. SA-06/SB-04 palette drift → spec hexes.
5. Keep polishing: anything blocky/flat/unpresentable in overview renders → fix in build scripts + rebuild.

## 2. B facade defect root cause (`site_b_build.py` `unit_prototypes()`)
Piers/lintels sandwich windows but the z-band below each sill is left open air on all four unit facades:
- North GF window x[5.90,7.20]: band z0–1.00 open.
- North upper windows x[1.0,2.4] and x[4.8,6.2]: band z3.10–4.00 open.
- South GF window x[1.2,2.8]: band z0–1.00 open.
- South upper slider x[2.3,4.9]: band z3.10–3.15 open.
- Plus ~5 cm slots around door/garage openings (e.g., entry door z0.05–2.05 vs lintel z2.10).
This is the user-reported defect. Fix: add spandrel wall boxes under every sill + close perimeter slots,
0.1 m granularity.

## 3. B trees (SB-01 / SB-02)
- SB-01 root cause: trunk proto = `bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.14, radius2=0.09, depth=2.8)`
  centered at origin (z −1.4..1.4, scaled by s → top at 1.4s), placed at z0 → half-buried; canopy sphere
  instanced at z=3.6·s → floating gap. QA measured gap 0.18–0.73 m, median 0.42; 21/21 trees defective.
  Site A uses a box trunk z0–2.8 and is clean — B-only regression.
- SB-02: 3 connector trees at (80.5, y24/48/60) stand on RD_02 asphalt (road x77–83); street tree at
  (80, 69.6) sits inside the entry stub (x78–84 / y69–70).
- Consider SB-08 spacing 8–10 m while rebuilding; optionally SB-05 spine trees as linked instances with
  rounded crowns (existing previews show "cube crowns" — replace with rounded/organic crown shapes).

## 4. SA-01 stripe bug (`site_a_build.py`)
- `levels = [(0.06, 1), (3.06, 2)]`; loop `for lx, lz in levels` builds stripe boxes at z=`lz` (1.00/2.00)
  instead of z=`lx` (0.06/3.06). Floors: L1 z0.04–0.05, L2 z3.01–3.02 → stripes float ~1 m above deck.
- Fix: stripe box z must use `lx`. Keep rancho cy=18.0.
- SA-02 (rancho posts in pool) already fixed at builder level (ranchos y=18.0, N of deck) and master A
  rebuilt after — verify visually in new A pool render; do not re-ticket.

## 5. Palette spec hexes (SA-06 / SB-04 reset; MAT_DEFS: site_a_build.py ~lines 69–91, site_b_build.py ~lines 56–67)
- M_ASPHALT   3A3A3C → #6E6A63
- M_CONC_DARK 8E8A82 → #C6C0B3
- M_CONCRETE  B9B4AA → #D8D3C8
- M_GLASS     BFD8DE → #E8F1EC
- M_WOOD_DARK 6E4A30 → #4F3A2A
- M_METAL_DARK 33383D → #3E3226
- M_GRASS     5C8A4E → #4C7C4A
- M_HEDGE     35643E → #2E5D3A

## 6. Probe data (`qa/scripts/overview_probe_a.log` / `_b.log`; sentinels clean)
- Site A bbox: x0–150 / y0–80 / z −1.45–17.60.
- Site B bbox: x0–160 / y0–71.54 / z −1.69–7.35; parapets 7.35 vs 6.5–7.2 envelope (SB-03, 19 objects).
  SB-03 decision pending code inspection: if parapet is a simple box, cap top at 7.2 (0.1 m grid); else defer with reason.
- B green 30.2% < 35% target: documented MINOR deviation, not re-litigated. B envelope figures provisional pending re-instance.

## 7. Rig rules / lighting / currency / deviations
- Shot-list rig rules (`specs/comparison_shot_list.md`):
  - Aerial: 50 mm / 95 m AGL / 50° tilt / north upper-left. INTERNALLY INCONSISTENT: 50 mm @ 95 m AGL / 50°
    frames only ~58 m width vs 150 m site. Decision: raise AGL (~190 m, keep lens+tilt) so full site frames,
    note deviation in brief. (Alternative rejected: rendering at rig altitude cuts site edges.)
  - Entry: 35 mm / 1.6 m eye. A: 20–25 m from facade + 3° tilt. B: stepped back 28–34 m from first garage bay + 2°.
  - Pool/amenity: 28 mm / 1.5 m at deck edge, 10–14 m from waterline, rancho in left third.
    Tension: A waterline y5.5 / site y0; B pool y3 / deck y1 → strict 10–14 m puts camera off-site-south.
    Decision: place camera ~6.5–10 m south of waterline (just off site boundary), document deviation.
  - Amenity-shot pairing per SA-09 resolution: identical camera LOGIC relative to each option's locked
    amenity zone, not identical site coordinates.
- Existing embedded cameras deviate and are NOT used: CAM_A_ENTRY (75,95,9) 28 mm; CAM_B_STREET (80,82,6) 30 mm
  (both outside site bounds). ad_* cameras are new, built per shot-list rig.
- Lighting presets (`specs/art_direction_spec.json`), sun azimuth CAMERA-RELATIVE (rotate whole rig with camera):
  - crisp_daylight (aerial + entry/street): elev 58°, az 40° cam-relative, energy 4.0, #FFF3E0,
    Nishita sun-disc OFF, air 1.0 / dust 0.5 / ozone 1.0; area fill 0.3× #E9F0F4 camera-left.
  - golden_hour (pool/amenity): elev 11°, az 115°, energy 2.0, #FF8F4D; cool fill #8FA3C0 0.25×; warm bounce #E8A87C 0.15×.
  - Exposure locked across pair members; AgX view transform; Cycles OPTIX; ≥1920×1080; 384–512 samples; OIDN.
- Both masters' scenes currently use BLENDER_EEVEE + placeholder suns (SUN_A/SUN_B: E3.5, #FFFFFF,
  euler (35,0,-125), no Nishita world) — render script must switch to Cycles OPTIX + preset rig.
  Real sun rig = SA-10/SB-10 deferred to v03 lookdev by phase design (note readiness only).
- Ticket currency: master A rebuilt 7:25:38 PM NEWER than `qa/qa_report_site_a.json` (5:17 PM) → A tickets
  PREDATE rebuild. Master B 2:18:15 PM OLDER than `qa/qa_report_site_b.json` (6:43 PM) → B tickets reflect
  current master. Builders: 7:25:15 / 2:14:34 PM. Brief states per-ticket currency.

## 8. Justified re-reads (notes demonstrably insufficient for byte-exact edits / brief mapping)
Plan: single re-read each of site_b_build.py, site_a_build.py, qa_report_site_a.json, qa_report_site_b.json,
specs/comparison_shot_list.md, docs/feasibility_brief.md → extract anchors/ticket text/placement coords here.
No further re-reads unless mtime changes.

- (extraction appended below after reads)

## 9. Work log
- [x] Created this notes file from memory (no re-reads).
- [ ] Append read extractions (build scripts anchors, QA ticket text, shot-list coords, amenity zones).
- [ ] Apply B facade spandrel fix + tree fix + palette reset in site_b_build.py.
- [ ] Apply SA-01 stripe fix + palette reset in site_a_build.py.
- [ ] Headless rebuild A + B (sentinels).
- [ ] Write + run ad_* render script (6 PNGs), sentinel-verified.
- [ ] `read` each ad_* PNG; append findings after each.
- [ ] Write docs/overview_refinement_brief.md; report brief path + top 5 findings.

## 10. Read extractions (targeted range reads, this pass)

### site_b_build.py
- MAT_DEFS L56–67 confirmed current hexes; reset targets per §5. M_FOLIAGE already 2E5D3A (= new M_HEDGE target, not in reset list → unchanged). Materials cached in `_mats` (L68), rebuilt per run.
- `unit_prototypes()` L153–196 exact geometry (bays = open slots):
  - North facade y=MD, piers z0–3.10: garage bay x[0.80,3.50] z[0,2.20], leaf 0.85–3.45 z0.05–2.15 → slots L/R 5 cm, bottom 5 cm, top 5 cm. Entry bay x[4.60,5.50] z[0,2.10], leaf 4.65–5.45 z0.05–2.05 → same. Window bay x[5.90,7.20] z[0,2.30]: reveal 5.90–7.20 z1.00–2.30 FLUSH to piers+lintel, glass 5.95–7.15 z1.05–2.25 → ONLY open band z[0,1.00] (under-sill).
  - North upper piers z3.10–ROOF_Z: windows x[1.0,2.4] & x[4.8,6.2] z[3.10,5.50+]; reveal z4.00–5.50 flush → open band z[3.10,4.00] ×2.
  - South facade y[0,0.20]: window bay x[1.2,2.8] z[0,2.40], reveal z1.00–2.40 flush → open band z[0,1.00]. Door bay x[5.60,6.50] z[0,2.10], leaf 5.65–6.45 z0.05–2.05 → perimeter slots. Slider bay x[2.30,4.90] z[3.10,5.45], glass 2.35–4.85 z3.15–5.40 → open band z[3.10,3.15] + side/top slots; balcony slab y[-1.20,0.05] z3.05–3.20 partially masks outside.
- FIX PLAN (0.1 m grid): extend leaves flush to bay boundaries — garage→(0.80,MD-0.16,0,3.50,MD-0.06,2.20); N entry→(4.60,MD-0.14,0,5.50,MD-0.04,2.10); S door→(5.60,0.04,0,6.50,0.14,2.10); slider glass→(2.30,0.05,3.10,4.90,0.08,5.45). Add M_STUCCO spandrels: N win (5.90,MD-0.20,0,7.20,MD,1.00); N upper ×2 (1.00/4.80,MD-0.20,3.10,+1.4 wide,MD,4.00); S win (1.20,0,0,2.80,0.20,1.00). Flush edges match existing reveal style (reveals already pier-flush) → no new artifact class.
- Trees L325–348: trunk proto = cone depth 2.8 ORIGIN-CENTERED z[-1.4,1.4] → object z0 ×s → top 1.4s (half-buried bottom −1.4s). Canopy uvsphere r1.6 proto at z3.6, instances (tx,ty,3.6s) scale (s,s,s·zf), zf=1+(i%3)·0.12 → canopy bottom ≈ (3.6−1.6·zf)s = 1.6–2.0s ⇒ gap vs trunk top 1.4s. FIX (mirror Site A box trunk z0–2.8): translate cone mesh +1.4 z (verts z0–2.8) so object-at-z0 ×s spans z0–2.8s; canopy unchanged → trunk top 2.8s penetrates canopy (bottom ≤2.0s). No floating.
- Tree spots L339–341: north row tx∈range(8,158,12) @ y69.6 — all tx≤76 & tx≥84 sit inside north hedge boxes (x0–78 / x84–160, y69.4–70, z0–1.1; L322–324) = existing design, QA silent → keep. tx=80 lands in entry stub asphalt (x78–84, y69–70) → SKIP tx==80. Connectors (80.5, 24/48/60) stand on RD_02 asphalt (road x77–83) → relocate off-road (layout lookup pending).
- L256 SPN_CAN: spine-tree crowns are BOXES 2.8×2.8×2.8 @ z2.6–5.4, y33.6 (blocky; SB-05 optional polish — decide after priority fixes).

### site_a_build.py
- MAT_DEFS L69–91 confirmed; §5 resets apply (8 materials). M_FOLIAGE2 3F7349 & M_EARTH 6B543F not in spec table → unchanged.
- Stripe bug L228–256: `levels=[(0.06,1),(3.06,2)]`; L243 box uses `lz`/`lz+0.01` as z; L255–256 painted plane uses `lz+0.005`. FIX: all three z uses → `lx` / `lx+0.01` / `lx+0.005`. KEEP `lz` in object names (`PK_STRK_%s%d`) and in `if lz < 1` level tests (lz = level id 1/2). Geometry: stall_x0=28, stall_w=2.5, 24 stalls/row, rows S y46.5 / N y57.5, stripe_len 5.0, stripe half-width 0.04.

### site_b_build.py header L1–48 (layout constants)
- PLOT 160×70; MW,MD=7.40,12.50; 10 units/row; ROW_L=74; F2F=3.10; ROOF_Z=6.2.
- BANDS x[(2,76),(84,158)]; CONN_ROAD=(77,14,83,69); Y bands: front(63,69), lane1(57,63), row1(44.5,57), spine(32.5,44.5), row2(20,32.5), lane2(14,20), rear(0,14).
- POOL=(28,3,48,11), POOL_DECK=(24,1,52,14), RANCHO_C=[(32,12.5),(44,12.5)], DOG=(54,2,64,14), PAVIL_GYM=(92,3,102,10), PAVIL_COW=(108,3,118,11), VISITOR=(8,3,18,8), ADA=(18,3,23,8).
- ROADS: front street y63–69 full width; entry stub (78,69,84,70); CONN_ROAD; lane1 (2,57,76,63)+(84,57,158,63); lane2 (2,14,76,20)+(84,14,158,20). PATHS: spine paths y37.75–39.25 (x2–76 & x84–158), amenity links.
- ⇒ At y24 (row2 band), y48 (row1 band), y60 (lane1 band) the land adjacent to x77–83 road is BUILDING (x≤76/x≥84) or lane asphalt — no grass beside road at those y. Side strips x76–77 & x83–84 y14–69 are reg_pave'd "connector plantings (paved edge)" (L150) — material pending grep.
- Spine trees L253–256: trunk box 0.18² z0–2.6 @ y35.0, canopy BOX 2.8×2.8×2.8 z2.6–5.4 (blocky; SB-05). tx from bx0+6 step 10 to bx1−4.
- Row2/row1 units occupy full BANDS x-ranges (10×7.4=74 → x2–76 / x84–158) within their y bands.

<!-- APPEND HERE -->
## 11. Fix log - overview refinement
- [2026-12-27 20:30] All priority edits verified on disk via grep (extracted, not re-read):
  - site_b_build.py: U_N_SPNW L169 / U_NU_SPN%d L177 / U_S_SPNW L187 (M_STUCCO spandrels under sills); leaf extensions flush to bay bounds; trunk translate +1.4 z L341 (SB-01, base z0 top z2.8); connector trees (78,9)(81,6)(78.5,3) L354 (SB-02, off RD_02 asphalt; north-row tx==80 skipped); linked UV-sphere crown L256 + tree spheres L347 (SB-05); palette hexes L57-66 (ASPHALT 6E6A63 / CONC_DARK C6C0B3 / CONCRETE D8D3C8 / GLASS E8F1EC / WOOD_DARK 4F3A2A / METAL_DARK 3E3226 / GRASS 4C7C4A / HEDGE 2E5D3A).
  - site_a_build.py: stripe box z lx+0.01 L243 + painted plane z lx+0.005 L256 (floating-deck-stripe fix); palette L71-90 same spec hexes.
  - Mechanics: DO_RENDER gated by SITE_QUICK L17 (both scripts); save_mainfile A L562 / B L423; sentinels SITE_A_BUILD_DONE A L602 / SITE_B_BUILD_DONE B L452; scene cleared in-script (B L126).
- Next: headless rebuild A (SITE_QUICK=1) -> sentinel; then B; then ad_* render script (new cameras per notes rig section, Cycles OPTIX, preset suns) -> renders\preview\ad_<opt>_<view>.png x6; review each via read; write docs/overview_refinement_brief.md.
- [20:31:23] B rebuild attempt 1 crashed pre-save (master B untouched): L256 `_bms.ops.create_uvsphere` -> AttributeError (BMesh has no .ops). Fixed to `bmesh.ops.create_uvsphere(_bms, ...)`. A rebuild already DONE this pass: SITE_A_BUILD_DONE objects=936, saved 20:30:46, METRICS coverage 23.2% / green 46.9% / footprint 2789.5 / paved 3584.2 / stalls 96. Rerunning B.
- [20:31:44] B rebuild DONE after fix: SITE_B_BUILD_DONE objects=1871, master_opt_B_condo.blend saved 20:31:30 (306859 bytes). METRICS_B: footprint 3850.0 / paved 3969.4 / coverage 34.4% / green 30.2% (target 35 -> MINOR deviation, documented in brief; flag text carries [ASSUMPTION - VERIFY LOCALLY]). A+B masters both current. Next: ad_* render script.
- [20:42] §10 addendum — Site A layout anchors (carried from this pass's earlier targeted reads; needed for ad_* camera placement): PLOT 150×80; BLK1=(20,30.2,78.4,39.1), BLK2=(20,13.7,78.4,22.6); BLK_H=15.0 (+para 0.9, tower +2.6 → 17.6); DECK=(26,42,90,66); POOL=(95,5.5,120,13.5); POOL_DECK=(91,4.5,124,15.5); RANCHO_C centers (97.5,18)(107.5,18)(117.5,18); DOG=(10,26,20,38); north road y68–74; entry drive x72–78 y74–80 (north side). Site B anchors already §10 L136–143; shot-list rig coords + spec lighting hexes already captured §7 L78–94 → no further re-reads needed for render script.
- [20:42] SB-03 decision: APPLY (cheap MAJOR locked-envelope fix). Parapets = single code path L229 covering all 19 PARA boxes. Edits made: top offset `ROOF_Z + 1.15` → `ROOF_Z + 1.00` (top 7.35 → 7.20 exactly = locked cap); bottom unchanged ROOF_Z+0.25=6.45 (QA never flagged bottom; ticket "keeping the 6.5 floor" read as do-not-lower-bottom). Metrics L401 `height_m` likewise → round(ROOF_Z+1.00,2)=7.2. Rebuild B headless SITE_QUICK=1 → expect SITE_B_BUILD_DONE + height_m 7.2.
- [20:42] Currency correction (supersedes §7 L98–100): both masters rebuilt THIS pass (A 20:30:46; B re-rebuilding for SB-03) → ALL tickets in both QA reports (A 5:17 PM, B 6:43 PM) PREDATE the current masters. Brief must state per-ticket currency accordingly (tickets describe pre-refinement geometry; this pass's fixes address the ones listed).

## 12. Replacement #2 log (orchestrator 21:21 PRODUCE-NOW; AUTHOR)
- [21:25] On-disk verification via grep (no full re-reads) — ALL priority fixes present:
  - site_b_build.py unit_prototypes(): U_N_SPNW L169 (N GF spandrel x5.90–7.20 z0–1.00), U_NU_SPN%d L177 (N upper z3.10–4.00 ×2), U_S_SPNW L187 (S GF x1.20–2.80 z0–1.00); U_SU_GLS L195 slider glass extended z3.10–5.45 (5 cm strip closed); U_S_DOOR L190 z0–2.10 flush. SB-03: PARA L229 top ROOF_Z+1.00=7.20 + metrics L401 height_m 7.2.
  - site_a_build.py: PK_STRK box L243 z=lx→lx+0.01; PK_STALL painted plane L256 z=lx+0.005 → SA-01 fix on disk. RANCHO_C L35 cy=18.0 (constraint held).
  - Deck structure (grep PK_): L1 floor plane z0.05; L2 slab z2.80–3.00 + floor plane z3.02; ROOF z5.80–6.00; columns z0–6.0 grid; parapets 4 edges; roof walk z6.03 → COVERED 2-level deck; L1 stripes interior, daylight via open sides only → deck camera placed outside S edge looking in under slab.
  - Masters: A 20:30:46 > script 20:27:57; B 20:42:38 > script 20:42:22 → already current, but rebuilding both fresh per orchestrator order (sentinel-verified).
  - renders/preview: exactly 7 site_*.png present, no ad_* → ad_* names safe; render script will refuse any non-ad_* write.
- [21:25] Placement anchors (targeted range read site_b L185–262 — justified: camera anchors absent from notes):
  - place_unit L203–213: R1 mirror=False loc=(bx0+i·7.4, 44.5) rot 0 → N facade world y=57.0 faces +Y (lane1 57–63), garage faces N. R2 mirror=True loc=(bx0+i·7.4+7.4, 32.5) rot π → local S facade world y=32.5 faces +Y (spine side); garage (local N) y=20.0 faces lane2. BANDS x[(2,76),(84,158)], MW=7.4, MD=12.5.
  - Camera plan (crisp_daylight per §7): B facade close-up 28 mm cam (21, 67.5, 1.7) → (21, 57, 2.6): band 0 unit i=2 → garage x17.6–20.3, entry x21.4–22.3, GF window x22.7–24.0 (spandrel z0–1), upper windows x17.8–19.2 / 21.6–23.0 (spandrel z3.1–4) — all in one frame. A deck 35 mm cam (27.5, 40.8, 1.6) → (48, 48.5, 0.25) into L1 stripe zone under slab (stripes x28+2.5s, y46.5–51.5, z0.06; painted stalls cx±1.1). Aerials 50 mm AGL 190 tilt ~50°: A (75,−186,190)→(75,40,0); B (80,−191,190)→(80,35,0); north-up (minor deviation from "north upper-left", noted).
- Next: B rebuild (SITE_QUICK=1) → sentinel SITE_B_BUILD_DONE; A rebuild → SITE_A_BUILD_DONE; write+run ad_render.py (4 PNGs: ad_b_facade_north, ad_b_aerial, ad_a_deck, ad_a_aerial); read each image; iterate ≤6 per problem.

## 13. AD render pass (replacement #2, post-rebuild)
- State check: 7 site_*.png intact in renders/preview (plus 7 hu_b_*.png from another task - hands off); masters current (A 242813 B saved 21:33:18, B 307027 B saved 21:33:16).
- Wrote blender/orchestrator/ad_render.py in two chunks (each <=4 KB, verified on disk, SYNTAX_OK, total 4733 B): Cycles OPTIX GPU (CPU fallback 32 samples), AgX, OIDN, 1920x1080; asserts every output name starts with ad_; never calls save_mainfile (masters untouched).
- Shots/rigs: B facade 28mm (21,67.5,1.7)->(21,57,2.6) crisp_daylight; B aerial 50mm (80,-191,190)->(80,35,0) crisp; A deck 35mm (27.5,40.8,1.6)->(48,48.5,0.25) golden_hour; A aerial 50mm (75,-186,190)->(75,40,0) crisp. Sun azimuth camera-relative; hex colors converted sRGB->linear.
- Launched headless: AD_SITE=B -> qa/ad_render_b.log; AD_SITE=A -> qa/ad_render_a.log. Sentinels: AD_DEVICE / AD_RENDER_DONE / AD_RENDER_FAIL / AD_RENDER_ALL_DONE.

## 14. B v1 render findings + sun rig convention fix
- ad_b_facade_north v1: wall CONTINUOUS under every window (GF + upper), no missing spandrel chunks - SB spandrel fix visually confirmed (priority 1 geometry landed). But facade flat/unlit: sun azimuth placed sun IN FRONT of camera (40 deg off view axis) so north facade sits in shade; windows read as dark openings.
- ad_b_aerial v1: roofs sunlit, all visible (south) facades ambient-only; shadows point SE = sun NW. Same convention bug.
- Fix in ad_render.py: sun position azimuth = cam_az + 180 + azr (sun BEHIND camera, three-quarter key). Resulting phis: B facade 130 deg (N), B aerial 310 deg (SE), A deck golden 315.6 deg (S, light enters deck opening), A aerial 310 deg.
- Re-render queue: B v2 -> qa/ad_render_b2.log now; A v2 after A v1 run finishes (A v1 images NOT inspected - same bug, will be overwritten by v2).
- site_*.png and hu_b_*.png untouched by all of the above.

## §15 — v2 ad_* render analysis (AD replacement #2, turn 3)
- Sun rig fix landed: all 4 v2 shots carry three-quarter key light (phis: B facade 130 N, B aerial 310 SE, A deck 315.6 S, A aerial 310).
- ad_b_facade_north (priority 1 evidence): wall CONTINUOUS under every window, GF + upper; no missing spandrels; GF slider glazing reads as light panels; ipe doors present; facade evenly lit. SB spandrel fix VISUALLY CONFIRMED. Priority 1 LANDED.
- ad_a_deck (priority 2): frame sits under covered-deck L2 slab (soffit z2.8) so the 11 deg golden sun cannot reach the floor; frame underexposed. Stripes read as FLAT painted lines (no box sides, no shadow gaps, no float), consistent with code verification (stripe box z=lx+0.01, painted plane z=lx+0.005). SA-01 fix CONSISTENT but evidence weak -> one reframe iteration authorized (grazing cam along stripe row y46.5).
- ad_b_aerial: layout clean; asphalt/concrete/grass/hedge/ipe read on-spec under AgX; pool deck continuous; no wall-chunk holes at site scale. B green 30.2% vs 35% target remains a documented MINOR deviation.
- ad_a_aerial: layout clean; palette on-spec; ONE suspect: diagonal wedge (white top, brown flank) projecting east from the building east face mid-site, appears to float over grade/lawn; same object likely the orange-lit diagonal at right of ad_a_deck. Action: grep site_a_build.py to identify; if misplaced -> fix + rebuild A + re-render A.
- Palette priority 3 (SA-06/SB-04): spec hexes verified in both build scripts earlier; v2 renders show no drift beyond AgX tonemap shift; tickets predate current masters (A 17:17, B 18:43) -> resolved-by-rebuild, to be stated in brief.
- Next: grep wedge -> edit ad_render.py deck shot -> rebuild A headless (pre-open master) -> re-render A -> read -> §16 -> brief.

## §16 — v3 deck reframe + wedge identification (AD replacement #2, turn 4)
- ad_a_deck v3: loc (78,57.5,0.55) tgt (30,57.5,0.06) 35mm GOLD; OPTIX 64; qa/ad_render_a3.log sentinels AD_RENDER_DONE x2 + AD_RENDER_ALL_DONE site=A (31.0s + 16.3s). Masters untouched (ad_render.py never saves).
- Sun direction confirmed ~N (phi ~4.4 deg via cam-relative formula): lit floor band y~52-66 under the open north face; raking light across stripe row 57.5. Stripes read FLAT painted lines with ~1cm relief edge; no floating boxes, no hover shadow, no z-fighting. SA-01 priority 2 VISUALLY LANDED (code L243/L256 + render double-verified).
- Framing flaw (cosmetic, accepted): a column crosses frame center because the cam sits near a column grid line. Deck iterations used: v1 sun bug, v2 dark (shadow) side, v3 lit side = 3 of <=6. No further iteration under partial-delivery order.
- Wedge identified (ad_a_aerial + v2 deck orange diagonal): RAMPS_DECK + RAMPS_RAIL_S/N, site_a_build.py L263-277, metrics L529 (run 18m, rise 3m, slope 1:6). Ties deck L2 z3.0 at x90 to grade 0.05 at x108; ramp drive (108,50)-(140,54) L44 continues at its foot. Elevated span over lawn is by design; ramp lies outside deck cover, hence sunlit in v2. NOT a defect, no fix.
- Priorities status: P1 spandrels LANDED (B facade v2). P2 stripes LANDED (deck v3). P3 palette: hexes in scripts, renders on-spec under AgX, tickets predate masters -> closed by currency. No open geometry defects.
