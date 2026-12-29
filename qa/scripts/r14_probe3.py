# R14 probe3: /data schedule JSONs vs source room schedules (semantic), cost_summary vs
# spec source, python-level blend byte test (HUA_/SHELF presence). Read-only.
import json, sys, pathlib, re
sys.stdout.reconfigure(encoding="utf-8")
SRC = pathlib.Path(r"C:\Users\kenic\Documents\realestate")

# --- schedules: /data viewer JSON vs source room schedule
for opt in ("a", "b"):
    src = json.loads((SRC / f"blueprints/opt_{opt}/hero_{opt}_room_schedule.json").read_text(encoding="utf-8"))
    data = json.loads((SRC / f"web_viewer/public/data/hero_{opt}_schedule.json").read_text(encoding="utf-8"))
    print(f"== hero_{opt}: source keys {sorted(src.keys())}")
    print(f"   data   keys {sorted(data.keys())}")
    # rooms + net
    srooms = src.get("rooms", src.get("schedule", []))
    drooms = data.get("rooms", data.get("schedule", []))
    print(f"   rooms src={len(srooms)} data={len(drooms)}")
    if srooms and isinstance(srooms[0], dict):
        sk = sorted(srooms[0].keys())
        print(f"   room keys src: {sk}")
    if drooms and isinstance(drooms[0], dict):
        print(f"   room keys data: {sorted(drooms[0].keys())}")
    # net areas
    def net(rooms):
        tot = 0.0
        for r in rooms:
            if isinstance(r, dict):
                for k, v in r.items():
                    if "net" in k.lower() and isinstance(v, (int, float)):
                        tot += v
        return round(tot, 2)
    print(f"   net src={net(srooms)} data={net(drooms)}")
    if "totals" in data or "summary" in data:
        print(f"   data totals/summary: {data.get('totals') or data.get('summary')}")

# --- cost_summary.json vs specs/cost_estimate_cr_comparison.md
cs = json.loads((SRC / "web_viewer/public/data/cost_summary.json").read_text(encoding="utf-8"))
print("== cost_summary.json:")
print(json.dumps(cs, indent=1)[:1800])

# --- blend byte test (python, exact bytes)
for f in ("blender/work/hu_a.blend", "blender/work/hu_b.blend",
          "blender/work/hu_a.blend1", "blender/work/hu_b.blend1"):
    b = (SRC / f).read_bytes()
    print(f"{f}: HUA_={b.count(b'HUA_')} HUB_={b.count(b'HUB_')} SHelf={b.count(b'SHelf')} "
          f"SHELF={b.count(b'SHELF')} shelf_ci={len(re.findall(b'(?i)shelf', b))} size={len(b)}")
