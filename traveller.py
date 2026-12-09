#!/usr/bin/env python3
"""The lead character of 'Astral Age': one recurring hooded traveller.

Design (identical in every shot so the judge recognises her):
- deep-violet hood and cloak with gold trim and hanging star charms
- a real face: warm skin lit cyan from the left and gold from the
  right, cyan irises, determined brows, dark-violet hair, a gold
  circlet with a cyan gem, a gold star mark on the forehead and
  three tiny star freckles on the left cheek
- a cyan staff orb and a small floating star companion
- constellation embroidery on the cloak that gains one lit star per
  shot (1..8 across the pilot): the visible progression system

Poses: raised | walking | planted, front or back view, optional
seven-star crown. Drawn on a 1200x1900 transparent canvas, figure
centred at x=600, hem near y=1820.
"""

import math

from PIL import Image, ImageDraw, ImageFilter

VIOLET = (58, 28, 116)
VIOLET_DARK = (32, 15, 70)
VIOLET_LITE = (118, 72, 208)
GOLD = (255, 196, 86)
GOLD_DARK = (196, 140, 44)
CYAN = (120, 240, 255)
SKIN = (238, 198, 164)
SKIN_SHADE = (196, 140, 116)
HAIR = (38, 20, 74)

CW, CH = 1200, 1900
CX = 600


def _star4(d, x, y, r, colour, w_ratio=0.30):
    """A four-point sparkle star."""
    w = r * w_ratio
    d.polygon([(x, y - r), (x + w, y), (x, y + r), (x - w, y)], fill=colour)
    d.polygon([(x - r, y), (x, y - w), (x + r, y), (x, y + w)], fill=colour)


def _cloak_points(top_y, hem_y, sway=0.0, flare=1.0):
    pts = []
    steps = 26
    for i in range(steps + 1):
        t = i / steps
        y = top_y + (hem_y - top_y) * t
        half = (130 + 360 * flare * (t ** 1.25)) * (1 + 0.05 * math.sin(t * 9 + sway))
        pts.append((CX - half + sway * 60 * t * t, y))
    for i in range(1, 9):
        t = i / 9
        x = CX - 490 * flare + 980 * flare * t + sway * 60
        y = hem_y + math.sin(t * math.pi * 4 + sway) * 28 - abs(t - 0.5) * 32
        pts.append((x, y))
    for i in range(steps, -1, -1):
        t = i / steps
        y = top_y + (hem_y - top_y) * t
        half = (130 + 360 * flare * (t ** 1.25)) * (1 + 0.05 * math.cos(t * 8 + sway))
        pts.append((CX + half + sway * 60 * t * t, y))
    return pts


# constellation star positions on the cloak (x offset, y), lit in order
CONSTELLATION = [
    (-150, 980), (-60, 1080), (40, 1010), (120, 1140),
    (30, 1260), (-90, 1330), (-170, 1210), (150, 1360),
]


