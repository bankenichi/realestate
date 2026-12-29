"""R12 probe 5: full B JSON lists + SVG tag census + room-label census."""
import json, os, re
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))
j = d["jsons"]["b_sched"]

print("== door_schedule (18) ==")
for it in j["door_schedule"]:
    print(f"  {it['name']:32s} {it['kind']:6s} wall={it['wall']:6s} a={it['a']:5.2f} b={it['b']:5.2f} z0={it['z0']:4.2f} z1={it['z1']:4.2f}")
print("== window_schedule (9) ==")
for it in j["window_schedule"]:
    print(f"  {it['name']:32s} {it.get('kind','?'):7s} wall={it['wall']:6s} a0={it['a0']:5.2f} a1={it['a1']:5.2f} z0={it['z0']:4.2f} z1={it['z1']:4.2f}")
print("== rooms (21) ==")
for it in j["rooms"]:
    r = it["rect_m"]
    print(f"  F{it['floor']} {it['name']:28s} rect=[{r[0]:5.2f},{r[1]:5.2f},{r[2]:5.2f},{r[3]:5.2f}] cat={it.get('category','?')}")

# ---- SVG tag census (hb_bp) ----
els = d["sheets"]["hb_bp"]["els"]
def f(a, k, dflt=0.0):
    try: return float(a.get(k, dflt))
    except: return dflt
tags = []
for i, e in enumerate(els):
    if e["tag"] != "text": continue
    t = e["t"].strip()
    if re.fullmatch(r"[DW]\d+", t):
        a = e["a"]
        tags.append((i, t, f(a,"x"), f(a,"y"), "rotate" in a.get("transform","")))
print(f"\n== hb_bp D/W tags: {len(tags)} ==")
ds = sorted(t[1] for t in tags if t[1].startswith("D"))
ws = sorted(t[1] for t in tags if t[1].startswith("W"))
print("D:", ds)
print("W:", ws)
from collections import Counter
dup = {k: v for k, v in Counter(t[1] for t in tags).items() if v > 1}
print("dup tags:", dup)
for (i, t, x, y, r) in sorted(tags, key=lambda z: z[1]):
    print(f"  ord{i:4d} {t:4s} @({x:7.1f},{y:7.1f}){'R' if r else ''}")
