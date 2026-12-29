# Orchestrator notes â€” pipeline state

Long-horizon task notes file per `AGENTS.md` Â§ Read discipline. Updated after every read, decision, dispatch and ticket change.

Last updated: 2026-12-27 ~20:24 local

## Active agents (board 4/4)

| Agent | Session ID | Task | Status |
|---|---|---|---|
| hero_a_builder REPLACEMENT | ses_d458e7277ffeePpS9HZUCnTT7G | Hero Unit A build (predecessor killed 20:16 â€” read loop) | running â€” notes appending since 20:23 |
| hero_b_builder REPLACEMENT | ses_d458e7276ffeKK3eZiN5XPqDCP | Hero Unit B build (predecessor killed 20:16 â€” write stall) | running â€” notes appending since 20:20 |
| variant_site_builder | ses_d45386d32ffexNobc6k8rhK377 | Site B Variant master (`master_opt_B_variant.blend`) | running â€” NOT killed; notes 18.4 KB @20:17 |
| art_director REPLACEMENT | ses_d458e7276ffdzrKYA0qKly2OOP | Overview refinement author (predecessor killed 20:16 â€” stall, zero fixes) | running â€” notes appending since 20:22 |

Orchestrator (this session): ses_d471cd075fferpfNnrA5E0Y2d6

## Directives sent this session

- 19:35 â€” heroes A+B: finish now, one pass, no more exploration/re-reads; deliver .blend + metrics + state doc + previews + rounded dims.
- 19:37 â€” art_director: scope review-only â†’ ART AUTHOR. Priority fix: chunks of wall missing under windows in master B (user-reported, "master b 2" = `master_opt_B_condo.blend`). Also fix (not report) SB-01 floating canopies, SA-01 floating deck stripes, SA-06/SB-04 palette drift (spec hexes). May edit site_a/site_b build scripts + both master blends; must NOT touch site_b_variant_build.py / master_opt_B_variant.blend. Rancho cy=18.0 stays.
- 19:45 â€” all four: relayed `AGENTS.md` Â§ Read discipline via subagent follow-ups (confirmed delivered). Findings files assigned: `docs/state/hero_a_build_notes.md` (hero A), `hero_b_build_notes.md` (hero B), `site_b_variant_notes.md` (variant), `overview_refinement_notes.md` (art). Each told to fill from memory â€” no re-reads â€” then act from notes.

## Key facts (extracted, do not re-derive)

- SA-02 FIXED+VERIFIED: rancho row cy 13.7 â†’ 18.0 in `blender/orestrator/site_a_build.py:35` (actual path `blender/orchestrator/site_a_build.py`); rebuilt headless; metrics unchanged (coverage 23.2%, green 46.9%, 96 stalls); 936 objects; QA ticket entry stale (not yet marked fixed).
- Session IDs live in `C:\Users\kenic\.local\share\opencode\opencode.db` â†’ `session_v2` table (parent_id = orchestrator session). IDs are easy to mistype â€” copy from THIS file, never from memory.
- Geometry: pool water x 95.1â€“119.9, y 5.6â€“13.4; north coping y 13.75; deck strip y 13.5â€“15.5; rancho roof Â±1.9, posts Â±1.4.
- Module tension: site skeleton 7.40Ã—12.50 vs Hero B exterior 7.60Ã—11.00 â€” variant builder proposes resolution, 0.1 m granularity, flagged [ASSUMPTION - VERIFY LOCALLY].
- Palette spec hexes: #6E6A63 asphalt, #C6C0B3/#D8D3C8 concrete, #E8F1EC glazing, #4F3A2A ipe, #3E3226 bronze, #4C7C4A grass, #2E5D3A hedge.

## Open items / queue

- [ ] Collect hero A+B reports: rounded dims, file paths, assumptions â†’ merge massing constants at site_a_build.py:21 / site_b_build.py:21; add HERO_A/HERO_B placeholder nodes (SA-11/SB-11).
- [ ] Collect variant master: files + metrics + flagged assumptions â†’ dispatch qa_engineer + visual_inspector when a slot frees.
- [ ] Collect art_director brief + fixes applied â†’ verify wall-under-window fix in a fresh render (read tool).
- [ ] Mark SA-02 fixed in `qa/qa_report_site_a.json` + `docs/review_queue.md`.
- [ ] Gate-3 remaining BLOCKs: SA-01, SA-03, SA-04/05/06; all Site B tickets (art-related ones now with art_director).
- [ ] Deck formal visual_inspector pass â€” queued, board full.
- [ ] Site A re-review after fixes land.
## 20:16â€“20:25 â€” Enforcement: 3 agents interrupted, 3 replacements spawned (board 4/4)

