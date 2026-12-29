# R14 ADVERSARIAL DATA-LEVEL AUDIT — notes (single source of truth)

Role: subagent auditor. Do NOT fix; report findings with evidence only.
Context: R13 fixes landed — GLB node-token casing patched in-place (opt_A 10 occ / opt_B 2 occ,
same-length SHelf->SHELF in JSON chunk; walktest ALL PASS post-patch), 4 source scripts +
hu_a/hu_b blends renamed. R13 visual CLEAN (0 findings). Job: confirm patch left no damage,
nothing else lurks. Do NOT re-report pre-declared accepted list (dispatch).

## Scope (dispatch)
1. GLB integrity post-patch: both GLBs parse (header/chunks/JSON valid), node names contain no
   SHelf, object counts sane, no SHelf bytes anywhere in either file.
2. Four sheets unchanged this round (expected hashes ha_bp 1E1682B2 / hb_bp 154C3613) —
   spot-check chains/tags vs JSON still pass.
3. /data hashes == sources; walktest vs :8123 (running; restart bg if dead, leave running;
   NEVER 8080/8081).
4. Metrics vs brief §2+§5.

## Facts extracted (one read per file)
- mtimes: GLBs 8:05:49 (patched; sizes 818548/1006320 == R8-recorded exact); 4 sheets
  7:50:25/7:50:50 (untouched this round); hero_b_room_schedule.json 6:36:18; site metrics
  6:36; brief 7:26:45; 4 patched scripts 8:05:19 (hu_a_build/hu_a_p3_fitout/hu_b_build/
  hu_b_p3b_decor — all carry SHELF tokens); master blends 8:05:23/24; work hu_a/hu_b.blend
  8:06:06/07 (.blend1 backups 4:31 pre-patch). goal_parity L415-424 = R13 fix record:
  opt_A 10 occ / opt_B 2 occ, renames 5/1 in work blends, "no re-export (master carries
  site content -> export would contaminate)".
