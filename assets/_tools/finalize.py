"""Build assets/manifest.json + assets/README.md from _tools/fetch_results.json."""
import json
import os

ROOT = r"C:\Users\kenic\Documents\realestate"
ASSETS = os.path.join(ROOT, "assets")
CC0 = os.path.join(ASSETS, "cc0")
TOOLS = os.path.join(ASSETS, "_tools")
TODAY = "2026-12-27"

res = json.load(open(os.path.join(TOOLS, "fetch_results.json"), encoding="utf-8"))
assets = res["textures"] + res["hdris"] + res["models"]

# ---- re-verify every referenced file exists; recompute sizes ----
missing_files = []
total_bytes = 0
file_count = 0


def walk_size(path):
    global total_bytes, file_count
    if os.path.isdir(path):
        for dirpath, _, files in os.walk(path):
            for fn in files:
                fp = os.path.join(dirpath, fn)
                total_bytes += os.path.getsize(fp)
                file_count += 1
    elif os.path.isfile(path):
        total_bytes += os.path.getsize(path)
        file_count += 1


for a in assets:
    p = os.path.join(ROOT, a["path"].replace("/", os.sep))
    if not os.path.exists(p):
        missing_files.append(a["path"])
        continue
    # per-map re-check
    if a["type"] == "texture":
        for m in a.get("maps", []):
            mp = os.path.join(p, m["file"])
            if not os.path.exists(mp):
                missing_files.append(mp)
                m["magic_ok"] = False
            else:
                actual = os.path.getsize(mp)
                if actual != m["size_bytes"]:
                    m["notes_size_mismatch"] = actual
    for ef in a.get("extra_files", []):
        ep = os.path.join(ROOT, ef.replace("/", os.sep))
        if not os.path.exists(ep):
            missing_files.append(ef)
        else:
            walk_size(ep)
    walk_size(p)

# ---- gaps ----
gaps = [
    {"item": "pool water surface texture", "status": "not sourced",
     "detail": "No dedicated CC0 water-surface PBR set found on Poly Haven; keep pool water "
               "procedural (noise/bump + glass BSDF) per mission allowance."},
    {"item": "photoreal palm tree model", "status": "gap",
     "detail": "Poly Haven has no palm models. Quaternius 'Ultimate Nature' palms (palm_tree_1/3) "
               "are stylized low-poly CC0 - good for the WebGL viewer, stylistically off for "
               "photoreal Cycles renders. If a photoreal palm is required, source separately "
               "(e.g. paid or CC-BY) or model procedurally."},
    {"item": "modern furniture (sofa/bed/chair/table)", "status": "skipped by design",
     "detail": "Mission says orchestrator builds furniture procedurally; Poly Haven furniture is "
               "vintage/scan-styled, not modern-minimalist. Available CC0 options if ever needed: "
               "polyhaven.com/a/sofa_02, sofa_03, painted_wooden_chair_01, round_wooden_table_01."},
    {"item": "board-formed concrete", "status": "not found",
     "detail": "No board-formed concrete on Poly Haven; brushed_concrete (smooth trowel finish) "
               "sourced instead for architectural concrete."},
    {"item": "ambientCG", "status": "not needed",
     "detail": "Poly Haven covered all texture categories; ambientCG not required."},
    {"item": "Kenney", "status": "not applicable",
     "detail": "Kenney 3D/nature offerings are 2D pixel-art oriented; no suitable CC0 3D plants."},
    {"item": "Quaternius original pack download", "status": "mirror used",
     "detail": "quaternius.com distributes Ultimate Nature via Google Drive / itch.io flows; the "
               "trebeljahr/quaternius-showcase GitHub mirror (LICENSES.md verified CC0-1.0, "
               "checked 2026-10-10 upstream) was used for ready GLBs instead."},
]
for e in res.get("errors", []):
    gaps.append({"item": f"{e.get('stage', '?')}: {e.get('id', '?')}", "status": "FAILED",
                 "detail": e.get("error", "")})
if missing_files:
    gaps.append({"item": "missing files after fetch", "status": "FAILED",
                 "detail": "; ".join(missing_files)})

