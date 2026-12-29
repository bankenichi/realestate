"""R12 probe 2: ha_bp texts, hb_bp band texts, hb_el texts, rects of all sheets."""
import json, os
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
d = json.load(open(os.path.join(OUT, "r12_dump.json"), encoding="utf-8"))

def fmt(e):
    a = e["a"]
    rot = "Y" if "rotate" in a.get("transform", "") else "-"
    return f"{a.get('x','?'):>9},{a.get('y','?'):>9} fs={a.get('font-size','?'):>4} rot={rot} {e['t'][:70]!r}"

def dump_texts(sheet, path, sort=True):
    ts = [e for e in d["sheets"][sheet]["els"] if e["tag"] == "text"]
    def key(e):
        a = e["a"]
        try: x, y = float(a.get("x", 0)), float(a.get("y", 0))
        except: x, y = 0, 0
        return (round(y, 1), x) if sort else 0
    with open(path, "w", encoding="utf-8") as f:
        for e in (sorted(ts, key=key) if sort else ts):
            f.write(fmt(e) + "\n")

def dump_rects(sheet, path):
    rs = [e for e in d["sheets"][sheet]["els"] if e["tag"] == "rect"]
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"{sheet}: {len(rs)} rects\n")
        for e in rs:
            a = e["a"]
            f.write(f"x={a.get('x','?'):>9} y={a.get('y','?'):>9} w={a.get('width','?'):>9} h={a.get('height','?'):>9} fill={a.get('fill','?'):>10} stroke={a.get('stroke','-'):>10} sw={a.get('stroke-width','-')}\n")

dump_texts("ha_bp", os.path.join(OUT, "ha_bp_texts.txt"))
dump_texts("hb_bp", os.path.join(OUT, "hb_bp_texts.txt"))
dump_texts("hb_el", os.path.join(OUT, "hb_el_texts.txt"))
for s in ("ha_bp", "ha_el", "hb_bp", "hb_el"):
    dump_rects(s, os.path.join(OUT, f"{s}_rects.txt"))
print("done")
