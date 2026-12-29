import json, os
from collections import Counter
d = json.load(open(r"C:\Users\kenic\AppData\Local\Temp\opencode\r12\r12_dump.json", encoding="utf-8"))
for sh in ("ha_bp", "ha_el", "hb_bp", "hb_el"):
    els = d["sheets"][sh]["els"]
    c = Counter()
    for e in els:
        if e["tag"] == "text":
            continue
        c[(e["tag"], tuple(sorted(e["a"].items())), e["t"])] += 1
    dups = {k: v for k, v in c.items() if v > 1}
    bytag = Counter(k[0] for k in dups)
    print(sh, "non-text dup keys:", len(dups), "by tag:", dict(bytag))
    for k, v in list(dups.items())[:10]:
        print("   ", v, k[0], dict(k[1]), repr(k[2])[:30])