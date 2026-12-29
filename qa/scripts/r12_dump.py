"""R12 audit dump: parse 4 sheets + JSONs + brief into one JSON for analysis.
Audit-only tool; writes to temp scratch, never touches artifacts."""
import json, re, hashlib, os
import xml.etree.ElementTree as ET

ROOT = r"C:\Users\kenic\Documents\realestate"
OUT = r"C:\Users\kenic\AppData\Local\Temp\opencode\r12"
os.makedirs(OUT, exist_ok=True)

SHEETS = {
    "ha_bp": r"blueprints\opt_A\hero_a_blueprint.svg",
    "ha_el": r"blueprints\opt_A\hero_a_elevations.svg",
    "hb_bp": r"blueprints\opt_B\hero_b_blueprint.svg",
    "hb_el": r"blueprints\opt_B\hero_b_elevations.svg",
}
JSONS = {
    "b_sched": r"blueprints\opt_B\hero_b_room_schedule.json",
    "a_sched": r"blueprints\opt_A\hero_a_room_schedule.json",
    "a_site": r"docs\site_a_metrics.json",
    "b_site": r"docs\site_b_metrics.json",
    "v_a_sched": r"web_viewer\public\data\hero_a_schedule.json",
    "v_b_sched": r"web_viewer\public\data\hero_b_schedule.json",
}

def strip_ns(tag):
    return tag.split("}")[-1]

def parse_sheet(path):
    root = ET.parse(path).getroot()
    els = []
    def walk(node):
        for ch in node:
            tag = strip_ns(ch.tag)
            if tag in ("text", "line", "rect", "path", "polyline", "circle", "g", "use", "tspan", "image"):
                attrs = {k: v for k, v in ch.attrib.items()}
                text = "".join(ch.itertext()).strip() if tag in ("text", "tspan") else ""
                els.append({"tag": tag, "a": attrs, "t": text})
            walk(ch)
    walk(root)
    return {"root": dict(root.attrib), "n": len(els), "els": els}

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(65536), b""):
            h.update(c)
    return h.hexdigest().upper()

out = {"sheets": {}, "jsons": {}, "hashes": {}, "brief": None}
for k, rel in SHEETS.items():
    p = os.path.join(ROOT, rel)
    out["sheets"][k] = parse_sheet(p)
for k, rel in JSONS.items():
    p = os.path.join(ROOT, rel)
    with open(p, encoding="utf-8") as f:
        out["jsons"][k] = json.load(f)
for rel in [r"blueprints\opt_A\hero_a_blueprint.svg", r"web_viewer\public\data\hero_a_plan.svg",
            r"blueprints\opt_B\hero_b_blueprint.svg", r"web_viewer\public\data\hero_b_plan.svg",
            r"blueprints\opt_A\hero_a_plan.svg", r"blueprints\opt_B\hero_b_plan_ground.svg",
            r"blueprints\opt_B\hero_b_plan_upper.svg"]:
    p = os.path.join(ROOT, rel)
    out["hashes"][rel] = {"sha256": sha(p), "size": os.path.getsize(p)}
with open(os.path.join(ROOT, r"docs\feasibility_brief.md"), encoding="utf-8") as f:
    out["brief"] = f.read()
with open(os.path.join(OUT, "r12_dump.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False)
print("dumped:", {k: v["n"] for k, v in out["sheets"].items()})
print("hashes:", {k.split(os.sep)[-1]: v["sha256"][:8] for k, v in out["hashes"].items()})