Police sweep evidence (user screenshot + disk state):
- hero_a_builder ses_d467edbb3ffei7N0CJdHGVFc84 â€” screenshot: 29 min into follow-up, duplicate reads of hu_a_p1_core.py, rationalized re-reads. Disk: zero edits since 17:48 (p1 16:30, p2a 17:30, p2b 16:58, p3 17:48), no hu_a_p4.py, notes stale since 19:43. Verdict: read/consolidate loop. Action: session.interrupt; cancellation confirmed.
- hero_b_builder ses_d467edbb3ffd9DwFcAaCJCG2yZ â€” notes 19:54: "writing chunk files c1..c8"; 21 min later zero hu_b_p3* anywhere in project (glob), no notes append. Verdict: failed-write/stall loop. Action: session.interrupt; cancellation confirmed.
- art_director ses_d45c7caafffd1RHWVTX3GiTbGj â€” 26 min silent; site_b_build.py untouched since 14:14; no ad_* renders; Â§9 worklog all unchecked; Â§8 placeholder still present; top-priority defect (wall chunks under Site B windows) unfixed. Verdict: stall. Action: session.interrupt; cancellation confirmed.
- variant_site_builder ses_d45c7caafffeOYQd6CEcK2bsUC â€” notes 20:03 substantive (Â§9 baseline extraction in progress); NOT killed; running at last check. Poll next tick.

Replacements spawned (general subagents; bounded briefs: predecessor notes file = ONLY whole-file read; targeted range reads â‰¤80 lines only where notes flag them; append after every step same turn; â‰¤4 KB chunk writes each verified on disk; headless Blender CLI only; 10-min orchestrator poll announced; stall/loop = interrupt + restart, no warning):
- hero_a replacement: ses_d458e7277ffeePpS9HZUCnTT7G â†’ docs/state/hero_a_build_notes.md
- hero_b replacement: ses_d458e7276ffeKK3eZiN5XPqDCP â†’ docs/state/hero_b_build_notes.md
- art director replacement: ses_d458e7276ffdzrKYA0qKly2OOP â†’ docs/state/overview_refinement_notes.md

Enforcement regime: automation aut_2ba7792a300170E9l2yz1GOJ5W ("agent-police-sweep-10m") prompts THIS session with sentinel AGENT_LOOP_WAKE_police every 10 minutes â€” recurring, no re-arm; pause/delete via tools.automation when board empties (expires 04:25 as safety net). Each wake: compare notes mtime + on-disk artifact growth vs agent activity; escalate/kill per above. Armed 20:24; first fire 20:35.

Pending housekeeping (next wakes, no slot needed): mark SA-02 fixed in qa/qa_report_site_a.json + docs/review_queue.md; dispatch remaining gate-3 fixers (SA-03/04/05, non-art SB tickets) as slots free; variant-master review + deck formal visual pass wait for a free slot.

20:24 sweep baseline (immediate run after arming): ALL FOUR healthy â€” hero_a notes 13,315 B @20:23 (+786 B), hero_b 12,063 B @20:20 (+2,961 B), art 11,833 B @20:22 (+3,358 B), variant 18,413 B @20:17 (+9,031 B). No new hu_a_p4 / hu_b_p3 / site scripts yet â€” expected this early (~6 min into restarts); first hard artifact check at the 20:35 fire. orchestrator_notes append verified via tail print.
## Sweep 20:35 (police automation fire #1, executed 20:36-20:39)
- hero_a REPLACEMENT (ses_d458e7277ffeePpS9HZUCnTT7G): HEALTHY — notes 13,315 -> 19,825 B (+6.5 KB), fresh 20:32. Part files not yet edited (consistent with phase 1 = section-3 edit-plan extraction). Hard check next sweep: part-file mtime moves OR hu_a_p4 chunk on disk.
- hero_b REPLACEMENT (ses_d458e7276ffeKK3eZiN5XPqDCP): BORDERLINE — notes 12,063 -> 15,715 B, last append 20:24 (11 min quiet at sweep time); ZERO hu_b_p3* chunks on disk 18 min after restart = predecessor's exact stall pattern. Preventive FIRM CORRECTIVE sent 20:37 via subagent follow-up (first-chunk-now + on-disk verification + 20:45 deadline). If no p3 chunk at 20:45 sweep -> interrupt + replace, no warning.
- variant_site_builder (ses_d45c7caafffeOYQd6CEcK2bsUC): HEALTHY — notes 18,413 -> 21,336 B, fresh 20:34 (1 min).
- art_director REPLACEMENT (ses_d458e7276ffdzrKYA0qKly2OOP): HEALTHY + PRODUCTIVE — notes 11,833 -> 15,043 B fresh 20:31; ARTIFACTS LANDED: site_a_build.py edited 20:27, site_b_build.py edited 20:31 (spandrel target touched), BOTH masters rebuilt headless (opt_A 20:30:46, opt_B 20:31:30). The 7 pre-existing previews untouched (ownership boundary respected); ad_* renders still pending as its final step.
- Board: 4/4 running. No kills this sweep. Next sweep 20:45: check hu_a_p4 / hu_b_p3* chunks, hero_b notes staleness threshold (>15 min + no artifacts = interrupt+replace), ad_* renders.

