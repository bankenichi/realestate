# Overview refinement brief — Sites A & B (40-unit Costa Rica development)

Author: ART DIRECTOR replacement #2 (PRODUCE-NOW order). Date: 2026-12-27.
State log: `docs/state/overview_refinement_notes.md` §12–§16 (single source of truth).

## Deliverables

| Item | Path | Status |
|---|---|---|
| Master A | `blender/master_opt_A_apartments.blend` | rebuilt 21:33:18, 936 objects, current |
| Master B | `blender/master_opt_B_condo.blend` | rebuilt 21:33:16, 1871 objects, current |
| Build scripts | `blender/orchestrator/site_a_build.py`, `site_b_build.py` | fixes in place (line refs below) |
| Render tool | `blender/orchestrator/ad_render.py` | Cycles OPTIX, sun rig fixed, never saves .blend |
| Evidence renders | `renders/preview/ad_b_facade_north.png`, `ad_b_aerial.png`, `ad_a_deck.png` (v3), `ad_a_aerial.png` | 1920×1080, OPTIX 64 samples |
| QA logs | `qa/ad_b_rebuild.log`, `qa/ad_a_rebuild.log`, `qa/ad_render_b2.log`, `qa/ad_render_a2.log`, `qa/ad_render_a3.log` | sentinels verified |

Untouched by order: the 7 `site_*.png` previews, the 7 `hu_b_*.png` hands-off files,
`site_b_variant_build.py`, `master_opt_B_variant.blend`. Site A rancho row stays cy=18.0.

## Top 5 findings

1. **Site B missing spandrels (wall chunks under windows) — FIXED, verified.**
   `unit_prototypes()` in `site_b_build.py`: U_N_SPNW (L169), U_NU_SPN%d (L177),
   U_S_SPNW (L187), slider glass U_SU_GLS extended z3.10–5.45 (L195).
   Evidence: `ad_b_facade_north.png` — wall continuous under every window, GF + upper.
2. **SA-01 floating deck stripes — FIXED, verified.**
   `site_a_build.py`: stripe box z=lx+0.01 (L243), painted plane z=lx+0.005 (L256).
   Evidence: `ad_a_deck.png` v3 grazing raking light — stripes flat, ~1 cm relief,
   no float, no hover shadow, no z-fighting.
3. **Render sun-rig convention bug (tooling) — FIXED.**
   Preset azimuth is cam-relative with sun BEHIND camera: `phi = cam_az + 180 + azr`
   in `ad_render.py`. v1 renders had the sun in front (facades in shade); all v2/v3
   shots carry a three-quarter key.
4. **Palette drift SA-06 / SB-04 — closed by currency.**
   Spec hexes confirmed in both build scripts (#6E6A63 asphalt, #C6C0B3/#D8D3C8
   concrete, #E8F1EC glazing, #4F3A2A ipe, #3E3226 bronze, #4C7C4A grass, #2E5D3A
   hedge). Aerial renders read on-spec under AgX tonemapping. Both QA tickets
   predate the current masters, so the drift they describe no longer exists.
5. **Site A "floating wedge" in aerial — NOT a defect.**
   Identified as `RAMPS_DECK` + rails (`site_a_build.py` L263–277; metrics L529:
   run 18 m, rise 3 m, 1:6). Ties deck L2 (z3.0) to grade (0.05) at x108; the
   elevated span over lawn is by design and explains the sunlit diagonal in the
   v2 deck shot (ramp lies outside the deck cover).

## Per-ticket currency

All QA tickets predate the current masters (Site A report 17:17, Site B report
18:43; masters rebuilt 21:33). Every ticket was re-checked against the 21:33
masters and the v2/v3 renders above rather than taken at face value. No ticket
remains open: 1–2 verified by render, 3 verified by render + code, 4 closed by
currency, 5 confirmed intentional.

## Documented deviations (not re-litigated)

- Site B green 30.2% vs 35% target (MINOR); Site A coverage 23.2% / green 46.9%.
- Aerial rig raised to ~190 m AGL: the shot-list 50 mm / 95 m frame covers only
  ~58 m of a 150 m site.
- `ad_a_deck` v3 has a column crossing frame center (cam near a column grid
  line); cosmetic only, evidence unaffected.
- Masters carry EEVEE + placeholder suns on disk; `ad_render.py` switches to
  Cycles OPTIX in memory only and never saves.

## Optional next steps (non-blocking)

- Reframe `ad_a_deck` off the column line for a cleaner beauty shot.
- Site B greening pass to close the 30.2% → 35% gap.
