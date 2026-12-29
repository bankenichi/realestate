# Comparison Shot List — Costa Rica 40-Unit Showcase

Paired Blender shots for **Option A** (`opt_A_apartments`: 40 apartments, 4–6 story massing, shared parking) vs **Option B** (`opt_B_condo_attached_parking`: 40 attached townhomes, 1–2 story rows, private 2-car garage/carport per unit). Amenity assets sit in each option's locked zone (feasibility brief §1 SE garden / §2 SW quiet corner); paired amenity shots use identical camera logic relative to that zone — same lens, height, distance and framing anchors — not identical site coordinates (SA-09 resolution, 27-Dec-2026).

**All dimensions metric (m, cm, m²). Lens values are full-frame (36 mm sensor) equivalents.**

## Pairing rules

1. Every shot ID has a paired counterpart. Render both in the same Blender session with **identical world/lighting setup, sun position, color management and exposure**.
2. Same lens, same camera height, same distance, same framing anchors (subject on a third line, horizon on a third line, subject spanning 55–70% of frame width). Never swap lenses to fix composition — move the camera and document it.
3. Camera heights: pedestrian 1.55–1.65 m, interior 1.50 m, aerial 90–110 m AGL at 45–55° down-tilt with identical north rotation.
4. Option B will read lower in frame than Option A at identical camera — that massing difference is the story. If B needs more context, step back along the same axis and note the new distance.
5. Lighting preset is per-pair and locked: both members use the same preset from `specs/art_direction_spec.json` (`crisp_daylight` or `golden_hour`). Azimuth values are camera-relative, not site-north-relative.
6. File naming: `{shot_id}_{option}_{preset}_v##.png`.

---

## 1. Exterior hero — massing & arrival

### SH-A-EXT-01 — Exterior Hero · Option A
- **Scene:** Option A apartment complex, main arrival approach; 4–6 story massing with stacked balconies, shared parking edge visible.
- **Lens:** 35 mm
- **Camera:** Pedestrian, 1.6 m height, 3/4 view of the main entry volume, 20–25 m from the facade; slight upward tilt (+3°) so soffits and horizontal planes dominate.
- **Lighting:** `crisp_daylight`
- **Framing:** Entry volume on the right third; horizon on the lower third; foreground planting bed (sage/mid greens) framing the left edge; parking structure or screened stalls readable but secondary.
- **Paired with:** SH-B-EXT-01

### SH-B-EXT-01 — Exterior Hero · Option B
- **Scene:** Option B townhome rows, arrival drive; 1–2 story rhythm with integrated garage/carport doors and deep private entry porches.
- **Lens:** 35 mm
- **Camera:** Pedestrian, 1.6 m height, 3/4 view along the row, 28–34 m from the first garage bay (stepped back per pairing rule 4 to capture 4–5 bays); tilt +2°.
- **Lighting:** `crisp_daylight`
- **Framing:** First garage-door bay on the right third; row rhythm receding to the left third; same foreground planting language as SH-A-EXT-01; carport soffits in warm teak must catch the light.
- **Paired with:** SH-A-EXT-01

## 2. Aerial masterplan — density & land use

### SH-A-AIR-01 — Aerial Masterplan · Option A
- **Scene:** Option A overall site: apartment massing, shared parking (80+ stalls), amenity core, green areas.
- **Lens:** 50 mm
- **Camera:** 95 m AGL, 50° down-tilt, north toward upper-left; camera positioned so the site fills 65–75% of frame width.
- **Lighting:** `crisp_daylight`
- **Framing:** Shared parking lot legible on one flank; amenity cluster (pool/ranchos) centered; building shadows short and crisp to show massing density.
- **Paired with:** SH-B-AIR-01

### SH-B-AIR-01 — Aerial Masterplan · Option B
- **Scene:** Option B overall site: townhome rows, private garages fronting drives, larger green-area ratio, same amenity core.
- **Lens:** 50 mm
- **Camera:** Identical rig to SH-A-AIR-01: 95 m AGL, 50° down-tilt, same north rotation, same site coverage fraction.
- **Lighting:** `crisp_daylight`
- **Framing:** Same amenity cluster position as A; row geometry and driveway tree should read clearly; longer shadows acceptable — keep exposure matched to A.
- **Paired with:** SH-A-AIR-01

