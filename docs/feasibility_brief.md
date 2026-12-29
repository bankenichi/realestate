# Feasibility Brief — 40-Unit Costa Rica Development (Phase 1 Gate Artifact)

**Status:** LOCKED by orchestrator (2026-12-27), incorporating `cost_estimator_cr` handoff
(`specs/cost_estimate_cr_comparison.md`, `specs/boq_opt_A.csv`, `specs/boq_opt_B.csv`) and
`art_director` handoff (`specs/art_direction_spec.json`, `specs/comparison_shot_list.md`).
All site-specific figures are design assumptions until a real topographic/geotechnical survey:
**[ASSUMPTION - VERIFY LOCALLY]** markers apply per `code.md` resilience rules.

## 0. Shared program (both options)
- 40 homes × 100 m² **net** living area = 4,000 m² net residential.
- Amenity program: pool with open-air **ranchos/gazebos**, **dog park**, **gym**, **coworking**, green areas.
- Style: modern tropical-minimalist per `art_direction_spec.json` (palette, PBR materials, lighting presets, UI theme).
- Metric everywhere; deterministic collections `00_…07_` in both master files.

## 0b. Entire-project hero model — SCOPE (orchestrator decision, user-confirmed)
- Both option sites are built as **hero-grade EXTERIORS**: articulated facades (windows/balconies per
  unit module, instanced), detailed amenity exteriors, landscaping, roads/parking — **no per-unit
  interiors** for the other 38 homes.
- Fully explorable in the web viewer: orbit + first-person walkthrough at street level, camera presets
  (Aerial Masterplan, Pool & Ranchos, Dog Park, Gym, Coworking, Parking Flow).
- The two **Hero Units are embedded at their real locations** (`HERO_A` / `HERO_B` nodes) and remain
  interior-explorable + dollhouse-cutaway via the *Hero Unit Interior* preset and layer toggles.

## 1. Option A — Apartment Complex (`opt_A_apartments`)
- **Site (assumed):** 150 m (E–W) × 80 m (N–S) = 12,000 m² ≈ **1.20 ha** (matches cost dossier basis).
  Flat terrain assumed; entry from an assumed northern road. **[ASSUMPTION - VERIFY LOCALLY]**
- **Massing:** 2 slab blocks, each **5 storeys × 4 units = 40 units total**.
  Unit module placeholder **14.6 × 8.9 m** exterior footprint (pending `hero_a_builder` handoff —
  site massing is parametric and will be re-instanced to final hero dims).
  Block footprint ≈ 58.4 × 8.9 m; gross residential ≈ 5,197 m² → **77% net-to-gross efficiency**
  (cost dossier base 80%, range 76–82%). Floor-to-floor 3.0 m, parapet +0.9 m → height ≈ 15.9 m.
  Cores (stair+lift) at block centers; lift tower reads above parapet.
- **Parking — LOCKED base case: 2-level structured deck** (cost dossier base; surface/podium/
  underground variants costed there for sensitivity).
  - **88 stalls = 80 residential + 6 visitor + 2 ADA** (visitor/ADA on level 1 near lift core).
  - Deck ≈ 56 × 24 m footprint; stall 2.5 × 5.0 m; double-loaded aisle 6.0 m; level height 3.0 m;
    straight ramp run ≈ 18 m (1:6) on deck east side; lift+stair core.
  - Deck roof = extensive green roof (counts toward green-area target, noted separately).
  - Covered walkway (3 m) from core to Block 1 entry.
- **Land use targets:** building+parking footprint ≈ 2,820 m² → **coverage ≈ 23.5% (target ≤35%)**;
  **green/planted ≥35%** (landscape bands, central spine, pool garden, street trees, green roof extra).
- **Setbacks (assumed, typical municipal):** front (N) 8 m; sides 5 m; rear 5 m. **[ASSUMPTION - VERIFY LOCALLY]**
- **Roads/circulation:** entry drive 6.0 m from north; perimeter/loop lanes 6.0 m wide;
  internal turning radius ≥ 6.0 m; sidewalks 1.5 m; parking-court aisles 6.0 m double-loaded.
- **Amenity placement (locked zones):** pool 25 × 8 m + deck ~180 m² + **3 ranchos (3×3 m)** in the
  south-east garden; dog park fenced 10 × 12 m west band between blocks; gym pavilion ~70 m²
  (10×7 m) east band; coworking pavilion ~80 m² (10×8 m) east band north of gym; central green spine
  between the two blocks. Exterior detail only for gym/coworking (per §0b).

## 2. Option B — Condo Townhouses (`opt_B_condo`)
- **Site (assumed):** 160 m (E–W) × 70 m (N–S) = 11,200 m² ≈ **1.12 ha** (cost dossier basis 1.1 ha).
  Flat; entry from assumed northern road. **[ASSUMPTION - VERIFY LOCALLY]**
- **Massing:** 40 semi-detached homes = **2 twin row-bands × 2 rows × 10 units**.
  Row module placeholder **≤7.60 m wide × 12.5 m deep** (pending `hero_b_builder` handoff — parametric).
  Party walls both sides (mirrored row pairs across shared spine gardens). 2 storeys,
  floor-to-floor ≈ 3.0–3.2 m, flat roof + parapet, height ≈ 6.5–7.2 m.
- **Parking — LOCKED:** **2 dedicated spaces built into every unit** (covered garage 30–36 m²/unit,
  side-by-side preferred) ≈ 1,200–1,440 m² total garage footprint; garage doors face 6.0 m
  private access lanes; **visitor 4 + ADA 2 surface stalls (2.5 × 5.0 m)** near the amenity core.