- GLB structure (r14_probe1/2): magic glTF v2, hdr len == file len, JSON first chunk,
  chunks consume file exactly, JSON parses; buffer byteLength == BIN chunk len exact
  (A 417024 / B 506064); all node children/mesh/camera/skin/scene/accessor/bufferView
  indices in range. Probe1 "BIN None"/json_pad false = probe artifacts (\0 in chunk type;
  JSON lens %4==0 so no pad needed). Counts: A 1288 nodes/607 meshes/44 mats/1234 acc;
  B 2023/614/51/1272. Anomaly scan (R13 probe9 pattern [A-Z]{2,}[a-z]): only
  PRESET_FPSpawn(+_TARGET) = intentional. HUA_FLOOR R00-R10 complete (R09_WIC exists,
  all-caps -> invisible to probe1's regex; 11 floors == 11 sched rooms).
- SHELF census: A 12 occ = 6 nodes (LND + WIC 0..4) x 2 arrays (nodes + mesh datablock
  names); B 2 occ = HUB_DEC_SHELF_ST x 2. == dispatch 10/2 pre-patch + pre-existing
  LND_SHELF x2. SHelf bytes 0/0. DEC census B: 68 DEC-containing = 64 HUB_DEC_ +
  4 AM_PDECK_* == R13 "67 siblings + 1 patched" (probe8 counted DEC-in-name). No loss.
- hu_a_geo.json stale: SHelf x5 keys (4:02 dump), consumed only by hu_a_blueprint.py
  WALL/OPENING/FRM keys — generators reference NO shelf keys -> re-run safe; accepted
  stale-dump class (dispatch itself flags r12_dupall stale dump). Blend byte scans
  (ASCII + UTF-16LE) inconclusive: 0 hits even for known strings — names not plain-stored;
  out of scope (GLB is the artifact; walktest confirms), renames orchestrator-recorded.
- /data: hero_a_plan.svg sha256[:8] 1E1682B2 == hero_a_blueprint.svg; hero_b_plan.svg
  154C3613 == hero_b_blueprint.svg. Schedules: A 11/11 rooms names+areas == source,
  interior_net 100.4 == net_reported (sum 100.5); B 21/21 == source, interior_net 128.7
  == net_reported (room sum 252.78 = 128.74 net + 67.8 garage + 19.44 corridor + 36.8
  backyard exact). cost_summary.json vs specs/cost_estimate_cr_comparison.md: A+B ALL
  MATCH (totals crc/usd both cases, gross 5000/4300, built 7830/6210, $/m2 985/904,
  88 parks, parking 825/1.85/9.38 + 170.9/0.38/1.94, fx 445, gaps 935.8/2.1/37%,
  delta 654.1/1.47). B "40 units" typology = cost dossier basis (brief §3: costs live in
  specs; §5 36-unit flag is a build decision) — faithful to declared source.
- Metrics vs brief §2+§5 recomputed independently: A plot 150x80=12000=1.2ha; module
  12.6x9.0; block 50.4x9.0 = 4x12.60 bays; 936 obj; coverage 22.1 (=2657.2/12000) <=35;
  green 48.0 (=5758.6/12000) >=35; land 2657.2+3584.2+5758.6=12000.0; gross 4536=40x113.4;
  eff 0.882=4000/4536; height 15.9=5x3+0.9. B plot 160x70=11200=1.12ha; 36=4x9 (§5 FLAG
  supersedes §2 40); row 70.65=9x7.85; module 7.85x14.4; homes_fp 4069.4=36x113.04;
  footprint 4219.4; coverage 37.7 FLAGGED; green 27.4 FLAGGED (both == brief §2 v03
  actuals + §5); F2F 3.0; height 6.65; land sum 11199.9 (0.1 rounding, R12-closed);
  parking 2/unit + 4 visitor + 2 ADA == §2. §5 phase-5: GLB case-correct names, 8 PRESET
  (7 anchors + FPSpawn) x2 nodes each GLB, walktest 8/8.
- Out-of-scope observation (not a finding): site_a_metrics parking ada_stalls=0/
  visitor=0 vs §1 "80+6+2" breakdown — §1 scope, metrics unchanged since 6:36, passed
  R11-R13; striped 96 >= required 88 noted.

## Findings log
NONE. 0 BLOCKER / 0 MAJOR / 0 MINOR.

## Verified clean
- GLB integrity post-patch (both): header/chunks/JSON valid; SHelf bytes 0 anywhere;
  SHELF census exact (A 12 = 6 nodes x2 arrays; B 2); no node lost (B DEC 68 == 67+1);
  structural indices/buffer lengths exact; sizes == R8 record; anomaly scan clean except
  intentional PRESET_FPSpawn; walktest loads both via GLTFLoader 8/8.
- Four sheets unchanged (hashes 1E1682B2/154C3613 + el mtimes 7:50 pre-patch) and
  r13_probe1/2/3 re-run on LIVE files reproduce R13 clean verdicts exactly: ha_el 14/14
  panels, grid rows/cols, chains == runs, sched pitch 412, dupkeys 0; hb_bp PROBLEMS:
  NONE (legend/band/overall/10-10 end ticks/dashes/54-16-1-6-14/0 zero-len/27-27 tags/
  8+13 rooms/42 halos); hb_el PROBLEMS: NONE (28 sched rows, 16/16 titles, 16 panels
  ticks+sums, 16 FFL dashes, 27 rects, dupkeys 0).
- /data == sources (SVG hashes; schedule rooms/names/areas/net; cost_summary vs spec doc
  all numbers). Walktest 8/8 vs live :8123 (PID 21300, left running; 8080/8081 untouched).
- Metrics vs brief §2+§5: every §5-locked + §2-v03 figure recomputed from JSONs and
  matches (incl. both FLAGGED deviations verbatim).
- Patched scripts carry SHELF; generators reference no shelf geo-dump keys; stale
  hu_a_geo.json keys inert (accepted stale-dump class).

## Steps
- [init] notes created; r13_audit_notes.md read (key facts: GLBs at 4:54 pre-patch per R13;
  sheets sha256[:8] 1E1682B2/154C3613 expected; R13 probe4 walktest 8/8; F1 SHelf outlier
  = the patched item: opt_B HUB_DEC_SHelf_ST x1... dispatch says opt_A 10 occ / opt_B 2 occ).
- [probe1] GLB structural + byte scan + name census (both GLBs). Probe artifacts noted
  (BIN \0, json_pad) — hand-verified compliant.
- [probe2] DEC/shelf reconciliation, SHELF contexts, floor R09, anomaly scan; script grep
  (4 patched scripts SHELF; hu_a_geo.json stale keys).
- [hashes] sheets 1E1682B2/3B0BBC6B/154C3613/3C943C01; /data SVG == sources; walktest
  8/8 ALL PASS (:8123 alive, left running).
- [probes r13 re-run] probe1/2/3 on live sheets == R13 clean verdicts.
- [probe3/4] schedules semantic == sources; cost_summary == spec ALL MATCH; blend byte
  scans inconclusive (out of scope); metrics recomputed vs brief §2+§5 all match.
- [close] report delivered: 0 BLOCKER / 0 MAJOR / 0 MINOR.

