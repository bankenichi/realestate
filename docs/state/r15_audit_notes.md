# R15 SLIM DATA-INTEGRITY AUDIT — notes (single source of truth)

Role: subagent auditor. Do NOT fix; report findings with evidence only.
Context: R14 QA CLEAN (0/0/0, r14_audit_notes.md). Since then: only camera lines in
blender/orchestrator/site_a_build.py + site_b_build.py and re-rendered site_*.png.
Sheets/GLB/data must be byte-identical to R14-verified state.

## Scope (dispatch)
1. Byte-identity: sha256 ha_bp (exp 1E1682B2) / hb_bp (exp 154C3613); elevations
   mtime 7:50:25/7:50:50 unchanged; web_viewer/public/data/hero_*_plan.svg == sources;
   opt_A.glb 818548 bytes 0 SHelf; opt_B.glb 1006320 bytes 0 SHelf.
2. Site rebuild side-effects: docs/site_a_metrics.json + site_b_metrics.json values
   still match feasibility_brief.md §2+§5 (A 936/22.1/48.0/4 bays; B 1679/37.7/27.4/36)
   — rebuild REWROTE these files; confirm values unchanged, not just mtime.
3. Walktest 8/8 vs :8123 (running; restart bg if dead, leave running; NEVER 8080/8081).

## Facts from R14 notes (single read, per discipline)
- Expected hash prefixes: ha_bp 1E1682B2 / ha_el 3B0BBC6B / hb_bp 154C3613 / hb_el 3C943C01.
- Sheet mtimes at R14: 7:50:25 (a_el) / 7:50:50 (b_el) untouched; GLB sizes 818548/1006320.
- Metrics recomputation basis (R14): A plot 150x80=12000; module 12.6x9.0; block 50.4x9.0
  = 4x12.60 bays; 936 obj; coverage 22.1 (=2657.2/12000); green 48.0 (=5758.6/12000);
  land 2657.2+3584.2+5758.6=12000.0. B plot 160x70=11200; 36=4x9 (§5 FLAG supersedes §2
  40); coverage 37.7 FLAGGED; green 27.4 FLAGGED; homes_fp 4069.4=36x113.04.
- /data hero_a_plan.svg sha256[:8] 1E1682B2 == hero_a_blueprint.svg; hero_b_plan.svg
  154C3613 == hero_b_blueprint.svg (R14 verified).
- Walktest: R14 8/8 vs live :8123 (PID 21300 left running); 8080/8081 untouched.

## Facts extracted (probe 1, one pass)
- Sheets: ha_bp sha8 1E1682B2 size 39450 mtime 07:50:25 == expected; hb_bp 154C3613
  size 95835 mtime 07:50:50 == expected; ha_el 3B0BBC6B mtime 07:50:25; hb_el 3C943C01
  mtime 07:50:50 (el hashes == R14-recorded 3B0BBC6B/3C943C01; el mtimes == dispatch
  7:50:25/7:50:50). All four untouched since R14.
- /data: hero_a_plan.svg 1E1682B2/39450/07:50:25 == opt_A blueprint; hero_b_plan.svg
  154C3613/95835/07:50:50 == opt_B blueprint. R14 source relationship intact.
  (blueprints/opt_A/hero_a_plan.svg CA33E9EB 04:35:35 is a distinct older artifact,
  never the /data source — R14 verified /data == blueprint hashes; unchanged.)
- GLBs: opt_A 818548 B / opt_B 1006320 B == expected exact; SHelf byte-scan 0/0;
  both mtime 08:05:49 == R14 patch time (untouched since). sha8 C6A4E17F / 7BC6B9A3.
- Change-window corroboration: site_a/b_build.py 08:12:03 (camera lines); metrics
  rewritten 08:12:08/08:12:25; renders/preview/site_*.png x7 re-rendered 08:12:14-43.
- Metrics values (post-rewrite) vs brief §2+§5: A objects_total 936 / coverage 22.1
  (2657.2/12000=22.14) / green 48.0 (5758.6/12000=47.99) / 4 bays (block 50.4 =
  4x12.6, module 12.6x9.0, land sum 12000.0) == §5 L106-108 verbatim. B objects_total
  1679 / coverage 37.7 (4219.4/11200=37.67, FLAGGED) / green 27.4 (3065.8/11200=27.37,
  FLAGGED) / 36 units (4 rows x 9, §5 FLAG supersedes §2 40) == §2 v03 actuals L66-69
  + §5 L110-115; footprint 4219.4, row 70.65=9x7.85, homes_fp 4069.4=36x113.04,
  parking 2/u+4 visitor+2 ADA == §2; land sum 11199.9 (0.1 rounding, R12-closed,
  same as R14). All R14-verified values unchanged by the rebuild.
- Walktest: node qa/scripts/wv_walktest.mjs -> 8/8 PASS + WALKTEST ALL PASS vs live
  :8123 (port ALIVE pre-run; left running; 8080/8081 untouched).

## Findings log
NONE. 0 BLOCKER / 0 MAJOR / 0 MINOR. Everything byte-identical to R14-verified state;
metrics values (not just mtimes) confirmed unchanged vs brief §2+§5.

## Steps
- [init] notes created; r14_audit_notes.md read (baseline above).
- [probe1] sha256+size+mtime on 4 sheets + 2 /data SVGs; GLB size + SHelf byte scan +
  mtime; metrics/script/render mtimes; :8123 TCP ALIVE. All == expected.
- [walktest] wv_walktest.mjs 8/8 ALL PASS vs :8123 (left running).
- [metrics] read both JSONs + brief §2/§5 (L50-117); recomputed ratios; all match.
- [close] report delivered: 0/0/0, byte-identical + values-clean.
