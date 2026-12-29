#!/usr/bin/env python3
"""Encode a clean, caption-free background loop for the site hero from flyby frames.

Takes the first N frames of a captured flyby sequence (aerial masterplan chapter,
daylight) and plays them forward then reversed, so the clip loops seamlessly:
N frames forward + N reversed at the capture frame rate.

Usage: python scripts/encode_hero_loop.py <frames_dir> <out.mp4> [--frames 38] [--fps 12] [--crf 24]
"""
import shutil
import subprocess
import sys
from pathlib import Path

FFMPEG = "ffmpeg"


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    out = Path(sys.argv[2])
    n_frames = int(sys.argv[sys.argv.index("--frames") + 1]) if "--frames" in sys.argv else 38
    fps = int(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 12
    crf = sys.argv[sys.argv.index("--crf") + 1] if "--crf" in sys.argv else "24"

    if not (src / "f_0000.jpg").exists() or not (src / f"f_{n_frames - 1:04d}.jpg").exists():
        raise SystemExit(f"missing frames 0..{n_frames - 1} in {src}")

    tmp = src / "_ff_loop"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    chain = (
        f"[0:v]trim=start_frame=0:end_frame={n_frames},setpts=PTS-STARTPTS,split[a][b];"
        f"[b]reverse[r];[a][r]concat=n=2:v=1:a=0,"
        f"scale=in_range=full:out_range=limited:flags=lanczos,format=yuv420p[v]"
    )
    fscript = tmp / "filter.txt"
    fscript.write_text(chain + "\n", encoding="utf-8")

    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "warning", "-y",
        "-framerate", str(fps), "-start_number", "0",
        "-i", str(src / "f_%04d.jpg"),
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
        dur = 2 * n_frames / fps
        print(f"OK {out} {out.stat().st_size / 1024:.0f} KB  {dur:.2f}s  {2 * n_frames} frames @ {fps} fps")
    return rc


if __name__ == "__main__":
    sys.exit(main())
