# hero_a_builder — STATE SNAPSHOT (paused for server restart)

Timestamp: 2026-12-27 (session paused by orchestrator mid-design/build).
Mission: Hero Unit A — fully 3D-modeled 100.00 m² net apartment (Option A, Costa Rica,
modern tropical-minimalist). Deliverables: hu_a.blend, hero_a_room_schedule.json,
hero_a_plan.svg, 5 preview PNGs.

## 1. WHAT EXISTS ON DISK RIGHT NOW (exact paths)

### blender\work\
- `C:\Users\kenic\Documents\realestate\blender\work\hu_a_build.py`
  — FIRST DRAFT, INCOMPLETE/INVALID. Truncated mid-function (`cut_wall`) by the write
  tool's output token limit. Never ran. MUST be deleted or fully replaced. Do not run.
- `C:\Users\kenic\Documents\realestate\blender\work\hu_a_p1_core.py`
  — Part 1 of a planned 4-part split build (~370 lines, written + edited once).
  Contains: scene setup (METRIC, scale_length 1.0), the 8 exact-named collections,
  21 spec materials (exact names/hex/roughness/metallic from art_direction_spec.json)
  + 11 extra helper materials, mesh helpers (box/cyl/ico via bmesh), exact-area solver
  (bisection + width-trim retry loop), room-rect layout, and structure geometry
  (floor slab, per-room floor finishes top z=0, terrace floor/fascia, ceiling z=2.70,
  roof slab + 1.50 m south eave + teak soffits + parapet, 4 ext walls 0.20, partitions
  0.10, site ground plane).
  **STATUS: NEVER RUN in Blender. UNVERIFIED. Its layout section is STALE** (see §3).
- `C:\Users\kenic\Documents\realestate\blender\work\hu_a_check.py`
  — scratch pure-Python (no Blender) validator for room rects/areas/coords.
  Latest version encodes the FINAL CANDIDATE TOPOLOGY (see §2) and last run output:
  W=12.16, A(living width)=6.86, NET=100.01, all room coords/areas printed (verified
  numerically in plain python, NOT in Blender).

### blueprints\opt_A\
- EMPTY. No hero_a_room_schedule.json, no hero_a_plan.svg yet.

### renders\preview\
- EMPTY. No hu_a_*.png yet.

### NOT touched (correctly): master_*.blend, other agents' files.

## 2. LAST SUCCESSFUL OUTPUT (the only verified result so far)

> **§7 ROUNDING RULE (added post-pause):** everything recorded below predates it. Re-derive at
> 0.1 m granularity (worked example in §7) before locking dims into p1. NET tolerance is ±0.5 m²,
> not ±0.05 — the "trim to exactly 100.00" solver behavior is retired.

`python hu_a_check.py` (plain python, no Blender) — final candidate geometry:
- Constants: T=0.10 partitions, TW=0.20 ext walls, DS=4.20 (south band depth),
  DN=4.30 (north band depth), D=8.60 interior depth, CH=2.70 clear ceiling.
- NORTH BAND (y 4.30→8.60), west→east widths:
  Kitchen 2.10 | Bed3/Study 1.86 | Hall/Foyer 1.80 | Bedroom2 2.30 |
  Bath2/Laundry column 1.80 | MasterBath/WIC column 1.80  → W = 12.16 exactly.
- SOUTH BAND (y 0→4.20): Living/Dining A=6.86 | MasterBed 3.30 | SuiteNook 1.80
  (A = W − MS − NOOK − 2T = 6.86).
- Key x-coords (verified): kitchen 0–2.10; bed3 2.20–4.06; hall 4.16–5.96;
  bed2 6.06–8.36; bath/laun col 8.46–10.26; mbath/WIC col 10.36–12.16;
  master bed x 6.96–10.26; nook x 10.36–12.16.
- Column sub-depths: laundry 1.45 (y 4.30–5.75), bath2 2.75 (y 5.85–8.60);
  WIC 1.75 (y 4.30–6.05), master bath 2.45 (y 6.15–8.60).
- AREAS: Living 28.812, MasterBed 13.860, Nook 7.560, Kitchen 9.030, Bed3 7.998,
  Hall 7.740, Bed2 9.890, Bath2 4.950, Laundry 2.610, MBath 4.410, WIC 3.150.
  **NET = 100.01** (within ±0.05 tolerance; could trim ~0.01 via NOOK/WB2 for exactness).
- TERRACE (planned, in p1 code): south, clear depth 3.20, width W+2TW−0.40, railing 1.10.
- GROSS (planned formula): W*D + terrace area.

## 3. KNOWN DEFECTS / UNRESOLVED ISSUES (critical)

1. **hu_a_p1_core.py layout is STALE.** It still contains the earlier "variant D"
   topology (NK=2.30, N3=2.10, WB2=2.70 in SOUTH band, Flex nook as north-band
   residual, solver a≈5.959). The FINAL topology (§2, from hu_a_check.py run 3)
   has NOT been written back into p1. The structure code in p1 (partitions etc.)
   references the stale XS dict keys — must be re-derived when layout is updated.
