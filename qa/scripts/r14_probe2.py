# R14 probe2: reconcile DEC/shelf node census, SHELF occurrence context, floor R09 gap,
# post-patch anomaly scan, script-level SHelf grep. Read-only.
import re, struct, json, sys, os, pathlib
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"

def glb_json(p):
    b = open(p, "rb").read()
    off = 12
    while off < len(b):
        ln, ty = struct.unpack("<II", b[off:off + 8])
        if ty == 0x4E4F534A:
            return json.loads(b[off + 8:off + 8 + ln]), b
        off += 8 + ln
    raise SystemExit("no JSON chunk " + p)

for g in ("opt_A.glb", "opt_B.glb"):
    p = os.path.join(SRC, r"web_viewer\public\models", g)
    js, b = glb_json(p)
    ns = [n.get("name", "?") for n in js["nodes"]]
    print("=" * 20, g)
    dec = [n for n in ns if "DEC" in n.upper()]
    pref = [n for n in dec if n.startswith("HUB_DEC_")]
    other = [n for n in dec if not n.startswith("HUB_DEC_")]
    print("DEC-containing nodes:", len(dec), "| HUB_DEC_ prefix:", len(pref), "| other:", sorted(other))
    shelfish = [n for n in ns if "shelf" in n.lower()]
    print("shelf-containing nodes:", len(shelfish), sorted(shelfish))
    # SHELF occurrence contexts in JSON text
    txt = json.dumps(js, ensure_ascii=False)
    ctxs = []
    for m in re.finditer("SHELF", txt):
        s = max(0, m.start() - 28)
        ctxs.append(txt[s:m.end() + 12].replace("\n", " "))
    print("SHELF occurrences:", len(ctxs))
    for c in ctxs: print("   ...", c)
    # anomaly scan (R13 probe9 pattern): >=2 caps then lowercase within a token
    bad = set()
    for n in ns:
        for tok in re.split(r"[_\-.]", n):
            if re.search(r"[A-Z]{2,}[a-z]", tok):
                bad.add((n, tok))
    print("SHelf-style anomaly tokens:", sorted(bad) if bad else "none")
    # mixed-case family census for opt_A floors
    if g == "opt_A.glb":
        fl = sorted(n for n in ns if n.startswith("HUA_FLOOR_"))
        print("HUA_FLOOR nodes (%d):" % len(fl))
        for n in fl: print("   ", n)
        ids = [int(re.search(r"R(\d+)", n).group(1)) for n in fl if re.search(r"R(\d+)", n)]
        print("floor ids:", ids, "| missing in range:", [i for i in range(min(ids), max(ids)+1) if i not in ids])
