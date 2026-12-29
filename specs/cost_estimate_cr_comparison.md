# Costa Rica 40-Unit Development — Cost Estimate Comparison
## Option A (apartments + structured parking) vs Option B (townhomes + attached garages)

**Prepared:** 27-Dec-2026 · **Status:** Order-of-magnitude planning estimate (Class 5 / feasibility grade), NOT a tender quote.
**Companion files:** `specs/boq_opt_A.csv`, `specs/boq_opt_B.csv` (line-level detail; totals reconcile exactly with this document — TOTAL = sum of sections 01–09; generator `scripts/rebuild_cost_model.py`).
**28-Dec-2026 COST CORRECTION (current totals):** (1) Option A elevators ₡75/85/100M per lift × 2; structured-parking rate ₡8.6/11.2/15.0M per stall × 80, podium footprint 2,500–2,820 m² (midpoint 2,660 m²); (2) Option B garages ₡7.5/8.25/9.0M per unit × 40 (₡3.75/4.125/4.50M per space); B garages counted physically at 67.8 m²/unit (2,712 m² for 40) in the gross built-area denominator (B built 9,634 m²); (3) explicit B utility lines: 40 individual water connections (B-06.04, ₡14/18/26M), 40 individual electrical connections (B-06.05, ₡16/24/36M), internal MV distribution (B-06.06, ₡15/25/40M); B permits ₡10/15/30M; (4) statutory & infrastructure allowances (§08, Base ₡370.0M both options) folded into the primary totals; (5) 13% IVA (non-creditable under a traspaso-sale exit) added as section 09 on construction (01–05) + CFIA design + technical direction; (6) CFIA design 7.5% (A) / 6% (B) and direction 3%/5%/5% recomputed on the corrected hard costs, contingency 8%/10%/12% likewise; (7) aviation height cap for A: DGAC OLS 12–15 m (3–4 storeys) if near Alajuela/SJO, replacing the 1.5× road-width rule. **Earlier re-baselines retained:** R16 — USER RULING 40 units; Option B on measured hero-B SSOT (40 × 128.7 m² net, 81.3% measured gross efficiency, locked plot 19,717.6 m² = 196.0 × 100.6 m). R18 — Option A on measured hero-A lock (40 × 100.3 m² net, 113.40 m² plate/unit → 4,536 m² gross residential @ 88.4% measured efficiency). **(8) HONEST AREA BASIS (28-Dec-2026):** every space belonging to each option is listed as interior (net) / enclosed garage / exterior, and the **headline per-m²** divides all-in Base cost by **total private area** — A **139.3 m²/home** = 100.3 interior net + 39.0 exterior terrace (40 homes: 5,572 m²); B **252.8 m²/home** = 128.74 interior net + 67.80 enclosed garage + 56.24 exterior (19.44 green corridor + 36.80 backyard; 40 homes: 10,111.2 m²). Interior net and gross built area (B **9,634 m²** incl. 2,712 m² garages) are secondary rows. Cost totals are unchanged.

> **HONESTY LEGEND**
> - **[VERIFIED – source, URL, date]** = benchmark tied to a citable public source retrieved on the stated date.
> - **[ASSUMPTION - VERIFY LOCALLY]** = planner estimate with no citable CR source; must be confirmed with local quotes, surveys and the municipality before any commitment.
> - **All figures INCLUDE statutory & infrastructure allowances (§08) and 13% IVA (non-creditable; traspaso exit)** and are **exclusive of land, financing, marketing, loose furniture (gym equipment allowance included) and exit costs** (1.5% impuesto de traspaso + ≈1.0–1.25% registry stamps/legal on selling 40 units), unless stated otherwise.
> - **No municipal permit fees, soil-test results or supplier quotes are fabricated anywhere in this document.** Where none could be verified, a flagged range is given instead.

---

## Executive summary

| Metric | **Option A — Apartments (4–5 storeys, structured podium parking)** | **Option B — Townhomes (2 storeys, attached garages)** |
|---|---|---|
| Program — honest areas | 40 units × **139.3 m² total private** (100.3 interior net + 39.0 exterior terrace) = **5,572 m²**; interior net 4,012 m² → **4,536 m² gross residential** @ 88.4% measured efficiency (R18 lock) | 40 units × **252.8 m² total private** (128.74 interior net + 67.80 enclosed garage + 56.24 exterior: 19.44 green corridor + 36.80 backyard) = **10,111.2 m²**; interior net 5,149.6 m² → **6,332 m² gross residential** @ 81.3% measured efficiency (R16 measured) |
| Parking | 88 spaces (80 resident + 8 visitor/ADA), structured podium base case | 88 spaces (80 attached 2/unit + 8 visitor/ADA surface) |
| **Total — Low** | **₡3,205.0M ≈ $7.20M** | **₡3,344.55M ≈ $7.52M** |
| **Total — Base** | **₡4,380.0M ≈ $9.84M** | **₡4,596.23M ≈ $10.33M** |
| **Total — High** | **₡6,066.66M ≈ $13.63M** | **₡6,263.99M ≈ $14.08M** |
| Statutory & infra allowances (§08, Base) | ₡370.0M (Low 291.5M / High 531.0M) | ₡370.0M (Low 278.5M / High 518.0M) |
| IVA 13%, non-creditable (§09, Base) | ₡425.02M ≈ $0.96M (Low 313.38M / High 577.19M) | ₡441.57M ≈ $0.99M (Low 325.28M / High 589.46M) |
| **All-in per m² total private (Base — headline)** | **$1,766/m²** (₡109.50M ÷ 139.3 m²; 40-home total 5,572 m²) | **$1,022/m²** (₡114.91M ÷ 252.78 m²; 40-home total 10,111.2 m²) — **B −42%** |
| All-in per interior net m² (Base, secondary) | $2,453/m² | $2,006/m² (−18%) |
| $/m² gross built area (Base, secondary) | **$1,264/m²** (7,786 m² built) | **$1,072/m²** (9,634 m² built = 6,332 residential + 2,712 garages @ 67.8 m²/unit + 220 visitor + 370 amenity) |
| All-in per unit, excl. land (Base) | ₡109.50M ≈ **$246,067** | ₡114.91M ≈ **$258,215** (unit 81% larger total private: 252.8 vs 139.3 m²; 28% larger interior net: 128.7 vs 100.3 m²) |
| **Parking cost (Base)** | **₡921.0M ≈ $2.07M** (₡10.47M/space all-in) | **₡342.0M ≈ $0.77M** (₡3.89M/space all-in) |
| **Parking delta** | **A costs ≈ ₡579.0M (≈ $1.30M) more than B for the same 88-space count** (Low ₡395.0M / $0.89M · High ₡884.0M / $1.99M) | |
| Base-case gap | **A is ≈ ₡216.2M (≈ $0.49M, −4.7%) LESS expensive than B at Base — B's units are 81% larger total private (28% larger interior net); B wins per m² total private (−42%), per interior net m² (−18.2%), per gross built m² (−15%, $1,072 vs $1,264) and per parking space** | |

