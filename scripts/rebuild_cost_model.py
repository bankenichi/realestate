# Rebuild the Option A / Option B BOQ CSVs after the 28-Dec-2026 cost corrections.
# Keeps TOTAL = exact sum of all rows (01-09). Run from repo root:
#   python -X utf8 scripts/rebuild_cost_model.py
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPECS = ROOT / "specs"
FX = 445.0

# --- correction inputs -------------------------------------------------------
A_ELEV_RATES = (75_000_000, 85_000_000, 100_000_000)
A_PARK_RATES = (8_600_000, 11_200_000, 15_000_000)
A_STAT_BASE = (79_100_000, 40_400_000, 75_600_000, 52_400_000,
               21_800_000, 51_100_000, 16_900_000, 32_700_000)
B_GARAGE_RATES = (7_500_000, 8_250_000, 9_000_000)
B_STAT_BASE = (82_700_000, 42_300_000, 62_200_000, 54_800_000,
               22_800_000, 53_400_000, 17_700_000, 34_100_000)
B_PERMITS = (10_000_000, 15_000_000, 30_000_000)
B_WATER = (350_000, 450_000, 650_000)
B_ELEC = (400_000, 600_000, 900_000)
B_MV = (15_000_000, 25_000_000, 40_000_000)
CASES = ("low", "base", "high")


