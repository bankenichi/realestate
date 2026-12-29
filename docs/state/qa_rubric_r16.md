# QA Rubric R16 — buyer-eye adversarial review (binding for all future rounds)

Replaces the R0–R15 review discipline, which was curated: gates measured file
self-consistency (hashes, chain sums, GLB bytes, walktest) and visual agents were
handed pre-declared "accepted" lists that suppressed findings. Result: plans with
no circulation and toy-like renders "passed". New rules:

1. **No suppression lists.** Reviewers receive NO pre-accepted findings list. They
   must produce numbered findings (BLOCKER / MAJOR / MINOR) with artifact + pixel/
   coordinate evidence + one-line fix. "Clean" is forbidden unless the reviewer
   enumerates every check performed with its evidence.
2. **Judge like a buyer and a resident, not a compiler.** Two first-class axes:
   - **Livability:** door-graph proof (every room reachable from entry without
     transiting another bedroom except en-suite; no enfilade); corridor clear
     width >= 1.10 m; daylight to every habitable room; furniture clearances;
     doors open without hitting furniture; entry legible.
   - **Looks like a real house:** furniture reads as furniture (legs/backs/
     bedding contrast, nothing floating); material variation across masses (no
     single-tone slabs); coherent single sun + contact shadows; sky not flat;
     detail density (frames, mullions, joints, caps, panel lines); designed
     landscape (dense varied planting, paths worn in); no raised toy pads;
     cars/paths/life evidence in site renders.
3. **Area/land accounting:** usable nets are clear space (D20); walls OUTSIDE
   rects; site footprints/coverage/green and cost gross-ups must include wall
   thickness; plot sized for 40 units' exterior footprints (user ruling R16).
4. **Images:** `read` tool ONLY (project AGENTS.md; vision tools banned).
5. **Serialization:** ONE subagent at a time (2 slots total: orchestrator + 1).
   Physical GPU contention counts as thrashing - do not run concurrent blender
   builds from separate agents.