## Sweep 20:45 (police automation fire #2, executed 20:45-20:47)
- hero_a REPLACEMENT: BORDERLINE -> FIRM CORRECTIVE sent 20:46. Notes 19,825 B stale since 20:32 (13 min, under 15-min threshold); ZERO part-file edits since restart (p1/p2a/p2b/p3 mtimes still 16:30-17:48), no hu_a_p4 chunk, 28 min post-restart. Corrective: apply first section-3 edit or write first p4 chunk NOW; deadline 20:55 sweep = interrupt+replace if no artifact movement.
- hero_b REPLACEMENT: FINAL WARNING sent 20:46. Notes GREW 15,715 -> 18,482 B at 20:43 (corrective worked, stall not repeated, fresh = healthy per governing rule) BUT still zero hu_b_p3* chunks on disk 26 min post-restart. 20:45 interrupt deadline NOT executed (notes fresh); re-anchored: >=1 verified p3 chunk on disk by 20:55 sweep or interrupt+replace, no further warning.
- variant_site_builder: WATCH. Notes 21,336 B stale since 20:34 (11 min, under threshold). NOTE: site_b_variant_build.py and master_opt_B_variant.blend DO NOT EXIST anywhere under blender\ (recursive search) - variant has produced no build artifacts yet; analytical phase per notes. If stale >15 min at 20:55 with no artifacts -> firm corrective.
- art_director REPLACEMENT: HEALTHY — notes 15,043 -> 16,499 B fresh 20:42; site_b_build.py re-edited 20:42:22; new file blender\orchestrator\_part1.py 20:42:45 (8,543 B, unattributed - timing matches art director turn, check next sweep). ad_* renders still pending (final step, OK). Old previews untouched.
- Board: 4/4 running. No kills. Two follow-ups in flight (hero_a corrective, hero_b final warning). Next sweep 20:55: hero_a artifact movement, hero_b p3 chunk on disk (hard), variant staleness, _part1.py attribution.

## Sweep 20:55 (police automation fire #3, executed 20:55-20:57) — ALL FOUR HEALTHY, no kills, no follow-ups
- hero_a REPLACEMENT: HEALTHY — 20:46 corrective WORKED. ALL FOUR part files edited 20:52:11 (section-3 plan applied: p1_core 18,761 -> 18,733 B, p2a/p2b/p3 touched), notes +2.2 KB -> 22,063 B @20:50. Deadline condition (part-file movement) MET. Next expected: hu_a_p4 chunk / concat / headless build / 5 renders.
- hero_b REPLACEMENT: HEALTHY — FINAL deadline MET: hu_b_p3_a.py ON DISK (2,982 B @20:53:37, within <=4 KB limit). Notes stale 12 min (under threshold) but artifact landing = healthy per governing rule. Next: further p3 chunks -> concat -> headless build -> 7 renders. Both 20:37 corrective and 20:46 final warning produced compliance.
- variant_site_builder: HEALTHY — notes +4.3 KB -> 25,672 B @20:47 (8 min fresh); 20:47 WATCH resolved. Build script still absent (planning phase, module-tension analysis); watch next sweep for site_b_variant_build.py.
- art_director REPLACEMENT: HEALTHY — artifacts landing: _part2.py @20:50:05 (5,228 B) + __pycache__ @20:53:27 in blender\orchestrator (Python execution there = headless build activity). Notes stale 13 min (under threshold). _part1/_part2 attribution unresolved (art director split-files vs variant chunks) — settle at completion review. ad_* renders still pending (final step). Old previews untouched.
- Enforcement scorecard: 3 escalations issued (hero_a corrective 20:46, hero_b final warning 20:46, variant watch 20:47) — ALL THREE resolved compliant by 20:55. Board 4/4. Next sweep 21:05: hero_a build/run evidence, hero_b p3 chunk progression, variant build script, art ad_* renders.

