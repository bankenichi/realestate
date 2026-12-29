# Real Estate — 40-Unit Costa Rica Showcase — Project Map

Marketing/feasibility showcase comparing two site options for a 40-unit Costa Rica
development (40 homes × 100 m² **net** each, shared amenity core):

- **Option A** — apartment complex (5-storey slabs + structured parking deck)
- **Option B** — condo townhomes (twin row-bands + attached garages)

This README is the **map**: what everything is and where to find it. Living status lives in
`docs/STATE_SNAPSHOT.md`, `docs/review_queue.md` and the per-agent briefs in `docs/state/`.
Everything here is a design study until a real topographic/geotechnical survey; unverified
Costa Rica figures carry **[ASSUMPTION - VERIFY LOCALLY]** and nothing is a tender quote.

## Pipeline (phases → where the output lands)

| Phase | What | Output location | Gate |
|---|---|---|---|
| 1 | Governance + cost gate (locked targets, art direction, shot list, CR cost model + BOQs) | `specs/`, `docs/feasibility_brief.md` | passed |
| 2 | Hero units (Hero A, Hero B, then Variant B) — fully modeled 100 m² homes | `blender/work/`, `blueprints/opt_*/`, `renders/preview/hu_*` | qa_engineer + visual_inspector after decorator pass |
| 3 | Site masters (whole-project exteriors, amenity core, parking, landscape) | `blender/master_opt_*.blend`, `docs/site_*_metrics.json`, `renders/preview/site_*` | gate-3 review (`qa/qa_report_site_*.json`) |
| 4 | Lookdev (CC0 textures/HDRIs) + final paired-shot renders | `assets/`, `renders/opt_A/`, `renders/opt_B/` | visual_inspector |
| 5 | WebGL showcase + GLB exports (drop-in, no code changes) | `web_viewer/`, `web_viewer/public/models/` | qa_engineer (web) + visual_inspector |

Review gate for every build: `docs/review_queue.md` (strict visual + geometry standards,
max 4 concurrent subagents, reviewers before builders unless the user assigns a slot).
Reports: `qa/qa_report_*.json` + sections in `qa/visual_inspection_log.md`.

## Directory map

### `specs/` — Phase 1 gate artifacts (LOCKED)
- `art_direction_spec.json` — art-direction ground truth: palette hexes, PBR materials,
  lighting presets (crisp_daylight / golden_hour), UI theme, webgl translation rules.
