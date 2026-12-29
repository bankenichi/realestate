# Cost-deck corrections audit — notes (SSOT for this task)

## R20 viewer findings (28-Dec) — B site
- User flagged: green "pool" outside plot, 2nd pool, model overhanging bounds.
- Root cause: `HUB_BG_CONTEXT_GROUND` (hero backdrop plane, was 120×140 m at hu_b_build.py p3_backdrop)
  spilled outside the 172×76 plot → shrunken to (−2,−2)..(10,16) local. Rebuilt hero B (r20, exit 0),
  re-exported GLB. Probe: OOB meshes = 0 (was 1). Amenity set AM_* fully in-plot; pool/ranchos/dog/gym/cowork
  all backed in site_b_build.py (RANCHO_C, DOG, PAVIL_GYM, PAVIL_COW, POOL/POOL_DECK). Nothing deleted
  (old amenity names only exist in placeholders.js JS — untouched). Viewer shots b_r20_aerial/amenity read-verified.
- Deck: JSON-edit route INVALID (DeckCraft reader rejects Python re-zipped container even byte-identical
  content; backup itself reads fine). Restored backup = PRE-audit state. 28 text edits + 4 boxes must be
  re-applied via `deckcraft-cli run --cmd-file` (sanctioned writer). CLI text commands: text.get/text.edit/
  text.select/text.insert (\n = new para)/text.exit; insert.textBox {rect, text}. Edit script: deck_edit.py
  (temp). Box script: deck_add_boxes.py (temp).
- CLI route done 28-Dec 11:19: generator gen_deck_cmds.py (temp) → deck_audit_cmds.txt (156 lines: 26 splices
  incl. 1.1→1.31 ha reconcile, 2 appends, 4 boxes) → run from backup → deliverables .deckcraft/.pptx/_landscape.pdf.
  Shape ids are SLIDE-scoped (slide.go before each group). insert.textBox does NOT enter edit mode: add
  text.edit={"end":true} before text.selectAll. Append offsets must use post-splice para length.
  Box geometry fixed from renders: s2 statutory → right-card void (498,272,406,114) 8pt; s6 parking → (48,462,
  864,46) 9pt; s7 fire → left-card void (56,352,404,36) 8pt; s8 product → gap (58,424,848,18) 7.5pt single para.
  All read-verified clean (dt_s2/dt_s7/dt_s8.png).
- B SITE verified vs docs/site_b_metrics.json (probe site_b_verify.mjs): terrain = 172×76 plot (1.31 ha);
  RD 6 + PTH 6 + STRIP 4 roads/paths; rows R10/R11/R20/R21 party 11/11/11/9 (hero row skips 2 bays by design)
  + GDN/WKW/APR 10 each = 40 units; hero slot clear (4 hits = boundary epsilon at x=109.225, roof/parapet
  split exactly at slot edge); AM_* amenities 86 meshes in-plot; OOB = 0.
  Deck slide 2 bullet reconciled to site SSOT: "1.31 ha (B, re-laid 28-Dec)".
  Metrics' own flags stand: 5 m lanes vs brief 6 m; green 23.4% vs 35% target at 1.31 ha.

## R21–R23 (28-Dec, user rulings) — expansion + rebuilds
- Site expansion (user ruling: built zone = 60% of total): PLOT_D 76→96.6 (north green buffer +
  entry drive PTH_06). Metrics: 1.66 ha; built (massing+paved) 9976.7/16615.2 = 60.05%; green 39.0%.
  Deck slide 2 bullet + coverage para reconciled to these figures.
- B row rebuild to new-B language (site_b_build.py): row-slab roof/PARA replaced by per-unit cap
  (overhang 0.45, wood fascia band, gravel inset); slot-adjacent caps clamp at hero slot face;
  per-unit private entry-side yard (YD_LAWN/YD_PATIO/YD_HEDGE) on both rows, hero bay skipped.
  Probe: OOB 0; slot hits = face-exact epsilon only. GLB r23 exported.
- A bug (user: "can't fit a single unit / can't fit 40"): facade modules instanced only floors 1–4
  (range(1,N_FL)) + full-width lobby glass band ⇒ model showed 32 units. Fixed: range(N_FL), lobby
  band removed ⇒ 40 units on facade (5 fl × 4 × 2 blocks). Module 12.6×9 = 113.4 plate exact;
  note schedule footprint_ext_m is a DICT ({w,d}) so site_a_build's len==2 guard falls back to the
  same hardcoded 12.60×9.00 (latent, harmless today). GLB r22 exported; aerial read-verified.