- **Row-band geometry (locked):** per band = 6.0 m lane + 12.5 m row + 8–10 m shared spine garden
  + 12.5 m mirrored row + 6.0 m lane ≈ 45 m depth; two bands side-by-side E–W with ≥8 m green
  connector; rear perimeter lane/footpath 6.0 m; front street 6.0 m.
- **Land use targets:** homes footprint ≈ 3,700 m² → **coverage ≈ 33% (target ≤35%)**;
  **green/planted ≥35%** via spine gardens (2×~740 m²), connectors, perimeter planting, front/rear
  strips, amenity gardens. Build script must REPORT actual coverage/green % for QA.
  **v03 actuals (module-locked build, supersedes v02 34.4/30.2): coverage 37.7% > 35%
  [FLAGGED DEVIATION]; green 27.4% — BELOW 35% target [FLAGGED DEVIATION]:** at 1.12 ha
  with 37.7% coverage + 6 m lanes the green target is not reachable; options: +0.1 ha site, narrower lanes
  (5.0–5.5 m shared-drive standard), or municipal green-ratio variance **[ASSUMPTION - VERIFY LOCALLY]**.
- **Setbacks (assumed):** front 5 m; end-unit sides 3 m; rear 3 m. **[ASSUMPTION - VERIFY LOCALLY]**
- **Roads/circulation:** perimeter loop + band lanes 6.0 m wide; turning radius ≥ 6.0 m;
  driveways apron 0.6 m; sidewalks 1.5 m; pedestrian spine-garden paths 1.5 m.
- **Amenity placement (locked zone):** south-west quiet corner + central spine: pool 20 × 8 m +
  deck + 2–3 ranchos; dog park 10 × 12 m fenced; gym ~60–70 m² pavilion; coworking ~70–80 m²
  pavilion. Exterior detail only (per §0b).

## 3. Cross-cutting locks
- **Water/pool:** pool water surface per art spec (`#45B3A8` turquoise family); ranchos = open-air
  timber pavilions, 3×3 m, flat/skillion roofs.
- **Landscaping:** native tropical palette per art spec greens; street trees on 8–10 m centers;
  CC0 plant assets from `assets/manifest.json` when available, else procedural placeholders.
- **Lighting/cameras:** Crisp Daylight + Golden Hour presets per art spec (Blender sun rigs and
  WebGL translation values); camera language per `comparison_shot_list.md` (paired A/B shots).
- **Instancing rule:** 40-unit massing + repeated fixtures use linked mesh data / collection
  instances in every file (Blender responsiveness + WebGL draw-call budget).
- **Phase 5 budgets (web):** target ≤ ~60 MB per option GLB (Draco/Meshopt + 2K textures),
  ≤ ~300 draw calls/option, ≥30 FPS mid-range GPU; foliage decimated on export if needed.
- **Checkpoints:** `blender/checkpoints/master_opt_{A,B}_v01_hero|v02_site|v03_lookdev|v04_final.blend`
  saved after each phase per option; exact tool failures logged, never silently skipped.
- **Costs:** figures live in `specs/` (cost dossier + BOQs); this brief does not re-quote costs.
  FX planning rate ₡445/USD per dossier (Dec-2026, [ASSUMPTION - VERIFY LOCALLY]).

## 4. Ownership map (orchestration)
| Work package | Owner | Status |
|---|---|---|
| Hero Unit A model + blueprints | `hero_a_builder` subagent | RUNNING |
| Hero Unit B model + blueprints | `hero_b_builder` subagent | RUNNING |
| CC0 asset library + manifest | `asset_sourcer` subagent | RUNNING |
| `web_viewer/` app (placeholder-mode complete) | `web_viewer_builder` subagent | RUNNING |
| Site A + Site B hero-grade exteriors, massing instancing | orchestrator (this session) | NEXT |
| Amenity/facade detail asset library | queued subagent (slot pending) | QUEUED |
| QA gates (geometry, web) | `qa_engineer` subagent | QUEUED (Phase 2/3/5 gates) |
| Visual inspection (renders + browser) | `visual_inspector` subagent | QUEUED (Phase 3/5 gates) |

## 5. Program & module amendments (2026-12-28, orchestrator)
- **Hero A module LOCKED: 12.60 × 9.00 m** exterior footprint (verified from `hero_a_blueprint`),
  replacing the §1 placeholder 14.6 × 8.9. Site A re-instanced with it: 936 objects, coverage 22.1% ✓
  (≤35%), green 48% ✓ (≥35%). Block footprints 4 × 12.60 m bays per slab.
- **Hero B module LOCKED: 7.85 m frontage × 14.40 m depth**, FH 3.00, roof 6.00 + parapet 6.65.
  **PROGRAM FLAG — Option B delivers 36 units, not 40:** 9 bays/row × 4 rows fits the 160 m plot
  (2 × 9 × 7.85 = 141.3 m + 6 m connector + margins); 40 units need 2 × 10 × 7.85 =
  157 m + 6 m connector = 163 m > 160 m. Options: (a) accept 36 units (current build), (b) widen plot
  to ≥163 m, (c) shrink connector to 3 m (still 160.0 m — no margin), (d) revert frontage to ≤7.60 m
  (would invalidate hero B blueprint). Build metrics: footprint 4219.4 m², **coverage 37.7% > 35%
  [FLAGGED DEVIATION]**, **green 27.4% < 35% [FLAGGED DEVIATION, pre-existing]**.
- Web viewer phase 5: `opt_A.glb` / `opt_B.glb` (case-sensitive) with 7 PRESET anchors + FPSpawn each;
  FP bounds/spawn refit to model bbox; on-screen touch stick/look added; `qa/scripts/wv_walktest.mjs` 8/8.