- `comparison_shot_list.md` — 18 shots / 9 A-vs-B pairs; pairing rules (camera logic must
  match relative to each option's locked amenity zone — SA-09 resolution).
- `cost_estimate_cr_comparison.md` — full CR cost model: hard/soft/contingency, Low/Base/High.
  Anchors: ₡3,433.6M (A) / ₡2,497.8M (B); parking delta ₡654.1M ≈ $1.47M; FX ₡445/USD.
- `boq_opt_A.csv`, `boq_opt_B.csv` — bills of quantities; contingency rows carry exact
  2-decimal hard-cost bases (A: 2080.70 / 2782.50 / 3808.00 M; B: 1490.34 / 2043.64 / 2808.96 M).

### `docs/` — governance + status
- `feasibility_brief.md` — LOCKED targets: program, amenity zones, 6.0 m lanes, 6.5–7.2 m
  envelope, tree spacing, hero-model scope (§0b), ownership map (§4).
- `review_queue.md` — review-gate rule, queue table, slot policy, pipeline additions
  (`interior_decorator`, `variant_b_builder`).
- `STATE_SNAPSHOT.md` — orchestrator pause/resume history + current board.
- `site_a_metrics.json`, `site_b_metrics.json` — measured site figures (A: coverage 23.2%,
  green 46.9%, 96 stalls; B: coverage 34.4%, green 30.2% — flagged deviation vs 35% target).
- `state/hero_a_state.md`, `state/hero_b_state.md` — cold-start briefs for the hero builders
  (what exists, verified vs unverified, next steps, **rounding rule §7 / §6**).
- `state/web_viewer_state.md` — web viewer build state (finished; gate-5 review closed).

### `blender/` — the 3D project
- `master_opt_A_apartments.blend` / `master_opt_B_condo.blend` — **the overview models**
  (whole-site masters; collections `00_`…`07_`, metric). `.blend1` files are Blender backups.
- `checkpoints/master_opt_{A,B}_v02_site.blend` — v02 site-state checkpoints.
- `orchestrator/site_a_build.py`, `site_b_build.py` — idempotent headless site-skeleton
  builders (run against the masters; write metrics + preview renders). Massing constants at
  line 21 of each are pending re-instance to final hero builder module dims at merge.
- `work/` — hero-unit build scripts, **owned by the hero builders; do not edit mid-flight**:
  - `hu_a_p1_core.py`, `hu_a_p2_openings_a.py`, `hu_a_p2_openings_b.py`, `hu_a_p3_fitout.py`
    — Hero A parts (p1 layout stale → being updated to final topology).
  - `hu_a_build.py` — **truncated invalid draft. Never run.**
  - `hu_a_check.py` — pure-python Hero A layout/area checker.
  - `hu_b_p1.py`, `hu_b_p2a.py`, `hu_b_p2b.py`, `hu_b_p2c.py` — Hero B parts (structure,
    openings, fitout, latest fragment).
  - `hu_b_layout_check.py` — pure-python Hero B layout/area/headroom checker (runs clean).
  - No `hu_*.blend` exists yet — heroes are script-only until the builders finish.

### `blueprints/` — `opt_A/`, `opt_B/`
Room-schedule JSONs + plan SVGs written by the hero builders (`hero_*_schedule.json`,
`hero_*_plan_*.svg`). Currently **empty** — pending hero completion. The web viewer's
blueprint drawer reads copies from `web_viewer/public/data/`.

### `renders/`
- `preview/` — 7 site preview PNGs (`site_a_{aerial,entry,pool}`, `site_b_{aerial,amenity,
  spine,street}`) + future `hu_*` hero previews.
- `opt_A/`, `opt_B/` — final paired-shot renders (Phase 4). Currently **empty**.

### `qa/` — review evidence
- `qa_report_site_a.json`, `qa_report_site_b.json` — gate-3 BLOCK tickets (SA-01…11, SB-01…12).
- `qa_report_web_viewer.json` — gate-5 web review (closed; WV-01/02/03 fixed, 44/44 selftest).
- `visual_inspection_log.md` — running inspection log with corroborating evidence.
- `scripts/` — probe/measure/palette-check tooling + logs from deck and site reviews.
- `crops/`, `pre_review_backup/` — deck-review evidence crops and pre-fix screenshots.

### `assets/` — CC0 library (see `assets/README.md` + `manifest.json`)
6 texture sets (2K PBR), 2 HDRIs (4K), 11 plant models (GLB + .blend), 259.7 MB, all
validated CC0. `_tools/` holds the sourcing scripts (provenance, not part of the library).
Gaps: no modern CC0 furniture (decorator builds procedurally); pool water stays procedural.

### `web_viewer/` — Phase 5 WebGL showcase (see `web_viewer/README.md`)
Placeholder-mode Three.js app, self-test 44/44. `public/models/` is the GLB drop point
(`opt_A.glb` / `opt_B.glb`, exact case); `public/data/` holds cost summary + hero schedule
copies. Run: `node scripts\serve.js 8123` — **never ports 8080/8081** (LLM server).

### `deliverables/`
Cost-comparison deck, three formats: `cost_comparison_A_vs_B.deckcraft` (native),
`.pptx`, `_landscape.pdf`. Formal visual_inspector pass still queued.

## Conventions (binding)

1. **Rounding rule** (hero_a_state.md §7 / hero_b_state.md §6): plan dimensions rounded to
   at most 0.1 m (half up); areas at 0.1 m²; NET target 100.0 m² ±0.5 m² (the old ±0.05
   solver tolerance is retired); stair risers/treads in clean mm (mm exception); percentages
   1 decimal. **Costs are OUT of scope** — currency keeps 2 decimals; the 0.1 m / 0.1 m²
   caps are geometry-only, never money.
2. **Blender**: agents build headless only —
   `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python <script>`.
   The MCP port 9876 is the orchestrator's live GUI — never call it. Cycles OPTIX GPU (RTX 5080).
3. **Ports**: 8080/8081 = local LLM server (never stop/restart); 8123 = web viewer.
4. **Structure-only builders**: hero/variant builders deliver empty interiors (pre-approved);
   `interior_decorator` furnishes all three variants, additive-only so NET areas hold.
5. **Node-naming contract** for GLB/web integration (`OPT_A`, `HERO_A…`, `ROOF_`, `FURN_`,
   `PRESET_*` …): `web_viewer/README.md`.
6. Windows/PowerShell environment; this folder is **not** a git repo.

## Status at time of writing (27-Dec-2026)

- Sites: gate-3 review landed — **both BLOCK**; fix tickets in `qa/qa_report_site_{a,b}.json`;
  re-review after fixes land. Shared palette fix (SA-06/SB-04) lands on both masters at once.
- Heroes: both builders iterating in `blender/work/`; rounded finals to be reported per §6/§7;
  massing re-instance + HERO_A/HERO_B placeholder nodes (SA-11/SB-11) at merge.
- Web viewer: done, gate-5 closed. Deck: exported; formal visual pass queued.
- **In flight (user directive, dispatched 27-Dec):** a third master — the Site B townhouse
  layout with the **Variant B treatment** (planted side-yard strip on one long side + small
  private backyard opposite the street-side garage) applied across the rows →
  `blender/master_opt_B_variant.blend`, builder `variant_site_builder` (site-scale analogue of
  the queued unit-scale `hu_b_variant`). Site-scale design study; side/backyard dims to be
  proposed and flagged [ASSUMPTION - VERIFY LOCALLY].
