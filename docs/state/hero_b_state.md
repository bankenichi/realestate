# hero_b_builder STATE SNAPSHOT (paused for server restart)

Written: pause instruction received. Nothing was mid-Blender-run; **no Blender process has been executed yet**. All work so far is design-data + untested build-script parts on disk.

## 1. What exists on disk (exact paths)

### EXISTS
- `C:\Users\kenic\Documents\realestate\blender\work\hu_b_p1.py` — PART 1 (complete, untested in Blender): scene reset, metric units, 8 master-merge collections, ~35 flat Principled materials (hex per `specs/art_direction_spec.json`), box/cyl/cut/wall helpers, **final design data** (R room dict, stair ST, DOORS, WINDOWS, voids), structure (slabs w/ boolean void cuts, per-room floor finishes incl. verified strip decomposition, ceilings, roof+eave+parapets, party walls).
- `C:\Users\kenic\Documents\realestate\blender\work\hu_b_p2a.py` — PART 2a (complete, untested): exterior walls with real boolean openings, GF/UF partitions, door frames+leaves, window units (frame+glass+mullions), garage sectional door (4 panels), stair (16 treads + stringer + posts + sloped handrail via box_rot), glass guardrails (stair opening, V1, V4, terrace), terrace slab/posts/guard, patio paving+lawn, front site (ground, planter, drive, walk, street, shrubs, tree).
- `C:\Users\kenic\Documents\realestate\blender\work\hu_b_p2b.py` — PART 2b **v2** (complete, untested): missing UF partitions (WIC_S, BED2_S), garage→foyer threshold, kitchen (run in zone I + fridge/oven column in hall_u + hood + sink + cooktop + 2 pendants; **no island** — doesn't fit, mission allows), media wall/TV, master suite furniture, mbath fixtures, WIC joinery, bed2 furniture, GF bath1+laundry fixtures (double-height south shower), bed1 flex furniture, hall/foyer/study joinery + art, living/dining furniture (void-safe positions), 7 plants, terrace/patio furniture, 1 car in west garage bay (mesh-rotated wheels).
- `C:\Users\kenic\Documents\realestate\blender\work\hu_b_layout_check.py` — pure-python layout/area/headroom checker. **RUN SUCCESSFULLY** (last output below).

### DOES NOT EXIST YET
- `blender\work\hu_b_build.py` (concatenation of p1+p2a+p2b+p3 — never created)
- `blender\work\hu_b.blend` — **never built**
- `blueprints\opt_B\hero_b_room_schedule.json` — not written
- `blueprints\opt_B\hero_b_plan_ground.svg`, `hero_b_plan_upper.svg` — not written
- `renders\preview\hu_b_*.png` (all 7) — none rendered
- PART 3 script (lighting objects, Sun+Nishita sky, 7+ cameras, Cycles GPU settings, self-QA printout, schedule JSON writer, SVG plan writer, save+render) — **not started**

## 2. Verified vs unverified

### VERIFIED (pure-python checker, last run output)
```
NET1=37.9600 NET2=62.0695 NET=100.0295 living=26.989 y_open=1.750 worstHR=2.171@t3
offset: 0.0295   -> NET = 100.03, within 100.00 ±0.05  [PASS]
```

> **§6 ROUNDING RULE (added post-pause):** the checker output above is a pre-rule record
> (0.17647 / 2.171 / 22.8895 / ±0.05). Re-state per §6; the ±0.05 offset-solver PASS criterion
> is RETIRED — clean 0.1 m dims, NET within ±0.5 m².

- Garage 33.04 m² (5.90 × 5.60 clear) — in 30–36, ≥5.50×5.20 [PASS]
- Stair: 17 risers × 0.17647 (≤0.185), 16 treads × 0.25 (≥0.25), width 1.00, run 4.00; headroom worst 2.171 m ≥ 2.05 [PASS]; 2F opening X[0,1.05] Y[1.75,5.00]
- Baths ≥1.80×2.10 (bath1 2.30×3.20, mbath 1.80×2.10) [PASS]; room widths ≥1.80 [PASS]
- master 12.92 (12–14 ✓), mbath 3.78 (3.5–4.5 ✓), bed2 9.36 (9–11 ✓)
- No rect overlaps; adjacency manually checked: entry→foyer→hall_g→hall_m→lobbyB→lobbyA→stair; bed1←lobbyB; bath1←hall; garage→foyer door; 2F: landing→master (door), mbath/wic←master (ensuite), bed2←dining nook. No bedroom pass-through. [PASS]
- Floor strip decomposition for 2F living (6 strips A,B,F,G,H,I) sums to 22.8895 = checker living-main ✓; GF infills A–I listed.

### UNVERIFIED (never executed)
- ALL Blender geometry code (p1/p2a/p2b): booleans, names, materials, placements. Expect first-run errors.
- Render pipeline (GPU/OPTIX), cameras, lighting — not written.
- SVG/schedule writers — not written.

## 3. Known defects / assumptions / risks
1. **Living area 26.99 m²** vs soft guidance ~28–34: unavoidable trade — net 100.00 hard cap + double-height voids. DOCUMENT as deviation. bed1 6.08 m² flex (soft 7–12) likewise documented.
2. **bath1+laundry combined** in one room (2.30×3.20, GF south band) — program asks "full bath + laundry"; space forced combination. Document.
3. **No kitchen island** ("island if fits" — open-plan strips too shallow). Document.
4. p2a leftovers: `HUB_SITE_PLANTER_N` created→deleted→recreated (works but ugly); stair handrail post loop has unused `pz_base` var (harmless); post heights linear-interpolated (approximate, fine visually).
5. p2b leftover: dead loop `for i, py in enumerate((2.0,2.8,3.6)): pass` (harmless).
6. Car wheels: fixed via mesh-level rotation (old object-rotation bug removed in v2).
7. Kitchen run X[1.10,4.65] Y[3.35,3.95] verified clear of stair opening (X[0,1.05] Y[1.75,5.00]) and V1/V4 voids; sofa/armchairs moved void-safe; fridge column X[0.05,0.70] Y[5.05,6.35] in hall_u. NOT yet geometry-tested.
8. Garage→patio side door OMITTED (garage south wall faces interior hall; no legal exterior path) — optional item, document.
9. GF foyer↔hall_g intentionally open (no partition); schedule lists them as separate zones.
10. `M["amber"]` never defined — p2b v2 uses M["teal"] for all art (accent discipline).
11. Depth-11.00 module chosen (interior 10.60) because depth-12 made NET unreachable ≥ ~117; bands fit exactly: 3.20+0.10+1.60+0.10+5.60 = 10.60.

## 4. Key design constants (for resume)
- Origin (0,0,0) = interior SW corner @ GF FFL z=0; +X east, +Y north (STREET), +Z up. 1 unit = 1 m.
- Module exterior 7.60 (X[−0.20,7.40]) × 11.00 (Y[−0.20,10.80]); interior X[0,7.20] Y[0,10.60].
- Levels: GF 0–2.70 clear; slab 2.70–3.00; UF 3.00–5.70; roof 5.70–5.90; parapet N/E/W 6.65, S 6.45. Eave south to Y=−1.60 (≥1.2 ✓), north to 11.40.
- Garage X[0,5.90] Y[5.00,10.60] = 33.04; door north X[0.30,5.50] × 2.30; garage→foyer door X590 Y[9.00,9.90] + seam glass Y[10.00,10.50] z[1.00,2.10].
- Voids: STAIR_OPEN (0,1.75,1.05,5.00); V1 (4.70,3.30,7.20,4.90) double-height over study; V4 (4.20,0,6.50,2.21) double-height over bath1 south + clerestory S X[4.50,6.20] z[3.80,5.30].
- Terrace X[0,7.20] Y[−1.60,−0.20] @ z3.00 (10.08 m²); patio X[0,7.20] Y[−3.20,−0.20] @ z−0.05 (21.60 m²) + lawn X[4.40,6.80] Y[−3.00,−1.80].
- Deliverables: `blender\work\hu_b.blend`; `blueprints\opt_B\hero_b_room_schedule.json`, `hero_b_plan_ground.svg`, `hero_b_plan_upper.svg`; `renders\preview\hu_b_plan_ground.png`, `hu_b_plan_upper.png`, `hu_b_north_street.png`, `hu_b_south_patio.png`, `hu_b_interior_living.png`, `hu_b_garage_integration.png`, `hu_b_dollhouse.png` (≥1280×720, Cycles OPTIX GPU, 32–64 samples, denoise; fallback CPU ≤32 @960px).
- Blender: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe --background --python <script>`; shell timeouts 300000–600000 ms. RTX 5080 present. NEVER use t3u blender MCP (port 9876 = orchestrator GUI).
- Write ONLY inside: `blender\work\` (hu_b*), `blueprints\opt_B\` (hero_b*), `renders\preview\` (hu_b*).

## 5. Concrete next steps (in order)
1. Write PART 3 (`blender\work\hu_b_p3.py`): lighting objects (recessed discs + pendants + sconces + area fills), Sun (elev ~55°, from SE) + Nishita sky world (crisp_daylight preset), Cycles scene settings (OPTIX GPU, samples 48, denoise), cameras: HUB_CAM_PLAN_G / PLAN_U (ortho top), NORTH_STREET 3/4 (~35mm, from NE), SOUTH_PATIO 3/4 (from SW), INTERIOR_LIVING (24mm, z=4.50, from SW corner toward slider/dining), GARAGE_INTEGRATION (28mm, inside garage toward seam glass+foyer door, z=1.55), DOLLHOUSE (top-iso ~50mm; hide ROOF/CEILING/SLAB_MID/UF via name+Z rule); render-visibility helper for plan/dollhouse passes; self-QA (recompute NET from R rects, garage area, object counts, NaN/zero-volume scan, adjacency graph check); schedule JSON writer (rooms[], totals net/gross/garage/terrace/patio, wall thicknesses, door_schedule[], window_schedule[], stair geometry, fixture clearances, origin note, solver_final_dims, net_definition + deviations); SVG plan writer (walls poché, labels+areas, dimensions, north arrow, title block, door swings, metric); save .blend; render 7 PNGs with per-pass hide lists.
2. Concatenate: `Get-Content hu_b_p1.py,hu_b_p2a.py,hu_b_p2b.py,hu_b_p3.py | Set-Content hu_b_build.py` (PowerShell, inside `blender\work\`).
3. Run headless (timeout 600000). Fix errors iteratively (max ~6 iterations). Check QA printout.
4. View each render with read tool; fix issues (floating/intersecting furniture, camera framing, exposure); re-render.
5. Verify schedule JSON + SVGs open/parse; final numbers consistent with checker (NET=100.03).
6. Reply contract: concise JSON-ish summary (files, net/gross/garage/terrace/patio, per-floor rooms, stair geometry, iterations, self-QA, deviations, tool failures). ALL numbers stated per §6 rounding rule.

## 6. ROUNDING RULE (added post-pause — BINDING on every final number)

User directive: construction realism. Every deliverable number must be realizable in
real life — no solver artifacts, no fake precision. Scope: dims, areas, tolerances,
quantities, percentages everywhere (scripts, schedule JSON, SVGs, replies). COSTS are
OUT of scope — currency keeps 2 decimals (e.g., BOQ hard-cost figures); the 0.1 m /
0.1 m² caps are geometry-only, never money.

1. PLAN DIMENSIONS — 0.1 m cap, round half up. Exterior 7.60×11.00 ✓ (trailing zero
   cosmetic), bands 3.20+0.10+1.60+0.10+5.60 ✓, voids/terrace/patio/garage dims all
   at 0.1 m. Anything with more decimals is a design-study artifact — re-derive clean.
2. ±0.05 OFFSET-SOLVER PASS CRITERION RETIRED. Clean 0.1 m dims; NET lands where it
   lands: target 100.0 m², tolerance ±0.5 m². Re-run the checker at 0.1 granularity.
3. AREAS reported at 0.1 m²: NET 100.03→100.0; garage 33.04→33.0 (dims 5.9×5.6 clean
   ✓); terrace 10.08→10.1; patio 21.60→21.6; floor-strip sums (22.8895) recomputed
   from 0.1 m dims, reported at 0.1 m². Rounded rooms need not sum exactly to rounded
   totals; if residual >0.1 m², state it.
4. STAIR — the mm exception (real stair schedules are stated in mm, not 0.1 m):
   riser/tread in clean code-compliant mm, NEVER solver decimals. 17×0.17647 retired.
   Worked example: the floor-to-floor must divide cleanly — 3.06 m = 17 × 180 mm
   (absorb the 60 mm in slab/ceiling build-up), or 16 × 190 mm = 3.04 m, or unequal
   16×176 + 1×177 mm = 3000 (Δ≤10 mm between risers is legal practice). Pick one;
   tread ≥250 mm; run/width stay at 0.1 m (4.00/1.00 ✓). Headroom reported at 0.1 m:
   worst 2.171 → "2.2 m ≥ 2.0 m ✓" (requirement stated as ≥2.0 m, not ≥2.05).
5. PERCENTAGES — 1 decimal max. QUANTITIES — practical units only. TOLERANCES —
   construction-real only (±0.5 m² on NET; no ±0.05 solver tolerance).
6. Any number that won't state at these granularities is a GEOMETRY error — fix the
   design, not the decimal display.
