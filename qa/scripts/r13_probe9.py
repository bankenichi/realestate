# r13_probe9.py : mixed-case token scan (ALLCAPS-style tokens containing lowercase) in both GLBs
import re, struct, json, sys, os
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"
def glb_nodes(p):
    b = open(p, "rb").read()
    off = 12
    while off < len(b):
        ln, ty = struct.unpack("<II", b[off:off + 8])
        if ty == 0x4E4F534A:
            return [n.get("name", "?") for n in json.loads(b[off + 8:off + 8 + ln]).get("nodes", [])]
        off += 8 + ln
for g in ("opt_A.glb", "opt_B.glb"):
    ns = glb_nodes(os.path.join(SRC, r"web_viewer\public\models", g))
    bad = set()
    for n in ns:
        for tok in re.split(r"[_\-.]", n):
            if re.search(r"[A-Z]{2,}[a-z]", tok):  # >=2 consecutive caps then lowercase (SHelf style)
                bad.add((n, tok))
    print(g, "SHelf-style tokens:", sorted(bad) if bad else "none")