**Read of the comparison (40 units both, honest-area basis, 28-Dec-2026).** On A's measured R18 program A is the **lower-capital total: −4.7% under B at Base** (₡4,380.0M vs ₡4,596.23M), because its units are smaller: 139.3 m² total private vs 252.8 m² for B (100.3 vs 128.7 m² interior net). Measured on what a buyer actually gets, B wins on every area basis: **42% less per m² of total private area** ($1,022 vs $1,766; 40-home totals 10,111.2 vs 5,572 m²), 18.2% less per interior net m² ($2,006 vs $2,453), 15% less per gross built m² ($1,072 vs $1,264, with B's 2,712 m² of garages counted physically at 67.8 m²/unit), and per parking space (₡3.89M vs ₡10.47M); B also wins on structural simplicity (no elevators, no deck, 2-storey confined masonry, CFIA repeated-design discount). A's premium buys vertical living and a shared podium; its total is still dominated by the parking decision (see §A-8). Totals include statutory allowances (§08) and 13% IVA (§09, non-creditable); neither includes land, financing, marketing or exit costs. Basis note: A's interior net includes its 10.9 m²/unit internal corridor; B's interior net excludes its 19.44 m² exterior green corridor (listed as exterior private area) — the per-interior-net-m² comparison carries that difference (flagged, §0.2).

**FX used throughout:** ₡445/USD (planning rate; see §0.3).

---

## 0) Basis & assumptions (shared by both options)

### 0.1 Program and site
- Option A (R18 re-baseline): **40 units × 100.3 m² interior net = 4,012 m²** (hero-A R18 SSOT measured; the 10.92 m²/unit internal corridor is inside interior net). **Plus an exterior terrace of 39.0 m²/unit** (clear 12.20 × 3.20 = 39.04 → 39.0) → **139.3 m² total private per home, 5,572 m² for 40 homes**.
- Option B (R16 re-baseline): **40 units × 128.74 m² interior net** (GF 34.87 + UF 93.87; 5,149.6 m² for 40) **+ 67.80 m² enclosed garage (2,712 m²) + 56.24 m² exterior private area** (19.44 m² green corridor + 36.80 m² backyard; 2,249.6 m²) → **252.78 m² total private per home (reported 252.8), 10,111.2 m² for 40 homes** (hero-B SSOT; USER RULING 40 units).
- **Coverage flag (R18/R34):** 40 unit plates at 113.40 m² = 4,536 m² built plate = **37.8% of the 1.2 ha site** — above a 35% ground-coverage cap if the plates were laid out at grade; feasible only as the 5-storey double-loaded stack (R34 stack ground coverage = 2 bars 33.0 × 19.8 = 1,306.8 m² = 10.9% before parking/roads; bars carry a 1.8 m cross hall at the unit seam + 1.8 m central corridor + 6 m end core, so unit gross 4,536 m² sits on a 653.4 m² plate per block-floor). Site re-layout is owned by the site agent; **flagged, not resolved here**.
- Shared amenity program (identical in both BOQs): pool with open-air ranchos/gazebos, dog park, gym, coworking pavilion, landscaping/green areas.
- **Site area [ASSUMPTION - VERIFY LOCALLY]:** Option A on **1.2 ha (12,000 m², 150 × 80 m)**; Option B on the locked **19,717.6 m² plot (1.97 ha, 196.0 × 100.6 m** — expanded south 4 m for the rear amenity strip, site_b_metrics R60). Typical Costa Rica development sites run 0.8–1.5 ha; the actual parcel, its cantón and its topography must be confirmed. Everything earthworks-related scales with this.
- Road lengths [ASSUMPTION - VERIFY LOCALLY]: A ≈ 400 m of 6 m-wide roads; **measured paving 4,060 m²** (R60: 6 m lanes + courts + pool deck + paths + 1.5 m lane sidewalks). B ≈ 700 m of loop roadways; **measured paving 7,596 m²** (R60: 6 m lanes + continuous 1.5 m sidewalk + courts + 8-stall visitor row + pool deck + expanded south strip).
- **Area basis — headline (what a buyer gets):** every space belonging to each option is listed as interior (net) / enclosed garage / exterior, and the headline $/m² divides the all-in Base cost by **total private area**. Per home: A **139.3 m²** = 100.3 interior net + 39.0 exterior terrace; B **252.8 m²** = 128.7 interior net + 67.8 enclosed garage + 56.2 exterior. 40-home totals: A interior 4,012 + terrace 1,560 = **5,572 m²**; B interior 5,149.6 + garage 2,712 + exterior 2,249.6 = **10,111.2 m²**. (B exterior = green corridor 777.6 + backyard 1,472.0.) Headline: A $246,067 ÷ 139.3 = **$1,766/m²**; B $258,215 ÷ 252.78 = **$1,022/m²**. Interior net and gross built area are carried as secondary per-m² rows.
- **Gross built area (denominator for $/m² gross, Base):** A **7,786 m²** = residential 4,536 + podium parking 2,660 (midpoint of 2,500–2,820 m²) + visitor stalls 220 + amenity buildings 370 (gym 120 + coworking 130 + rancho 120). B **9,634 m²** = residential 6,332 + garages **2,712** (40 × 67.8 m²/unit physical) + visitor stalls 220 + amenity buildings 370.

### 0.2 Gross-up efficiency (net → gross)
- **Option A: 88.4% efficiency (MEASURED, R18)** → 4,536 m² gross residential = 40 × 113.40 m² plate (100.3 interior net + 13.10 wall gross-up: 4.62 partitions + 8.48 exterior wall area). Supersedes the 80% assumption. The 39.0 m² terrace is exterior deck outside the gross residential plate (envelope 105.0 interior + 39.0 terrace = 144.0 m² total built + deck per home). Basis difference vs B flagged: A's interior net includes its internal corridor (10.92 m²/unit), B's interior net excludes its 19.44 m² corridor (which is exterior private area, not common). [MEASURED – hero_a_room_schedule.json + hu_a_geo.json]
- **Option B: 81.3% efficiency (MEASURED, R16)** → 6,332 m² gross residential (158.3 m²/unit = 128.7 interior net + 19.44 corridor + wall gross-up; supersedes the 93% assumption — the hero-B plan carries a real circulation corridor, so the old "minimal internal circulation" basis was wrong). Garages costed separately (B-03) and counted at their full physical **2,712 m² (40 × 67.8 m²/unit)** in the gross built-area denominator → B built 9,634 m². [MEASURED – hero_b_room_schedule.json]