- Deck deliverables updated from deck_test (dt2 renders s2/s7/s8 read clean): .deckcraft + .pptx +
  _landscape.pdf re-exported 28-Dec ~11:40.

Source: `Costa_Rica_40Unit_Dossier_Corrections_Audit.pdf` (user attachment, 6 pp, extracted via pypdf to
`%TEMP%\opencode\pdf_extract_out.txt`). Target: 9-page cost deck `deliverables/cost_comparison_A_vs_B.pptx`
(+ `.deckcraft` source). FX ₡445/USD. Audit = register only; we apply corrections to the deck.

## Core defect (drives ~6 corrections)
- B base capital updated to ₡3,504.2M ($7.87M) on pp.3–4, but downstream metrics/delta/IVA/conclusion still use
  superseded ₡2,498.0M ($5.61M). Reverses which option is cheaper. ADOPT ₡3,504.2M as B base (deck's own update).

## §1 Mathematical/textual corrections
| Loc | Severity | Fix |
|---|---|---|
| p1+p3 net m² | CRITICAL | "A: 4,000 m² net (40×100) \| B: 5,148 m² net (40×128.7)" (p2/p3 already imply 5,148) |
| p1 header | EDITORIAL | remove duplicate "40 HOMES · A 100²" layer; clean overlap |
| p3 delta card | CRITICAL | B=₡3,504.2M ⇒ A ₡3,433.6M ($7.72M) is −2.0% (−₡70.6M/−$0.16M) cheaper; (old-B branch +37.5% no longer used) |
| p3 per-home | CRITICAL | B @3,504.2 = ₡87.61M ($196.87k)/home > A ₡85.84M ($192.89k); old B ₡62.45M ($140.3k) dropped |
| p3 narrative | CRITICAL | B is NOT lower-capital route ($7.87M vs A $7.72M); still cheaper per gross m² ($817 vs $985) and per net m² ($1,529 vs $1,929, units 28.7% larger) |
| p3+p6 parking USD | HIGH | ₡260.0M ÷ 445 = $0.58M ($584,270), not $0.38M; delta $1.85M−$0.58M=$1.27M |
| p5 vs p6 parking CRC | HIGH | label p5 direct hard cost (₡785.0M vs ₡130.9M), p6 all-in burdened (₡825.0M vs ₡260.0M), or align BOQ cut |
| p3+p7 B gross area | HIGH | 5,148/0.813=6,332 gross resid; +40 garages (30–36 m²) = 7,532–7,772; 9,630 leaves 1,858–2,098 unaccounted — verify amenity/terrace inclusion |
| p7 seismic | HIGH | "RGS-02" → Código Sísmico de Costa Rica (CSCR-2010, Rev. 2014), CFIA |
| p8 IVA | CRITICAL | B illustration used superseded total (2,822.6/1.13=2,497.9); correct: 3,504.2×1.13 = ₡3,959.7M ($8.90M). A ₡3,880M ($8.72M) ok. Note: CFIA fees+construction carry 13% IVA; permits/stamp/land-transfer do NOT |
| p9 CCSS | EDITORIAL | indices = INEC (Índices de Precios de la Construcción) + CCC; CCSS = employer social charges ~26.67% payroll |

## §2 Missing cost categories (add explicit allowances)
1. PTAR (package aerobic/activated-sludge + MINAE/MoH discharge permit + outfall): $140k–260k (₡62M–116M)
2. Stormwater detention/laminación (SETENA/municipal): $65k–140k (₡29M–62M)
3. Potable storage/pumping + fire protection (AyA/ASADA + Bomberos Reglamento; A higher ≥4 storeys NFPA): $110k–220k
4. Electrical grid upgrade + MT interconnection (ICE/CNFL/ESPH/JASEC; 40 meters B vs central room A): $90k–175k (₡40M–78M)
5. SETENA viability + studies (D1/PGA or EsIA, hydrogeo, percolation, traffic, archaeology + bond): $35k–75k (₡15.5M–33.5M)
6. Statutory municipal/institutional fees: license ≤1.0% CFIA value (Ley 4240 Art.70) + CFIA stamps 0.25–0.35% + INS RT 3.5–5.5% payroll ≈ 1.5–2.2% of direct cost (₡45M–70M / $100k–157k)
7. Condominium legal + topography (Ley 7933 escritura, plano catastrado, finca filial, Registro stamps): $30k–55k (₡13.5M–24.5M)
8. Perimeter security/guardhouse (INVU >30 dwellings or 3,500 m²): $55k–110k (₡24.5M–49M)

## §3 Zoning/regulatory
- B coverage: footprint ~97.4 m²/unit (64.4 living + 33 garage) ×40 = 3,896 m² roofed (35.4% of 11,000 m²);
  + pavilion/gym/ranchos ~400 + roads 2,800–3,200 (6–7 m two-way) + 8 visitor stalls ~250 ⇒ impervious
  7,350–7,750 m² (67–70%). INVU caps 75%, GAM municipalities 50–60% (15–30% aquifer/low-density).
  FIX: assume B site 1.35–1.50 ha (or verify zone ≥70% + permeable pavers).
- Open space: reserve 1,100–1,200 m² contiguous green/recreation outside ROW (Ley 7933; 10% or 10–20 m²/unit).
- Parking: stalls ≥5.50×2.60 m (14.3 m²), 6.0 m two-way aisles, structured 28–32 m²/stall gross, ramps ≤15%;
  Ley 7600 accessible 3.30 m (2.50+1.20 aisle) × 5.50, shortest route. p6: 88 stalls @25–30 m²; podium 2,240 m² (25.5).
- Fire/height (A, 4–5 storeys ~13–16 m > 8 m): pressurized/enclosed exit stairs (INVU), NFPA 13R/13 + Class I
  standpipes (Bomberos Reg., DE 37615-MP); street-frontage cap 1.5× road width; aviation height near SJO.

## §4 Feasibility corrections
- Net-to-gross: A claimed 80% → 73–76% realistic (2 elevators + 2 fire stairs + corridors) ⇒ gross residential
  5,000 → 5,260–5,480 m². B claimed 81.3% → townhome standard 88–92%; fix area definitions (garages/terraces/
  structural walls classified consistently).
- CFIA fees (DE 18636-MOPT Art.5.C): tiered discount (100/60/50/30/20%) applies only to plans 4% + budget
  0.5–1% + scheduling 1% (=5.5–6.0% unit 1 → ~1.1–1.2% by unit 5); studies 0.5% + anteproyecto 1% + inspection
  3% + tech direction 5% get NO discount. B blended ≈10.8–11.5% (not ~6%); A ≈14.0–14.5%.
- Unit mix: 100 m² apt = large 3-bed (std 2-bed/2-bath 65–80 m²); 128.7 m² townhome (+33 garage ≈162 built) =
  std 3-bed family townhome. Townhomes: 10–18% $/m² premium + faster presale velocity (family buyers);
  apts need more upfront capital (shared podium, no easy phasing). Add revenue/m² + absorption to model.
- Phasing: A podium = full structure + core infra before first units ⇒ peak equity + loan interest;
  B horizontal phasing (2×20) recycles phase-1 proceeds.
- FX: model symmetric ±10% (p8 has only colón −10% depreciation +₡110–170M); separate USD items
  (finishes/elevators/MEP) from CRC items (labor/concrete); colón appreciation compresses USD margins.

## §5 References (append/verify list)
1. CFIA Arancel: DE 18636-MOPT Arts.3,4,5.C (cfia.or.cr PDF)
2. IVA 13%: Ley 9635 reformed Ley 9887 Transitorio V/V bis (full 13% from 2023-09-01) — hacienda.go.cr
3. CSCR-2010 (4th ed., Rev. 2014) — codigosismico.or.cr
4. INVU Reglamento de Construcciones cap. XVIII (parking 5.50×2.60, ramp ≤15%, >8 m stairs, >30 units guardhouse) — invo.go.cr
5. Ley 7933 + DE 32303-MIVAH-MEIC-TUR (condominium) — SINALEVI
6. Ley 4240 Art.70 (municipal ≤1.0% permit tax) — SINALEVI
7. Ley 7600 + DE 26831-MP (accessibility)
8. Ley 8228 + DE 37615-MP (fire, NFPA 13/13R/14/72)
9. SETENA: DE 31849-MINAE-S-MOPT-MAG-MEIC (D1/EsIA thresholds)
10. Indices: INEC Índices de Precios de la Construcción; CCC bulletins; Acunaiyp Guía de Costos 2025

## Status
- [x] PDF extracted (pypdf, 6 pp)
- [ ] locate deck source (.pptx vs .deckcraft vs spec md) + how it was built
- [ ] apply §1 corrections
- [ ] apply §2 allowances
- [ ] apply §3/§4 text+numbers
- [ ] re-export, read-verify pages
- NOTE: p8 IVA A figure ₡3,880M consistent with 3,433.6×1.13=3,880.0 ✓