2. **Door/access plan for the final geometry is UNRESOLVED.** Exhaustive analysis
   (documented in session) concluded: for a rectangular 2-band plan, "EVERY bedroom
   and BOTH baths with direct hall/living/foyer doors" is INFEASIBLE together with
   the program sizes + min widths. Final topology door plan (proposed, not yet
   locked/verified):
   - Entry door: north wall within hall x-range (4.16–5.96), 1.00 wide. OK.
   - Hall→Living: band-partition opening x∈[4.30,5.50] (hall x1=5.96 ≤ A=6.86 ✓). OK.
   - Kitchen→dining: cased opening in band partition (kitchen 0–2.10 ⊂ living ✓). OK.
   - Bed3→Living: band-partition door x∈[2.45,3.35] (bed3 ⊂ living ✓). OK strict.
   - MasterBed→Living: door in west wall (living/master partition x 6.86–6.96),
     y∈[3.00,3.90]. OK strict.
   - Bed2→Hall: door in bed2 WEST wall (x 5.96–6.06 partition, bed2 y-range). OK strict.
   - **UNRESOLVED:** Bath2/Laundry column (x 8.46–10.26) sits above the MASTER
     BEDROOM (x 6.96–10.26): bath2 west door → bed2 (via-bedroom deviation) OR
     south door → master bedroom (guest bath via master bedroom — worse).
   - **UNRESOLVED:** MasterBath/WIC column (x 10.36–12.16) sits above the SUITE
     NOOK, not above master bedroom: master bath / WIC south doors would open into
     the nook. Likely fix: swap the two 1.80 columns (bath2/laundry ↔ mbath/WIC) so
     mbath/WIC lands above master bedroom (suite bath, documented deviation) and
     re-check bed2 door (would then be west→hall still OK if bed2 stays slot 4).
     Column swap keeps W/areas identical; only door assignments change.
   - Suite Nook (1.80×4.20=7.56, SE corner, terrace-facing): OFF-PROGRAM bonus room
     ("master suite sitting/study"), door west → master bedroom. Document as bonus.
3. **Range deviations to document in schedule:** Living 28.81 (~2.9% over "~24-28");
   Hall 7.74 (over "~4-6" — driven by min-room-width 1.80 rule; circulation 7.74% ≤ 8% OK);
   Bed2 9.89 (~1.1% under "~10-12"); Kitchen 9.03 ✓; Bed3 8.00 ✓; Nook off-program.
4. **Write-tool output token limit:** single large file writes FAIL/truncate. Working
   approach = split into part files (p1..p4) then concatenate via PowerShell
   `Get-Content p1,p2,p3,p4 | Set-Content hu_a_build_full.py` before running Blender.
   p1 written OK (~370 lines). Parts 2–4 NOT written yet.
5. hu_a_p1_core.py has NOT been syntax-checked or run. Untested.

## 4. ENVIRONMENT FACTS (verified)

