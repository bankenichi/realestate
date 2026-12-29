# r13_probe4.py : /data hashes, viewer JSONs, GLB node-name case, brief vs metrics
import re, json, zlib, hashlib, sys, os, struct
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"C:\Users\kenic\Documents\realestate"

def crc32(p):
    return format(zlib.crc32(open(p, "rb").read()) & 0xFFFFFFFF, "08X")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]

pairs = [
    (r"blueprints\opt_A\hero_a_blueprint.svg", r"web_viewer\public\data\hero_a_plan.svg", "1E1682B2"),
    (r"blueprints\opt_B\hero_b_blueprint.svg", r"web_viewer\public\data\hero_b_plan.svg", "154C3613"),
]
for src, dst, exp in pairs:
    cs, cd = crc32(os.path.join(SRC, src)), crc32(os.path.join(SRC, dst))
    same = open(os.path.join(SRC, src), "rb").read() == open(os.path.join(SRC, dst), "rb").read()
    print("%s: src %s data %s expect %s match=%s bytes=%s" %
          (os.path.basename(dst), cs, cd, exp, cs == cd == exp, same))

print("\n/data contents:")
for f in sorted(os.listdir(os.path.join(SRC, r"web_viewer\public\data"))):
    print("  ", f, os.path.getsize(os.path.join(SRC, r"web_viewer\public\data", f)))

# viewer schedule JSONs vs sources
for vf, sf in [(r"web_viewer\public\data\hero_a_room_schedule.json", r"blueprints\opt_A\hero_a_room_schedule.json"),
               (r"web_viewer\public\data\hero_b_room_schedule.json", r"blueprints\opt_B\hero_b_room_schedule.json")]:
    pv, ps = os.path.join(SRC, vf), os.path.join(SRC, sf)
    if not os.path.exists(pv):
        print("viewer sched MISSING:", vf); continue
    jv, js = json.load(open(pv)), json.load(open(ps))
    print("%s: rooms %d/%d equal=%s" % (vf, len(jv.get("rooms", [])), len(js.get("rooms", [])), jv == js))

# GLB node names + case
def glb_nodes(p):
    b = open(p, "rb").read()
    assert b[:4] == b"glTF"
    off = 12
    while off < len(b):
        ln, ty = struct.unpack("<II", b[off:off + 8])
        if ty == 0x4E4F534A:
            j = json.loads(b[off + 8:off + 8 + ln])
            return [n.get("name", "?") for n in j.get("nodes", [])]
        off += 8 + ln
    return []
for g in ("opt_A.glb", "opt_B.glb"):
    ns = glb_nodes(os.path.join(SRC, r"web_viewer\public\models", g))
    print("\n%s nodes=%d" % (g, len(ns)))
    print("  sample:", ns[:12])
    low = [n for n in ns if n != n.upper() and re.search("[a-z]", n)]
    print("  non-uppercase names: %d %s" % (len(low), low[:8]))

# brief vs metrics
brief = open(os.path.join(SRC, r"docs\feasibility_brief.md"), encoding="utf-8").read()
a = json.load(open(os.path.join(SRC, r"docs\site_a_metrics.json")))
b = json.load(open(os.path.join(SRC, r"docs\site_b_metrics.json")))
print("\nbrief mentions:")
for pat in [r"936", r"22\.1", r"48\.0", r"1679", r"37\.7", r"27\.4", r"36 unit", r"4\s*[×x]\s*12\.60",
            r"50\.4", r"12000", r"11200", r"1\.2 ha", r"1\.12"]:
    ms = re.findall(pat, brief)
    print("  %-14s -> %d hit(s)" % (pat, len(ms)))
m = re.search(r"[^\n]*4\s*[×x]\s*12\.60[^\n]*", brief)
print("  §5 bay line:", m.group(0).strip() if m else "NOT FOUND")
m2 = re.search(r"[^\n]*units_per_floor[^\n]*", brief)
print("  units line:", m2.group(0).strip()[:160] if m2 else "-")
# arithmetic
print("A: upfb %d x block %.1f == %.1f (module %.2f)" %
      (a["massing"]["units_per_floor_per_block"], a["massing"]["block_footprint_m"][0],
       a["massing"]["units_per_floor_per_block"] * a["massing"]["block_footprint_m"][0],
       a["massing"]["module_m"][0]))
print("A land: %.1f+%.1f+%.1f = %.1f (plot %.1f)" %
      (a["land_use"]["building_footprint_m2"], a["land_use"]["paved_m2"],
       a["land_use"]["green_plus_paths_m2"],
       a["land_use"]["building_footprint_m2"] + a["land_use"]["paved_m2"] + a["land_use"]["green_plus_paths_m2"],
       a["plot"]["area_m2"]))
print("B: rows %d x %d = %d (units_total %d); row_length %.2f (9 x 7.85 = %.2f)" %
      (b["massing"]["rows"], b["massing"]["units_per_row"],
       b["massing"]["rows"] * b["massing"]["units_per_row"], b["massing"]["units_total"],
       b["massing"]["row_length_m"], 9 * 7.85))
print("B land: %.1f+%.1f+%.1f = %.1f (plot %.1f)" %
      (b["land_use"]["building_footprint_m2"], b["land_use"]["paved_m2"], b["land_use"]["green_m2"],
       b["land_use"]["building_footprint_m2"] + b["land_use"]["paved_m2"] + b["land_use"]["green_m2"],
       b["plot"]["area_m2"]))
print("B homes_fp %.1f vs 36 x %.2f = %.1f" % (b["massing"]["homes_footprint_m2"],
      b["massing"]["module_m"][0] * b["massing"]["module_m"][1],
      36 * b["massing"]["module_m"][0] * b["massing"]["module_m"][1]))