## Sweep 21:05 (police automation fire #4, executed 21:05-21:07) — 2 VIOLATIONS -> 2 FIRM CORRECTIVES
- hero_a REPLACEMENT: HEALTHY — notes +1.4 KB -> 23,495 B @20:56 (9 min). Part files unchanged since 20:52 section-3 edits (expected next: p4 chunk / concat / headless build / 5 renders).
- hero_b REPLACEMENT: VIOLATION (soft) -> FIRM CORRECTIVE sent 21:06. Notes stale 22 min (>15 threshold); p3_a landed 20:53 (final-warning deadline met) BUT without same-turn notes append (protocol violation); zero progression since 20:53 (no p3_b/concat/build). Deadline: 21:15 sweep — notes still stale + no new artifact = interrupt+replace, no warning.
- variant_site_builder: VIOLATION -> FIRM CORRECTIVE sent 21:06. Notes stale 18 min; ZERO attributable build artifacts (site_b_variant_build.py / master_opt_B_variant.blend absent; nothing new in orchestrator/work dirs). Deadline: 21:15 — same criteria = interrupt+replace.
- art_director REPLACEMENT: HEALTHY by letter — notes stale 23 min BUT artifacts landed INSIDE the stale window: _part2.py @20:50:05 + __pycache__ @20:53:27 in blender\orchestrator (headless build executed there). ad_* renders still pending. Escalate at 21:15 if artifacts static since 20:53 AND notes stale 33 min.
- Board: 4/4 running. No kills. Two correctives in flight (hero_b, variant). Next sweep 21:15: hero_b p3 progression, variant artifacts, art ad_* renders / artifact movement, hero_a build evidence.