- Blender 5.3.0 confirmed: `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --version` → 5.3.0.
- Headless CLI ONLY (`--background --python <script>`), generous timeouts (300000–600000 ms).
- NEVER call t3u-5ac113a7-blender MCP tools (orchestrator's live GUI owns port 9876).
- Render plan: Cycles OPTIX GPU (enable devices in script, samples 32–64, denoise True);
  fallback CPU ≤32 samples @960px. Previews ≥1280×720.
- Specs READ: specs/art_direction_spec.json (material names/hex/roughness/metallic —
  encoded in p1 MAT_DEF; staging rules; blueprint typography) and
  specs/comparison_shot_list.md (interior shot 24mm @1.50m; dollhouse 50mm ~26m height
  ~37° down; crisp_daylight sun elev 58°/az 40°/energy 4.0 color #FFF3E0 + Nishita sky).
- docs/feasibility_brief.md read: unit module placeholder 13.6×8.3 m exterior is
  PARAMETRIC — my final dims (≈12.56×9.00 exterior incl. walls; terrace adds south)
  will be reported for re-instancing.
- Write roots: blender/work (hu_a*), blueprints/opt_A (hero_a*), renders/preview (hu_a*).

## 5. CONCRETE NEXT STEPS (in order)

1. Update hu_a_p1_core.py layout/solver + partition block to FINAL topology (§2),
   bands RE-DERIVED at 0.1 m granularity per §7 — pre-rule values N3=1.86, A=6.86,
   W=12.16 must become clean 0.1 m (recompute the chain, don't just round labels);
   NK=2.10, HALL=1.80, WB2=2.30, COL=1.80×2, MS=3.30, NOOK=1.80 already clean.
   NO solver trim: NET target 100.0 ±0.5 per §7. Export XS coords incl.
   bed2/bathcol/mbcol keys. Resolve column-swap question (§3.2) and LOCK the door
   schedule (door_schedule entries with wall + location for every door/opening).
2. Write part 2 (openings): opening defs, cutter boxes, boolean DIFFERENCE on walls
   (apply), frames+leaves (interior 0.90×2.10, entry 1.00), window frames+glass
   (sill 0.90/h 1.50; baths high sill 1.50), sliders (living 2.80, master 2.40,
   h≥2.30), cased opening (no leaf), north+south operable windows per room where
   geometry allows.
3. Write part 3 (fit-out): kitchen (base+wall cabinets, quartz counter, sink+faucet,
   cooktop+hood, fridge massing; galley 2.10×4.30 — no island), closets w/ door seams
   (master, bed2, bed3, nook shelves), TV wall panel, headboards, vanities, WC/showers
   +glass screens+trays, basins, stacked/side-by-side washer-dryer, terrace railing
   1.10 + lounge set (2 chairs+table) + 1–2 planters. Note fixture clearances ≥0.60.
4. Write part 4: furniture staging (queen beds base+mattress+pillows+duvet, sofa+coffee
   table+rug, dining table+4–6 chairs, desk+chair in bed3/nook, 2–4 plants, minimal art,
   nothing floating/intersecting), light objects (area/point per room + fixture geometry)
   + Sun + Nishita sky world, cameras (interior living corner 24mm@1.50m, dollhouse
   top-iso 50mm, top ortho plan, south elevation, north elevation; dollhouse-hideables
   named with ROOF/CEILING), self-QA printout (recompute net from rects, object counts,
   <0 volume/NaN mesh warnings, adjacency door-path check), save hu_a.blend, write
   hero_a_room_schedule.json (rooms[], totals{net,gross,terrace}, wall thicknesses,
   door_schedule[], window_schedule[], fixture_clearances notes, solver_final_dims).
5. Concatenate parts → `blender.exe --background --python hu_a_build_full.py`
   (timeout 600000). Fix errors, re-run (iteration loop).
6. Write SVG generator (pure python string; walls double-line, room labels+areas,
   dimension lines, north arrow, title block, metric 2-dec) → hero_a_plan.svg.
   Also render hu_a_plan.png (top ortho) and VIEW with read tool; check rooms/doors/
   geometry; fix; repeat (max ~6 iterations).
7. Render script: Cycles OPTIX GPU, 5 PNGs ≥1280×720 → renders/preview/hu_a_{plan,
   south_elevation,north_elevation,interior_living,dollhouse}.png; view each with read.
8. Final reply: JSON-ish summary (files, net/gross/terrace, room list+areas,
   iterations, self-QA results, deviations/assumptions; log all tool failures).

## 6. REPLY CONTRACT (unchanged)
Concise JSON-ish summary: files written, final net/gross/terrace m², room list with
areas, iterations taken, self-QA results, known deviations/assumptions. Tool failures
logged explicitly, never skipped silently. ALL numbers stated per §7 rounding rule.

## 7. ROUNDING RULE (added post-pause — BINDING on every final number)

User directive: construction realism. Every deliverable number must be realizable in
real life — no solver artifacts, no fake precision. Scope: dims, areas, tolerances,
quantities, percentages everywhere (scripts, schedule JSON, SVGs, replies). COSTS are
OUT of scope — currency keeps 2 decimals (e.g., BOQ hard-cost figures); the 0.1 m /
0.1 m² caps are geometry-only, never money.

1. PLAN DIMENSIONS — 0.1 m cap, round half up. Widths/depths/lengths/opening/terrace
   dims at most one decimal (12.56→12.6; 1.86→1.9; 6.86→6.9; 12.16→12.2). Trailing
   zeros are cosmetic (7.60 = 7.6 ✓) but extra decimals are not. §2–§5 predate the
   rule: re-derive the layout at 0.1 m granularity BEFORE locking dims into p1.
2. EXACT-AREA SOLVER RETIRED. No bisection / NOOK-trim to hit 100.00 exactly.
   Pick clean 0.1 m bands; NET lands where it lands.
3. NET AREA — target 100.0 m², tolerance ±0.5 m² (NOT ±0.05). Report all areas
   (rooms, net, gross, terrace) at 0.1 m²: 28.812→28.8, 7.998→8.0, 9.030→9.0.
   Rounded rooms need not sum exactly to rounded NET; if residual >0.1 m², say so.
4. PERCENTAGES — 1 decimal max. QUANTITIES — practical units (whole m²/m³, counts).
   TOLERANCES — construction-real only (±0.5 m² on NET; no ±0.05 solver tolerance).
5. Any number that won't state at these granularities is a GEOMETRY error — fix the
   design, not the decimal display.

Worked example (illustrative): a solver band of 1.86 m becomes 1.9 m; module width
re-computed from the clean bands (e.g. ≈12.2 m); NET recomputed from the clean rects
(e.g. 100.2 m²) → within 100.0 ±0.5 ✓ → report "NET ≈100.2 m²", rooms at 0.1 m²;
door/window/slider dims already at 0.1 m (0.90×2.10, sill 0.90, slider 2.80) stay.