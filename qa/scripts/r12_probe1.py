"""R12 probe 1: sheet roots + structural samples."""
import json, os
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))

for k, s in d["sheets"].items():
    print(f"== {k}: root={s['root']} n={s['n']}")

def texts(sheet, lim=None):
    return [e for e in d["sheets"][sheet]["els"] if e["tag"] == "text"]

# ha_el: all texts sorted by y then x (find panel titles + grid)
print("\n-- ha_el texts (x,y,size,text) sorted by y --")
ts = texts("ha_el")
def key(e):
    a = e["a"]
    try: x, y = float(a.get("x", 0)), float(a.get("y", 0))
    except: x, y = 0, 0
    return (round(y, 1), x)
for e in sorted(ts, key=key):
    a = e["a"]
    print(f"{a.get('x','?'):>8},{a.get('y','?'):>8} fs={a.get('font-size','?'):>4} rot={'Y' if 'rotate' in a.get('transform','') else '-'} {e['t'][:60]!r}")
