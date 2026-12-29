# beautify_fixes notes (user feedback round: wood, cramped baths/scale, door swing, Hero B fridge)

## Baselines (taken 2026-12-28 before any edits)
- `C:\Users\kenic\AppData\Local\Temp\opencode\wv_test\hero_bbox_baseline.txt` = copy of current hero_bbox.txt (A 319 meshes, B 404 meshes).
- GLB md5 before edits: opt_A.glb 182B82384ACC73C567C44733A17BEFD5, opt_B.glb AF2F934D00C6A8BFFB894BC90A80A550.
- Temp dev server on 8132 running (started this session; kill only that PID at end).
- Current backups of GLBs in `C:\Users\kenic\AppData\Local\Temp\opencode\glb_backup\`.

## Progress log
- WOOD DONE: textures.js `grainTexture` -> teakGrain/ipeGrain/oakGrain; enhance.js SITE_SPECS M_TEAK/M_WOOD_DARK/M_IPE -> teakGrain/ipeGrain/ipeGrain tile 1.2; HERO_SPECS Wood Teak Warm / Wood Ipe Dark Accent -> grain tile 1.1; Interior Oak Floor stays oak planks; placeholders teak/ipe -> grain tile 1.2, oakGrain added, FURN_COWORK_WOOD -> m.oakGrain. node --check ok. beauty_probe (v4_after): A 436 calls/48254 tris/textures 24, FRAME 170.8; B 513/66660/28, FRAME 216.7; LOGCOUNT 0. Shots inspected: A_hero_day, B_hero_day, A_pool_day -> smooth grain reads correctly.
- PIPELINE VERIFIED: clean rebuild hu_b_build.py + export -> opt_B.glb md5 AF2F934D00C6A8BFFB894BC90A80A550 (identical); hu_a_build.py + export -> opt_A.glb md5 182B82384ACC73C567C44733A17BEFD5 (identical). Deterministic.
- Blender rebuild time ~70 s each; export ~15 s.

## Plan / progress
- [x] 1. Wood materials: add grain-only wood textures (teakGrain/ipeGrain/oakGrain) in textures.js; remap enhance.js SITE_SPECS M_TEAK/M_WOOD_DARK/M_IPE, HERO_SPECS Wood Teak Warm / Wood Ipe Dark Accent (keep Interior Oak Floor as oak planks); placeholders m.teak/m.ipe and FURN_COWORK_WOOD -> grain.
- [ ] 2. Verify Blender rebuild pipeline determinism (hu_b_build.py -> hu_b.blend, export_viewport_glb.py -> opt_B.glb) vs baseline bbox.
- [ ] 3. Hero B: move fridge to north kitchen run west end; fix baths (Bath G WC, Bath F tub+WC, MBath shower+WC, real scales); rugs/decor outliers.
- [ ] 4. Hero A: de-cramp Bath 2 + Master Bath (slim vanity ~0.50, slim WC, >=0.9 shower, aisle >=0.75); TV/sofa orientation.
- [ ] 5. Doors: fix swing direction/hinge for A (tokens/sign) and B (add hinge/open metadata).
- [ ] 6. Rebuild A+B, re-export GLBs, re-run probes + screenshots, inspect via read.

## Key file facts
- textures.js: planksTexture({size=512, seed, base, dark, seam, planks=8, grainAmp=22}); teak seed 21 base[186,126,74] dark[122,74,40]; ipe seed 27 base[104,72,48] dark[58,38,24]; oak seed 33 base[204,164,112] dark[150,110,68] planks 10. getTextures() cache lines ~224-252.
- enhance.js: SITE_SPECS L17-47 (M_TEAK/M_WOOD_DARK/M_IPE -> teak/ipe/ipe plans tile 1.8); HERO_SPECS L50-76 (Interior Oak Floor->oak 1.8; Wood Teak Warm->teak 1.6; Wood Ipe Dark Accent->ipe 1.6).
- placeholders.js: L31 teak mapped('teak',1.8,...), L32 ipe, L50 oak.

## 28-Dec round 2 (doors + A baths + A TV)
- Hero B BED2 door moved y[5.02,5.82] (was 5.90-6.70) in hu_b_build.py DOORS + HUB_PARTITION_U_X490; B rebuilt + exported, opt_B.glb md5 8AECE4B8FAF9D7CBC0D282C5F017A1D5 (QA PASS, no Traceback).
- controls.js: DOOR_TOKENS_B scene-space table added (ENTRY_MAIN lW, GARAGE_HOUSE rS, BATH_G lE, ENTRY lE, LAUNDRY lE, LAUNDRY_YARD rN, MASTER rS, MBATH rN, MBATH2 lW, BED2 lE, WIC2 lE, BATH_F lE, BED3 lW, OFFICE rN); HUA_ E/W swap in scene; alongZ sign fixed to (ah==='l'?-1:1)*(ao==='E'?1:-1); node --check ok.
- controls.js DOOR_TOKENS_B flipped MASTER rS->rN and OFFICE rN->rS (both open into their rooms; candidate zones empty in bbox).
- door_audit.mjs (door_audit.log): A 7 doors + B 14 doors all tok OK vs EXPECT, hinge inference err <=0.016, hitOpen/hitMid/hitOpp all [] for every door. (Re-run after B dresser move.)
- hu_a_build.py: wc() emits name_TANK/BOWL/SEAT (no double HUA_); Bath2 rebuilt (tray x[6.70,8.40] y[7.65,8.60], glass S x 6.70..7.60 with 0.80 entry gap at x 7.60..8.40, vanity x[6.70,7.18] y[5.82,6.58] beside D8, WC tank x[6.72,6.94] bowl to x 7.38 y[6.82,7.42] -> scene bowl x[5.22,5.66], 1.02 m aisle); Master Bath rebuilt (tray x[10.30,12.20] y[7.65,8.60], glass S x 10.30..11.25, gap x 11.25..12.20, vanity x[10.32,10.82] y[5.82,6.58], WC tank x[10.32,10.54] bowl to 10.98 -> scene bowl x[1.62,2.06], 1.22 m aisle); TV console HUA_DEC_TV_C builder x[0.10,0.50] y[0.15,1.05] h0..0.45 + screen HUA_DEC_TV_S x[0.01,0.06] y[0.20,1.00] h0.80..1.30 on west wall below W8 -> scene x[12.1,12.5] z[-1.05,-0.15], screen x[12.54,12.59]; sofa/coffee/rug shifted 0.60 south (scene sofa x[8.5,9.25] z[-2.1,-0.3], coffee x[9.55,10.25] z[-1.7,-0.9], rug x[8.5,10.55] z[-2.3,-0.3]). A rebuilt + exported, opt_A.glb md5 F0C32E688AE1E5D32404603CA59CD057, QA PASS.
- hero_bbox_new.txt (766 entries) confirms all A/B new coords.
- hero_shots.mjs v5 run: A living TV faces sofa OK; A corridor OK; B upper-floor shots were taken at y=1.55 (forgot +3.0 floor height) -> hero_shots2.mjs written with local coords + floor height and tween settle.
- B decor: HUB_DEC_DRS_M/_T ("Master dresser") was at GF coords x[6.55,7.45] y[10.05,10.55] z0-0.88 = inside bath GF mid-room (the wooden box in B_bath_g.png). Moved to UF master NE corner body x[9.50,10.00] y[13.25,14.15] z[3.00,3.85], top x[9.48,10.00] y[13.23,14.17] z[3.85,3.88].
- B dresser final: body x[7.15,7.65] y[10.02,10.85] z[3.00,3.85], top x[7.13,7.65] y[10.00,10.87] z[3.85,3.88] (master rect is x[3.80,7.65] y[10.00,14.20], local z -14.2..-10.0; first guess at x 9.5-10.0 was outside the room and was corrected before the final export). B rebuilt + exported: opt_B.glb md5 5DD3CFB8CECC2AC3F5C6CB467A715E29, QA PASS, no Traceback.
- hero_bbox re-run (hero_bbox_new.txt): DEC_DRS_M x[7.15,7.65] h[3,3.85] z[-10.85,-10.02]; BED2 door z[-5.82,-5.02]; A/B bath fixtures as planned.
- door_audit re-run on final GLBs: all 21 doors tok OK, hitOpen/hitMid/hitOpp none.
- hero_shots2.mjs (fov 68 diagnostic-only, local coords, UF +3.0 height) -> review_shots/v5_after: A living TV faces sofa across room (console/TV on east wall beside slider), A sofa/coffee/rug aligned; A bath2 & master bath read as proper walk-in shower + vanity + WC with clear aisle; B fridge flush in north kitchen run left of counter/hood/sink; B_bath_g now shows WC + vanity + mirror (dresser gone); B master bath/family bath/master bedroom + relocated dresser SE corner all look right.
- beauty_probe.mjs (beauty_after3.txt, OUT review_shots/v4_after, all): LOGCOUNT 0; A aerial 436 calls / 48,254 tris / 24 tex / 10 programs / 404 visMeshes, FRAME 177.1 ms; B aerial 554 calls / 68,064 tris / 28 tex / 51 programs / 530 visMeshes, FRAME 220.8 ms. A_hero_day.png / B_hero_day.png inspected: fine.
- Regression after final GLBs (dev server restarted on 8132 via web_viewer/scripts/serve.js, then stopped; only PID 32452 killed):
  - placeholder_probe: exit 0, A ph aerial 104 calls/33,190 tris, B ph aerial 110/42,022, LOGCOUNT 0.
  - hnd_probe: exit 0, A attached 7 (unattached HUA_D1_ENTRY_HND <- HERO_A as before), B attached 28, mismatches [], B doors 14 minHandleTravel 0.61, MASTER live open cur 1.44 handleTravelWorld 0.83, closed ok, LOGCOUNT 0.
  - review2_core_8132: exit 0, presets/floor layers/labels/topbar checks logged, LOGCOUNT 0, no FAIL lines.
  - review2_ui_8132: exit 0, DOORS A pivot 7 / B pivot 14 (zeroDisp []), BATH_F door shot, race/labels ok, LOGCOUNT 0.
  - drawer_esc: exit 0 (rapid reopen + ESC closes ok).
  - inspect_scene (8132): exit 0, merged/roof/hero visibility lists emitted, no errors.
- Final GLB md5: opt_A.glb F0C32E688AE1E5D32404603CA59CD057; opt_B.glb 5DD3CFB8CECC2AC3F5C6CB467A715E29.
- Final changed files: web_viewer/src/controls.js (door tokens/sign + DOOR_TOKENS_B incl. MASTER rN / OFFICE rS / BED2 lE), blender/work/hu_a_build.py (wc() names, Bath2 + Master Bath rebuild, TV/sofa/coffee/rug), blender/work/hu_b_build.py (Bath GF/Master/Family rebuild + _vanity/_wc helpers, fridge flush, BED2 door + partition opening, rugs, mirrors, dresser moved to UF master SE corner), web_viewer/public/models/opt_A.glb, opt_B.glb.

## Static site wrap-up round (site/ → GitHub Pages)
- B flyby capture (site_capture.mjs video B) finished: 205 frames f_0000..f_0204 + manifest; chapters AerialMasterplan 38 / PoolRanchos 36 / custom(gym) 31 / custom(cowork) 31 / HeroInterior 31 / AerialMasterplan 38. Encoded via `python scripts/encode_flyby.py <B dir> site/assets/video/B_flyby.mp4 B`: 4,888,110 B (4.77 MB), h264 High 1280x720 yuv420p tv, 12 fps, 205 frames, 17.083 s. Stills extracted at 1.5/4.5/7.4/9.9/12.6/15.5 s inspected: chapters 01 Aerial masterplan, 02 Pool & ranchos, 03 Gym pavilion, 04 Coworking pavilion, 05 Hero townhome interior, 06 Golden hour all captioned cleanly.
- site/assets/css/site.css edits: amenity caption gradient `rgba(5,18,15,0) 16% → 0.64 46% → 0.95 100%` + `.amenity-cap` text-shadow; `.section-lead code, .src-note code { font-family: var(--mono); font-size: 0.88em; overflow-wrap: anywhere; }`. Confirmed captions legible on desktop + mobile.
- hero video autoplay probe (wv_test/hero_probe.mjs on 8141): after load t=1.98 playing; scrolled to y=3000 → paused; back to top → playing t=3.21; bottom → paused; back to top → playing t=4.43. Earlier QA "paused:true" was a smooth-scroll timing artifact in the test; QA now scrolls instant and re-checks after returning to top.
- SVG check (wv_test/svg_check.mjs): hero_b_blueprint.svg (1091×1189) and hero_a_blueprint.svg rendered natively — text, dims, door tags all normal (the lightbox thumbnail only looks dense at 135% of a huge sheet).
- Puppeteer element screenshot artifact: d_index_amenities_full.png misses row 2 (cards 4–5) even though amenity_probe.mjs shows all 5 `.amenity.in` opacity 1 at scroll and the regular viewport shot (amenity_probe.png) shows them; not a site defect.
- site_qa.mjs updates: warmLazy uses behavior:"instant"; full-section shots for amenities/viewer/films/costs; hero check re-reads after scroll back to top; schedules-a threshold relaxed to top in [-20, 340) (scroll-margin-top 150 → measured 154; 215 seen under smooth scroll).
- QA final (base http://127.0.0.1:8141/realestate/, sim subpath via junction gh_sim/realestate → site):
  - desktop: ALL PASS — index links 29 refs 200, images 11 visible all ok, overflow 1440=1440, films A+B both playing (dur 17.08), hero resumes (t=4.72, w=1280), console clean; blueprints #option-b selects B/scrolled, links 25, images ok, lightbox opens/zoom 135%/Esc closes, tab A switch, schedules-a jump top=154, rows A 27 / B 54, openings A 17 / B 25, B subtotals GF 34.87 / UF 93.87 / Outdoor 56.24 / NET 128.74 / Excluded 124.04; costs #a sy=4751 top=72, links 15, console clean.
  - mobile (390×844): ALL PASS — no horizontal overflow on index/blueprints/costs, menu opens (5 links, aria-expanded true), images ok, console clean. (overflow report's lb-tools items are inside the closed fixed lightbox; scrollWidth 399 = innerWidth.)
  - viewer: ALL PASS — ?option=B&preset=HeroInterior (state B/glb, body.in-site, #site-home 92×30 href ../index.html, click → /realestate/index.html), ?option=A&preset=PoolRanchos, default link from index, mobile 390×844; console clean on all.
- Viewer regression: drawer_esc.mjs PASS (rapid reopen end state open; ESC closes). review2_ui_8132.mjs was killed mid-run because it grabs the OS mouse (user asked to stop) — not a viewer failure; site_qa viewer mode + drawer_esc cover deep links, back link, console cleanliness. 8132 server PID 25168 untouched.
- build_site.py re-run after video: `viewer/src 13, vendor 9, data 5, models 2; docs 2; opt_A 8 SVG, opt_B 4 SVG; schedules injected; download sizes PDF 2.7 MB / PPTX 51 KB / opt_A.glb 1.2 MB / opt_B.glb 1.7 MB; site/: 63 files, 22.7 MB`. Markers SCHEDULE_A/B:START each 1 (idempotent), site html files: index, blueprints, costs, viewer/index. `node --check web_viewer/src/main.js` rc=0. site/viewer/src/main.js md5 == web_viewer/src/main.js md5 (3EB396064A9E3007E5CF90CFE7ED5420).
- Git: `.gitignore` excludes `assets/cc0/` raw CC0 library (247.6 MB; README/manifest/_tools kept), `__pycache__/`, `*.pyc`, node_modules, .venv. Included: blender, blueprints, deliverables, docs, qa, renders/preview (23 PNG, 109.2 MB), scripts, site, specs, web_viewer.