### 0.3 Exchange rate
- **Planning rate: ₡445/USD.**
- [VERIFIED – BCCR reference indicators, accessed 27-Dec-2026]: BCCR reference band mid-December 2026 ≈ ₡439.9–441.0 (buy) / ₡445.4–446.6 (sell) — https://sdd.bccr.fi.cr/es/IndicadoresEconomicos/Inicio/Contenedor/6 ; press summary 20-Dec-2026: ₡440.10 buy / ₡445.81 sell — https://noticiascostarica.cr/tipo-de-cambio ; XE mid-market 443.24 on 26-Dec-2026 — https://www.xe.com/en-us/currencyconverter/convert/?Amount=1&From=USD&To=CRC .
- Sensitivity: a 10% colón depreciation adds roughly 4–6% to hard costs (imported content: steel, aluminum, sanitaryware, lifts, appliances) ≈ +₡110–170M (A) / +₡80–120M (B). [ASSUMPTION - VERIFY LOCALLY on import content]

### 0.4 Price environment (why Base assumes ~flat escalation)
- [VERIFIED – INEC, accessed 27-Dec-2026]: INEC's monthly Construction Price Index (edificios y vivienda de interés social, base feb-2012) showed **−1.32% interannual in Feb-2025** (https://inec.cr/noticias/principales-indices-precios-la-construccion-aumentan-durante-febrero-2025) and a near-flat social-interest housing index in late 2026 (101,341 → 101,189, −0.15% m/m; https://stinecdtiprod01.blob.core.windows.net/inec/admin.inec.cr/2026-12/anEconomIPCONS112026-01.pdf). Index tables: https://estadisticas.inec.cr/es/anuario-estadistico/cuadro-6-costa-rica-indices-de-precios-para-la-construccion-de-edificios-y
- [VERIFIED – UCR "Balance y tendencias del sector vivienda 2025", 2026]: building price index still negative interannually (−1.4%, citing INEC 2026b); BCCR publishes the IPi-CTR (construction inputs index) — https://ucr.ac.cr/medios/documentos/2026/balance-y-tendencias-del-sector-vivienda-2025-6aa3156768511.pdf
- **Consequence:** Base case assumes no escalation; the High case embeds +5–8% escalation on materials/labor.

