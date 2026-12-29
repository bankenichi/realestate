# R11 ADVERSARIAL DATA-LEVEL AUDIT — notes (single source of truth)

Role: subagent auditor. Do NOT fix; report findings with evidence only.
Pre-declared accepted items: see dispatch brief (do NOT re-report; verify-and-move-on).

## Scope
1. Four sheets (hero_a_blueprint / hero_a_elevations / hero_b_blueprint / hero_b_elevations):
   chain arithmetic per run vs labels vs legend vs overall. R10 REGRESSIONS:
   (a) A_bp 4 perimeter rails end ticks both ends (N/S x1519, W/E y284.5), no dup ticks;
   (b) hb vertical rules x34/x528.8 end ticks y90/y899.6;
   (c) ha_el grid: no panel-rect overlaps grid-vs-fullwidth, rects inside sheet (h~2496, 60 bottom margin), z/x chains sum per panel;
   (d) schedule text collisions at pitches ha_el 412 / hb_el 517 / ha_bp 617 (estimate extents);
   (e) halo twins paired (stroke-only under fill), overlap gate classes respected.
2. D#/W# tag counts vs hero_b_room_schedule.json (18 doors incl HUB_GARAGE_DOOR sec 0.85-6.60, 9 windows; wall_key_crosswalk present); room labels vs rooms[].rect_m; legend keys unique + match elev panel titles.
3. Viewer: opt_A.glb/opt_B.glb case-sensitive; /data hashes equal sources (must re-verify); walktest vs :8123.
4. Consistency: site_a/b_metrics.json vs feasibility_brief.md §2+§5 (A 936/22.1/48.0; B 1679/37.7/27.4/36).

## Facts extracted
- mtime: all 4 sheets + /data copies 7:03:02 (R10 regen). blueprints/opt_A/hero_a_plan.svg 38434 B @4:35 STALE vs blueprint 39450 @7:03 (check refs). hero_b split sheets dead-accepted.
- R10 geometry anchors: A_bp N rail y258.5 x133->1519, S y1300.5, W x107, E x1545; overall h@224.5 v@73. hb vert rules x34/x528.8 y90->899.6 (18.40m @44px/m). ha_el grid ox=col*550+(550-L*S)/2, row pitch 226, H computed 2496. Pitches: ha_el sched 412 (cols 90/502/914), hb_el 517 (cols 96..3198), ha_bp band 617 (cols 100/717/1334).

## Findings log
FINAL: 0 BLOCKER, 0 MAJOR, 3 MINOR. No fixes applied (audit-only).

1. MINOR — docs/feasibility_brief.md §5 line 108 "Block footprints 5 × 12.60 m bays per slab"
   contradicts docs/site_a_metrics.json: units_per_floor_per_block 4, block_footprint_m [50.4, 9.0]
   (= 4 × 12.6), units_total 40 = 2 blocks × 5 storeys × 4. 5 bays/slab would give 50 units.
   Fix: brief §5 → "4 × 12.60 m bays per slab".
2. MINOR — blueprints/opt_B/hero_b_elevations.svg schedule wall-run column: 10/27 rows use keys
   matching no elev panel title. D18 row "Y830" vs panel "Y830W [UF]" (ord639); windows W1–W9 rows
   use raw "N"/"E"/"S" (ords 138/145/152/159/166/173/180/187/194) while doors D1/D2/D7 use panel
   keys N1/E1/S1 — raw face keys also ambiguous GF vs UF (panels N1/N2, E1/E2, S1/S2).
   Fix: rename rows to panel keys (W1→E1, W2/W3→S1, W4/W7→E2, W5/W6→S2, W8/W9→N2, D18→Y830W).
3. MINOR — blueprints/opt_B/hero_b_blueprint.svg "Great Room + Kitchen" label block at x228.0
   (ords 75/76/77/78) vs room rect_m center x247.8 (rect 1.4–5.5 @44px/m, origin 96): −19.8px
   = −0.45 m off-centre; all other 20 room labels centred to ±1px. Fix: move label block to x247.8.

## Verified clean (evidence)
- Scope 1 chains: A_bp N/S/W/E = 12.60/12.60/9.00/9.00 + BAND 12.60 (13 segs, 13 halo labels at
  segment midpoints, y828.5); A_el 14 panels z-chains (2.82 ext / 2.70 int-band) + x-chains
  (12.60/9.00/12.20/4.30/1.80/4.20) all sum; B_bp GF+UF N/S = 7.85 each, W/E = 14.4 each, opening
  ticks == door/window schedule spans exactly (e.g. GF S: W2 0.3–0.9, W3 2.0–3.8, D7 5.9–6.8);
  B_el 16 panels x-chain == wall length, opening segments == schedule spans, tags at segment
  centres, z-chains 2.70 (GF 0.60+2.10 / 0.40+2.30 garage head, UF sill/head ticks 3.90/5.40).
