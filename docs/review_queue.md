# Review Queue — mandatory agent review gate for every build

**Rule (orchestrator, per user directive 2026-12-27):** no build advances to the next phase, and no
artifact ships in the final deliverable index, until it has been **inspected and reviewed at the
strictest visual-quality standards by the appropriate agent** (`visual_inspector` for visuals,
`qa_engineer` for geometry/program/web), **when a subagent slot is available**. If a review cannot
run yet, the build stays in this queue; the orchestrator may apply a documented interim override
only for non-final artifacts.

## Strict review standards (applies to every build)
- **visual_inspector:** framing, blown highlights/crushed blacks, floating or intersecting props,
  cramped parking/vehicle access, Z-fighting, unreadable dimension callouts, UI overlap (web),
  style drift between Option A and Option B, palette/material consistency vs `specs/art_direction_spec.json`.
- **qa_engineer:** exact 100 m² net area (hero units, excluding parking), parking stall/aisle/turning
  geometry, instancing integrity across all 40 units, blueprint-to-mesh dimension parity, overlapping
  meshes / inverted normals / missing materials, glTF compression + budgets + broken paths (web),
  load/FPS sanity.
- Every review writes a report (`qa/qa_report_*.json`, `visual_inspection_log.md` sections) with
  PASS/BLOCK per item and targeted fix tickets back to the builder.

## Queue
| Build | Artifact(s) | Reviewers | Gate phase | Status |
|---|---|---|---|---|
| Site A v02 skeleton | `master_opt_A_apartments.blend`, `renders/preview/site_a_*.png`, `docs/site_a_metrics.json` | visual_inspector + qa_engineer | 3 | **IN REVIEW** — combined slot `site_reviewer`, resumed 27-Dec post-restart (checkpoint `master_opt_A_v02_site.blend`) |
| Site B v02 skeleton | `master_opt_B_condo.blend`, `renders/preview/site_b_*.png`, `docs/site_b_metrics.json` | visual_inspector + qa_engineer | 3 | **IN REVIEW** — combined slot `site_reviewer`; **known deviation: green 30.2% < 35% target — verify figure + severity, options already documented in feasibility brief** |
| Hero Unit A | `blender/work/hu_a.blend` + schedule + SVGs + previews (hero_a_builder) | qa_engineer (net 100 m², clearances) + visual_inspector | 2 | **BUILD RESUMED** — fresh session + `docs/state/hero_a_state.md` brief, 27-Dec; review deferred until after the `interior_decorator` pass (one review covers the furnished hero) |
| Hero Unit B | `blender/work/hu_b.blend` + schedules + SVGs + previews (hero_b_builder) | qa_engineer + visual_inspector | 2 | **BUILD RESUMED** — fresh session + `docs/state/hero_b_state.md` brief, 27-Dec; review deferred until after the `interior_decorator` pass |
| Interior decorator pass (all 3 variants) | staged hero .blend(s) (FURN_* collections) + re-rendered interior/dollhouse shots + staging notes (interior_decorator) | qa_engineer (NET areas unchanged, no intersecting/floating props) + visual_inspector | 2 | QUEUED — primary trigger: BOTH hero builds complete (stages A + B); Variant B staging = follow-up after variant_b completes (user directive 27-Dec) |
| Variant B hero — FULL variant: structure + interior + landscape | `blender/work/hu_b_variant.blend` + variant renders + design notes (variant_b_builder) | qa_engineer + visual_inspector | 2 | QUEUED — dispatch when hero_b completes, takes its slot (user directive 27-Dec). Interiors structure-only (no furniture); decorator stages later |
| Site B Variant master — Variant B treatment across the rows (SITE scale) | `blender/master_opt_B_variant.blend`, `blender/orchestrator/site_b_variant_build.py`, `docs/site_b_variant_metrics.json` + `_notes.md`, `renders/preview/site_b_variant_*.png` (variant_site_builder) | qa_engineer + visual_inspector | 3 | **BUILDING** — user directive 27-Dec ("Variant B embedded in Site B"); took a freed slot; site-scale analogue of the queued unit-scale `hu_b_variant`; design study only, no cost re-run; side/backyard dims = agent proposal [ASSUMPTION - VERIFY LOCALLY] |
| Web viewer (placeholder mode) | `web_viewer/` + README.md + docs_screenshots/ | qa_engineer (web QA) + visual_inspector (browser shots) | 5 | BUILD DONE 27-Dec (self-test 44/44, label-clamp + FP-spawn fixes, README, server killed) — **IN REVIEW**: combined slot `web_reviewer` dispatched 27-Dec |
| GLB exports opt_A/opt_B | `web_viewer/public/models/*.glb` | qa_engineer (Draco/budgets/paths) | 5 | QUEUED (post Phase 5 export) |
| Final renders (paired shots) | `renders/` | visual_inspector | 4 | QUEUED |
| Cost-comparison deck (pptx + landscape pdf) | `deliverables/cost_comparison_A_vs_B.pptx` / `_landscape.pdf` / `.deckcraft` | orchestrator self-review v4 DONE (fixed: title overlap, chart placeholder, palette note); formal visual_inspector pass QUEUED | — | SELF-REVIEWED |
| Amenity/facade detail library | future asset .blends | visual_inspector | 3 | QUEUED |

