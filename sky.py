#!/usr/bin/env python3
"""Nebula skies, starfields, planets and drifting particles for
'Astral Age'. All procedural (PIL + numpy), all original.

Scenes are 1620x2880. The nebula is layered value noise with ridged
filaments and a second noise layer breaking up the colour ramps, so
no two skies read the same; foreground bokeh particles add depth in
front of the traveller.
"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1620, 2880

# (deep, mid, bright, accent) per scene family
PALETTES = {
    "violet_gold": ((16, 6, 42), (74, 28, 140), (168, 92, 255), (255, 196, 86)),
    "teal_violet": ((4, 18, 38), (16, 92, 120), (64, 224, 208), (176, 120, 255)),
    "magenta_teal": ((26, 4, 44), (110, 22, 110), (255, 92, 196), (84, 232, 216)),
    "gold_dawn": ((30, 10, 48), (140, 62, 120), (255, 150, 84), (255, 220, 130)),
    "deep_blue": ((4, 8, 36), (24, 48, 140), (96, 160, 255), (255, 200, 110)),
    "aurora": ((3, 22, 30), (10, 110, 96), (90, 255, 190), (150, 120, 255)),
}


def rng(seed):
    return np.random.default_rng(seed)


def value_noise(seed, octaves=(6, 12, 24, 48, 96)):
    """Smooth multi-octave value noise in [0,1], shape (H, W)."""
    r = rng(seed)
    total = np.zeros((H, W), dtype=np.float32)
    weight = 0.0
    for i, cells in enumerate(octaves):
        small = r.random((cells * 16 // 9 + 2, cells + 2), dtype=np.float32)
        img = Image.fromarray((small * 255).astype(np.uint8)).resize(
            (W, H), Image.BICUBIC)
        amp = 1.0 / (1.6 ** i)
        total += np.asarray(img, dtype=np.float32) / 255.0 * amp
        weight += amp
    total /= weight
    lo, hi = total.min(), total.max()
    return (total - lo) / max(hi - lo, 1e-6)


def nebula(seed, palette_name, glow_spots=()):
    """Colourised nebula sky with radial glow spots and a starfield."""
    deep, mid, bright, accent = PALETTES[palette_name]
    n1 = value_noise(seed)
    n2 = value_noise(seed + 777)
    ridge = 1.0 - np.abs(n1 * 2.0 - 1.0)
    field = np.clip(0.55 * n1 + 0.45 * ridge ** 2, 0, 1)
    field = field ** 1.3

    def lerp(a, b, t):
        return np.array(a, dtype=np.float32) * (1 - t[..., None]) + \
            np.array(b, dtype=np.float32) * t[..., None]

    img = lerp(deep, mid, np.clip(field * 1.7, 0, 1))
    img = lerp(img, bright, np.clip((field - 0.42) * 1.9, 0, 1) * (0.35 + 0.65 * n2))
    img = lerp(img, accent, np.clip((field - 0.76) * 3.4, 0, 1) * 0.6)

    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    img *= (1.14 - 0.30 * yy)[..., None]

    xs = np.linspace(0, W, W, dtype=np.float32)[None, :]
    ys = np.linspace(0, H, H, dtype=np.float32)[:, None]
    for gx, gy, gr, col, gs in glow_spots:
        d2 = ((xs - gx) / gr) ** 2 + ((ys - gy) / gr) ** 2
        g = np.exp(-d2 * 2.2) * gs
        img += np.array(col, dtype=np.float32)[None, None, :] * g[..., None]

    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    draw_stars(out, seed + 31)
    return out


def draw_stars(img, seed, count=1150):
    """Dense starfield: pinpoints plus four-point sparkles."""
    r = rng(seed)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(count):
        x = float(r.random() * W)
        y = float(r.random() ** 1.12 * H)
        s = float(r.random())
        rad = 1.0 + s * 2.8
        warm = r.random() < 0.25
        col = (255, 226, 170) if warm else (225, 240, 255)
        a = int(95 + s * 160)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col + (a,))
    for _ in range(30):
        x = float(r.random() * W)
        y = float(r.random() * H * 0.85)
        L = 15 + float(r.random()) * 32
        wdt = 3.4
        col = (255, 244, 214, 240)
        d.polygon([(x, y - L), (x + wdt, y), (x, y + L), (x - wdt, y)], fill=col)
        d.polygon([(x - L, y), (x, y - wdt), (x + L, y), (x, y + wdt)], fill=col)
    return img


def planet(img, cx, cy, rad, tint=(150, 190, 255), crescent=True):
    """A banded gas planet with a lit crescent and a thin ring."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=tint + (255,))
    for i in range(-4, 5):
        y = cy + i * rad * 0.19
        shade = (90, 120, 210, 90) if i % 2 else (210, 225, 255, 70)
        d.rectangle([cx - rad, y - rad * 0.05, cx + rad, y + rad * 0.05], fill=shade)
    # storm spot
    d.ellipse([cx + rad * 0.15, cy + rad * 0.28, cx + rad * 0.55, cy + rad * 0.52],
              fill=(255, 190, 150, 160))
    if crescent:
        d.ellipse([cx - rad * 0.55, cy - rad * 1.02, cx + rad * 1.45, cy + rad * 0.98],
                  fill=(16, 14, 52, 185))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=255)
    layer.putalpha(mask)
    img.alpha_composite(layer)
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([cx - rad * 1.55, cy - rad * 0.34, cx + rad * 1.55, cy + rad * 0.34],
               outline=(255, 230, 180, 195), width=7)
    img.alpha_composite(ring)
    return img


def aurora_ribbons(img, seed=5, bands=3):
    """Wavy translucent aurora curtains across the upper sky."""
    r = rng(seed)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    cols = [(90, 255, 190), (120, 240, 255), (176, 120, 255)]
    for b in range(bands):
        base_y = 240 + b * 190
        amp = 90 + float(r.random()) * 60
        phase = float(r.random()) * 6.28
        col = cols[b % len(cols)]
        for k in range(9):
            a = int(52 - k * 5)
            pts_top = []
            pts_bot = []
            for i in range(41):
                x = W * i / 40
                y = base_y + math.sin(x / 260 + phase) * amp + k * 16
                pts_top.append((x, y))
                pts_bot.append((x, y + 130 - k * 9))
            d.polygon(pts_top + pts_bot[::-1], fill=col + (max(a, 6),))
    layer = layer.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(layer)
    return img


def foreground_particles(img, seed=17, count=46):
    """Soft bokeh orbs and bright motes in front of the scene."""
    r = rng(seed)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    for _ in range(count):
        x = float(r.random() * W)
        y = float(r.random() * H)
        rad = 8 + float(r.random()) * 46
        warm = r.random() < 0.4
        col = (255, 224, 160) if warm else (170, 235, 255)
        a = int(26 + r.random() * 60)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col + (a,))
        d.ellipse([x - rad * 0.35, y - rad * 0.35, x + rad * 0.35, y + rad * 0.35],
                  fill=col + (min(a + 70, 200),))
    layer = layer.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(layer)
    return img
