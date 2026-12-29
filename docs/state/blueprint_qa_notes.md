# Blueprint QA review notes (adversarial blind review, 4 sheets)

Task: review ha_blueprint_qa.png, hb_blueprint_qa.png, ha_elev_qa.png, hb_elev_qa.png (Temp/opencode).
Output: numbered findings only (sheet, region+px coords, defect, severity). No fixes, no praise.

## Extract-on-read log

### Full-view impressions (read tool, downscaled)
- ha_blueprint_qa.png 2200x2543. Title "HERO A - OPTION A APARTMENT - PLAN (net 100.4 m2 + terrace 39.0 m2)".
  Rooms: Kitchen 2.10x4.30, Bedroom3/Study 1.90x4.30, Hall/Foyer 1.80x4.30, Bedroom2 2.30x4.30,
  Bath2 1.80x2.75, MasterBath 1.80x2.45, Laundry 1.80x1.45, WIC 1.80x1.75, Living/Dining 6.90x4.20,
  MasterBedroom 3.30x4.20, SuiteNook 1.80x4.20, Terrace 12.20x3.20. North arrow top-right.
  Grey band above plan (terrace?) with "12.60" dim. Tiny legend/schedule text at bottom.
  Suspicion: top chain segments may not sum to 12.60; left chain vs 9.00; right chain vs 9.00;
  bottom chain vs 12.60. MUST verify by crop.
- hb_blueprint_qa.png 3000x3022. Two panels GF+UF. Header mentions "D21 geometry" (internal jargon).
  GF: Garage 7.45x9.10, Great+Kitchen 4.10x4.80, Entry 2.05x1.40, BathGF 2.05x1.60, Laundry 2.05x1.60,
  Green Corridor (rot label), Backyard 9.20x4.00, stair hatched w/ UP arrow + tiny "Stair (footprint)" label.
  UF: Bed3 3.50x4.60, FamBath 2.65x2.00, Storage 2.65x1.80, Closet4(bed2) 2.65x0.80?, Office 3.50x2.10,
  Hall 6.35x1.50 + "Hall (north)"/"Hall (west arm)" tiny labels, WIC 2.40x1.90, Master 3.85x4.20,
  MBath 2.40x2.20, Closet3 3.50x1.20, Bed2 2.65x3.40, "void" dashed.
  Overall dims "7.85 built / 9.20 plot" x2. Segment schedules under each panel. Legend line bottom.
  Suspicion: UF N chain sum (read 7.75?), UF S chain (read 7.55 vs 7.85) - verify by crop.
  NO north arrow symbol visible on plan sheet (header says "north up").
- ha_elev_qa.png 2200x6320. Title "HERO A - OPENING SHEET: frontal elevations per wall run, absolute z (m)".
  Schedule top (tiny, 2 columns): ID|wall|kind|w x h|sill z|head z for D1-D11, W1-W7, S1, S2.
  14 stacked panels: EXT N, EXT S, EXT W, EXT E, BAND_S, K_N, NSS_H, K_S2, W2_C5, C1_C2, C1_SLAB,
  C2_SLAB, UB2WG, MB_NOOK. Each: head/FFL labels left, subtitle "X run, top Y", bottom chain.
  Suspicion: EXT W bottom chain looked like a copy of S chain values (2.20/2.80/2.54...) - verify.
  EXT E chain read 2.00/2.20/1.60/2.10 = 7.90 vs 9.00 wall - verify. Empty panels (K_N, NSS_H, C1_C2,
  C1_SLAB) = walls without openings.
- hb_elev_qa.png 2600x2202. Title "HERO B - BLUEPRINT ELEVATIONS - NORTH UP - openings + wall + chain".
  4 panels: N1 (street), S1 (yard), E1, W1 + OPENING SCHEDULE 20 rows (W1-W8, D1-D12):
  ID|type|wall|chain|w|h|note. North arrow top-right.
  Suspicion: D6 int S and D7 ext S have IDENTICAL chain "0.30|0.90|0.85" - possible duplicate opening.
  W4/W5/W7 E chains differ - verify vs plan. D1 garage 5.75 wide.

## Findings (verified 2026-12-28; SVG text = source of truth for sums/anchors, PNG crops for raster)
Verified arithmetic: HA N/S=12.60, W/E=9.00 close; HA BAND=12.59 (off 0.01); HA elev BAND_S=12.19 vs run 12.20;
HB all perimeter/interior chains close; HB elev chains close; HA net rooms sum 100.35->100.4 ok; terrace 39.04->39.0 ok.
Raster-confirmed: hb footer legend overprinted by UF sched row (crop hb_foot_e2); hb stair label over treads (hb_stair2);
ha elev K_N3 title overprinted by BAND_S first chain label (ha_elev_band); hb elev X490 D15 z-label over chain label (hb_elev_x490);
ha plan west pier 0.20 label on dark poche (ha_band_w). Withdrawn suspicions: narrow chain labels ARE rotated (legible);
D4 vs Bathroom GF label clear; D3 schedule range vs chains consistent under inner-face origin convention.
Cross-sheet: HA plan D3 cased vs HA elev D3 door; HA plan window heads 0.95/1.55 vs elev 2.40; HA plan EXT N chain uncut at D1
(1.80 seg vs 1.00 door; elev cuts 0.90/1.00/0.94); HB plan sched missing Y8.30 run (elev Y830W panel + D18 exist);
HB plan sched 2nd "X3.75" row = elev "X260" run; HB plan no north arrow; "D21 geometry" jargon in HB titles.