# ---- summary ----
by_type = {}
for a in assets:
    by_type[a["type"]] = by_type.get(a["type"], 0) + 1
validation_ok = all(
    a["validation"]["magic_ok"] and
    all(m.get("magic_ok", True) for m in a.get("maps", []))
    for a in assets
) and not missing_files

manifest = {
    "generated": TODAY,
    "project": "realestate - 40-unit Costa Rica development showcase (tropical-minimalist)",
    "license_blanket": "All assets CC0 1.0 Universal (public domain). No attribution required; "
                       "commercial use permitted. Per-asset license + source_url recorded below.",
    "counts": {"texture_sets": by_type.get("texture", 0), "hdris": by_type.get("hdri", 0),
               "models": by_type.get("model", 0), "files": file_count},
    "total_size_bytes": total_bytes,
    "total_size_mb": round(total_bytes / 1e6, 1),
    "validation_all_ok": bool(validation_ok),
    "path_convention": "paths are relative to the project root",
    "assets": assets,
    "gaps": gaps,
}

with open(os.path.join(ASSETS, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=1, ensure_ascii=False)

readme = f"""# CC0 Asset Library (`assets/`)

Curated **CC0 / public-domain** assets for the 40-unit Costa Rica development showcase
(tropical-minimalist; Blender/Cycles lookdev + glTF web textures). Sourced {TODAY}.

- `cc0/textures/<asset>/` - PBR surface maps, 2K, metallic-roughness workflow. Map naming:
  `<asset>_basecolor.jpg`, `<asset>_roughness.jpg`, `<asset>_ao.jpg`, `<asset>_metallic.jpg` (when
  provided), `<asset>_normal.png`. Basecolor/roughness/AO are JPG (size discipline); normals are
  PNG (lossless), **OpenGL/+Y convention** (glTF & Blender). 4K/8K available on Poly Haven.
- `cc0/hdris/<name>.hdr` - 4K Radiance HDRIs for Cycles IBL: crisp midday partly-cloudy sky
  (`kloofendal_48d_partly_cloudy_puresky`) + warm golden-hour sunset (`kiara_8_sunset`).
- `cc0/models/<name>/<name>.glb` - self-contained GLB (embedded textures), web-ready. Poly Haven
  photoreal plants also keep their `.blend` source; Quaternius low-poly palms/grass/bush are
  **stylized** (best for the WebGL viewer; prefer Poly Haven plants in photoreal renders).
- `manifest.json` - machine-readable index: `id`, `type`, `path`, `license`, `source_url`,
  `maps`, `resolution`, `triangles`, `intended_use`, per-file `validation` (size/magic/dims),
  `notes`, plus `gaps`. Paths are relative to the project root.
- `_tools/` - the sourcing scripts + fetch log (provenance/reproducibility; not part of the library).

**License blanket statement:** every asset under `cc0/` is **CC0 1.0 Universal** (Poly Haven;
Quaternius "Ultimate Nature" via the LICENSES.md-verified trebeljahr/quaternius-showcase mirror).
Public domain - no attribution required, commercial use OK. Each manifest entry records its
`source_url` for audit.

Library: {by_type.get('texture', 0)} texture sets, {by_type.get('hdri', 0)} HDRIs, {by_type.get('model', 0)} models,
{file_count} files, {round(total_bytes / 1e6, 1)} MB. Validation: {"ALL PASS" if validation_ok else "SEE MANIFEST"}.
Gaps: pool water stays procedural; no photoreal CC0 palm (stylized Quaternius palms instead);
furniture left to the orchestrator's procedural build (see `manifest.json` -> `gaps`).
"""

with open(os.path.join(ASSETS, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

# tidy stray probe file
stray = os.path.join(TOOLS, "pp04.gltf")
if os.path.exists(stray):
    os.remove(stray)

print(f"manifest.json written: {len(assets)} assets, {file_count} files, {round(total_bytes/1e6,1)} MB")
print(f"validation_all_ok={validation_ok} missing={missing_files}")
print(f"counts={by_type}")