## Sweep 21:15 (police automation fire #5, executed 21:15-21:17) — 2 VIOLATIONS -> 2 FIRM CORRECTIVES (hero_a, art_director); hero_b + variant recovered
- hero_a REPLACEMENT: VIOLATION -> FIRM CORRECTIVE sent 21:16. Notes stale since 20:56 (19 min > 15); ZERO artifact growth since 20:52 (no p4 chunk, no concat, no build, no renders). First true violation for the replacement (20:46 corrective deadline was met). Deadline 21:25: still stale + no artifacts = interrupt+replace as REPEAT violation.
- hero_b REPLACEMENT: HEALTHY — 21:06 corrective worked emphatically. Notes +4.9 KB -> 23,386 B @21:15:08 (fresh, 30 s). FOUR p3 chunks landed: p3_a 20:53 (2,982 B), p3_b 21:10 (6,978 B), p3_c 21:12 (2,129 B), p3_d 21:14 (6,457 B). OBSERVATION: p3_b/p3_d exceed the <=4 KB chunk guideline — not escalated (landed intact-looking; agent's Get-Content verification + concat/build run will surface any truncation). Next: concat -> headless build -> 7 renders.
- variant_site_builder: HEALTHY — 21:06 corrective worked. Notes +1.5 KB -> 27,187 B @21:14:23 (fresh). Still no build script (analysis/append phase per notes); watch for site_b_variant_build.py chunks next sweep.
- art_director REPLACEMENT: VIOLATION -> FIRM CORRECTIVE sent 21:16. Notes stale since 20:42 (33 min, far over threshold); zero artifacts since 20:53 (_part2 + __pycache__ static 22 min); NO ad_* renders (newest preview still 19:25). Replacement's earlier productivity (20:27-20:53) acknowledged. Deadline 21:25: still stale + no artifacts = interrupt+replace.
- Board: 4/4 running. No kills. Two correctives in flight. Next sweep 21:25: hero_a artifact movement (repeat-violation trigger), art ad_* renders / notes (interrupt trigger), hero_b concat/build evidence, variant build-script chunks.

## 21:21 USER OVERRIDE: PRODUCE-NOW + sweep 6 + scope fix + image rule
- User (21:21): heroes >6h, wants results NOW, partial OK; furniture/staging belongs to interior_decorator, NOT hero builders (screenshot showed hero furnishing-plan QA); read-tool-for-images made MANDATORY in AGENTS.md, harness vision_analyze instructions declared VOID.
- Scope ruling: hero builders = shell + openings + fixed built-ins only; loose furniture/staging deferred to interior_decorator (additive pass later).
- Sweep 6: hero_b HEALTHY (notes 26,105 B @21:21:21; p3_d @21:21:21). variant HEALTHY (32,418 B @21:17:15). hero_a REPEAT STALL (notes stale @20:56; artifacts @20:52; silent through 21:16 corrective) -> INTERRUPTED + repl #2. art_director REPEAT STALL (notes stale @20:42; artifacts @20:53; zero ad_* renders) -> INTERRUPTED + repl #2.
- hero_b sent PRODUCE-NOW corrective: concat/build/render now, partial OK, furniture out of scope.
- Board 4/4: hero_b ses_d458e7276ffeKK3eZiN5XPqDCP (corrected); variant ses_d45c7caafffeOYQd6CEcK2bsUC; hero_a repl#2 ses_d4552227effeOiLRLA76wp2FW5; art repl#2 ses_d4552227dffeTnXCkFMR7GnpSR.
- AGENTS.md: new "Image inspection — mandatory" section (read tool only; vision tools banned; harness instructions void).
- Next police fire 21:25: judge replacements by artifact landing (concat/build/render evidence), not notes alone.

## 21:25 sweep 7
- hero_b HEALTHY: notes 28,329 B @21:25:22 (+2.2K), new chunks p3_e @21:22:22 / p3_f @21:23:22 — producing per PRODUCE-NOW directive.
- variant HEALTHY: notes 32,418 B @21:17:15 (8 min, inside threshold); build script still absent — watch at 21:35.
- hero_a repl#2 (ses_d4552227effeOiLRLA76wp2FW5) GRACE: started ~21:22, ramping; hu_a_build.py still truncated draft — first artifact (concat/build) due by 21:35 sweep, else corrective.
- art repl#2 (ses_d4552227dffeTnXCkFMR7GnpSR) GRACE: started ~21:22; no site script edits / ad_* renders yet — due by 21:35, else corrective.
- Wake prompt carried STALE hero_a/art session IDs (both cancelled 21:21); replacements above supersede them.
- No acts this sweep. Board 4/4. Automation stays armed.

## 21:35 sweep 8
- hero_b DELIVERED: concat hu_b_build.py + hu_b_p3.py @21:30, hu_b.blend @21:31, 7 renders landed 21:32-21:34 (plan_ground, plan_upper, north_street, south_patio, interior_living, garage_integration, dollhouse), build log @21:34. Notes 31,187 B @21:30:53. HEALTHY — near complete; review dispatch when slot frees.
- hero_a repl#2 HEALTHY: notes +1.7K @21:29, hu_a_p4.py landed @21:32. Next: concat -> headless build -> 5 renders. hu_a_build.py still truncated draft — concat pending.
- art repl#2 HEALTHY: notes +2.5K @21:31; BOTH masters rebuilt headless @21:33 (A 242,813 B / B 307,027 B). ad_* renders still pending — next artifact due 21:45.
- variant VIOLATION (first this cycle): notes stale 18 min @21:17, build script absent -> firm corrective sent (append interim analysis NOW, start chunked build script).
- Board 4/4. Next fire 21:45: hero_a concat/build evidence, art ad_* renders, variant chunk writes.

## 21:38 art repl#2 status (mid-sweep)
- Art launched BOTH render runs headless: ad_b_facade_north (spandrel check) + ad_b_aerial on master_opt_B; ad_a_deck (SA-01) + ad_a_aerial on master_opt_A. Logs qa/ad_render_b.log / ad_render_a.log. Render script in 2 verified <=4 KB chunks; refuses non-ad_* writes; masters not saved. Notes §13 updated. Sentinels AD_RENDER_DONE / AD_RENDER_ALL_DONE pending -> verify ad_* PNGs + logs at 21:45 sweep.

## 21:4x USER REJECTION of hero_b renders
- User inspected latest hero_b plan/interior output: "unreadable trash with no measurements and misaligned walls", "no labels", "nothing usable", "first floor opens into a hall with no living room".
- Defects: (1) washed-out/unreadable renders; (2) no labels/dimensions on plans; (3) first-floor program wrong (hall, no living room); (4) wall misalignment.
- Corrective sent to hero_b: program fix (living room first floor, user ruling), labels + 0.1 m dimension strings on plans, exposure/contrast legibility fix, wall-on-grid verification, re-render fixed shots FIRST.
- Watch: art repl#2 ad_* renders may share the wash-out problem (AgX/milky lookdev) — check at 21:45 sweep; lookdev corrective to art if milky.

## 21:52 sweep 9 verdicts + acts (post user rejection of hero_b round 1)
- hero_a repl#2: notes 27,522 B @21:45:35 (+2.3K), hu_a_p4.py landed - HEALTHY, still pre-render; hu_a_build.py still truncated draft (concat pending). Preemptive quality bar sent 21:48 BEFORE first render (living-room program, labels + 0.1m dims on plans, legibility, walls on grid, shell-only scope). Due: concat+compile by 22:00, renders by 22:10.
- hero_b: 7 renders overwritten 21:46-21:49 (RUN2/3 self-QA output, predates corrective). Read-tool check: plan_ground STILL no labels/dims; GF STILL no living room (own R list: GF=foyer/hall/lobbies/stair/bed1/bath1/hall_m/study, living is UF 35.28); interior milky wash-out persists. Corrective NOT yet logged (notes tail t15 = mid RUN3). Reinforcement sent 21:52: GF living-room fix + PNG-plan labels/0.1m dims + legibility test-one-first + grid check + t16 log same turn.
- variant: KILLED 21:48 (repeat stall: notes stale 31+ min, zero build chunks). repl#2 = ses_d45386d32ffexNobc6k8rhK377 (board row updated, produce-now brief).
- art repl#2: all 4 ad_* DONE + self-iterated second pass (a2/b2 @21:44, OPTIX 64spp, AD_RENDER_ALL_DONE x2 sites). Next: overview_refinement_brief.md. Spot-check ad_a_deck (SA-01 stripes) next sweep; if milky like hero_b -> lookdev corrective.
- Board 4/4. Next fire 22:00; wake prompt IDs stale - trust board row + this entry.

## Sweep 9-10 verdicts + USER STOP + orchestrator verification (2026-12-27, appended ~22:30)

### Sweeps 9-10 (22:00-22:06)
- Sweep 9: data collected; no new artifacts. Hero A build still INCOMPLETE (hu_a_build.py truncated invalid draft 16,859 B; concat + py_compile + headless run never done; no hu_a.blend, no renders, no blueprints/opt_A artifacts).
- Sweep 10 (22:00-22:06): variant builder landed ZERO artifacts (site_b_variant_build.py, master_opt_B_variant.blend never existed). Hero B renders rejected 3rd round (program defect: main rooms on UF).
- ~22:05 USER HALT: all builder agents cancelled (hero_a ses_d458e7277ffeePpS9HZUCnTT7G, hero_b ses_d458e7276ffeKK3eZiN5XPqDCP, variant ses_d45c7caafffeOYQd6CEcK2bsUC, art ses_d458e7276ffdzrKYA0qKly2OOP). Board EMPTY. Police automation aut_2ba7792a300170E9l2yz1GOJ5W stays PAUSED - its stale wake prompts must NEVER trigger respawns.
- Art repl#2 COMPLETED: docs/overview_refinement_brief.md (3,806 B, 21:53). All its QA tickets re-verified, none open. Slot released.

### Orchestrator verification (this session) - user ruled hero B inversion is a DEFECT; orchestrator verifies hero A itself from on-disk data
#### Hero A verdict: PROGRAM SOUND, ONE HARD DEFECT (missing suite door), build never completed
- Net check: south band 50.40 (living 6.90x4.20=28.98 + master 3.30x4.20=13.86 + nook 1.80x4.20=7.56) + north band 49.95 = 100.35 -> report 100.4 (lock +/-0.5) OK. Single storey. Terrace 39.0, gross 144.0.
- Flow OK: entry D1 north->foyer; kitchen via D3 from living band (NOT through bed3); bed2 via D6 from hall; master via D5 from living; terrace sliders S1 living x2.00-4.80 (2.80 w) + S2 master x7.64-10.04 (2.40 w); windows W1-W8 on every habitable room except laundry (minor flag).
- HARD DEFECT: master suite SEALED. Locked plan (hu_a_p1_core.py:192) requires "MasterBed -> Nook (door in mb/nook partition, strict)" but the build never cuts it: HUA_PARTITION_MB_NOOK (x10.30-10.40, y0-4.20) is a SOLID box (p1_core:361); D1-D10 never touch it; nook south/east openings are WINDOWS only (W8 x10.84-11.84, W7 y1.00-2.40, sill 0.90; sliders exist only over living+master). Result: nook->WIC (D7) -> mbath (D8) island is unreachable from every room; master bath effectively inaccessible; "master-suite vestibule" unusable.
- FIX (implements the already-locked plan): cut one door in MB_NOOK partition at x10.30-10.40, y~3.00-3.90 (0.90 wide, WHT 2.10, hinge + open into nook); one cut_opening + frame/leaf pass in p2a. Chain master->nook->WIC->mbath then works as locked.
- Minor documented deviations (surface to user): D9 guest bath2 is ensuite of bed2 ONLY (no hall-adjacent door); D10 laundry accessed via master bedroom (service); laundry has no window. Bed3 is narrow (1.90 m wide x 4.30 = 8.17 m2; fine as study/single, tight as double).
- Build status: never completed. Fix + concat + headless build + 5 renders + blueprint artifacts all pending user go-ahead.
#### Hero B rework plan (presented to user; NO respawn without go-ahead)
- Defect confirmed on disk: UF "Living / Dining / Kitchen" rect (0,0,7.20,4.90) gross 35.28 / net 23.02 (voids: stair clip 3.20 + V1 4.00 + V4 5.06 = 12.26) sits on UF; GF holds Bedroom 1/Flex 6.08 instead. Ruling violated.
- Full UF inventory now on file: LDK 23.02 + Dining Nook 3.2 + Edge Strip 0.9 + Landing 5.78 + Master 12.92 (0,6.8,3.4,10.6) + Master Bath 3.78 (3.5,8.5,5.3,10.6) + WIC 3.24 (3.5,6.6,5.3,8.4) + Bedroom 2 9.36 (5.4,5.4,7.2,10.6) = 62.20 net. Terrace 10.08 / patio 21.60 outdoor, not counted.
- Locked constraints: module 7.60x11.00 (interior 7.20x10.60); NET 100.16 -> 100.2 (+/-0.5); garage 33.04 LOCKED; terrace 10.08; patio 21.60; gross 167.20; walls ext 0.2 / partition 0.1; voids are UF slab openings z2.70-2.98; net rule = sum(room rects) - slab-void overlap (GF floor solid, voids deduct UF only).
- Current split: GF non-garage 37.96 + UF 62.20 = 100.16.
- Rework (recommended): (1) Great room (LDK) -> GF full south strip rect (0,0,7.20,4.90) = 35.28 net (solid GF floor, no void deduction). Open-plan: stair absorbed as open-tread feature (STAIR_OPEN x0-1 y1.70-5.00 remains as UF slab penetration, deducts 3.20 from UF room above); lobby/coat niche + mid hall (dining zone) + study nook absorbed into great room. (2) Entry spine unchanged: foyer (6.0,9.1,7.2,10.6) 1.8 + hall (6.0,5.0,7.2,9.1) 4.92; cased opening hall->great room; garage + garage-foyer door unchanged (locked). (3) V1 (4.70,3.30,7.20,4.90) + V4 (4.20,0,6.50,2.20) voids FILLED (UF slab solid above great room); clerestory -> high south-facade window over great room (light preserved). ALTERNATIVE: keep V4 as double-height living feature (costs 5.06 m2 UF floor; net budget then must come from enlarging other rooms). (4) Bedroom 1/Flex 6.08 -> UF south strip, enlarged to real bedroom (~10). (5) Bathroom 1+Laundry 7.36 -> UF south strip as family bath + laundry (~7). Tradeoff: NO GF bath in recommended plan (garage locked, cannot carve from it; GF powder only via great-room re-cut, optional). (6) UF south strip re-tiled as bedroom floor: ~32.08 available (35.28 - 3.20 stair penetration); must tile 23.08 net of rooms (Bed1 ~10 + Bath/Laundry ~7 + circulation/expansion ~6) to land total net 100.16; remaining ~9 = partitions + niches. (7) Terrace door (currently off old UF LDK) relocates to a UF room (Bed1 or Master; builder call). Patio door (S wall x1.2-2.0) now opens off great-room dining zone - keep.
- Net budget: GF 42.00 (35.28 + 4.92 + 1.80) + UF 58.16 (35.08 north strip unchanged + 23.08 south strip) = 100.16 exactly on lock.
- Open rulings needed: (a) fill V4 vs keep double-height; (b) accept no-GF-bath vs optional GF powder re-cut; (c) go-ahead + builder assignment.
- SA-02 marked FIXED in qa/qa_report_site_a.json (evidence: site_a_build.py:35 RANCHO_C centers y13.7->18.0; posts/roofs y>=16.1 clear pool water bbox y5.6-13.4 by 2.7 m; blend rebuilt 21:33 after fix landed 20:27). docs/review_queue.md has NO SA-02 row (noted; nothing to update there). Pool-shot re-render still pending gate-3 re-review.

- 22:35 update: hero A verdict + hero B rework plan REPORTED to user; awaiting rulings (a) V4 fill vs double-height, (b) GF bath yes/no, (c) go-ahead/assignment. Post-write checks: qa_report_site_a.json re-parses OK after SA-02 status edit (status line 111); notes tail verified clean ASCII. Board still EMPTY, no respawns.

- 22:40 USER RULINGS (binding): (a) FILL V4 - UF slab solid above great room. (b) Laundry room STAYS on GF; GF MUST have a bathroom (user: "ensure there is also a downstairs bathroom"). (c) GF powder room: CARVE it (from great room near entry spine). (d) Execution: "fix both yourself" - orchestrator does hero A door fix + build completion AND hero B program rework directly. No builder dispatches. Board stays empty.
=== 2026-12-27 ~22:55 SERVER-RESTART PARK POINT (user-initiated stop) ===

STATUS AT PARK: no builds running, no background tasks, board empty. Nothing mid-flight. Both hero tracks are at defined, resumable points.

HERO A (fix-both-itself mandate, round 10):
- hu_a_build.py is STALE: 16,859 B truncated draft (14:07). Must be deleted and rebuilt by concat p1 -> p2a -> p2b -> p3 -> p4.
- Chunk completeness verified: p1_core OK, p2a OK, p2b OK, p3 OK.
- hu_a_p4.py TRUNCATED: 394 lines, ends inside _rig() definition. MISSING: final render loop (5 shots), [HUA][P4] DONE sentinel, and any post-render save/report tail. Present so far: cleanup, OPTIX setup, denoiser, engine print, world/sky, lights+cams, blend save (pre-cut), schedule JSON, SVG, cut-QA, annos, _rig helper.
- Suite-door fix NOT yet applied: plan locked = one 0.90 m door in HUA_PARTITION_MB_NOOK, ax='y', y 3.00-3.90, x 10.30-10.40, WHT 2.10, leaf opening into nook; single cut_opening + frame/leaf pass in hu_a_p2_openings_a.py. DO NOT re-swap columns (rejected earlier; Nook = master-suite vestibule deviation stays documented).
- Renders pending: hu_a_plan, hu_a_south_elevation, hu_a_north_elevation, hu_a_interior_living, hu_a_dollhouse -> renders\preview\ (7 pre-existing site_* PNGs must not be touched). Plus hu_a_room_schedule.json + hu_a_plan.svg -> blueprints\opt_A\.

HERO B (rework, not started):
- Rulings locked 22:40: FILL V4 void (UF slab solid above great room); laundry STAYS GF; CARVE GF powder room from great room near entry spine; GF = living+dining+kitchen (+garage+foyer+powder+laundry); UF = bedrooms.
- Net budget must land 100.16 +/-0.5 (report 100.2); garage 33.04 excluded; walls ext 0.2 / part 0.1; module 7.60x11.00.
- Targets: hu_b_p1.py design data (R dict, DOORS, WINDOWS, voids, floor/infill strips) -> carry to p2a/p3 -> rebuild hu_b_build.py concat (EXCLUDES p2b; structural pieces live in p2c; note exclusion in final report).
- hu_b_build.py currently 67,063 B complete concat of OLD program (p1+p2a+p2c+p3) - stale after rework.

RESUME ORDER (next session):
1. Finish hu_a_p4.py: append render loop (C4 shots through _rig) + DONE sentinel, chunks <= 4 KB, ASCII-safe.
2. Apply suite-door fix in hu_a_p2_openings_a.py.
3. Delete stale hu_a_build.py; concat p1->p2a->p2b->p3->p4; py_compile; headless run: "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python <file>. Test ONE interior render via read tool before mass render.
4. Hero B: revise rework spec per rulings, edit p1 data, carry to p2a/p3, rebuild concat, headless run, renders (labels + dims 0.1 m, legible).
5. Inspect all renders with read tool ONLY (vision tools banned).

STILL BLOCKED/DEFERRED (unchanged): gate-3 fixers (SA-03/04/05, SB-02/03/05/10/11), SA-02 pool re-render, reviewer dispatches, hero merge, interior decorator, Phases 4-5, variant site builder (never started). Police automation aut_2ba7792a300170E9l2yz1GOJ5W stays PAUSED. Ports 8080/8081 off-limits. realestate is NOT a git repo.

=== 23:4x SWEEP 11: HERO A SEALED ===
* All 5 hero A deliverables verified at root + misplaced trees deleted; fix list + deviations
  in hero_a_build_notes.md round 10 final. Lighting: iter5 knobs final (sun 40/40/40/10/30,
  sky 0.05-0.25); STD 3 crisp-shadow intent unmet - documented deviation.
* BOARD: hero A COMPLETE (no open hero A tickets). Hero B rework = NEXT active task.
* Second context slot: held idle (fix-both-yourself ruling = no dispatches).
