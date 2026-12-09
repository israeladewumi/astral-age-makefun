#!/usr/bin/env python3
"""Chrome geometry, glowing sigils, crystal monoliths, the star gate
and the reflective ground for 'Astral Age'.

Sigils are drawn twice: baked into the scene and onto a separate
rotator layer (build/rot-N.png) that make_video.py spins slowly, so
the rings visibly turn while a shot plays. Chrome rings carry
nebula-coloured reflection arcs and a hard specular highlight.
"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1620, 2880
GOLD = (255, 196, 86)


def rng(seed):
    return np.random.default_rng(seed)


# ---------------------------------------------------------------- chrome
def chrome_gradient(width, height):
    """Vertical chrome banding: white / cyan / deep blue / white."""
    t = np.linspace(0, 1, height, dtype=np.float32)[:, None]
    stops = np.array([0.00, 0.18, 0.38, 0.52, 0.66, 0.84, 1.00], dtype=np.float32)
    cols = np.array([
        (250, 252, 255), (170, 225, 255), (52, 110, 210), (16, 26, 80),
        (120, 190, 250), (235, 245, 255), (140, 170, 230)], dtype=np.float32)
    out = np.zeros((height, width, 3), dtype=np.float32)
    for c in range(3):
        out[..., c] = np.interp(t[:, 0], stops, cols[:, c])[:, None]
    return Image.fromarray(out.astype(np.uint8), "RGB").convert("RGBA")


def chrome_ring(img, cx, cy, rad, thick, squash=1.0, reflect=(168, 92, 255)):
    """A chrome torus ring with nebula reflections and a specular arc."""
    layer = chrome_gradient(W, H)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([cx - rad, cy - rad * squash, cx + rad, cy + rad * squash], fill=255)
    md.ellipse([cx - rad + thick, cy - (rad - thick) * squash,
                cx + rad - thick, cy + (rad - thick) * squash], fill=0)
    layer.putalpha(mask)
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img, "RGBA")
    # coloured reflection arcs on the band
    mid = rad - thick / 2
    d.arc([cx - mid, cy - mid * squash, cx + mid, cy + mid * squash],
          15, 95, fill=reflect + (150,), width=int(thick * 0.55))
    d.arc([cx - mid, cy - mid * squash, cx + mid, cy + mid * squash],
          195, 265, fill=(120, 240, 255, 130), width=int(thick * 0.5))
    # specular highlight (top-left) and rims
    d.arc([cx - mid, cy - mid * squash, cx + mid, cy + mid * squash],
          205, 285, fill=(255, 255, 255, 230), width=max(5, int(thick * 0.28)))
    d.ellipse([cx - rad, cy - rad * squash, cx + rad, cy + rad * squash],
              outline=(255, 255, 255, 225), width=5)
    d.ellipse([cx - rad + thick, cy - (rad - thick) * squash,
               cx + rad - thick, cy + (rad - thick) * squash],
              outline=(20, 30, 90, 210), width=4)
    # small gold studs around the ring
    for i in range(8):
        ang = 2 * math.pi * i / 8 + 0.39
        x = cx + math.cos(ang) * mid
        y = cy + math.sin(ang) * mid * squash
        rr = max(6, thick * 0.16)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=GOLD + (255,))
    return img


def chrome_pyramid(img, cx, cy, half_w, height):
    """Floating chrome pyramid with a gold apex orb and light beam."""
    grad = chrome_gradient(W, H)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.polygon([(cx, cy - height), (cx + half_w, cy), (cx - half_w, cy)], fill=255)
    grad.putalpha(mask)
    img.alpha_composite(grad)
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(cx, cy - height), (cx + half_w, cy), (cx, cy)], fill=(10, 16, 60, 115))
    d.line([(cx, cy - height), (cx - half_w, cy)], fill=(255, 255, 255, 235), width=6)
    d.line([(cx, cy - height), (cx + half_w, cy)], fill=(255, 210, 120, 205), width=5)
    d.line([(cx - half_w, cy), (cx + half_w, cy)], fill=(255, 255, 255, 205), width=5)
    # horizontal chrome bands
    for k in (0.3, 0.55, 0.8):
        y = cy - height * (1 - k)
        hw = half_w * k
        d.line([(cx - hw, y), (cx + hw, y)], fill=(255, 255, 255, 120), width=4)
    # apex orb with halo
    for rr, aa in ((76, 60), (48, 115), (28, 255)):
        d.ellipse([cx - rr, cy - height - rr, cx + rr, cy - height + rr],
                  fill=(255, 205, 92, aa))
    return img


# ---------------------------------------------------------------- sigils
def sigil(img, glow, rot, cx, cy, rad, colour=(120, 240, 255), squash=1.0,
          rings=3, ticks=24, rune_seed=5):
    """Concentric glowing sigil: rings, rune ticks, inner star polygon.

    Drawn on the scene, the glow layer, and the rotator layer (the
    rotator copy is spun by make_video.py; it must be centred on the
    frame centre to rotate in place, so callers pass rot=None for
    off-centre sigils).
    """
    r = rng(rune_seed)
    targets = [(glow, 255), (img, 240)]
    if rot is not None:
        targets.append((rot, 235))
    for target, base_a in targets:
        d = ImageDraw.Draw(target, "RGBA")
        for k in range(rings):
            rr = rad * (1.0 - k * 0.16)
            d.ellipse([cx - rr, cy - rr * squash, cx + rr, cy + rr * squash],
                      outline=colour + (base_a - k * 30,), width=max(4, int(rad * 0.016)))
        for i in range(ticks):
            ang = 2 * math.pi * i / ticks
            x1 = cx + math.cos(ang) * rad * 1.02
            y1 = cy + math.sin(ang) * rad * 1.02 * squash
            L = rad * (0.07 + 0.06 * float(r.random()))
            x2 = cx + math.cos(ang) * (rad * 1.02 + L)
            y2 = cy + math.sin(ang) * (rad * 1.02 + L) * squash
            d.line([(x1, y1), (x2, y2)], fill=colour + (base_a,), width=6)
            if r.random() < 0.4:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                px, py = -math.sin(ang) * L * 0.35, math.cos(ang) * L * 0.35 * squash
                d.line([(mx - px, my - py), (mx + px, my + py)],
                       fill=colour + (base_a,), width=5)
        pts = []
        n = 7
        for i in range(n * 2 + 1):
            ang = -math.pi / 2 + i * math.pi / n
            rr = rad * 0.62 if i % 2 == 0 else rad * 0.30
            pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * squash))
        d.line(pts, fill=colour + (base_a - 20,), width=max(4, int(rad * 0.014)))
        # small star nodes on the middle ring
        for i in range(7):
            ang = -math.pi / 2 + i * 2 * math.pi / 7
            x = cx + math.cos(ang) * rad * 0.84
            y = cy + math.sin(ang) * rad * 0.84 * squash
            rr = rad * 0.035
            d.polygon([(x, y - rr), (x + rr * 0.3, y), (x, y + rr), (x - rr * 0.3, y)],
                      fill=colour + (base_a,))
    return img, glow, rot


def crystal(img, glow, cx, base_y, height, half_w, tint=(120, 240, 230), lean=0.0):
    """A faceted crystal monolith rising from base_y."""
    top_x = cx + lean * height
    pts = [(cx - half_w, base_y), (cx - half_w * 0.55, base_y - height * 0.72),
           (top_x, base_y - height), (cx + half_w * 0.55, base_y - height * 0.72),
           (cx + half_w, base_y)]
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon(pts, fill=tint + (95,))
    d.polygon([(cx - half_w, base_y), (cx - half_w * 0.55, base_y - height * 0.72),
               (top_x, base_y - height), (cx, base_y)], fill=(235, 255, 255, 55))
    d.line([(cx - half_w * 0.55, base_y - height * 0.72), (cx - half_w * 0.2, base_y)],
           fill=(255, 255, 255, 120), width=4)
    d.polygon([(top_x, base_y - height), (cx + half_w * 0.55, base_y - height * 0.72),
               (cx + half_w, base_y), (cx, base_y)], fill=(18, 24, 80, 130))
    d.line(pts + [pts[0]], fill=(255, 255, 255, 230), width=5)
    d.line([(top_x, base_y - height), (cx, base_y)], fill=(255, 255, 255, 170), width=4)
    # inner glow core
    d.line([(cx, base_y - 40), (top_x, base_y - height + 60)], fill=tint + (150,), width=7)
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.polygon(pts, fill=tint + (80,))
    return img, glow


def star_gate(img, glow, cx, base_y, half_w, height, open_frac=1.0):
    """A chrome star gate: twin pillars, ring top, blazing doorway."""
    d = ImageDraw.Draw(img, "RGBA")
    top_y = base_y - height
    door_w = half_w * 0.78 * open_frac
    door_top = top_y + height * 0.16
    steps = 48
    for i in range(steps):
        t = i / steps
        y0 = door_top + (base_y - door_top) * t
        y1 = door_top + (base_y - door_top) * (t + 1 / steps) + 2
        col = (255, int(252 - 60 * t), int(235 - 110 * t))
        d.rectangle([cx - door_w, y0, cx + door_w, y1], fill=col + (255,))
    rcx, rcy = cx, door_top + (base_y - door_top) * 0.42
    for k in range(11):
        ang = -math.pi / 2 + (k - 5) * 0.30
        ex = rcx + math.cos(ang) * door_w * 1.7
        ey = rcy + math.sin(ang) * door_w * 1.7
        d.line([(rcx, rcy), (ex, ey)], fill=(255, 255, 255, 80), width=11)
    for rr, aa in ((165, 90), (110, 145), (62, 205)):
        d.ellipse([rcx - rr, rcy - rr, rcx + rr, rcy + rr], fill=(255, 255, 240, aa))
    d.rectangle([cx - door_w, door_top, cx + door_w, base_y],
                outline=(255, 210, 120, 235), width=8)
    d.arc([cx - door_w, door_top - door_w * 0.55, cx + door_w, door_top + door_w * 0.55],
          180, 360, fill=(255, 210, 120, 235), width=8)
    # doorway star field: the gate opens onto other stars
    r = rng(4242)
    for _ in range(60):
        x = cx + (float(r.random()) * 2 - 1) * door_w * 0.92
        y = door_top + float(r.random()) * (base_y - door_top)
        rr = 2 + float(r.random()) * 4
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(190, 220, 255, 200))
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.rectangle([cx - door_w, top_y + height * 0.16, cx + door_w, base_y],
                 fill=(255, 240, 190, 210))
    pw = half_w * 0.24
    for sx in (-1, 1):
        x0 = cx + sx * half_w - (pw if sx > 0 else 0)
        x1 = x0 + pw
        grad = chrome_gradient(W, H)
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).rectangle([x0, top_y, x1, base_y], fill=255)
        grad.putalpha(mask)
        img.alpha_composite(grad)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([x0, top_y, x1, base_y], outline=(255, 255, 255, 215), width=5)
        d.rectangle([x0 - 8, top_y - 26, x1 + 8, top_y + 14], fill=GOLD + (255,))
        # gold rune strip down each pillar
        for k in range(6):
            y = top_y + 90 + k * (height - 180) / 5
            d.polygon([(x0 + pw / 2, y - 16), (x0 + pw / 2 + 10, y),
                       (x0 + pw / 2, y + 16), (x0 + pw / 2 - 10, y)],
                      fill=GOLD + (255,))
    chrome_ring(img, cx, top_y - half_w * 0.12, half_w * 1.06, int(half_w * 0.16),
                reflect=(255, 200, 110))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([cx - 32, top_y - half_w * 0.12 - half_w * 1.06 - 32,
               cx + 32, top_y - half_w * 0.12 - half_w * 1.06 + 32],
              fill=(120, 240, 255, 255))
    return img, glow


def ground(img, y, colour=(10, 6, 34), glow_colour=(120, 200, 255)):
    """Reflective dark ground with a light pool and sparkle reflections."""
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, y, W, H], fill=colour + (222,))
    pool = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pool)
    for i in range(6):
        a = 100 - i * 13
        pd.ellipse([W * 0.5 - 600 + i * 70, y - 30 + i * 30,
                    W * 0.5 + 600 - i * 70, y + 180 + i * 30],
                   fill=glow_colour + (max(a, 8),))
    pool = pool.filter(ImageFilter.GaussianBlur(38))
    img.alpha_composite(pool)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(0, y), (W, y)], fill=glow_colour + (130,), width=4)
    r = rng(88)
    for _ in range(90):
        x = float(r.random() * W)
        yy = y + 20 + float(r.random()) * (H - y - 40)
        ln = 8 + float(r.random()) * 30
        d.line([(x, yy), (x + ln, yy)], fill=glow_colour + (int(40 + r.random() * 90),),
               width=3)
    return img


def rising_rings(img, glow, cx, base_y, count=4):
    """Rings of light rising from a ground sigil (ritual shot)."""
    d = ImageDraw.Draw(img, "RGBA")
    gd = ImageDraw.Draw(glow, "RGBA")
    for i in range(count):
        y = base_y - i * 210
        rad = 470 - i * 55
        a = 235 - i * 34
        d.ellipse([cx - rad, y - rad * 0.20, cx + rad, y + rad * 0.20],
                  outline=(140, 240, 255, a), width=12)
        gd.ellipse([cx - rad, y - rad * 0.20, cx + rad, y + rad * 0.20],
                   outline=(140, 240, 255, a), width=20)
    # vertical light motes rising inside the rings
    r = rng(31)
    for _ in range(26):
        x = cx + (float(r.random()) * 2 - 1) * 380
        y = base_y - float(r.random()) * 760
        rr = 5 + float(r.random()) * 9
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(190, 245, 255, 190))
    return img, glow