def _draw_face(d, smile=0.0):
    """Front face inside the hood opening. Centre (600, 430)."""
    fx, fy = CX, 430
    # hood shadow behind the face
    d.ellipse([fx - 185, fy - 215, fx + 185, fy + 215], fill=(14, 8, 38, 255))
    # face base: warm skin
    d.ellipse([fx - 152, fy - 190, fx + 152, fy + 200], fill=SKIN + (255,))
    # shading: violet shadow on the right, soft blush on both cheeks
    shade = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([fx + 30, fy - 190, fx + 210, fy + 200], fill=(120, 70, 150, 90))
    sd.ellipse([fx - 150, fy + 40, fx - 40, fy + 120], fill=(240, 150, 130, 70))
    sd.ellipse([fx + 45, fy + 40, fx + 150, fy + 120], fill=(240, 150, 130, 55))
    shade = shade.filter(ImageFilter.GaussianBlur(18))
    # keep the shading inside the face ellipse by intersecting alpha
    mask = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(mask).ellipse([fx - 152, fy - 190, fx + 152, fy + 200], fill=255)
    alpha = shade.getchannel("A")
    shade.putalpha(Image.composite(alpha, Image.new("L", (CW, CH), 0), mask))
    d._image.alpha_composite(shade)
    # rim light: cyan arc left, gold arc right (drawn on the face edge)
    d.arc([fx - 150, fy - 188, fx + 150, fy + 198], 115, 245, fill=CYAN + (190,), width=9)
    d.arc([fx - 150, fy - 188, fx + 150, fy + 198], -65, 65, fill=GOLD + (190,), width=9)

    # hair: dark-violet strands framing the face, centre parting
    d.polygon([(fx - 152, fy - 60), (fx - 120, fy - 185), (fx - 30, fy - 205),
               (fx - 102, fy - 30), (fx - 122, fy + 170), (fx - 146, fy + 110)],
              fill=HAIR + (255,))
    d.polygon([(fx + 152, fy - 60), (fx + 120, fy - 185), (fx + 30, fy - 205),
               (fx + 102, fy - 30), (fx + 122, fy + 170), (fx + 146, fy + 110)],
              fill=HAIR + (255,))
    d.polygon([(fx - 120, fy - 190), (fx + 120, fy - 190), (fx + 40, fy - 150),
               (fx, fy - 168), (fx - 40, fy - 150)], fill=HAIR + (255,))
    for hx in (-112, 112):
        d.line([(fx + hx, fy - 110), (fx + hx * 0.94, fy + 140)],
               fill=VIOLET_LITE + (80,), width=4)

    # circlet: gold band with a cyan gem, worn over the hairline
    d.arc([fx - 158, fy - 205, fx + 158, fy + 60], 180, 360, fill=GOLD + (255,), width=13)
    _star4(d, fx, fy - 196, 26, GOLD + (255,))
    d.ellipse([fx - 13, fy - 209, fx + 13, fy - 183], fill=CYAN + (255,))
    d.ellipse([fx - 5, fy - 205, fx + 4, fy - 196], fill=(255, 255, 255, 255))
    # forehead star mark
    _star4(d, fx, fy - 128, 17, GOLD_DARK + (255,))

    # brows: determined, angled down toward the centre
    d.line([(fx - 108, fy - 52), (fx - 34, fy - 38)], fill=(52, 30, 44, 255), width=11)
    d.line([(fx + 108, fy - 52), (fx + 34, fy - 38)], fill=(52, 30, 44, 255), width=11)
    # eyes: almond whites, cyan irises, lashes, highlights
    for sgn in (-1, 1):
        ex = fx + sgn * 70
        ey = fy - 8
        d.ellipse([ex - 40, ey - 21, ex + 40, ey + 21], fill=(252, 250, 246, 255))
        d.ellipse([ex - 17, ey - 19, ex + 17, ey + 19], fill=(28, 150, 190, 255))
        d.ellipse([ex - 8, ey - 9, ex + 8, ey + 9], fill=(10, 16, 40, 255))
        d.ellipse([ex - 12, ey - 15, ex - 2, ey - 5], fill=(255, 255, 255, 255))
        d.ellipse([ex + 4, ey + 4, ex + 10, ey + 10], fill=(255, 255, 255, 220))
        d.arc([ex - 42, ey - 26, ex + 42, ey + 20], 180, 360, fill=(30, 18, 40, 255), width=9)
        d.line([(ex + sgn * 38, ey - 14), (ex + sgn * 52, ey - 24)],
               fill=(30, 18, 40, 255), width=7)
    # nose: soft shadow line and base
    d.line([(fx + 4, fy + 18), (fx - 3, fy + 66)], fill=SKIN_SHADE + (255,), width=6)
    d.arc([fx - 22, fy + 52, fx + 22, fy + 82], 20, 160, fill=SKIN_SHADE + (255,), width=6)
    # mouth: small, set; smile>0 lifts the corners (finale)
    lift = int(14 * smile)
    d.arc([fx - 38, fy + 96 - lift, fx + 38, fy + 140 - lift], 15, 165,
          fill=(150, 70, 80, 255), width=8)
    # three star freckles on the left cheek -- her signature mark
    for dx, dy, r in ((-96, 52, 9), (-78, 72, 7), (-104, 80, 6)):
        _star4(d, fx + dx, fy + dy, r, GOLD_DARK + (255,))
    # dangling star earring on the right
    d.line([(fx + 148, fy + 60), (fx + 156, fy + 120)], fill=GOLD + (255,), width=5)
    _star4(d, fx + 158, fy + 138, 16, GOLD + (255,))


