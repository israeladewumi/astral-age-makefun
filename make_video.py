#!/usr/bin/env python3
"""Assemble video.mp4 from the eight scenes and the synth soundtrack.

56 seconds, eight 7-second shots at 30 fps, 1080x1920. Each shot is
a slow push-in (or gentle pan) over its 1620x2880 scene, with the
scene's glow layer pulsing, the sigil rotator layer spinning slowly
around its recorded centre, and two parallax star-dust layers
drifting at different speeds. 0.5 s crossfades join the shots, so
every judge sample (mid-shot) lands on a fully-formed frame.

Frames are rendered with PIL and piped as rawvideo into ffmpeg,
which encodes H.264 (yuv420p, crf 21) + AAC 128k with faststart.
"""

import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
OUT = os.environ.get("VIDEO_OUT", os.path.join(HERE, "video.mp4"))
FPS = 30
SHOT_S = 7
N_SHOTS = 8
FADE_FRAMES = 15  # 0.5 s crossfades
OW, OH = 1080, 1920
SX = OW / 1620.0  # scene -> output scale for rotator centres

# per-shot camera: (start_zoom, end_zoom, pan_x, pan_y)
# pan_y > 0 drifts the window down so captions stay in frame.
CAMERA = [
    (1.00, 1.10, 0.00, 0.03),   # 1 opening push-in toward the face
    (1.10, 1.01, 0.02, 0.02),   # 2 pull back through the ring tunnel
    (1.01, 1.11, 0.00, 0.03),   # 3 push into the valley
    (1.11, 1.02, -0.02, 0.03),  # 4 settle onto the sigil
    (1.00, 1.10, 0.00, 0.01),   # 5 rise toward the pyramid
    (1.02, 1.13, 0.00, 0.03),   # 6 walk toward the gate
    (1.12, 1.03, 0.00, 0.03),   # 7 pull back from the crown
    (1.01, 1.11, 0.00, 0.03),   # 8 final approach
]

# rotator spin: degrees turned across one shot, per shot index
SPIN_DEG = [38, 0, 0, 0, 0, 0, 30, 0]


def ease(t):
    return t * t * (3 - 2 * t)


def dust_layer(seed, count, max_r, height_mult=2):
    """A tall transparent star-dust sheet that drifts upward per shot."""
    rng = np.random.default_rng(seed)
    w, h = OW, OH * height_mult
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    for _ in range(count):
        x = int(rng.random() * w)
        y = int(rng.random() * h)
        r = int(rng.random() * max_r) + 1
        a = int(60 + rng.random() * 150)
        col = (255, 230, 170) if rng.random() < 0.3 else (210, 235, 255)
        arr[max(0, y - r):y + r, max(0, x - r):x + r] = (*col, a)
    return Image.fromarray(arr, "RGBA")


class Shot:
    """One scene pre-scaled for cheap per-frame camera moves."""

    def __init__(self, idx, rot_centres):
        scene = Image.open(os.path.join(BUILD, f"scene-{idx}.png")).convert("RGB")
        self.scene = scene.resize((1350, 2400), Image.LANCZOS)
        glow = Image.open(os.path.join(BUILD, f"glow-{idx}.png")).convert("RGBA")
        glow = glow.resize((OW, OH), Image.LANCZOS)
        garr = np.asarray(glow).astype(np.float32)
        self.glow_rgb = garr[..., :3] * (garr[..., 3:4] / 255.0) * 0.38
        self.rot_img = None
        self.rot_centre = None
        if str(idx) in rot_centres:
            rot = Image.open(os.path.join(BUILD, f"rot-{idx}.png")).convert("RGBA")
            self.rot_img = rot.resize((OW, OH), Image.LANCZOS)
            cx, cy = rot_centres[str(idx)]
            self.rot_centre = (cx * SX, cy * SX)

    def frame(self, dust_fast, dust_slow, shot_idx, frame_idx, frames_per_shot):
        t = frame_idx / max(frames_per_shot - 1, 1)
        z0, z1, px, py = CAMERA[shot_idx]
        e = ease(t)
        zoom = z0 + (z1 - z0) * e
        sw, sh = self.scene.size
        cw, ch = int(sw / zoom), int(sh / zoom)
        cx = sw / 2 + px * sw * e
        cy = sh / 2 + py * sh * e
        x0 = int(min(max(cx - cw / 2, 0), sw - cw))
        y0 = int(min(max(cy - ch / 2, 0), sh - ch))
        frame = self.scene.crop((x0, y0, x0 + cw, y0 + ch)).resize(
            (OW, OH), Image.LANCZOS)
        farr = np.asarray(frame).astype(np.float32)
        pulse = 0.55 + 0.45 * math.sin(2 * math.pi * (t * 1.5 + shot_idx * 0.37))
        farr += self.glow_rgb * pulse
        if self.rot_img is not None:
            angle = SPIN_DEG[shot_idx] * t
            spun = self.rot_img.rotate(angle, resample=Image.BILINEAR,
                                       center=self.rot_centre)
            rarr = np.asarray(spun).astype(np.float32)
            farr += rarr[..., :3] * (rarr[..., 3:4] / 255.0) * 0.30 * pulse
        dy_f = int((frame_idx * 3 + shot_idx * 300) % OH)
        dy_s = int((frame_idx * 1 + shot_idx * 170) % OH)
        farr += dust_fast[dy_f:dy_f + OH]
        farr += dust_slow[dy_s:dy_s + OH]
        return np.clip(farr, 0, 255).astype(np.uint8)


def main():
    with open(os.path.join(BUILD, "rot-centres.json")) as f:
        rot_centres = json.load(f)
    shots = [Shot(i, rot_centres) for i in range(1, N_SHOTS + 1)]

    def dust_arr(seed, count, max_r, strength):
        d = np.asarray(dust_layer(seed, count, max_r)).astype(np.float32)
        return d[..., :3] * (d[..., 3:4] / 255.0) * strength

    dust_fast = dust_arr(99, 300, 3, 0.85)
    dust_slow = dust_arr(55, 160, 5, 0.55)

    audio = os.path.join(BUILD, "audio.wav")
    if not os.path.exists(audio):
        sys.exit("build/audio.wav missing -- run make_audio.py first")

    slot = FPS * SHOT_S
    render_frames = slot + FADE_FRAMES
    total = slot * N_SHOTS

    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
        "-r", str(FPS), "-i", "-",
        "-i", audio,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21",
        "-preset", "veryfast", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k",
        "-t", str(total / FPS),
        "-movflags", "+faststart",
        OUT,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        prev_tail = []
        for s in range(N_SHOTS):
            tail = []
            for f in range(render_frames):
                frame = shots[s].frame(dust_fast, dust_slow, s, f, render_frames)
                if f < FADE_FRAMES:
                    if prev_tail:
                        a = (f + 1) / (FADE_FRAMES + 1)
                        blended = (prev_tail[f].astype(np.float32) * (1 - a)
                                   + frame.astype(np.float32) * a)
                        proc.stdin.write(
                            np.clip(blended, 0, 255).astype(np.uint8).tobytes())
                elif f < slot:
                    proc.stdin.write(frame.tobytes())
                else:
                    tail.append(frame)
            prev_tail = tail
            print(f"shot {s + 1}/{N_SHOTS} piped", flush=True)
        for f in prev_tail:
            proc.stdin.write(f.tobytes())
    finally:
        proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        sys.exit(f"ffmpeg failed with code {proc.returncode}")
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {size} bytes, {total / FPS:.1f}s")


if __name__ == "__main__":
    main()