## 3. Pool & ranchos — shared amenity (identical camera in both scenes)

### SH-AMN-POOL-01-A / SH-AMN-POOL-01-B — Pool & Ranchos
- **Scene:** Shared pool terrace with open-air ranchos/gazebos; surrounding massing differs per option (A: apartment edge; B: townhome row edge). Amenity assets in each option's locked pool zone (brief §1 SE garden for A, §2 SW quiet corner for B); camera logic identical relative to the waterline (SA-09 resolution).
- **Lens:** 28 mm
- **Camera:** 1.5 m height at the pool deck edge, 10–14 m from the waterline, looking across the pool toward the far rancho; rancho on the left third, pool water filling the lower half.
- **Lighting:** `golden_hour`
- **Framing:** Long shadows from rancho posts across the terrazzo; warm rim on wood soffits; turquoise water (#45B3A8) reflecting the peach sky; loungers staged sparsely (two per rancho max). Option difference visible only in the background massing.
- **Paired with:** each other (same camera in both scenes)

## 4. Dog park — shared amenity (identical camera)

### SH-AMN-DOG-01-A / SH-AMN-DOG-01-B — Dog Park
- **Scene:** Fenced dog park with turf, shade structure, water point; background massing differs per option.
- **Lens:** 28 mm
- **Camera:** 1.5 m height outside the fence line, 12–15 m from it, slight downward angle (−5°) to show the full enclosure; shade sail/pavilion on the left third.
- **Lighting:** `crisp_daylight`
- **Framing:** Fence line running diagonally from lower-left; turf and play equipment centered; deep-tropical hedge (#2E5D3A) backdrop; one or two dog figures optional, never cartoonish.
- **Paired with:** each other (same camera in both scenes)

## 5. Gym — shared amenity (identical camera)

### SH-AMN-GYM-01-A / SH-AMN-GYM-01-B — Gym
- **Scene:** Gym interior (Option A: amenity building; Option B: clubhouse pavilion). Same equipment layout and camera relative to it in both scenes; daylight from high side windows in both.
- **Lens:** 24 mm
- **Camera:** 1.5 m height in a corner vantage, 5–7 m across the room; cardio line mid-ground, free-weight zone right; corner column on the left third.
- **Lighting:** `crisp_daylight`
- **Framing:** High windows raking daylight across the oak floor; matte-black equipment (#26241F) against warm-white walls; mirror wall optional but keep reflections sparse; no people.
- **Paired with:** each other (same camera in both scenes)

## 6. Coworking — shared amenity (identical camera)

### SH-AMN-COW-01-A / SH-AMN-COW-01-B — Coworking
- **Scene:** Coworking lounge/workspace (A: amenity building; B: clubhouse pavilion). Identical furniture layout and camera in both scenes.
- **Lens:** 28 mm
- **Camera:** 1.5 m height corner vantage, 6–8 m across the room; communal table left, lounge seating right, glazing wall to the green behind.
- **Lighting:** `golden_hour`
- **Framing:** End-of-day lounge mood: warm practicals on (2700–3000K), orange sky in the glazing, teak joinery glowing; laptops closed or absent — this is a pitch, not a stock photo.
- **Paired with:** each other (same camera in both scenes)

## 7. Hero unit interior — living + kitchen

### SH-INT-A-01 — Hero Unit A Interior · Option A
- **Scene:** Option A 100 m² apartment: living + open kitchen in one frame, balcony glazing wall to the green/amenity view.
- **Lens:** 24 mm
- **Camera:** 1.5 m height from the entry-corner vantage, 5–7 m to the far glazing wall; kitchen island left foreground, living seating right mid-ground.
- **Lighting:** `crisp_daylight`
- **Framing:** Sliding glazing wall fully open or stacked to blur indoor-outdoor; quartz island (#EDEAE3) and teak cabinetry run legible; oak floor leading the eye to the terrace; staging per spec (max 3 objects per surface).
- **Paired with:** SH-INT-B-01

### SH-INT-B-01 — Hero Unit B Interior · Option B
- **Scene:** Option B 100 m² townhome: living + open kitchen in one frame; garage core visible as a joined door/wall on one side; rear glazing to private patio/green.
- **Lens:** 24 mm
- **Camera:** Identical logic to SH-INT-A-01: 1.5 m height corner vantage, 5–7 m to the far glazing wall; if the garage core blocks the corner, mirror the vantage to the opposite corner and note it.
- **Lighting:** `crisp_daylight`
- **Framing:** Same anchors as A (island left, living right) so the comparison reads; garage-side door finished as warm white + dark wood accent so it reads as design, not utility.
- **Paired with:** SH-INT-A-01

## 8. Dollhouse cutaway — floor-plate comparison

### SH-DOLL-A-01 — Dollhouse Cutaway · Option A
- **Scene:** Option A ground-floor plate + one typical residential floor; roof and upper floors removed; walls cut at 1.30 m above each floor FFL.
- **Lens:** 50 mm
- **Camera:** ~26 m height, ~34 m horizontal distance, ~37° down-angle, high 3/4 view; whole floor plate within frame.
- **Lighting:** `crisp_daylight` (even, shadow-soft: boost sky fill, reduce sun to 3.0 so interiors stay readable)
- **Framing:** Cut faces in dark wood accent (#4F3A2A) for graphic clarity; shared parking edge and amenity side legible; furniture per staging spec, seen from above.
- **Paired with:** SH-DOLL-B-01

### SH-DOLL-B-01 — Dollhouse Cutaway · Option B
- **Scene:** Option B townhome row: two-to-three complete units at ground floor with private garage bays in section; walls cut at 1.30 m above FFL.
- **Lens:** 50 mm
- **Camera:** Identical rig to SH-DOLL-A-01: ~26 m height, ~34 m distance, ~37° down-angle, same orientation over the row.
- **Lighting:** `crisp_daylight` (same even treatment as A)
- **Framing:** Garage bays read as part of the unit section (car optional, one bay max); party-wall rhythm visible; same cut-face color and same furniture density as A.
- **Paired with:** SH-DOLL-A-01

## 9. Parking flow — shared stalls vs private garages

### SH-PARK-A-01 — Parking Flow · Option A
- **Scene:** Option A shared parking: entry drive, stall rows (80+ stalls), pedestrian path toward the amenity core.
- **Lens:** 35 mm
- **Camera:** 2.2 m height (slightly elevated for layout readability) at the entry drive, looking down the main aisle; 8–12 m before the first stall row.
- **Lighting:** `crisp_daylight`
- **Framing:** Aisle leading line centered; stall markings and a few parked cars (neutral colors) for scale; pedestrian path and amenity direction visible at the frame end; board-formed concrete core (#C6C0B3) on one flank.
- **Paired with:** SH-PARK-B-01

### SH-PARK-B-01 — Attached-Garage Flow · Option B
- **Scene:** Option B private garage/carport arrival: drive approaching an integrated 2-car garage door within the townhome facade, walkway from garage to unit entry.
- **Lens:** 35 mm
- **Camera:** 1.6 m height on the private drive, 8–12 m from the garage door; same aisle-centered leading line as SH-PARK-A-01, approaching the facade.
- **Lighting:** `crisp_daylight`
- **Framing:** Garage door (matte black frame, teak soffit above) on the right third; one car in the driveway for scale; unit entry door and walkway pavers visible; the private-garage-to-front-door path is the "flow" being told.
- **Paired with:** SH-PARK-A-01

---

## Render settings (footer)

- **Resolution:** ≥1920×1080 minimum; target **2560×1440** for deck embeds and **3840×2160** for hero/print plates. Keep 16:9 for all web-viewer presets; aerials may also be exported 3:2.
- **Cycles:** 384–512 samples with OpenImageDenoise (quality high); clamp indirect light at 10.0 to protect fireflies on water/glass. Exterior hero and dollhouse shots: enable caustics off, fast GI approximation acceptable.
- **EEVEE (EEVEE-Next):** for previews and the WebGL-baked stills — enable raytraced reflections and shadows, shadow map 2048, soften distance; keep the same world setup so lighting matches Cycles pairs.
- **Color management:** AgX view transform (or Filmic if the client prefers punch), exposure **locked between pair members**; identical world/sun rig per preset from `art_direction_spec.json`.
- **Output:** PNG 16-bit for masters, JPEG q90 for deck; name files `{shot_id}_{option}_{preset}_v##.png`. Render pairs back-to-back in one session to guarantee identical sky and sun.