def _draw_hood(d, back=False):
    hood = []
    for i in range(25):
        ang = math.pi * (i / 24)
        hood.append((CX - 262 * math.cos(ang), 470 - 330 * math.sin(ang)))
    hood += [(CX + 262, 580), (CX + 168, 680), (CX - 168, 680), (CX - 262, 580)]
    d.polygon(hood, fill=VIOLET + (255,))
    d.polygon([(x + 12, y + 10) for x, y in hood[:13]], fill=VIOLET_LITE + (85,))
    # hood fold shading
    for fx in (-180, -90, 90, 180):
        d.line([(CX + fx * 0.55, 220), (CX + fx, 620)], fill=VIOLET_DARK + (140,), width=8)
    # gold trim arc + hanging star charms along it
    trim = []
    for i in range(25):
        ang = math.pi * (i / 24)
        trim.append((CX - 232 * math.cos(ang), 478 - 296 * math.sin(ang)))
    d.line(trim, fill=GOLD + (255,), width=14)
    for i in (3, 6, 18, 21):
        x, y = trim[i]
        d.line([(x, y), (x, y + 34)], fill=GOLD + (255,), width=4)
        _star4(d, x, y + 48, 13, GOLD + (255,))
    if back:
        d.line([(CX, 160), (CX, 640)], fill=GOLD + (170,), width=8)
        _star4(d, CX, 400, 30, GOLD + (220,))


def traveller(pose="raised", back=False, crowned=False, stars_lit=1, smile=0.0):
    """Render the traveller; returns (image, orb_xy)."""
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    sway = {"raised": 0.0, "planted": 0.4, "walking": 1.4}[pose]
    flare = 1.06 if back else 1.0

    # rim-light ghosts behind the cloak (cyan left, gold right)
    for dx, col in ((-16, CYAN), (16, GOLD)):
        pts = [(x + dx, y) for x, y in _cloak_points(580, 1810, sway, flare)]
        d.polygon(pts, fill=col + (130,))

    # cloak body with shading bands and folds
    pts = _cloak_points(580, 1810, sway, flare)
    d.polygon(pts, fill=VIOLET + (255,))
    d.polygon([(CX - 70, 580), (CX + 50, 580), (CX + 330, 1800), (CX - 200, 1800)],
              fill=VIOLET_LITE + (95,))
    d.polygon([(CX + 140, 580), (CX + 230, 650), (CX + 470, 1790), (CX + 290, 1810)],
              fill=VIOLET_DARK + (160,))
    for fx in (-290, -140, 40, 210, 350):
        d.line([(CX + fx * 0.35, 740), (CX + fx + sway * 50, 1760)],
               fill=VIOLET_DARK + (180,), width=10)
        d.line([(CX + fx * 0.35 + 13, 740), (CX + fx + 13 + sway * 50, 1760)],
               fill=VIOLET_LITE + (130,), width=5)
    hem = [(x, y - 38) for x, y in _cloak_points(580, 1810, sway, flare)[26:35]]
    d.line(hem, fill=GOLD + (255,), width=13)

    if not back:
        # inner robe panel, gold V trim, star clasp, sash
        d.polygon([(CX - 145, 630), (CX + 145, 630), (CX + 210, 1620), (CX - 210, 1620)],
                  fill=(26, 17, 62, 255))
        d.line([(CX - 145, 630), (CX, 870), (CX + 145, 630)], fill=GOLD + (255,), width=15)
        d.line([(CX - 210, 1620), (CX + 210, 1620)], fill=GOLD + (210,), width=8)
        _star4(d, CX, 905, 36, CYAN + (255,))
        d.rectangle([CX - 230, 1160, CX + 230, 1225], fill=GOLD + (240,))
        d.rectangle([CX - 230, 1178, CX + 230, 1196], fill=GOLD_DARK + (255,))
    else:
        d.line([(CX, 640), (CX + sway * 40, 1740)], fill=GOLD + (190,), width=9)

    # constellation embroidery: stars_lit stars joined by gold thread
    lit = CONSTELLATION[:max(1, min(stars_lit, 8))]
    if len(lit) > 1:
        d.line([(CX + x, y) for x, y in lit], fill=GOLD + (200,), width=4)
    for x, y in lit:
        for rr, aa in ((22, 55), (12, 120)):
            d.ellipse([CX + x - rr, y - rr, CX + x + rr, y + rr], fill=CYAN + (aa,))
        _star4(d, CX + x, y, 24, (255, 240, 190, 255))
    for x, y in CONSTELLATION[len(lit):]:
        _star4(d, CX + x, y, 9, (150, 130, 200, 120))

    # shoulders
    d.ellipse([CX - 275, 545, CX + 275, 760], fill=VIOLET + (255,))
    d.arc([CX - 275, 545, CX + 275, 760], 180, 360, fill=GOLD + (230,), width=11)

    _draw_hood(d, back=back)
    if not back:
        _draw_face(d, smile=smile)

    # staff + orb
    if pose == "raised":
        sx0, sy0, sx1, sy1 = CX + 360, 1280, CX + 520, 250
        orb = (sx1, sy1 - 44)
    elif pose == "walking":
        sx0, sy0, sx1, sy1 = CX + 420, 1770, CX + 365, 540
        orb = (sx1, sy1 - 50)
    else:
        sx0, sy0, sx1, sy1 = CX + 395, 1810, CX + 395, 450
        orb = (sx1, sy1 - 50)
    if crowned:
        orb = (CX, 105)
    if not back:
        hx = sx0 + (sx1 - sx0) * 0.35
        hy = sy0 + (sy1 - sy0) * 0.35
        d.line([(CX + 190, 740), (hx, hy)], fill=VIOLET + (255,), width=70)
        d.ellipse([hx - 33, hy - 33, hx + 33, hy + 33], fill=SKIN + (255,))
        d.line([(hx - 20, hy - 8), (hx + 20, hy + 8)], fill=SKIN_SHADE + (255,), width=6)
    d.line([(sx0, sy0), (sx1, sy1)], fill=(140, 96, 52, 255), width=22)
    d.line([(sx0 - 6, sy0), (sx1 - 6, sy1)], fill=GOLD + (255,), width=6)
    ox, oy = orb
    glow_r = ((95, 42), (62, 90), (38, 170), (24, 255)) if crowned else \
        ((165, 48), (110, 95), (68, 175), (42, 255))
    for rr, aa in glow_r:
        d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=CYAN + (aa,))
    d.ellipse([ox - 14, oy - 22, ox + 6, oy - 3], fill=(255, 255, 255, 255))
    _star4(d, ox, oy, 26, (255, 255, 255, 200))

    if crowned:
        # crown of seven bold gold stars arcing over the hood
        for i in range(7):
            ang = math.pi * (0.10 + 0.80 * i / 6)
            px = CX - 365 * math.cos(ang)
            py = 330 - 315 * math.sin(ang)
            for rr, aa in ((52, 60), (34, 130)):
                d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=GOLD + (aa,))
            _star4(d, px, py, 46, GOLD + (255,))
    return img, orb


