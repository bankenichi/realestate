#!/usr/bin/env python3
"""Encode a captured flyby frame sequence into a titled MP4.

Input : <frames_dir>/f_####.jpg + manifest.json  (written by the website capture script)
Output: <out.mp4>  (H.264 / yuv420p / faststart, 12 fps, no audio)

Usage: python scripts/encode_flyby.py <frames_dir> <out.mp4> <A|B> [--crf 20]
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

FFMPEG = "ffmpeg"
FONT_SANS_B = "C\\:/Windows/Fonts/segoeuib.ttf"
FONT_SANS = "C\\:/Windows/Fonts/segoeui.ttf"
FONT_MONO_B = "C\\:/Windows/Fonts/consolab.ttf"
FONT_MONO = "C\\:/Windows/Fonts/consola.ttf"

TITLES = {
    "A": [
        "01  \u00b7  Aerial masterplan",
        "02  \u00b7  Pool & ranchos",
        "03  \u00b7  Coworking pavilion",
        "04  \u00b7  Gym pavilion",
        "05  \u00b7  Parking podium",
        "06  \u00b7  Golden hour",
    ],
    "B": [
        "01  \u00b7  Aerial masterplan",
        "02  \u00b7  Pool & ranchos",
        "03  \u00b7  Gym pavilion",
        "04  \u00b7  Coworking pavilion",
        "05  \u00b7  Hero townhome interior",
        "06  \u00b7  Golden hour",
    ],
}
CHIPS = {
    "A": "OPTION A  \u00b7  APARTMENTS",
    "B": "OPTION B  \u00b7  TOWNHOMES",
}


def esc_path(p: Path) -> str:
    return p.resolve().as_posix().replace(":", "\\:")


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    frames = Path(sys.argv[1])
    out = Path(sys.argv[2])
    opt = sys.argv[3].upper()
    crf = "22"
    if "--crf" in sys.argv:
        crf = sys.argv[sys.argv.index("--crf") + 1]

    man = json.loads((frames / "manifest.json").read_text(encoding="utf-8"))
    fps = man["fps"]
    chapters = man["chapters"]
    titles = TITLES[opt]
    if len(titles) != len(chapters):
        raise SystemExit(f"title count {len(titles)} != chapter count {len(chapters)}")

    first = frames / "f_0000.jpg"
    last = frames / f"f_{man['total'] - 1:04d}.jpg"
    if not first.exists() or not last.exists():
        raise SystemExit("frame sequence incomplete")

    tmp = frames / "_ff"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)

    def textfile(name: str, text: str) -> str:
        p = tmp / name
        p.write_text(text, encoding="utf-8")
        return esc_path(p)

    total_dur = man["total"] / fps
    chain = []

    # top-left brand chip
    chain.append(
        f"drawtext=fontfile='{FONT_MONO_B}':text='COSTA RICA 40':fontsize=15:fontcolor=white:"
        f"box=1:boxcolor=black@0.42:boxborderw=11:x=36:y=30"
    )
    # top-right option chip
    chip_tf = textfile("chip.txt", CHIPS[opt])
    chain.append(
        f"drawtext=fontfile='{FONT_SANS_B}':textfile='{chip_tf}':fontsize=15:fontcolor=0xF2D9A0:"
        f"box=1:boxcolor=black@0.42:boxborderw=11:x=w-tw-36:y=30"
    )
    # bottom-right caption
    live_tf = textfile("live.txt", "LIVE 3D SHOWCASE  \u00b7  WEBGL")
    chain.append(
        f"drawtext=fontfile='{FONT_MONO}':textfile='{live_tf}':fontsize=13:fontcolor=white@0.86:"
        f"shadowx=0:shadowy=1:shadowcolor=black@0.65:x=w-tw-38:y=h-th-40"
    )
    # chapter captions (fade in / out per chapter)
    t = 0.0
    for i, ch in enumerate(chapters):
        dur = ch["frames"] / fps
        t0 = t + 0.12
        t1 = t + dur - 0.08
        tf = textfile(f"cap_{i}.txt", titles[i])
        alpha = (
            f"if(lt(t,{t0 + 0.35:.3f}),clip((t-{t0:.3f})/0.35,0,1),"
            f"if(gt(t,{t1 - 0.3:.3f}),clip(({t1:.3f}-t)/0.3,0,1),1))"
        )
        chain.append(
            f"drawtext=fontfile='{FONT_SANS_B}':textfile='{tf}':fontsize=25:fontcolor=white:"
            f"box=1:boxcolor=black@0.40:boxborderw=15:x=38:y=h-th-58:"
            f"enable='between(t,{t0:.3f},{t1:.3f})':alpha='{alpha}'"
        )
        t += dur
    # picture fade in / out, then convert the full-range JPEG frames to standard limited-range 4:2:0
    chain.append(f"fade=t=in:st=0:d=0.45")
    chain.append(f"fade=t=out:st={total_dur - 0.65:.3f}:d=0.65")
    chain.append("scale=in_range=full:out_range=limited:flags=lanczos")
    chain.append("format=yuv420p")

    fscript = tmp / "filter.txt"
    fscript.write_text("[0:v]" + ",".join(chain) + "[v]\n", encoding="utf-8")

    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "warning", "-y",
        "-framerate", str(fps), "-start_number", "0",
        "-i", str(frames / "f_%04d.jpg"),
        "-/filter_complex", str(fscript),
        "-map", "[v]",
        "-c:v", "libx264", "-preset", "slow", "-crf", crf,
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-r", str(fps), "-g", str(fps * 2),
        "-movflags", "+faststart", "-an",
        str(out),
    ]
    print("RUN", " ".join(cmd))
    rc = subprocess.run(cmd).returncode
    if rc == 0:
        print(f"OK {out} {out.stat().st_size/1024:.0f} KB  {total_dur:.2f}s  {man['total']} frames @ {fps} fps")
    return rc


if __name__ == "__main__":
    sys.exit(main())
