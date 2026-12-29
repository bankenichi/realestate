# R14 probe4: cost_summary vs spec numbers, /data schedule rooms vs source rooms, blend UTF-16 test.
import json, sys, pathlib, re
sys.stdout.reconfigure(encoding="utf-8")
SRC = pathlib.Path(r"C:\Users\kenic\Documents\realestate")

cs = json.loads((SRC / "web_viewer/public/data/cost_summary.json").read_text(encoding="utf-8"))
print("== cost_summary B block + tail keys:")
print(json.dumps({k: v for k, v in cs.items() if k not in ("options",)}, indent=1))
print("B:", json.dumps(cs["options"]["B"], indent=1))

# spec numbers to check against (from cost_estimate_cr_comparison.md)
spec = {
    "A": {"totals_crc": (2480.6, 3433.6, 4786.0), "totals_usd": (5.57, 7.72, 10.76),
          "gross": 5000, "built": 7830, "usd_m2": 985, "parks": 88,
          "park_crc": 825.0, "park_usd": 1.85, "park_space": 9.38},
    "B": {"totals_crc": (1758.6, 2497.8, 3500.0), "totals_usd": (3.95, 5.61, 7.87),
          "gross": 4300, "built": 6210, "usd_m2": 904, "parks": 88,
          "park_crc": 170.9, "park_usd": 0.38, "park_space": 1.94},
}
for o in ("A", "B"):
    j = cs["options"][o]; s = spec[o]
    checks = [
        ("totals_crc", tuple(j["totals_crc_millions"][k] for k in ("low", "base", "high")) == s["totals_crc"]),
        ("totals_usd", tuple(j["totals_usd_millions"][k] for k in ("low", "base", "high")) == s["totals_usd"]),
        ("gross", j["gross_residential_m2"] == s["gross"]),
        ("built", j["built_area_m2"] == s["built"]),
        ("usd_m2", j["usd_per_m2_gross_base"] == s["usd_m2"]),
        ("park_spaces", j["parking_spaces"] == s["parks"]),
        ("park_crc", j.get("parking_crc_millions_base") == s["park_crc"]),
        ("park_usd", j.get("parking_usd_millions_base") == s["park_usd"]),
        ("park_space", j.get("parking_per_space_crc_millions") == s["park_space"]),
        ("units", j["units"] == 40),
    ]
    print(f"cost {o}:", "ALL MATCH" if all(c[1] for c in checks) else [c for c in checks if not c[1]])

# schedules: data rooms vs source rooms
for opt in ("a", "b"):
    src = json.loads((SRC / f"blueprints/opt_{opt}/hero_{opt}_room_schedule.json").read_text(encoding="utf-8"))
    data = json.loads((SRC / f"web_viewer/public/data/hero_{opt}_schedule.json").read_text(encoding="utf-8"))
    sr, dr = src["rooms"], data["rooms"]
    print(f"== hero_{opt}: rooms {len(sr)} vs {len(dr)}")
    mism = []
    for a, b in zip(sr, dr):
        if opt == "a":
            sa = a["area_reported_m2"]; sn = a["name"]
        else:
            sa = a["net_m2"]; sn = a["name"]
        da = b["area_m2"]; dn = b["name"]
        if sn != dn or abs(sa - da) > 1e-9:
            mism.append((sn, sa, dn, da))
    print("   room name/area mismatches:", mism if mism else "none")
    stot = sum(r["area_reported_m2"] if opt == "a" else r["net_m2"] for r in sr)
    dtot = sum(r["area_m2"] for r in dr)
    print(f"   sums src={round(stot,2)} data={round(dtot,2)} | data.interior_net_area_m2={data.get('interior_net_area_m2')}")
    if opt == "a":
        print(f"   src net_reported_m2={src.get('net_reported_m2')} net_exact={src.get('net_exact_m2')} target={src.get('net_target_m2')} within={src.get('net_within_tolerance')}")
    else:
        print(f"   src totals={src.get('totals')}")

# blend UTF-16LE name test
for f in ("blender/work/hu_a.blend", "blender/work/hu_b.blend"):
    b = (SRC / f).read_bytes()
    u16 = lambda s: b.count(s.encode("utf-16-le"))
    print(f"{f}: u16 HUA_={u16('HUA_')} HUB_={u16('HUB_')} SHelf={u16('SHelf')} SHELF={u16('SHELF')} shelf_ci_u16={len(re.findall(re.escape('shelf'.encode('utf-16-le')), b, re.I))}")