## Slot policy
Max 4 concurrent subagents. When any slot frees (hero_a_builder, hero_b_builder, asset_sourcer,
web_viewer_builder, site_reviewer, or the 27-Dec additions), it is immediately offered to the next
queue entry — reviewers before new builders, unless a user directive assigns the slot explicitly
(see `variant_b_builder` trigger below). Reviews run headless/file-scoped; reviewers never touch
the live GUI session.

### Board — 27-Dec restart (user-confirmed: 5 slots = 1 orchestrator + 4 subagents, 100k tok cap each)
1. `hero_a_builder` — resume Hero Unit A build (fresh session, state-file brief)
2. `hero_b_builder` — resume Hero Unit B build (fresh session, state-file brief)
3. `web_viewer_builder` — finish web viewer (cosmetic pass, README, self-test re-run)
4. `site_reviewer` — combined qa_engineer + visual_inspector gate-3 review of Site A + Site B v02

`asset_sourcer`: COMPLETE (slot freed, state fully on disk). Deferred next-in-queue as slots rotate:
deck formal visual pass · Hero A/B reviews (post-decorator pass) · web viewer review (post-finish, gate 5).

### Pipeline additions — user directive 27-Dec (post-restart)
- `interior_decorator` — dedicated staging agent for ALL THREE unit variants (Hero A, Hero B,
  Variant B). User directive 27-Dec: hero/variant builders deliver STRUCTURE ONLY (no furniture,
  no staging props — empty interiors in renders are expected and pre-approved); the decorator
  furnishes everything. Primary trigger: BOTH hero builds complete (stages A + B). Variant
  staging = follow-up task after variant_b completes (same agent via follow-up, or fresh dispatch
  if the slot has rotated). Scope: furnish per `specs/art_direction_spec.json`
  (modern tropical-minimalist). Furniture is built procedurally — manifest gap: no modern CC0
  furniture exists (Poly Haven catalog is vintage/scan-styled); CC0 plants used as accents
  (Poly Haven photoreal for Cycles renders, Quaternius low-poly reserved for the web viewer).
  HARD RULE: additive only — architect geometry and NET 100 m² areas must not change; QA re-checks.
- `variant_b_builder` — Variant B = a FULL variant of Hero B (user directive 27-Dec): complete
  structure + interior geometry at Hero B's fidelity (walls, openings, stair, garage, floors,
  roof) PLUS the landscape delta — a stripe of green (planted side-yard strip) on one long side
  and a small private backyard at the rear (opposite the street-side garage). Interiors stay
  structure-only; the decorator furnishes later. Side choice (E/W) and backyard dimensions =
  agent proposal with solar/streetscape rationale, documented [ASSUMPTION - VERIFY LOCALLY].
  Design study only — no cost/BOQ re-run unless asked. Trigger: hero_b completes; takes that
  freed slot. Builds from the hu_b script pattern once the final verified design data lands.
