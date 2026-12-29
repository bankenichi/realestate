"""R12 probe 3: duplicate-text census (halo census), hb_bp chain region texts, hb_el texts."""
import json, os
from collections import Counter
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))

for s in ("ha_bp", "ha_el", "hb_bp", "hb_el"):
    ts = [e for e in d["sheets"][s]["els"] if e["tag"] == "text"]
    c = Counter((e["a"].get("x"), e["a"].get("y"), e["t"]) for e in ts)
    dups = {k: v for k, v in c.items() if v > 1}
    print(f"== {s}: texts={len(ts)} unique={len(c)} dup_positions={len(dups)} dup_instances={sum(v for v in dups.values())}")
    # sample first 3 dups with full attrs
    for k in list(dups)[:3]:
        els = [e for e in ts if (e["a"].get("x"), e["a"].get("y"), e["t"]) == k]
        for e in els:
            a = e["a"]
            print(f"   dup x={a.get('x')} y={a.get('y')} t={k[2][:30]!r} fill={a.get('fill')} stroke={a.get('stroke')} sw={a.get('stroke-width')} fs={a.get('font-size')}")

print("\n== hb_bp texts y<585 (chain region), doc order ==")
ts = [e for e in d["sheets"]["hb_bp"]["els"] if e["tag"] == "text"]
def yf(e):
    try: return float(e["a"].get("y", 0))
    except: return 0
for e in sorted([e for e in ts if yf(e) < 585], key=lambda e: (round(yf(e),1), float(e["a"].get("x",0)))):
    a = e["a"]
    rot = "Y" if "rotate" in a.get("transform", "") else "-"
    print(f"{a.get('x','?'):>9},{a.get('y','?'):>9} fs={a.get('font-size','?'):>4} rot={rot} fill={a.get('fill','?'):>8} {e['t'][:60]!r}")