### 0.5 Published cost benchmarks used to bracket the BOQ
- [VERIFIED – Costa Rica House Builder cost guide, 2026 edition, accessed 27-Dec-2026]: construction-only ranges — económica **$900–1,200/m²**, a la medida **$1,300–1,900/m²**, lujo **$2,000–3,200/m²** (CRC conversions on the publisher's ₡460/USD planning rate) — https://costaricahousebuilder.com/es/guia-de-costos . *Scope caveat: custom single-family homes, not 40-unit repeated plans; repetition typically earns −8–20% per the same source.*
- [VERIFIED (medium confidence – industry blog) – Acunaiyp, 2025]: basic finishes **₡250,000–300,000/m²**, intermedios **₡320,000+/m²** — https://www.acunaiyp.com/post/cuanto-cuesta-construir-casa-costa-rica
- **Calibration (Base):** the BOQ residential building lands at **≈ ₡339k/m² gross** for A (category 02 ₡1,536.98M ÷ 4,536 m², R18 measured areas) and **≈ ₡348k/m² gross** for B (category 02 ₡2,202.99M ÷ 6,332 m², incl. end-unit premium effects), i.e., between the two published anchors above, reflecting 40-unit repetition. On total private area (the headline buyer-facing basis) all-in Base is **$1,766/m² for A** (₡109.50M ÷ 139.3 m²) and **$1,022/m² for B** (₡114.91M ÷ 252.78 m²). Individual rates remain [ASSUMPTION - VERIFY LOCALLY].
- **Important caveat on public unit-price tables:** the Ministerio de Hacienda / MOPT **"Manual de Valores Base Unitarios por Tipología Constructiva"** (https://www.hacienda.go.cr/docs/ManualdeValoresBaseUnitariosporTipologiaConstructiva.pdf ; MOPT record: https://repositorio.mopt.go.cr/items/714c0092-54cf-44ba-bc00-a4e0e6936b04, accessed 27-Dec-2026) is an **appraisal / tax (BBI) valuation baseline — NOT a turnkey construction quote.** It was not used to set rates; it is listed so nobody mistakes it for one.
- [VERIFIED – note on "CCSS"]: no publication under the exact name "Consejo de Costos de la Construcción (CCSS)" could be verified in the time allotted. The closest verified cost-index bodies are **INEC** (price indices, above), **BCCR** (IPi-CTR inputs index), **CFIA** (its own per-m² cost-estimation/"tasación" system: https://centrodeayuda.cfia.or.cr/hc/es/articles/115003352293-Costo-por-metro-cuadrado, accessed 27-Dec-2026) and the industry chamber **Cámara Costarricense de la Construcción (CCC)**. Treated as UNVERIFIED pending a local check.

### 0.6 Scope boundaries
**Included in every total:** construction sections 01–05, soft costs (§06, incl. CFIA design and direction fees and permits/connections allowances), contingency (§07), statutory & infrastructure allowances (§08: PTAR, stormwater detention, potable water storage/pumping/fire protection, electrical/MV interconnection, SETENA studies, municipal/institutional fees, condominium constitution & topography, guardhouse/security), and 13% IVA (§09, non-creditable; on construction 01–05 + CFIA design + technical direction).
**Excluded from every total:** land acquisition and due diligence · financing/interest · marketing and sales · loose furniture (gym equipment allowance is included) · owner's legal costs · impact fees beyond the §08 allowance · price escalation beyond the flagged cases · **exit costs** (1.5% impuesto de traspaso + ≈1.0–1.25% registry stamps/legal on selling 40 units — noted as a row in §12 but not modeled).

---

## OPTION A — opt_A_apartments (apartment complex, structured podium parking)

### Category subtotals (CRC millions)

| # | Category | Low | Base | High |
|---|---|---:|---:|---:|
| 01 | Preliminary & earthworks | 25.0 | 38.3 | 57.2 |
| 02 | Residential building (RC frame, 4–5 storeys, incl. elevators) | 1,168.32 | 1,536.98 | 2,019.73 |
| 03 | Amenities (pool/rancho/gym/coworking/dog park/landscape) | 163.5 | 234.8 | 349.2 |
| 04 | Site works (roads, lighting, drainage, gate, visitor stalls) | 121.72 | 175.02 | 260.44 |
| 05 | Parking (structured podium, 80 stalls + excavation) | 703.0 | 921.0 | 1,260.0 |
| 06 | Soft costs (CFIA design 7.5% + direction 3%/5%/5% + permits allowance) | 244.06 | 388.26 | 538.32 |
| 07 | Contingency (8/10/12% of hard cost) | 174.52 | 290.61 | 473.59 |
| 08 | Statutory utilities & site infrastructure (audit §2, 8 allowances) | 291.5 | 370.0 | 531.0 |
| 09 | IVA 13% (non-creditable; traspaso exit) | 313.38 | 425.02 | 577.19 |
| | **Hard cost subtotal (01–05)** | **2,181.54** | **2,906.10** | **3,946.57** |
| | **TOTAL (incl. §08 and IVA; excl. land, financing, marketing, exit costs)** | **3,205.0** | **4,380.0** | **6,066.66** |
| | **TOTAL in USD @ ₡445** | **$7.20M** | **$9.84M** | **$13.63M** |

### A-1) Preliminary / earthworks + retaining walls — ₡25.0M / 38.3M / 57.2M
Clearing 12,000 m², earthworks ~9,000 m³, retaining walls ~350 m² face (BOQ A-01.01–01.03). All [ASSUMPTION - VERIFY LOCALLY]: volumes depend on the topographic survey and geotechnical report, neither of which exists yet. A steep-site variant would push this category past the High case.

### A-2) Structure — RC frame + shear-wall cores, 4–5 storeys (BOQ A-02.01–02.03, A-02.09)
- Foundations ₡34–60k/m², RC frame (columns/beams/slabs/cores/stairs) ₡58–98k/m² on 4,536 m² gross (R18 measured), infill masonry ₡20–38k/m². Seismic design per Costa Rica's seismic code (CSCR-2010) is assumed. [ASSUMPTION - VERIFY LOCALLY]
- **No piles assumed.** If geotech shows weak soils, add ≈ ₡40–80M allowance [ASSUMPTION - VERIFY LOCALLY].
- **Elevators:** 2 units (one stretcher-sized), supply/install/certification, **₡75/85/100M each (Low/Base/High ≈ $170k/$191k/$225k)** → ₡150.0M / 170.0M / 200.0M (BOQ A-02.09). No citable CR public price — bracket against supplier quotes [ASSUMPTION - VERIFY LOCALLY].
- Chosen over confined masonry because 4–5 storeys + podium parking calls for the ductile RC frame/shear-wall system; confined masonry is uneconomic above ~3 storeys.
- **Fire & height:** at 4–5 storeys (≈13–16 m, above the 8 m threshold) pressurized or enclosed stairs (INVU) + NFPA 13R sprinklers and Class I standpipes (DE 37615-MP) apply; **if the site is near Alajuela/SJO, the DGAC OLS aviation height cap of 12–15 m (3–4 storeys) applies regardless of municipal zoning.**

### A-3) Envelope (BOQ A-02.04, A-02.05)
Roof/terraces ~1,300 m² with waterproofing (₡20–40k/m²) — stack footprint ≈ 4,536/4.5 ≈ 1,008 m² plus partial terraces; aluminum glazing + external carpentry ~820 m² openings (₡26–50k/m²) ≈ 18% of gross. The 40 private apartment terraces (39.0 m² each = 1,560 m² exterior) are deck-finish scope outside the 4,536 m² residential gross and sit inside the headline total private area. [ASSUMPTION - VERIFY LOCALLY]

### A-4) Interior finishes (BOQ A-02.06, A-02.08)
Mid-grade package on 4,012 m² net (₡66–118k/m²) + common areas on ~524 m² (₡26–52k/m²; = gross 4,536 − net 4,012). Bracketed by the published ranges in §0.5. [ASSUMPTION - VERIFY LOCALLY]

### A-5) MEP allowances (BOQ A-02.07)
Sanitary/electrical/low-current on 4,012 m² net (₡46–84k/m²), incl. water-heater and split-A/C pre-install allowances; no central A/C modeled. [ASSUMPTION - VERIFY LOCALLY]

### A-6) Amenities (BOQ A-03.01–03.07) — ₡163.5M / 234.8M / 349.2M
Pool ≈300 m² water surface (shell, hydraulics, deck, fence); rancho/gazebos ≈120 m²; gym pavilion ≈120 m² + equipment allowance; coworking/lounge ≈130 m² fit-out + furniture; dog park ≈200 m²; landscaping ≈2,500 m² with irrigation. Areas are program assumptions [ASSUMPTION - VERIFY LOCALLY]; identical program priced in Option B for comparability.

### A-7) Site works (BOQ A-04.01–04.05) — ₡121.72M / 175.02M / 260.44M
Roads/paving 4,060 m² measured (site_a_metrics R60: 6 m lanes + courts + pool deck + paths + 1.5 m lane sidewalks added for parity with B), exterior lighting, storm drainage with separators, perimeter/gate/access control, and 8 surface visitor/ADA stalls. [ASSUMPTION - VERIFY LOCALLY]

### A-8) Parking — variants costed, base case chosen

| Variant | Rate per stall | Total for 88 spaces | Land footprint | Notes |
|---|---|---|---|---|
| Surface lot | ₡4.5–7M | ≈ ₡484M (₡5.5M × 88) ≈ $1.09M | 2,200–2,640 m² (@25–30 m²/stall) | Cheapest; consumes the most buildable land; heat-island and shading issues; conflicts with amenity/green program on a tight site |
| **Structured podium/deck (BASE CASE)** | **₡8.6/11.2/15.0M** (80 resident stalls) + ₡3.5/5.0/7.5M (8 surface visitor stalls) + excavation allowance ₡15/25/60M | **≈ ₡921.0M ≈ $2.07M** = ₡10.47M/space all-in (Low 703.0M / High 1,260.0M) | **2,500–2,820 m² podium footprint** (midpoint 2,660 m² used in gross-area denominator; 2 levels; 28–32 m² gross per stall + ramps + accessible circulation) + small surface visitor area | Recycles ground plane under/beside buildings for landscape and circulation; stiff low-rise massing suits seismic design |
| Underground | ₡18–30M | ≈ ₡2,112M ≈ $4.75M + deep-excavation risk | minimal | Deep excavation, dewatering and shoring in seismic terrain; water table unknown [ASSUMPTION - VERIFY LOCALLY]. Order-of-magnitude anchor only: Parque La Merced, San José — 3 levels, ≈US$12M (https://observador.cr/parque-la-merced-tendra-parqueo-subterraneo-de-3-pisos-y-costara-12-millones, capacity not stated in the article) |

**Why structured/podium is the Base case:** on an assumed ~1.2 ha site the program must fit 40 units + pool/amenities + ~2,500 m² green + roadways. A surface lot would eat 2,200–2,640 m² of the most usable ground; a podium under/beside the buildings returns that plane to the amenity and green program, and the brief's land-tightness points the same way. Underground is ≈2.3× the Base parking cost with real geotechnical risk and is rejected for the base case. **If the real parcel proves larger/flatter than assumed, surface parking saves ≈ ₡437M vs the Base parking case** — the largest single lever in Option A. Stalls ≥ 5.50 × 2.60 m with 6.0 m two-way aisles; ramps ≤ 15%; accessible stalls 3.30 m (2.50 + 1.20 aisle) × 5.50 m on the shortest route. No citable CR public per-stall price was found; all rates are [ASSUMPTION - VERIFY LOCALLY], bracketed as above.

### A-9) Soft costs (BOQ A-06.01–06.03) — ₡244.06M / 388.26M / 538.32M
- **Design package [VERIFIED – CFIA arancel]:** Decreto N.° 18636-MOPT (La Gaceta N.° 225 del 25/11/1988) sets **minimum** fees as % of construction cost: estudios preliminares 0.5%, anteproyecto 1%, planos y especificaciones 4%, presupuesto detallado 1%, programación 1% (= 7.5% package here) → ₡163.62M / 217.96M / 295.99M on hard cost ₡2,181.54M / 2,906.10M / 3,946.57M. Source PDF: https://cfia.or.cr/site/wp-content/uploads/2024/pdf/descargas/reglamentos/ejercicio/arancel-de-servicios-profesionales-de-consultoria-para-edificaciones.pdf ; independently cross-checked 12/10/2026: https://cimenta.io/documentacion/arancel-honorarios-cfia . Repeated designs earn reductions (Art. 5C: 100/60/50/30/20% per extra unit) — modest for stacked apartment plans, larger for repeated unit prototypes.
- **Construction-phase direction [VERIFIED – same arancel]:** dirección técnica ≥5% of final cost; inspección ≥3% (Low case = inspection only 3%; Base/High = 5%) → ₡65.45M / 145.31M / 197.33M.
- **Permits/connections allowance [ASSUMPTION - VERIFY LOCALLY]:** ₡15M / 25M / 45M lump sum covering municipal permit fees (which vary by cantón as a % of declared construction value — no fixed citable national fee exists), CFIA seals/stamps, SETENA if triggered, AyA/ICE connections (shared risers / central meter banks), topographic and geotechnical surveys. **Do not treat as a quote.**
- These are **legal minima**; market fees for a 40-unit complex can exceed them — flagged, not fabricated.

### A-10) Contingency (BOQ A-07.01)
8% / 10% / 12% of hard cost (₡2,181.54M / 2,906.10M / 3,946.57M) → ₡174.52M / 290.61M / 473.59M. Covers design development, site conditions and the flagged geotech/parking risks.

### A-11) Statutory allowances (§08) & IVA treatment (§09) — see shared §11 below and the §08 register.

---

## OPTION B — opt_B_condo_attached_parking (townhome rows, attached garages)

### Category subtotals (CRC millions)

| # | Category | Low | Base | High |
|---|---|---:|---:|---:|
| 01 | Preliminary & earthworks | 29.68 | 45.13 | 66.89 |
| 02 | Townhome rows (confined masonry, 2 storeys, incl. end-unit premium) | 1,630.2 | 2,202.99 | 2,947.59 |
| 03 | Attached parking (garages per unit + private drives) | 308.0 | 342.0 | 376.0 |
| 04 | Amenities (identical program to A) | 163.5 | 234.8 | 349.2 |
| 05 | Site works & visitor parking | 164.15 | 235.13 | 345.3 |
| 06 | Soft costs (CFIA design ≈6% w/ repeated-design discount + direction + permits + utility connections + MV) | 261.6 | 418.61 | 581.35 |
| 07 | Contingency (8/10/12% of hard cost) | 183.64 | 306.01 | 490.2 |
| 08 | Statutory utilities & site infrastructure (audit §2, 8 allowances) | 278.5 | 370.0 | 518.0 |
| 09 | IVA 13% (non-creditable; traspaso exit) | 325.28 | 441.57 | 589.46 |
| | **Hard cost subtotal (01–05)** | **2,295.53** | **3,060.06** | **4,084.98** |
| | **TOTAL (incl. §08 and IVA; excl. land, financing, marketing, exit costs)** | **3,344.55** | **4,596.23** | **6,263.99** |
| | **TOTAL in USD @ ₡445** | **$7.52M** | **$10.33M** | **$14.08M** |

### B-1) Preliminary / earthworks + retaining walls — ₡29.68M / 45.13M / 66.89M
Clearing on the locked 19,717.6 m² plot (196.0 × 100.6 m, site_b_metrics R60 — expanded south 4 m for the rear amenity strip; BOQ B-01.01 clears 19,700 m²), earthworks ~7,200 m³ with terrace grading for rows, retaining walls ~250 m² face (BOQ B-01.01–01.03). [ASSUMPTION - VERIFY LOCALLY] — same geotech caveat as A.

### B-2) Structure — confined masonry rows, 2 storeys (BOQ B-02.01–02.08)
- **Mampostería confinada** (confined columns + bond beams) on 6,332 m² gross (R16 measured): foundations ₡26–48k/m², structure ₡40–70k/m², floor slabs + roof ₡42–74k/m², envelope ₡22–40k/m². Seismic design per CSCR-2010. [ASSUMPTION - VERIFY LOCALLY]
- **Roof spans ≈6–7 m** between row walls; a light-gauge metal roof + insulated terrace alternative would shift the slab/roof rate. [ASSUMPTION - VERIFY LOCALLY]
- **Party walls vs end units:** 4 rows × 10 units → 32 mid-row units share 2 party walls, **8 end units** share 1. End units carry a premium (extra exposure, end garage wall, added waterproofing): ₡6–14M each → ₡48M / 72M / 112M (BOQ B-02.08). [ASSUMPTION - VERIFY LOCALLY]
- Each unit carries a real internal circulation corridor (19.44 m²) — no common corridors, no elevators — the structural savings vs Option A.

### B-3) Envelope, B-4) Finishes, B-5) MEP (BOQ B-02.04–02.07)
Envelope on 6,332 m²; glazing/openings ~1,260 m² incl. garage doors; mid-grade finishes on all 6,332 m² (all area is private — no common-area line); MEP ₡46–84k/m² with water-heater allowance, no central A/C. Same published-range brackets as A (§0.5). [ASSUMPTION - VERIFY LOCALLY]

### B-6) Amenities (BOQ B-04.01–04.07) — ₡163.5M / 234.8M / 349.2M
Identical program and rates to Option A (pool + ranchos, gym + equipment, coworking, dog park, landscaping) so the comparison stays clean. [ASSUMPTION - VERIFY LOCALLY]

### B-7) Site works & visitor parking (BOQ B-05.01–05.05) — ₡164.15M / 235.13M / 345.3M
Internal shared roadways 7,596 m² paved measured (site_b_metrics R60: 6 m lanes + continuous 1.5 m lane sidewalks + courts + 8-stall visitor row + pool deck + expanded south strip; ₡91.15M / 129.13M / 182.30M), lighting, drainage, perimeter/gate, and 8 separate visitor/ADA surface stalls per the program brief. [ASSUMPTION - VERIFY LOCALLY]

### B-8) Attached parking — per unit (BOQ B-03.01–03.02) — ₡308.0M / 342.0M / 376.0M
- **2 dedicated spaces built into each unit**; hero-B measured garage 7.45 × 9.10 = 67.8 m² per unit (40 × 67.8 = 2,712 m² physical). **Rate: ₡7.5 / 8.25 / 9.0M per unit (₡3.75 / 4.125 / 4.50M per space) × 40 units = ₡300.0M / 330.0M / 360.0M** (BOQ B-03.01) + private drives/aprons ~16 m²/unit → ₡8.0M / 12.0M / 16.0M (BOQ B-03.02). [ASSUMPTION - VERIFY LOCALLY] — no citable CR public price found.
- **Gross-area counting:** garages are carried at their full physical **2,712 m² (40 × 67.8 m²/unit)** in the $/m² gross denominator (B built area 9,634 m²). The earlier 33 m²/unit classification (1,320 m², B built 8,242 m²) is retired: the buyer gets the whole 67.8 m² enclosed garage, and it is listed as enclosed garage inside B's 252.8 m² total private area. [MEASURED – hero_b_room_schedule.json]
- **Per-space economics:** B delivers 88 spaces (80 attached + 8 visitor) for ≈ ₡342.0M ≈ **₡3.89M/space** Base, vs A's ≈ ₡10.47M/space — the garage is part of the dwelling envelope (simple roof + slab-on-grade) rather than a shared multi-storey structure with ramps and circulation. This is the **₡579.0M (≈$1.30M) Base-case parking delta** quoted in the executive summary (Low ₡395.0M / $0.89M · High ₡884.0M / $1.99M).

### B-9) Soft costs (BOQ B-06.01–06.06) — ₡261.6M / 418.61M / 581.35M
- **Design package [VERIFIED – CFIA arancel + Art. 5C]:** same decree and minima as A (§A-9), **but** identical repeated row plans qualify for the repeated-design reduction (drawings/budget/scheduling: 100% first unit, 60% second, 50% third, 30% fourth, 20% each additional). Base case uses a conservative blended **6% of hard cost** → ₡137.73M / 183.60M / 245.10M on hard ₡2,295.53M / 3,060.06M / 4,084.98M (vs A's 7.5%).
- **Direction/inspection [VERIFIED – same arancel]:** 3% (Low) / 5% (Base/High) → ₡68.87M / 153.00M / 204.25M.
- **Permits allowance [ASSUMPTION - VERIFY LOCALLY]:** ₡10M / 15M / 30M (reduced to offset the explicit utility lines below).
- **Explicit utility connections [ASSUMPTION - VERIFY LOCALLY]:** potable water — 40 individual AyA/ASADA meters, service lines and inspection fees at ₡0.35/0.45/0.65M each → ₡14M / 18M / 26M (B-06.04); electrical — 40 individual ICE meters, service drops and inspection fees at ₡0.40/0.60/0.90M each → ₡16M / 24M / 36M (B-06.05); internal medium-voltage distribution — MV backbone, pad-mounted transformer(s), duct banks → ₡15M / 25M / 40M (B-06.06). A carries shared risers / central meter banks inside its permits allowance.

### B-10) Contingency (BOQ B-07.01)
8% / 10% / 12% of hard cost (₡2,295.53M / 3,060.06M / 4,084.98M) → ₡183.64M / 306.01M / 490.20M.

### B-11) Statutory allowances (§08) & IVA treatment (§09) — see shared §11 and the §08 register.

---

## 11) Statutory allowances (§08) and IVA treatment (§09) — shared

### 11.1 Statutory utilities & site infrastructure allowances (§08, now inside the totals)
Eight allowances per option, all [ASSUMPTION - VERIFY LOCALLY], folded into the primary totals (BOQ section 08; Base case scaled so each option's §08 sums to **₡370.0M ≈ $0.83M**):

| Item | Option A Base (₡M) | Option B Base (₡M) |
|---|---:|---:|
| Wastewater treatment plant (PTAR), package aerobic/activated-sludge civil + electromechanical | 79.1 | 82.7 |
| Stormwater detention & laminación (retardo pluvial) | 40.4 | 42.3 |
| Potable water storage, pumping & fire protection | 75.6 | 62.2 |
| Electrical grid upgrade & medium-voltage interconnection | 52.4 | 54.8 |
| SETENA environmental viability & technical studies (D1/PGA or EsIA, hydrogeological, percolation) | 21.8 | 22.8 |
| Statutory municipal & institutional fees (construction license ≤1.0% CFIA-assessed value, Ley 8220, CFIA stamps) | 51.1 | 53.4 |
| Condominium legal constitution & topography (Ley 7933, plano catastrado) | 16.9 | 17.7 |
| Perimeter security, guardhouse & access control (caseta de vigilancia, INVU >30 dwellings or 3,500 m²) | 32.7 | 34.1 |
| **§08 total, Base** | **370.0** | **370.0** |
| §08 range (Low / Base / High) | 291.5 / 370.0 / 531.0 | 278.5 / 370.0 / 518.0 |

### 11.2 IVA treatment — now included in the totals (section 09)
All totals in this document **include 13% IVA as a non-creditable cost** on construction (01–05) + CFIA design package + technical direction. The rules below are [VERIFIED] unless flagged:

- **General rate 13%** on construction services since **1-Sep-2023**, when the Ley 9635 Transitorio V bis phase-in (added by Ley 9887: exemption → 4% → 8% → 13%) ended. There is **no** reduced construction rate today; budgets citing 4% describe an expired period. Source: Alegra Costa Rica guide, updated 27-Nov-2026 — https://blog.alegra.com/costa-rica/iva-servicios-profesionales-sector-construccion/ (cites Ley 6826 arts. 2, 9, 10, 11, 16, 18, 20, 21 and the Colegio de Contadores statement on materials).
- **Contracted as a single turnkey service (llave en mano):** the 13% applies to the **full contract price, materials and labor included** (same source; corroborated by oficioia.app guides and the Ciat regional study snippet: base imponible = total contract value including materials).
- **Goods vs services nuances [VERIFIED with limits]:**
  - Construction **materials and material transport: 13%** — no reduced tariff exists for them (Colegio de Contadores statement, via Alegra guide above).
  - **Equipment rental: 13%.**
  - **Own payroll labor (relación laboral): not subject to IVA** (art. 9, inc. 8) — so a "administración" (owner-built) contracting structure shrinks the taxable base versus turnkey; the Alegra worked example shows IVA of ≈9.2% of budget under administración vs 13% under turnkey.
  - **Professional fees** (architecture, engineering, topography, dirección técnica, inspección): 13% on top of the CFIA minima.
  - **Sale of the finished units:** property transfers are **not subject to IVA** — they pay the traspaso transfer tax (Ley 6999) instead (same source).
- **Credit (crédito fiscal) treatment [VERIFIED rule, project-specific flag]:** input IVA is creditable only when used in taxable (non-exempt) operations (art. 21). A developer whose exit is **traspaso sales (non-subject)** may be unable to fully credit construction IVA, turning it into cost. Prorrata rules may apply if the business mixes taxed and exempt activities. **[ASSUMPTION - VERIFY LOCALLY with a Costa Rican tax advisor before structuring contracts.]** The Base case models IVA as **non-creditable**.
- **Modeled IVA (BOQ section 09) = 13% × (hard cost 01–05 + CFIA design + technical direction).** Municipal permits, CFIA stamp fees, statutory §08 allowances and land transfer taxes are **not** in the taxable base (municipal/institutional fees are not construction services; §08 items such as permits, legal deeds and SETENA studies are not construction services).
  - **Option A:** Low ₡313.38M ($0.70M) · **Base ₡425.02M (≈$0.96M)** · High ₡577.19M ($1.30M).
  - **Option B:** Low ₡325.28M ($0.73M) · **Base ₡441.57M (≈$0.99M)** · High ₡589.46M ($1.32M).
  - The 13% is applied to the cash amounts above; an administración-vs-turnkey mix or a creditable exit structure would change the real number (creditability flagged above).
- **Exit costs — not modeled:** selling the 40 units triggers **1.5% impuesto de traspaso** plus **≈1.0–1.25% registry stamps/legal** on the transfer value (not carried in any total or in IVA §09).
- Historical context [VERIFIED]: CCC/Carvajal (2020) reported CFIA/CCC estimates that the IVA phase-in added up to ~9% to final building prices — https://www.carvajalcr.com/impuestos-iva-en-construccion.html (accessed 27-Dec-2026).

## 12) Comparison & sensitivity — what moves Base → High

| Driver | Option A effect | Option B effect |
|---|---|---|
| **Parking type (A only)** | Surface ≈ ₡484M (−₡437M vs Base); underground ≈ ₡2,112M (+₡1,191M vs Base) | n/a (attached garages are the design) |
| **Site slope / geotech** | Earthworks+retaining+possible piles: +₡30–150M over Base | +₡20–100M over Base |
| **FX (colón −10%)** | ≈ +₡110–170M hard cost | ≈ +₡80–120M hard cost |
| **Finish level** | Finishes+MEP span ₡449M (Low) → ₡810M (High) (R18 areas) | ₡726M → ₡1,304M (R16 areas) |
| **Amenity spec level** | ₡163.5M → ₡349.2M | ₡163.5M → ₡349.2M |
| **Escalation** | Base assumes flat (INEC/BCCR indices ~flat 2025–26); High embeds +5–8% | same |
| **Permits/SETENA/municipality** | ±₡30M around allowance (cantón-dependent) | ±₡30M; 40 individual utility connections now explicit in B-06.04–06 |
| **CFIA fees** | Arancel are **minima**; complex projects/market fees can exceed 5% dirección | same, partially offset by repeated-design discount |
| **IVA 13% (§09)** | ₡313.4M → ₡577.2M (Base ₡425.0M); non-creditable, inside totals | ₡325.3M → ₡589.5M (Base ₡441.6M); non-creditable, inside totals |
| **Exit costs (not modeled)** | 1.5% impuesto de traspaso + ≈1.0–1.25% registry stamps/legal on selling 40 units | Same exposure on 40 unit sales |

**The High case is the combination of:** difficult site, upper-mid finishes, high parking rates, 12% contingency, +5–8% escalation, and no CFIA discounts. **The Low case is:** flat site, basic finishes, surface/simple parking where design permits, 8% contingency, inspection-only oversight.

**Decision shorthand (40 units both, honest-area basis, 28-Dec-2026):** at equal unit counts **A costs −4.7% Base of B** (₡4,380.0M vs ₡4,596.23M) because A's units are smaller: 139.3 m² total private vs 252.8 m² (81% more for B; 28% more interior net). **B wins per m² on every basis** — 42% less per m² total private ($1,022 vs $1,766), 18.2% less per interior net m² ($2,006 vs $2,453), 15% less per gross built m² ($1,072 vs $1,264, B built 9,634 m² incl. 2,712 m² garages), **per parking space (₡3.89M vs ₡10.47M)** — and on structural simplicity; **A wins on total capital** at the measured R18 program, on land efficiency per resident and on shared-amenity density, and its total remains dominated by the parking decision — resolve the parcel's real size/topography first (see the §0.1 coverage flag), then re-run §A-8 before committing.

## 13) Sources list

| # | Source | URL | Accessed | Used for | Confidence |
|---|---|---|---|---|---|
| 1 | CFIA Arancel de Servicios de Consultoría para Edificaciones, Decreto N.° 18636-MOPT (La Gaceta 225, 25/11/1988) | https://cfia.or.cr/site/wp-content/uploads/2024/pdf/descargas/reglamentos/ejercicio/arancel-de-servicios-profesionales-de-consultoria-para-edificaciones.pdf | 27-Dec-2026 | Design/direction fee minima (0.5/1/4/1/1/3/5/12%), repeated-design Art. 5C | High (official) |
| 2 | Cimenta.io cross-check of the arancel (cotejado 12/10/2026) | https://cimenta.io/documentacion/arancel-honorarios-cfia | 27-Dec-2026 | Independent confirmation of #1 percentages | Medium-high |
| 3 | CFIA "Costo por metro cuadrado" estimation system | https://centrodeayuda.cfia.or.cr/hc/es/articles/115003352293-Costo-por-metro-cuadrado | 27-Dec-2026 | Recommended tool for detailed tasación refinement | Medium |
| 4 | INEC construction price indices (edificios y vivienda de interés social, base feb-2012) + Feb-2025 release + Dec-2026 bulletin | https://estadisticas.inec.cr/es/anuario-estadistico/cuadro-6-costa-rica-indices-de-precios-para-la-construccion-de-edificios-y · https://inec.cr/noticias/principales-indices-precios-la-construccion-aumentan-durante-febrero-2025 · https://stinecdtiprod01.blob.core.windows.net/inec/admin.inec.cr/2026-12/anEconomIPCONS112026-01.pdf | 27-Dec-2026 | Flat/slightly-declining price environment (§0.4) | High (official) |
| 5 | UCR Balance y tendencias del sector vivienda 2025 (cites INEC 2026b; BCCR IPi-CTR) | https://ucr.ac.cr/medios/documentos/2026/balance-y-tendencias-del-sector-vivienda-2025-6aa3156768511.pdf | 27-Dec-2026 | Edificios index −1.4% interannual; inputs-index source | Medium-high |
| 6 | Hacienda/ONT "Manual de Valores Base Unitarios por Tipología Constructiva" + MOPT repository record | https://www.hacienda.go.cr/docs/ManualdeValoresBaseUnitariosporTipologiaConstructiva.pdf · https://repositorio.mopt.go.cr/items/714c0092-54cf-44ba-bc00-a4e0e6936b04 | 27-Dec-2026 | Listed **as tax/appraisal baselines only — NOT turnkey quotes**; not used to set rates | High (official), but wrong tool for this use |
| 7 | Costa Rica House Builder — guía de costos (2026) | https://costaricahousebuilder.com/es/guia-de-costos | 27-Dec-2026 | $900–1,200 / $1,300–1,900 / $2,000–3,200 per m² brackets; repetition −8–20%; site factors | Medium (builder guide; single-family scope; CRC at their ₡460 planning rate) |
| 8 | Acunaiyp — costo construir casa CR (2025) | https://www.acunaiyp.com/post/cuanto-cuesta-construir-casa-costa-rica | 27-Dec-2026 | ₡250–300k/m² basic, ₡320k+ intermediate | Medium-low (industry blog) |
| 9 | BCCR reference exchange-rate indicators | https://sdd.bccr.fi.cr/es/IndicadoresEconomicos/Inicio/Contenedor/6 · https://noticiascostarica.cr/tipo-de-cambio · https://www.xe.com/en-us/currencyconverter/convert/?Amount=1&From=USD&To=CRC | 27-Dec-2026 | FX band ≈₡440/₡446 mid-Dec-2026; planning rate ₡445/USD | High (official) |
| 10 | Alegra — IVA en construcción en Costa Rica (updated 27-Nov-2026) | https://blog.alegra.com/costa-rica/iva-servicios-profesionales-sector-construccion/ | 27-Dec-2026 | 13% since 1-Sep-2023; materials/transport/equipment 13%; payroll not subject (art. 9 inc. 8); traspaso not subject (Ley 6999); crédito fiscal arts. 16–21 | Medium-high (practitioner guide citing statute) |
| 11 | Carvajal CPA / CCC context on IVA phase-in | https://www.carvajalcr.com/impuestos-iva-en-construccion.html | 27-Dec-2026 | Phase-in history (Ley 9635 Transitorio V bis / Ley 9887); CCC/CFIA ~9% price-impact estimate | Medium (2020 article) |
| 12 | Observador CR — Parque La Merced underground parking | https://observador.cr/parque-la-merced-tendra-parqueo-subterraneo-de-3-pisos-y-costara-12-millones | 27-Dec-2026 | Order-of-magnitude anchor for underground parking (≈US$12M, 3 levels; capacity not stated) | Medium (news; no capacity figure) |
| 13 | "CCSS — Consejo de Costos de la Construcción" | — | 27-Dec-2026 | **NOT VERIFIED.** No publication under this exact name could be confirmed; nearest verified bodies: INEC, BCCR (IPi-CTR), CFIA tasación, CCC chamber. Flagged, not used. | n/a |

**Key [ASSUMPTION - VERIFY LOCALLY] items (consolidated):**
1. Site area/topography (A: 1.2 ha, 12,000 m²; B: locked 19,717.6 m² = 1.97 ha, 196.0 × 100.6 m per R60) and all earthworks/retaining-wall quantities — topographic + geotechnical survey required.
2. All CRC unit rates in the BOQs (no citable public CR private-turnkey unit-price source exists; MOPT/Hacienda tables are tax baselines).
3. Municipal permit fees by cantón; SETENA applicability; CFIA seal/stamp costs.
4. Utility connection costs (AyA / ICE / sewage or ASADA) — 40 individual water + electrical meters and internal MV distribution now explicit in B-06.04–06; shared risers / central meter banks for A.
5. Elevator pricing (A: ₡75–100M per lift, 2 lifts), pool/gym/coworking supplier quotes, import duties on equipment.
6. Parking per-stall rates (A: surface ₡4.5–7M; structured ₡8.6–15.0M; underground ₡18–30M) and B garage rate (₡7.5–9.0M per unit) — no citable CR source.
7. Net-to-gross efficiencies (A: 88.4% measured R18; B: 81.3% measured R16 — both supersede the old assumption bands); honest area basis (A 139.3 / B 252.8 m² total private per home); B garages counted physically at 67.8 m²/unit (2,712 m²) in the gross built area (the 33 m²/unit classification is retired).
8. Road/paving quantities (A: ≈400 m of roads, 4,060 m² measured paving; B: ≈700 m of loop roads, 7,596 m² measured paving).
9. IVA credit eligibility for the developer's specific corporate structure and exit strategy (traspaso vs rental; modeled as non-creditable).
10. FX planning rate ₡445/USD and its volatility; import-content share for FX sensitivity.
11. Exit costs (1.5% impuesto de traspaso + ≈1.0–1.25% registry stamps/legal on selling 40 units) are not modeled.
