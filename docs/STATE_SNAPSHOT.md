# STATE SNAPSHOT — orchestrator pause (server restart pending)

**When:** 27-Dec-2026, after user directive: "have all agents write out the current state, whatever
it is and stop them, then stop." Reason: basalt/LLM server misconfigured (512k context per agent).
**SUPERSEDED 27-Dec:** user restarted the server (5 slots = 1 orchestrator + 4 subagents, 100k tok
cap each) and said "go ahead and resume work" — see RESUMED section at bottom.

## Completed & on disk
- **Phase 1 gate:** `specs/art_direction_spec.json`, `specs/comparison_shot_list.md` (art_director);
  `specs/cost_estimate_cr_comparison.md`, `specs/boq_opt_A.csv`, `specs/boq_opt_B.csv` (cost_estimator_cr).
- **Masters + checkpoints:** `blender/master_opt_A_apartments.blend`, `blender/master_opt_B_condo.blend`
  (collections 00–07, metric units); Site A + Site B v02 skeletons built headless via CLI
  (`blender/orchestrator/site_a_build.py`, `site_b_build.py`); checkpoints
  `blender/checkpoints/master_opt_{A,B}_v02_site.blend`; previews `renders/preview/site_a_*.png`, `site_b_*.png`.
  Metrics: `docs/site_a_metrics.json` (coverage 23.2%, green 46.9%, 96 stalls), `docs/site_b_metrics.json`
  (coverage 34.4%, green 30.2% — **flagged deviation vs 35% target**).
- **Governance:** `docs/feasibility_brief.md` (locked targets incl. project-hero exterior-only scope);
  `docs/review_queue.md` (strict visual+geometry review gate; parked until slots free post-restart).
- **CC0 asset library (asset_sourcer COMPLETED):** `assets/manifest.json` (19 entries), `assets/README.md`,
  `assets/cc0/**` (6 texture sets 2K, 2 HDRIs 4K, 11 plant models GLB+blend), 259.7 MB, all validated.
  Cautions recorded in manifest (Quaternius stylized vs photoreal; plaster grey tint; grass grade; wood aged).
- **Cost deck (orchestrator, DeckCraft MCP):** 9 slides; bar-inset visual fix applied (accent bars now fit
  straight sections of rounded cards) and saved. Deliverables:
  `deliverables/cost_comparison_A_vs_B.pptx`, `..._landscape.pdf` (16:9 landscape pages), `...deckcraft` (native).
  Known limit: chart series colors stay theme default (DeckCraft `chart.options` palette hex not accepted).

## Stopped mid-flight by directive (state files being written by each agent)
- `hero_a_builder` → will write `docs/state/hero_a_state.md`
- `hero_b_builder` → will write `docs/state/hero_b_state.md`
- `web_viewer_builder` → will write `docs/state/web_viewer_state.md`
Their in-memory/headless Blender work is NOT merged into masters yet; whatever exists on disk in
`blender/work/`, `blueprints/opt_*`, `renders/preview/` is the real state — the state files will say so.

## Environment at stop
- Blender 5.3 GUI running with `blender_mcp` addon (port 9876) + T3 blender MCP connected; agent builds
  use headless CLI (`blender --background --python …`) per user directive; RTX 5080 (Cycles OPTIX).
- DeckCraft in-memory doc now saved to disk (three formats above).
- 4 subagent slots were full; after restart: offer freed slots to review queue first (reviewers before builders).

## Next after restart — DONE, superseded by RESUMED below
1. Read the three state files; decide merge/redo per hero + web viewer.
2. Merge hero units into masters at final module dims; re-instance massing.
3. Run review queue (qa_engineer + visual_inspector) as slots free.
4. Phases 4–5: lookdev with CC0 textures, GLB export, web integration, gates, final deliverable index.

## RESUMED — 27-Dec (server restart confirmed by user)
Decision after reading the three state files: **resume all three unfinished builds in fresh
sessions** (state files are complete enough to cold-start; fresh sessions respect the new 100k cap),
plus one combined reviewer slot. Board:
1. `hero_a_builder` — resume per `docs/state/hero_a_state.md` §5 (p1 layout is stale → update to
   final topology, write p2–p4, concat, headless run, renders, schedule JSON, SVG).
2. `hero_b_builder` — resume per `docs/state/hero_b_state.md` §5 (write p3, concat p1+p2a+p2b+p3,
   headless run, 7 renders, schedules, 2 SVGs).
3. `web_viewer_builder` — finish per `docs/state/web_viewer_state.md` §5 (inspect shots 05/06,
   label-clamp + FP-spawn cosmetic pass, self-test re-run 44/44, README.md, kill server).
4. `site_reviewer` — combined qa_engineer + visual_inspector gate-3 review of Site A + Site B v02
   (read-only on masters; reports to `qa/`).
Orchestrator while board runs: governance/doc updates only. Hero merge → massing re-instance →
lookdev → GLB export → web integration start when the heroes land. Deck formal visual pass and
hero/web reviews are next-in-queue as slots rotate.

**Pipeline additions (user directive, 27-Dec):** two new slots queued —
`interior_decorator` (furnishes ALL THREE variants — A, B, Variant B; primary dispatch when BOTH
heroes complete, variant staged as follow-up; procedural furniture per manifest gap, CC0 plant
accents, additive-only so NET areas hold) and `variant_b_builder` (FULL Variant B: complete
structure + interior at Hero B fidelity + green side-strip + small backyard landscape; dispatch
when hero_b completes, taking its slot). All builders deliver STRUCTURE ONLY — no furniture;
hero review gate runs AFTER the decorator pass so one review covers the furnished heroes.
See `docs/review_queue.md`.
