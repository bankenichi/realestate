# CC0 Asset Library (`assets/`)

Curated **CC0 / public-domain** assets for the 40-unit Costa Rica development showcase
(tropical-minimalist; Blender/Cycles lookdev + glTF web textures). Sourced 2026-12-27.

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

Library: 6 texture sets, 2 HDRIs, 11 models,
43 files, 259.7 MB. Validation: ALL PASS.
Gaps: pool water stays procedural; no photoreal CC0 palm (stylized Quaternius palms instead);
furniture left to the orchestrator's procedural build (see `manifest.json` -> `gaps`).