def load(opt):
    with open(SPECS / f"boq_opt_{opt}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def set_rates(r, vals):
    r["unit_rate_crc_low"], r["unit_rate_crc_base"], r["unit_rate_crc_high"] = (str(v) for v in vals)


def cat_sum(rows, key, idx):
    return sum(float(r["quantity"]) * float(r[f"unit_rate_crc_{idx}"])
               for r in rows if r["item_code"] != "TOTAL" and r["category"].startswith(key))


def hard_case(rows, idx):
    return sum(cat_sum(rows, k, idx) for k in ("01", "02", "03", "04", "05"))


def recompute_A(rows):
    by = {r["item_code"]: r for r in rows if r["item_code"] != "TOTAL"}
    set_rates(by["A-02.09"], A_ELEV_RATES)
    by["A-02.09"]["notes"] = (
        "2 units (one stretcher-sized); allowance CRC 75-100M per lift (USD 170-225k at FX 445) "
        "per 28-Dec-2026 cost correction; no citable CR public price found - bracket against supplier "
        "quotes required [ASSUMPTION - VERIFY LOCALLY]; include first 1-2 years maintenance contract separately")
    set_rates(by["A-05.01"], A_PARK_RATES)
    by["A-05.01"]["notes"] = (
        "80 resident stalls (2/unit); structured gross 28-32 m2/stall + ramps/accessible circulation per "
        "INVU/Ley 7600 gives approx 2,500-2,820 m2 podium footprint (midpoint 2,660 m2 used for gross-area "
        "denominator). Rates CRC 8.6/11.2/15.0M per stall (was 7.5/9.5/12.5; +17.9% base) per 28-Dec-2026 "
        "cost correction. No citable CR public per-stall price found; bracketed by surface-stall practice "
        "CRC 4.5-7M and underground order-of-magnitude (Parque La Merced San Jose approx USD 12M for 3 levels "
        "- observador.cr). Variants: surface CRC 4.5-7M/stall; underground CRC 18-30M/stall "
        "[ASSUMPTION - VERIFY LOCALLY]")
    stat_codes = [f"A-08.0{i}" for i in range(1, 9)]
    for code, rate in zip(stat_codes, A_STAT_BASE):
        by[code]["unit_rate_crc_base"] = str(rate)
    for code in stat_codes:
        n = by[code]["notes"].rstrip()
        if "folded into Base Case" not in n:
            by[code]["notes"] = n + (" | 28-Dec-2026 cost correction: base rate scaled so section 08 sums to "
                                     "CRC 370.0M; section 08 is now folded into the Base Case total (BOQ).")

    by["A-06.01"]["notes"] = (
        "CFIA minimum fee schedule, Decreto 18636-MOPT (La Gaceta 225 del 25/11/1988): "
        "https://cfia.or.cr/site/wp-content/uploads/2024/pdf/descargas/reglamentos/ejercicio/arancel-de-servicios-profesionales-de-consultoria-para-edificaciones.pdf ; "
        "cross-checked 12/10/2026: https://cimenta.io/documentacion/arancel-honorarios-cfia . Amount = 7.5% of the "
        "corresponding hard-cost case (28-Dec-2026 cost correction recompute on hard 2,181.54 / 2,906.10 / 3,946.57 M). "
        "Percentages are legal MINIMA. Repeated-design discounts (Art. 5C: 60/50/30/20% per extra unit) could reduce "
        "the drawings component")
    by["A-06.02"]["notes"] = (
        "CFIA arancel minima: direccion tecnica 5% of final cost; inspeccion 3% (low case = inspection only). "
        "Same sources as A-06.01. 28-Dec-2026 cost correction recompute on hard 2,181.54 / 2,906.10 / 3,946.57 M")
    by["A-07.01"]["notes"] = (
        "8% / 10% / 12% of the corresponding hard-cost case (CRC 2,181.54M / 2,906.10M / 3,946.57M; "
        "28-Dec-2026 cost correction recompute)")
    return [r for r in rows if r["item_code"] not in ("TOTAL", "A-09.01")]


def recompute_B(rows):
    by = {r["item_code"]: r for r in rows if r["item_code"] != "TOTAL"}
    set_rates(by["B-03.01"], B_GARAGE_RATES)
    by["B-03.01"]["notes"] = (
        "Rates CRC 7.5/8.25/9.0M per unit (CRC 3.75/4.125/4.50M per space) for the measured 67.8 m2 "
        "garage (cost doc B-8) per 28-Dec-2026 cost correction (was 3.8/5.2/7.1M); garage counted physically at "
        "67.8 m2/unit (40 x 67.8 = 2,712 m2) in the gross built-area denominator (B built 9,634 m2); no citable CR "
        "public price found [ASSUMPTION - VERIFY LOCALLY]")
    by["B-06.01"]["notes"] = (
        "CFIA minimum fee schedule, Decreto 18636-MOPT (La Gaceta 225 del 25/11/1988): "
        "https://cfia.or.cr/site/wp-content/uploads/2024/pdf/descargas/reglamentos/ejercicio/arancel-de-servicios-profesionales-de-consultoria-para-edificaciones.pdf ; "
        "cross-checked 12/10/2026: https://cimenta.io/documentacion/arancel-honorarios-cfia . Art. 5C repeated-design "
        "reduction (100/60/50/30/20% per unit) applies to identical row plans; base case uses conservative blended 6% "
        "of hard cost (studies 0.5 + schematic 1 + discounted drawings + budget 1 + scheduling 1). 28-Dec-2026 cost "
        "correction recompute on hard 2,295.53 / 3,060.06 / 4,084.98 M. Percentages are legal MINIMA; amounts are estimates")
    by["B-06.02"]["notes"] = (
        "CFIA arancel minima: direccion tecnica 5% of final cost; inspeccion 3% (low case = inspection only). "
        "28-Dec-2026 cost correction recompute on hard 2,295.53 / 3,060.06 / 4,084.98 M. Same sources as B-06.01")
    by["B-06.03"]["notes"] = (
        "Municipal permit fees vary by canton as a percentage of declared construction value; no fixed citable "
        "national fee found - do not treat as quote. 28-Dec-2026 cost correction: reduced to CRC 10/15/30M; "
        "40 individual water/electrical connections and internal MV distribution are now explicit lines B-06.04-06 "
        "[ASSUMPTION - VERIFY LOCALLY]")
    by["B-07.01"]["notes"] = (
        "8% / 10% / 12% of the corresponding hard-cost case (CRC 2,295.53M / 3,060.06M / 4,084.98M; "
        "28-Dec-2026 cost correction recompute)")
    for k in ("description", "notes"):
        by["B-06.02"][k] = by["B-06.02"][k].replace("direcciA3n tAccnica", "dirección técnica")
    stat_codes = [f"B-08.0{i}" for i in range(1, 9)]
    for code, rate in zip(stat_codes, B_STAT_BASE):
        by[code]["unit_rate_crc_base"] = str(rate)
    for code in stat_codes:
        n = by[code]["notes"].rstrip()
        if "folded into Base Case" not in n:
            by[code]["notes"] = n + (" | 28-Dec-2026 cost correction: base rate scaled so section 08 sums to "
                                     "CRC 370.0M; section 08 is now folded into the Base Case total (BOQ).")

    out = []
    for r in rows:
        if r["item_code"] in ("TOTAL", "B-09.01", "B-06.04", "B-06.05", "B-06.06"):
            continue
        out.append(r)
        if r["item_code"] == "B-06.03":
            new_rows = [
                dict(item_code="B-06.04", category="06 Soft costs",
                     description="Potable water connections: 40 individual AyA/ASADA meters, service lines and inspection fees",
                     unit="unit", quantity="40", flag="ASSUMPTION",
                     notes="40 individual utility connections vs shared risers in A; CRC 0.35/0.45/0.65M per "
                           "connection (CRC 14/18/26M) per 28-Dec-2026 cost correction [ASSUMPTION - VERIFY LOCALLY]"),
                dict(item_code="B-06.05", category="06 Soft costs",
                     description="Electrical connections: 40 individual ICE meters, service drops and inspection fees",
                     unit="unit", quantity="40", flag="ASSUMPTION",
                     notes="40 individual electrical meters vs central meter banks in A; CRC 0.40/0.60/0.90M per "
                           "connection (CRC 16/24/36M) per 28-Dec-2026 cost correction [ASSUMPTION - VERIFY LOCALLY]"),
                dict(item_code="B-06.06", category="06 Soft costs",
                     description="Internal medium-voltage distribution: MV backbone, pad-mounted transformer(s), duct banks",
                     unit="lot", quantity="1", flag="ASSUMPTION",
                     notes="Internal MV distribution for the 196 m deep townhouse rows; CRC 15/25/40M per "
                           "28-Dec-2026 cost correction [ASSUMPTION - VERIFY LOCALLY]"),
            ]
            for nr, vals in zip(new_rows, (B_WATER, B_ELEC, B_MV)):
                set_rates(nr, vals)
            out += new_rows
    return out


def add_calc_costs(rows, opt, design_rate, direction_rates, permits_vals, conn_rows=False):
    by = {r["item_code"]: r for r in rows}
    out = [r for r in rows]
    for idx, case in enumerate(CASES):
        hard = hard_case(out, case)
        design = design_rate * hard
        direction = direction_rates[idx] * hard
        permits = permits_vals[idx]
        conn = sum(float(r["quantity"]) * float(r[f"unit_rate_crc_{case}"]) for r in out
                   if r["item_code"] in ("B-06.04", "B-06.05", "B-06.06"))
        by[f"{opt}-06.01"][f"unit_rate_crc_{case}"] = str(int(round(design)))
        by[f"{opt}-06.02"][f"unit_rate_crc_{case}"] = str(int(round(direction)))
        by[f"{opt}-06.03"][f"unit_rate_crc_{case}"] = str(int(round(permits)))
        cont_rate = {"low": 0.08, "base": 0.10, "high": 0.12}[case]
        by[f"{opt}-07.01"][f"unit_rate_crc_{case}"] = str(int(round(cont_rate * hard)))
    # IVA row: 13% of (hard 01-05 + design + direction); recompute from row values after writing above
    iva = dict(item_code=f"{opt}-09.01", category="09 IVA (non-creditable; traspaso exit)",
               description="IVA 13% on construction (01-05), CFIA design package and technical direction (non-creditable under traspaso-sale exit)",
               unit="lot", quantity="1", flag="VERIFIED", notes="")
    for idx, case in enumerate(CASES):
        hard = hard_case(out, case)
        design = float(by[f"{opt}-06.01"][f"unit_rate_crc_{case}"])
        direction = float(by[f"{opt}-06.02"][f"unit_rate_crc_{case}"])
        iva[f"unit_rate_crc_{case}"] = str(int(round(0.13 * (hard + design + direction))))
    iva["notes"] = (
        "General IVA rate 13% on construction services since 1-Sep-2023 (Ley 9635 transitorio V bis, per Ley 9887; "
        "Alegra guide 27-Nov-2026). Base = hard 01-05 + CFIA design + technical direction; municipal permits, CFIA "
        "stamps and statutory section 08 allowances are not taxed. Traspaso sale of finished units is not subject to "
        "IVA and input IVA is treated as non-creditable (cost), so IVA is included in the totals per 28-Dec-2026 "
        "cost correction [creditability ASSUMPTION - VERIFY LOCALLY with a CR tax advisor]. Exit costs not modeled: "
        "1.5% impuesto de traspaso + approx 1.0-1.25% registry stamps/legal on selling 40 units.")
    out.append(iva)
    # TOTAL row = exact sum of all rows
    total = dict(item_code="TOTAL", category="TOTAL", description="", unit="lot", quantity="1", flag="ASSUMPTION", notes="")
    sums = {}
    for case in CASES:
        sums[case] = sum(float(r["quantity"]) * float(r[f"unit_rate_crc_{case}"]) for r in out)
    if opt == "A":
        total["description"] = ("TOTAL Option A development cost - incl. IVA 13% (non-creditable; traspaso exit) and "
                                "statutory section 08; excl. land, financing, marketing, loose furniture (gym equipment included)")
        total["notes"] = (
            "GOVERNANCE: TOTAL = exact sum of all BOQ rows (sections 01-09). 28-Dec-2026 cost correction: "
            "elevators CRC 75/85/100M x2; structured parking CRC 8.6/11.2/15.0M x80; section 08 base scaled to "
            "CRC 370.0M and folded into totals; IVA 13% on hard+design+direction added as section 09. "
            "USD at FX 445: Low 7.20M / Base 9.84M / High 13.63M. Gross built area 7,786 m2 "
            "(residential 4,536 + gym 120 + coworking 130 + rancho 120 + podium parking 2,660 midpoint of "
            "2,500-2,820 + visitor stalls 220). Honest areas: 139.3 m2 total private per home = 100.3 interior net "
            "+ 39.0 exterior terrace (40 homes: 5,572 m2). Exit costs not modeled: 1.5% traspaso + ~1.0-1.25% registry/legal.")
    else:
        total["description"] = ("TOTAL Option B development cost - incl. IVA 13% (non-creditable; traspaso exit) and "
                                "statutory section 08; excl. land, financing, marketing, loose furniture (gym equipment included)")
        total["notes"] = (
            "GOVERNANCE: TOTAL = exact sum of all BOQ rows (sections 01-09). 28-Dec-2026 cost correction: garage "
            "CRC 7.5/8.25/9.0M x40; permits 10/15/30M; added B-06.04-06 (40 water + 40 electrical connections + internal "
            "MV); section 08 base scaled to CRC 370.0M and folded into totals; IVA 13% on hard+design+direction added "
            "as section 09. USD at FX 445: Low 7.52M / Base 10.33M / High 14.08M. Gross built area 9,634 m2 "
            "(residential 6,332 + garages 2,712 @ 67.8 m2/unit + gym 120 + coworking 130 + rancho 120 + visitor stalls 220). "
            "Honest areas: 252.8 m2 total private per home = 128.74 interior net + 67.80 enclosed garage + 56.24 exterior "
            "(40 homes: 10,111.2 m2). Exit costs not modeled: 1.5% traspaso + ~1.0-1.25% registry/legal.")
    for case in CASES:
        total[f"unit_rate_crc_{case}"] = str(int(round(sums[case])))
    out.append(total)
    return out


def normalize_order(rows):
    """Maintain item_code order but put TOTAL last (already appended last)."""
    return rows


def write_csv(opt, rows):
    fields = ["item_code", "category", "description", "unit", "quantity",
              "unit_rate_crc_low", "unit_rate_crc_base", "unit_rate_crc_high", "flag", "notes"]
    for r in rows:
        for k in fields:
            r.setdefault(k, "")
    with open(SPECS / f"boq_opt_{opt}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def summarize(rows, opt):
    print(f"== {opt}")
    res = {}
    for case in CASES:
        cats = {k: cat_sum(rows, k, case) / 1e6 for k in ("01", "02", "03", "04", "05", "06", "07", "08", "09")}
        hard = sum(cats[k] for k in ("01", "02", "03", "04", "05"))
        tot_row = next(r for r in rows if r["item_code"] == "TOTAL")
        tot = float(tot_row[f"unit_rate_crc_{case}"]) / 1e6
        res[case] = dict(cats=cats, hard=hard, tot=tot, usd=tot / FX)
        print(case, "cats", {k: round(v, 2) for k, v in cats.items()})
        print("   hard", round(hard, 2), "tot", round(tot, 2), "usd", round(tot / FX, 4))
    return res


def main():
    A = load("A")
    B = load("B")
    A2 = recompute_A(A)
    B2 = recompute_B(B)
    A3 = add_calc_costs(A2, "A", 0.075, (0.03, 0.05, 0.05), (15_000_000, 25_000_000, 45_000_000))
    B3 = add_calc_costs(B2, "B", 0.06, (0.03, 0.05, 0.05), B_PERMITS)
    ra = summarize(A3, "A")
    rb = summarize(B3, "B")
    # sanity anchors (rounded CRC M)
    assert round(ra["low"]["tot"], 2) == 3205.00, ra["low"]["tot"]
    assert round(ra["base"]["tot"], 2) == 4380.00, ra["base"]["tot"]
    assert round(ra["high"]["tot"], 2) == 6066.66, ra["high"]["tot"]
    assert round(rb["low"]["tot"], 2) == 3344.55, rb["low"]["tot"]
    assert round(rb["base"]["tot"], 2) == 4596.23, rb["base"]["tot"]
    assert round(rb["high"]["tot"], 2) == 6263.99, rb["high"]["tot"]
    write_csv("A", A3)
    write_csv("B", B3)
    print("WROTE specs/boq_opt_A.csv and specs/boq_opt_B.csv")


if __name__ == "__main__":
    main()
