#!/usr/bin/env python3
"""Build keyframes.jpg from video.mp4 with the bounty's method:
eight stills sampled at (i+0.5)*D/8, tiled 4x2 into a 1004x886
sheet, JPEG -q:v 3 (falling back to -q:v 8 if over 1 MiB).
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
VIDEO = os.path.join(HERE, "video.mp4")
OUT = os.path.join(HERE, "keyframes.jpg")
LIMIT = 1_048_576


def duration():
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", VIDEO]).decode().strip()
    return float(out)


def main():
    os.makedirs(BUILD, exist_ok=True)
    dur = duration()
    stills = []
    for i in range(8):
        t = (i + 0.5) * dur / 8
        path = os.path.join(BUILD, f"still-{i}.png")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", VIDEO,
             "-frames:v", "1", "-vf", "scale=251:443", path], check=True)
        stills.append(path)
    for q in ("3", "8"):
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for s in stills:
            cmd += ["-i", s]
        filt = ("[0][1][2][3]hstack=4[top];[4][5][6][7]hstack=4[bot];"
                "[top][bot]vstack=2")
        cmd += ["-filter_complex", filt, "-frames:v", "1",
                "-q:v", q, OUT]
        subprocess.run(cmd, check=True)
        size = os.path.getsize(OUT)
        print(f"keyframes.jpg q={q}: {size} bytes")
        if size <= LIMIT:
            break
    else:
        sys.exit("keyframes.jpg still over 1 MiB at q=8")
    for s in stills:
        os.remove(s)


if __name__ == "__main__":
    main()
