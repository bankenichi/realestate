#!/usr/bin/env python3
"""Assemble the static showcase website in site/ from the project's sources.

What it does (idempotent - safe to re-run after any source change):
  web_viewer/index.html (body.in-site injected) + src/ + vendor/ + public/data + public/models
        -> site/viewer/
  blueprints/opt_A/*.svg, blueprints/opt_B/*.svg
        -> site/assets/blueprints/opt_A|opt_B/
  blueprints/*/hero_*_room_schedule.json
        -> room-schedule + openings tables inside site/blueprints.html
  deliverables/cost_comparison_A_vs_B.{pdf,pptx}
        -> site/assets/docs/
  actual file sizes of the four downloads
        -> download card labels in site/index.html
  site/assets/img, site/assets/video, site/assets/css, site/assets/js, the three HTML pages
        -> authored in place, never regenerated here (except the marked schedule blocks)

Usage:
  python scripts/build_site.py [--captures <shots_dir>]

  --captures <shots_dir>   optional: refresh the curated stills in site/assets/img from a
                           capture folder produced by scripts/site_capture.mjs (only the
                           names in CURATED_STILLS are copied; other captures are ignored).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

# Stills actually referenced by the site pages (output name -> capture name).
CURATED_STILLS = {
    "A_aerial.jpg": "A_aerial.jpg",        # hero video poster
    "A_pool.jpg": "A_pool.jpg",            # bento tall tile + Option A film poster
    "A_pool_wide.jpg": "A_pool_wide.jpg",  # Option A card
    "A_gym_int.jpg": "A_gym_int.jpg",      # bento
    "A_cowork_int.jpg": "A_cowork_int.jpg",  # bento + viewer band
    "B_pool.jpg": "B_pool.jpg",            # Option B film poster
    "B_pool_wide.jpg": "B_pool_wide.jpg",  # Option B card
    "B_dogpark.jpg": "B_dogpark.jpg",      # bento
    "B_hero.jpg": "B_hero.jpg",            # bento
}

OPENING_KIND = {
    "entry": "Entry door", "door": "Door", "cased": "Cased opening",
    "slide": "Sliding door", "win": "Window",
    "int": "Interior door", "ext": "Exterior door", "fixed": "Fixed glazing", "slider": "Sliding door",
}
FINISH = {
    "epoxy": "Epoxy floor", "oak": "Oak", "porcel": "Porcelain tile",
    "paver": "Paver", "grass": "Lawn",
}
DASH = "&mdash;"

log: list[str] = []


def say(msg: str) -> None:
    log.append(msg)
    print(msg)


# ── generic helpers ────────────────────────────────────────────────────────────
def copy_tree_fresh(src: Path, dst: Path, exclude: tuple[str, ...] = (".gitkeep",)) -> int:
    """Replace dst with a fresh copy of src (skipping excluded file names). Returns file count."""
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=lambda _d, names: [n for n in names if n in exclude])
    return sum(1 for p in dst.rglob("*") if p.is_file())


def copy_flat(src: Path, dst: Path, pattern: str = "*.svg") -> int:
    """Copy files matching pattern from src into dst, removing stale files of that pattern."""
    dst.mkdir(parents=True, exist_ok=True)
    keep = set()
    n = 0
    for p in sorted(src.glob(pattern)):
        if p.is_file():
            shutil.copy2(p, dst / p.name)
            keep.add(p.name)
            n += 1
    for old in dst.glob(pattern):
        if old.name not in keep:
            old.unlink()
    return n


def human_size(n: int) -> str:
    if n >= 1024 * 1024:
        return f"{n / (1024 * 1024):.1f} MB"
    return f"{n / 1024:.0f} KB"


def num(v: float, nd: int = 1) -> str:
    """Format a number without trailing zeros (9.30 -> 9.3, 0.20 -> 0.2, 7.845 -> 7.85)."""
    s = f"{float(v):.{nd}f}".rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


def fnum(v: float, nd: int = 1) -> str:
    """Format a number with fixed decimals (39.0, 100.3, 128.74)."""
    return f"{float(v):.{nd}f}"


def signed(v: float, nd: int = 1) -> str:
    s = f"{v:+.{nd}f}"
    return s.replace("-", "&minus;")


# ── viewer ─────────────────────────────────────────────────────────────────────
def build_viewer() -> None:
    wv = ROOT / "web_viewer"
    dst = SITE / "viewer"
    dst.mkdir(parents=True, exist_ok=True)

    src_html = (wv / "index.html").read_text(encoding="utf-8")
    if "<body>" not in src_html:
        raise SystemExit("web_viewer/index.html: expected a plain <body> tag to mark as in-site")
    out_html = src_html.replace("<body>", '<body class="in-site">', 1)
    out_html = out_html.replace(
        '<link rel="icon" href="data:,">',
        '<link rel="icon" href="../assets/img/favicon.svg" type="image/svg+xml">',
        1,
    )
    (dst / "index.html").write_text(out_html, encoding="utf-8")

    for sub in ("src", "vendor"):
        n = copy_tree_fresh(wv / sub, dst / sub)
        say(f"viewer/{sub}: {n} files")
    for sub in ("data", "models"):
        n = copy_tree_fresh(wv / "public" / sub, dst / sub)
        say(f"viewer/{sub}: {n} files")


# ── docs / blueprints assets ───────────────────────────────────────────────────
def build_assets() -> None:
    docs_dst = SITE / "assets" / "docs"
    docs_dst.mkdir(parents=True, exist_ok=True)
    for name in ("cost_comparison_A_vs_B.pdf", "cost_comparison_A_vs_B.pptx"):
        src = ROOT / "deliverables" / name
        if not src.exists():
            raise SystemExit(f"missing deliverable: {src}")
        shutil.copy2(src, docs_dst / name)
    say(f"docs: {len(list(docs_dst.iterdir()))} files")

    for key in ("opt_A", "opt_B"):
        n = copy_flat(ROOT / "blueprints" / key, SITE / "assets" / "blueprints" / key, "*.svg")
        say(f"blueprints/{key}: {n} SVG sheets")


def build_captures(shots_dir: Path) -> None:
    img_dst = SITE / "assets" / "img"
    img_dst.mkdir(parents=True, exist_ok=True)
    for out_name, src_name in CURATED_STILLS.items():
        src = shots_dir / src_name
        if not src.exists():
            raise SystemExit(f"capture not found: {src}")
        shutil.copy2(src, img_dst / out_name)
    say(f"captures: refreshed {len(CURATED_STILLS)} stills from {shots_dir}")


# ── room schedules -> blueprints.html ──────────────────────────────────────────
def stat_chips(chips: list[tuple[str, str, str]]) -> str:
    out = ['      <div class="stat-chips">']
    for k, value, unit in chips:
        u = f" <small>{unit}</small>" if unit else ""
        out.append(f'        <div class="stat-chip"><span class="k">{k}</span><b>{value}{u}</b></div>')
    out.append("      </div>")
    return "\n".join(out)


def schedule_a_html() -> str:
    d = json.loads((ROOT / "blueprints" / "opt_A" / "hero_a_room_schedule.json").read_text(encoding="utf-8"))
    rooms = d["rooms"]

    # independent reconciliation from the raw room list
    sum_rep = round(sum(r["area_reported_m2"] for r in rooms), 2)
    sum_exact = round(sum(r["area_exact_m2"] for r in rooms), 2)
    if abs(sum_rep - d["sum_room_reported_m2"]) > 0.051:
        raise SystemExit(f"A schedule: sum of rooms {sum_rep} != JSON {d['sum_room_reported_m2']}")
    if abs(sum_exact - d["net_exact_m2"]) > 0.051:
        raise SystemExit(f"A schedule: exact sum {sum_exact} != JSON net_exact {d['net_exact_m2']}")
    residual = round(sum_rep - d["net_reported_m2"], 2)
    if abs(residual - d["rounding_residual_m2"]) > 0.051:
        raise SystemExit(f"A schedule: residual {residual} != JSON {d['rounding_residual_m2']}")

    openings = d["openings"]
    n_door = sum(1 for o in openings if o["kind"] in ("door", "entry", "cased"))
    n_win = sum(1 for o in openings if o["kind"] == "win")
    n_slide = sum(1 for o in openings if o["kind"] == "slide")
    fp = d["footprint_ext_m"]
    wc = d["wall_counts"]

    rows = []
    for r in rooms:
        rows.append(
            "<tr>"
            f"<td><b>{html.escape(r['name'])}</b></td>"
            f'<td class="num">{num(r["x"], 2)}, {num(r["y"], 2)}</td>'
            f'<td class="num">{num(r["w"], 2)} &times; {num(r["d"], 2)}</td>'
            f'<td class="num"><b>{fnum(r["area_reported_m2"], 1)}</b></td>'
            f"<td>{html.escape(r['material'])}</td>"
            "</tr>"
        )
    tfoot = [
        '<tr class="subtotal"><td>Sum of rounded rooms</td><td class="num">&mdash;</td><td class="num">&mdash;</td>'
        f'<td class="num">{fnum(sum_rep, 1)}</td><td>{fnum(sum_exact, 2)} m&sup2; before rounding</td></tr>',
        '<tr class="subtotal"><td>Rounded NET &middot; target '
        f'{fnum(d["net_target_m2"], 1)} &plusmn; {fnum(d["net_tolerance_m2"], 1)}</td><td class="num">&mdash;</td><td class="num">&mdash;</td>'
        f'<td class="num">{fnum(d["net_reported_m2"], 1)}</td>'
        f'<td>Residual {signed(residual, 1)} m&sup2; &mdash; rounding only (spec &sect;7.3)</td></tr>',
    ]

    op_rows = []
    for o in openings:
        frm = html.escape(o["frm"])
        to = html.escape(o["to"]) if o.get("to") else "Exterior"
        sill = o.get("sill_z")
        sill = 0.0 if sill is None else sill
        op_rows.append(
            "<tr>"
            f'<td style="font-family:var(--mono);font-size:12.5px">{html.escape(o["tag"])}</td>'
            f"<td>{OPENING_KIND.get(o['kind'], o['kind'])}</td>"
            f"<td>{frm} &rarr; {to}</td>"
            f'<td class="num">{num(o["width"], 2)}</td>'
            f'<td class="num">{num(sill, 2)} &rarr; {num(o["head_z"], 2)}</td>'
            "</tr>"
        )

    chips = [
        ("Net &middot; reported", fnum(d["net_reported_m2"], 1), "m&sup2;"),
        ("Sum of rounded rooms", fnum(sum_rep, 1), "m&sup2;"),
        ("Terrace", fnum(d["terrace_reported_m2"], 1), "m&sup2;"),
        ("Gross &middot; reported", fnum(d["gross_reported_m2"], 1), "m&sup2;"),
        ("Footprint &middot; ext", f'{fnum(fp["w"], 1)} &times; {fnum(fp["d"], 1)}', "m"),
        ("Corridor clear", fnum(d["corridor_clear_m"], 1), "m"),
        ("Walls", f'{wc["exterior"]} ext &middot; {wc["partitions"]} part.', ""),
        ("Openings", f'{n_door} doors &middot; {n_win} win &middot; {n_slide} slide', ""),
    ]

    return f'''<!--SCHEDULE_A:START-->
<div class="schedule-block" id="schedules-a">
  <h2>Hero A &mdash; room schedule</h2>
  <p>Ten rooms inside the {fnum(d["net_reported_m2"], 1)} m&sup2; net apartment. Dimensions are clear usable space (rule D20) &mdash; partitions and exterior walls sit outside the room rectangles. Source: <code>blueprints/opt_A/hero_a_room_schedule.json</code>.</p>
{stat_chips(chips)}
  <div class="table-wrap">
    <table class="data-table">
      <thead><tr><th>Room</th><th class="num">Position x, y (m)</th><th class="num">Size w &times; d (m)</th><th class="num">Area (m&sup2;)</th><th>Finish</th></tr></thead>
      <tbody>
        {chr(10).join("        " + r for r in rows).strip()}
      </tbody>
      <tfoot>
        {chr(10).join("        " + r for r in tfoot)}
      </tfoot>
    </table>
  </div>

  <details class="openings">
    <summary><span>Openings schedule<small>{len(openings)} openings &mdash; {n_door} doors &amp; cased openings, {n_win} windows, {n_slide} sliding doors to the terrace</small></span></summary>
    <div class="table-wrap">
      <table class="data-table">
        <thead><tr><th>Tag</th><th>Type</th><th>Connects</th><th class="num">Width (m)</th><th class="num">Sill &rarr; head (m)</th></tr></thead>
        <tbody>
          {chr(10).join("          " + r for r in op_rows).strip()}
        </tbody>
      </table>
    </div>
  </details>
</div>
<!--SCHEDULE_A:END-->'''


def schedule_b_html() -> str:
    d = json.loads((ROOT / "blueprints" / "opt_B" / "hero_b_room_schedule.json").read_text(encoding="utf-8"))
    rooms = d["rooms"]
    tot = d["totals"]

    gf = [r for r in rooms if r["floor"] == "1" and r["category"] != "outdoor"]
    uf = [r for r in rooms if r["floor"] == "2" and r["category"] != "outdoor"]
    outdoor = [r for r in rooms if r["category"] == "outdoor"]

    def net_sum(rs: list[dict]) -> float:
        return round(sum(r["net_m2"] for r in rs if r["counts_net"]), 2)

    # independent reconciliation: per-floor subtotals must equal the JSON totals
    checks = [
        ("GF net", net_sum(gf), tot["net_gf_m2"]),
        ("UF net", net_sum(uf), tot["net_uf_m2"]),
        ("NET total", round(net_sum(gf) + net_sum(uf), 2), tot["net_m2"]),
        ("garage", round(sum(r["net_m2"] for r in rooms if r["category"] == "garage"), 2), tot["garage_m2"]),
        ("corridor", round(sum(r["net_m2"] for r in outdoor if r["category"] == "outdoor" and "orridor" in r["name"]), 2), tot["corridor_m2"]),
        ("backyard", round(sum(r["net_m2"] for r in outdoor if r["category"] == "outdoor" and r["name"] == "Backyard"), 2), tot["backyard_m2"]),
    ]
    for label, got, want in checks:
        if abs(got - want) > 0.011:
            raise SystemExit(f"B schedule: {label} computed {got} != JSON {want}")
    excluded = [r for r in rooms if not r["counts_net"]]
    net_total = round(net_sum(gf) + net_sum(uf), 2)

    def row(r: dict) -> str:
        x1, y1, x2, y2 = r["rect_m"]
        w, dd = round(x2 - x1, 2), round(y2 - y1, 2)
        flag = '<span class="lvl">NET</span>' if r["counts_net"] else '<span class="lvl up">Excluded</span>'
        return (
            "<tr>"
            f"<td>{'GF' if r['floor'] == '1' and r['category'] != 'outdoor' else ('Outdoor' if r['category'] == 'outdoor' else 'UF')}</td>"
            f"<td><b>{html.escape(r['name'])}</b></td>"
            f'<td class="num">{num(x1, 2)}, {num(y1, 2)} &rarr; {num(x2, 2)}, {num(y2, 2)}</td>'
            f'<td class="num">{num(w, 2)} &times; {num(dd, 2)}</td>'
            f'<td class="num"><b>{fnum(r["net_m2"], 2)}</b></td>'
            f"<td>{flag}</td>"
            f"<td>{FINISH.get(r['material'], r['material'])}</td>"
            "</tr>"
        )

    def subtotal(label: str, value: float, note: str) -> str:
        return (
            f'<tr class="subtotal"><td colspan="4">{label}</td>'
            f'<td class="num">{fnum(value, 2)}</td><td colspan="2">{note}</td></tr>'
        )

    body = []
    body.append('<tr class="subtotal"><td colspan="7">Ground floor &mdash; garage and live rooms</td></tr>')
    body += [row(r) for r in gf]
    body.append(subtotal(f"Ground floor net &middot; {sum(1 for r in gf if r['counts_net'])} rooms", net_sum(gf), "sum of GF NET rows = " + fnum(tot["net_gf_m2"], 2)))
    body.append('<tr class="subtotal"><td colspan="7">Upper floor &mdash; bedrooms, office, baths and halls</td></tr>')
    body += [row(r) for r in uf]
    body.append(subtotal(f"Upper floor net &middot; {sum(1 for r in uf if r['counts_net'])} rooms", net_sum(uf), "sum of UF NET rows = " + fnum(tot["net_uf_m2"], 2)))
    body.append('<tr class="subtotal"><td colspan="7">Outdoor &mdash; green corridor and backyard (excluded from net)</td></tr>')
    body += [row(r) for r in outdoor]
    body.append(subtotal("Outdoor &middot; excluded from net", round(sum(r["net_m2"] for r in outdoor), 2), "corridor " + fnum(tot["corridor_m2"], 2) + " + backyard " + fnum(tot["backyard_m2"], 2)))
    body.append(subtotal("NET &middot; ground + upper floor", net_total, f"Rounded {fnum(tot['net_reported_m2'], 1)} m&sup2; &middot; target 128.7"))
    body.append(subtotal("Excluded &middot; garage + corridor + backyard", round(sum(r["net_m2"] for r in excluded), 2), f"garage {fnum(tot['garage_m2'], 2)} + corridor {fnum(tot['corridor_m2'], 2)} + backyard {fnum(tot['backyard_m2'], 2)}"))

    doors = d["door_schedule"]
    wins = d["window_schedule"]
    op_rows = []
    for o in doors:
        op_rows.append(
            "<tr>"
            f'<td style="font-family:var(--mono);font-size:12.5px">{html.escape(o["name"])}</td>'
            f"<td>{OPENING_KIND.get(o['kind'], o['kind'])}</td>"
            f"<td>Wall {html.escape(o['wall'])}</td>"
            f'<td class="num">{num(o["a"], 2)} &rarr; {num(o["b"], 2)}</td>'
            f'<td class="num">{num(o["z0"], 2)} &rarr; {num(o["z1"], 2)}</td>'
            "</tr>"
        )
    for o in wins:
        op_rows.append(
            "<tr>"
            f'<td style="font-family:var(--mono);font-size:12.5px">{html.escape(o["name"])}</td>'
            f"<td>{OPENING_KIND.get(o['kind'], o['kind'])}</td>"
            f"<td>Wall {html.escape(o['wall'])}</td>"
            f'<td class="num">{num(o["a0"], 2)} &rarr; {num(o["a1"], 2)}</td>'
            f'<td class="num">{num(o["z0"], 2)} &rarr; {num(o["z1"], 2)}</td>'
            "</tr>"
        )

    chips = [
        ("Net &middot; reported", fnum(tot["net_reported_m2"], 1), "m&sup2;"),
        ("Net &middot; exact", fnum(tot["net_m2"], 2), "m&sup2;"),
        ("Ground floor net", fnum(tot["net_gf_m2"], 2), "m&sup2;"),
        ("Upper floor net", fnum(tot["net_uf_m2"], 2), "m&sup2;"),
        ("Gross built &middot; 2 plates", fnum(tot["gross_m2"], 2), "m&sup2;"),
        ("Garage &middot; excluded", fnum(tot["garage_m2"], 2), "m&sup2;"),
        ("Green corridor &middot; 1.35 m", fnum(tot["corridor_m2"], 2), "m&sup2;"),
        ("Backyard &middot; excluded", fnum(tot["backyard_m2"], 2), "m&sup2;"),
    ]

    return f'''<!--SCHEDULE_B:START-->
<div class="schedule-block" id="schedules-b">
  <h2>Hero B &mdash; room schedule</h2>
  <p>{len(rooms)} entries across two floors plus the outdoor areas. NET counts the usable interior rooms only (stair included); the garage, green corridor and backyard are listed so every square metre of the plot is accounted for. Source: <code>blueprints/opt_B/hero_b_room_schedule.json</code>.</p>
{stat_chips(chips)}
  <div class="table-wrap">
    <table class="data-table">
      <thead><tr><th>Floor</th><th>Room</th><th class="num">Plan rect x1, y1 &rarr; x2, y2 (m)</th><th class="num">Size w &times; d (m)</th><th class="num">Area (m&sup2;)</th><th>Counts toward net</th><th>Finish</th></tr></thead>
      <tbody>
        {chr(10).join("        " + r for r in body).strip()}
      </tbody>
    </table>
  </div>

  <details class="openings">
    <summary><span>Openings schedule<small>{len(doors)} doors &amp; sliders and {len(wins)} windows &mdash; wall, span along the wall, sill &rarr; head height</small></span></summary>
    <div class="table-wrap">
      <table class="data-table">
        <thead><tr><th>Name</th><th>Type</th><th>Wall</th><th class="num">Span a &rarr; b (m)</th><th class="num">Sill &rarr; head (m)</th></tr></thead>
        <tbody>
          {chr(10).join("          " + r for r in op_rows).strip()}
        </tbody>
      </table>
    </div>
  </details>
</div>
<!--SCHEDULE_B:END-->'''


def inject_schedule(page: str, key: str, block: str) -> str:
    """Replace the marked schedule region (or the original placeholder) in blueprints.html."""
    start, end = f"<!--SCHEDULE_{key}:START-->", f"<!--SCHEDULE_{key}:END-->"
    # indent the whole block to sit neatly inside its container (same result on every run)
    indented = "\n".join(("    " + line if line else line) for line in block.splitlines())
    pattern = re.compile(r"[ \t]*" + re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if pattern.search(page):
        return pattern.sub(lambda _m: indented, page, count=1)
    placeholder = f"<!--SCHEDULE_{key}-->"
    if placeholder in page:
        if "    " + placeholder in page:
            return page.replace("    " + placeholder, indented, 1)
        return page.replace(placeholder, indented, 1)
    raise SystemExit(f"blueprints.html: no {placeholder} or marked region for schedule {key}")


def build_blueprints_page() -> None:
    path = SITE / "blueprints.html"
    page = path.read_text(encoding="utf-8")
    page = inject_schedule(page, "A", schedule_a_html())
    page = inject_schedule(page, "B", schedule_b_html())
    path.write_text(page, encoding="utf-8")
    say("blueprints.html: schedules A and B reconciled to JSON and injected")


# ── download labels in index.html ──────────────────────────────────────────────
def set_size_label(page: str, placeholder: str, label: str, size_text: str) -> str:
    if placeholder in page:
        return page.replace(placeholder, size_text)
    pattern = re.compile(r"(" + re.escape(label) + r" &middot; )[^<]*(</span>)")
    page, n = pattern.subn(lambda m: m.group(1) + size_text + m.group(2), page, count=1)
    if n != 1:
        raise SystemExit(f"index.html: could not locate size label for {label}")
    return page


def build_download_labels() -> None:
    path = SITE / "index.html"
    page = path.read_text(encoding="utf-8")
    targets = [
        ("__SIZE_PDF__", "PDF", SITE / "assets" / "docs" / "cost_comparison_A_vs_B.pdf"),
        ("__SIZE_PPTX__", "PPTX", SITE / "assets" / "docs" / "cost_comparison_A_vs_B.pptx"),
        ("__SIZE_GLBA__", "GLB", SITE / "viewer" / "models" / "opt_A.glb"),
        ("__SIZE_GLBB__", "GLB", SITE / "viewer" / "models" / "opt_B.glb"),
    ]
    # the two GLB cards both say "GLB"; handle them by URL so the right size lands on the right card
    for ph, label, p in targets[:2]:
        page = set_size_label(page, ph, label, human_size(p.stat().st_size))
    for opt, ph in (("A", "__SIZE_GLBA__"), ("B", "__SIZE_GLBB__")):
        p = SITE / "viewer" / "models" / f"opt_{opt}.glb"
        size = human_size(p.stat().st_size)
        if ph in page:
            page = page.replace(ph, size)
        else:
            pat = re.compile(r'(models/opt_' + opt + r'\.glb"[^>]*>.*?<span class="dl-meta"><span>GLB &middot; )[^<]*(</span>)', re.DOTALL)
            page, n = pat.subn(lambda m: m.group(1) + size + m.group(2), page, count=1)
            if n != 1:
                raise SystemExit(f"index.html: could not locate GLB size label for option {opt}")
    for ph in ("__SIZE_PDF__", "__SIZE_PPTX__", "__SIZE_GLBA__", "__SIZE_GLBB__"):
        if ph in page:
            raise SystemExit(f"index.html: placeholder {ph} left unresolved")
    path.write_text(page, encoding="utf-8")
    sizes = ", ".join(f"{p.name} {human_size(p.stat().st_size)}" for _, _, p in targets)
    say(f"index.html: download sizes -> {sizes}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--captures", type=Path, default=None, help="optional capture folder (site_assets/shots) to refresh curated stills from")
    args = ap.parse_args()

    if not SITE.exists():
        raise SystemExit("site/ folder not found - nothing to assemble into")
    build_viewer()
    build_assets()
    if args.captures:
        build_captures(args.captures.resolve())
    build_blueprints_page()
    build_download_labels()

    (SITE / ".nojekyll").write_text("", encoding="utf-8")

    total = sum(p.stat().st_size for p in SITE.rglob("*") if p.is_file())
    files = sum(1 for p in SITE.rglob("*") if p.is_file())
    say(f"site/: {files} files, {total / (1024 * 1024):.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