- R10 regressions: (a) A_bp rails end ticks both ends (ord192@133/ord230@1519; ord232@133/…),
  no dup ticks; (b) hb vertical rules x34/x528.8 y90→899.6 with end ticks (ord281–283, ord723–725);
  (c) ha_el zero panel×panel overlaps (5 flagged pairs = panel×opening containment, intentional;
  e.g. ord84 EXT S panel ⊃ ord85/90 openings), all rects inside 1100×2496, lowest content y2372.8
  ≤ 2436 (60 margin); (d) schedule-text collision gaps: ha_el 270.2px / hb_el 413.6px / ha_bp 81.3px
  (est. extents, pitches 412/517/617) — none collide; (e) halo twins: B_bp 89/89 paired, A_bp 13/13
  paired (halo ord < fill ord), A_el/B_el none present.
- Scope 2: B plan tags D1–D18 = 18 = JSON door_schedule (17 int/entry/ext/slide + 1 sec
  HUB_GARAGE_DOOR 0.85–6.60 → D1 row + N1 panel chain 0.85|5.75|1.25 = 7.85 ✓); W1–W9 = 9 =
  JSON window_schedule; wall_key_crosswalk present (JSON line 6) and applied (X570→X550 rows D4–D6,
  X260→X370E rows D9/D11); every tag on its wall line, at/near span (slide-door tags D9/D14/D17
  +29px along wall = accepted slide-ring-tag convention); room labels 21/21 inside rect_m, all dims
  strings == rect_m extents (e.g. garage "7.45 x 9.10", corridor "1.35 x 14.40"); legend keys unique;
  A_el schedule 21 keys (D1–D11, W1–W8, S1–S2) unique, wall runs ⊆ 14 panel titles, widths/sills/
  heads == A_bp legend exactly; 4 no-opening panels say "no openings on this run" ✓.
- Scope 3: /data hashes == sources (hero_a_plan.svg 1E1682B2 == hero_a_blueprint.svg;
  hero_b_plan.svg D7CA1EAB == hero_b_blueprint.svg); models opt_A.glb (818548 B) / opt_B.glb
  (1006320 B) exact case, HTTP 200; walktest 8/8 ALL PASS vs live :8123 (first attempt: transient
  puppeteer navigation timeout — server verified healthy, all assets 200, PID 21300 left running;
  immediate retry 8/8 PASS).
- Scope 4: A objects_total 936 / coverage_pct 22.1 / green_pct 48.0 == brief §5 ✓; B objects 1679 /
  coverage 37.7 / green 27.4 / units_total 36 == brief §5+§2 ✓; B building_footprint 4219.4 ==
  homes 4069.4 (36×7.85×14.4) + gym 70 + coworking 80 (derivable); coverage internally consistent
  (4219.4/11200 = 37.67→37.7); deviation flags text matches §2 v03 actuals. Only conflict = finding 1.
- Known/historical, NOT re-reported: stale blueprints/opt_A/hero_a_plan.svg (38434 B @4:35 vs
  blueprint 39450 @7:03) — goal_parity_notes records overwrite + "deletion needs user ruling";
  hu_a_build.py/hu_a_p4.py still write it; viewer only fetches /data copies (hash-verified current).
- Disproved mid-audit (byte-verified, not defects): suspected W1/D2 tag overlap — raw SVG has
  W1@(437.0,523.2) = E_BATH_G span centre+2 and D2@(437.0,613.4) = ENTRY_MAIN centre+2 (90px apart);
  suspected D4 misplacement — raw SVG D4@(340.2,527.6) = BATH_G span centre+2 ✓.

## Steps
- [init] notes created; mtimes + tool versions checked (py3.14.4, node 24.15.0).
- [dump] r11_dump.py → r11_dump.json (4 sheets parsed; element counts logged in prior session).
- [scope3] hashes match; :8123 up; walktest 8/8 on retry (transient timeout first).
- [scope1] A_bp chains/ticks/labels/legend/hands-off; A_el 14 panels z/x sums + grid + overlap;
  B_bp rails/ticks/chains (N/S/W/E GF+UF) + tags; B_el 16 panels chains + schedule rows vs JSON.
- [scope2] tag counts vs hero_b_room_schedule.json (18 D + 9 W ✓); crosswalk applied; room labels
  vs rect_m (21/21 inside; Great Room off-centre = finding 3); legend/panel-title matching.
- [scope4] site_a/b_metrics.json vs brief §2+§5: all scope numbers match; 5-bays conflict = finding 1.
- [report] 3 MINOR delivered; no fixes (audit-only role).