def companion(scale=1.0):
    """The small floating star companion with an orbit ring and a face."""
    s = int(360 * scale)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    c = s // 2
    for rr, aa in ((c * 0.95, 42), (c * 0.62, 85), (c * 0.4, 155)):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], fill=(255, 220, 140, aa))
    L = c * 0.54
    _star4(d, c, c, L, (255, 242, 204, 255), w_ratio=0.34)
    d.ellipse([c - 17, c - 21, c - 4, c - 6], fill=(60, 40, 90, 255))
    d.ellipse([c + 5, c - 21, c + 18, c - 6], fill=(60, 40, 90, 255))
    d.ellipse([c - 14, c - 19, c - 9, c - 13], fill=(255, 255, 255, 255))
    d.ellipse([c + 8, c - 19, c + 13, c - 13], fill=(255, 255, 255, 255))
    d.arc([c - 15, c + 2, c + 15, c + 26], 15, 165, fill=(60, 40, 90, 255), width=5)
    d.ellipse([c - L * 1.3, c - L * 0.36, c + L * 1.3, c + L * 0.36],
              outline=CYAN + (210,), width=6)
    _star4(d, c + L * 1.05, c - L * 0.30, 12, CYAN + (255,))
    return img


def paste_traveller(img, glow, pose, cx, hem_y, height, back=False,
                    crowned=False, stars_lit=1, smile=0.0,
                    comp_at=None, comp_scale=1.0):
    """Paste the traveller so its hem sits at hem_y with the given height."""
    fig, orb = traveller(pose, back=back, crowned=crowned,
                         stars_lit=stars_lit, smile=smile)
    scale = height / CH
    nw, nh = int(CW * scale), int(CH * scale)
    fig = fig.resize((nw, nh), Image.LANCZOS)
    x = int(cx - nw / 2)
    y = int(hem_y - nh)
    img.alpha_composite(fig, (x, y))
    ox, oy = x + orb[0] * scale, y + orb[1] * scale
    gd = ImageDraw.Draw(glow, "RGBA")
    rr = 210 * scale
    gd.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=CYAN + (130,))
    if comp_at is not None:
        comp = companion(comp_scale)
        img.alpha_composite(comp, (int(comp_at[0] - comp.width / 2),
                                   int(comp_at[1] - comp.height / 2)))
        gd.ellipse([comp_at[0] - 160 * comp_scale, comp_at[1] - 160 * comp_scale,
                    comp_at[0] + 160 * comp_scale, comp_at[1] + 160 * comp_scale],
                   fill=(255, 220, 140, 95))
    return img, glow
