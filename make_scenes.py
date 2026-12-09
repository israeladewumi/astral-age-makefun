#!/usr/bin/env python3
"""Render the eight 1620x2880 scenes for 'Astral Age' (v2).

Eight shots, one recurring lead, visible escalation:
  1. THE ARRIVAL        traveller huge, sigil igniting, title card
  2. THE RING FIELD     seven chrome rings in a tunnel
  3. THE CRYSTAL VALLEY nine crystal monoliths, path of light
  4. THE SIGILS WAKE    36-rune ground sigil, rings of light rising
  5. THE PYRAMID        chrome pyramid at gold dawn, apex beam
  6. THE APPROACH       back view walking to the half-open gate
  7. CROWNED            close-up, seven-star crown
  8. THE GATE OPENS     front-facing finale, constellation cloak lit

The cloak gains one lit constellation star per shot (STARLIGHT n OF
8 in each chapter caption). Each scene writes build/scene-N.png, a
pulsing build/glow-N.png and a build/rot-N.png sigil layer that
make_video.py spins around the centre recorded in
build/rot-centres.json.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFilter

import captions
import props
import sky
from traveller import paste_traveller

W, H = 1620, 2880
BUILD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
ROT_CENTRES = {}


def fresh():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def finish(img, glow, rot, n, rot_centre=None):
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    img.convert("RGB").save(os.path.join(BUILD, f"scene-{n}.png"))
    glow.save(os.path.join(BUILD, f"glow-{n}.png"))
    rot.save(os.path.join(BUILD, f"rot-{n}.png"))
    if rot_centre is not None:
        ROT_CENTRES[str(n)] = rot_centre
    print(f"scene {n} done")


def scene1():
    """Opening grab: the traveller fills the frame, sigil igniting."""
    img = sky.nebula(101, "violet_gold",
                     glow_spots=[(810, 850, 980, (150, 80, 255), 0.9),
                                 (810, 850, 430, (255, 190, 90), 0.75)]).convert("RGBA")
    glow, rot = fresh(), fresh()
    sky.planet(img, 215, 300, 140)
    props.sigil(img, glow, rot, 810, 800, 580, colour=(140, 240, 255),
                ticks=32, rune_seed=11)
    props.chrome_ring(img, 810, 800, 700, 48, reflect=(255, 196, 86))
    props.ground(img, 2500, glow_colour=(170, 120, 255))
    paste_traveller(img, glow, "raised", 790, 2660, 2380, stars_lit=1,
                    comp_at=(1350, 520), comp_scale=1.2)
    sky.foreground_particles(img, seed=21, count=40)
    captions.title_card(img)
    finish(img, glow, rot, 1, rot_centre=(810, 800))


def scene2():
    """The ring field: seven chrome rings receding in a tunnel."""
    img = sky.nebula(202, "teal_violet",
                     glow_spots=[(1150, 700, 700, (60, 220, 210), 0.6),
                                 (350, 1500, 650, (150, 90, 255), 0.55)]).convert("RGBA")
    glow, rot = fresh(), fresh()
    sky.aurora_ribbons(img, seed=7, bands=2)
    sky.planet(img, 1340, 380, 175, tint=(170, 200, 255))
    # seven rings, largest first, shrinking toward the tunnel end
    ring_specs = [(700, 64), (580, 56), (470, 48), (370, 40),
                  (280, 34), (200, 28), (130, 22)]
    for i, (rad, thick) in enumerate(ring_specs):
        cx = 810 + (i - 3) * 14
        cy = 1120 - i * 26
        props.chrome_ring(img, cx, cy, rad, thick, squash=0.94,
                          reflect=(64, 224, 208) if i % 2 else (176, 120, 255))
    props.sigil(img, glow, None, 810, 960, 105, colour=(255, 210, 120),
                ticks=14, rune_seed=22)
    props.ground(img, 2520, glow_colour=(90, 220, 210))
    paste_traveller(img, glow, "walking", 720, 2640, 1480, stars_lit=2,
                    comp_at=(1160, 1330), comp_scale=1.0)
    sky.foreground_particles(img, seed=22, count=34)
    captions.chapter_caption(img, "II", "THE RING FIELD", 2)
    finish(img, glow, rot, 2)


def scene3():
    """The crystal valley: nine monoliths frame a path of light."""
    img = sky.nebula(303, "magenta_teal",
                     glow_spots=[(810, 900, 800, (255, 110, 200), 0.55),
                                 (810, 2100, 700, (80, 230, 220), 0.5)]).convert("RGBA")
    glow, rot = fresh(), fresh()
    crystals = [
        (170, 1900, 210, (120, 240, 230), 0.06),
        (1450, 2100, 230, (255, 150, 220), -0.05),
        (430, 1200, 150, (170, 160, 255), 0.04),
        (1190, 1050, 140, (120, 240, 230), -0.03),
        (90, 900, 120, (255, 190, 120), 0.08),
        (1540, 800, 110, (170, 160, 255), -0.07),
        (620, 760, 100, (120, 240, 230), 0.03),
        (1010, 680, 95, (255, 150, 220), -0.04),
        (810, 520, 80, (255, 220, 160), 0.0),
    ]
    for cx, hgt, hw, tint, lean in crystals:
        props.crystal(img, glow, cx, 2620, hgt, hw, tint=tint, lean=lean)
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(700, 2880), (920, 2880), (855, 2050), (765, 2050)],
              fill=(255, 244, 200, 115))
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.polygon([(700, 2880), (920, 2880), (855, 2050), (765, 2050)],
               fill=(255, 240, 190, 135))
    props.ground(img, 2560, glow_colour=(255, 150, 220))
    paste_traveller(img, glow, "walking", 810, 2620, 1460, stars_lit=3,
                    comp_at=(1090, 1090), comp_scale=0.95)
    sky.foreground_particles(img, seed=23, count=34)
    captions.chapter_caption(img, "III", "THE CRYSTAL VALLEY", 3)
    finish(img, glow, rot, 3)


def scene4():
    """The sigils wake: 36-rune ground sigil, rings of light rising."""
    img = sky.nebula(404, "violet_gold",
                     glow_spots=[(810, 800, 750, (140, 90, 255), 0.6),
                                 (810, 2300, 650, (120, 240, 255), 0.55)]).convert("RGBA")
    glow, rot = fresh(), fresh()
    sky.planet(img, 1300, 340, 125)
    props.chrome_ring(img, 810, 660, 225, 40, reflect=(255, 196, 86))
    props.chrome_ring(img, 290, 1070, 125, 26)
    props.chrome_ring(img, 1330, 1020, 145, 30)
    props.ground(img, 2120, glow_colour=(120, 240, 255))
    props.sigil(img, glow, None, 810, 2420, 740, colour=(120, 240, 255),
                squash=0.34, ticks=36, rune_seed=44)
    props.sigil(img, glow, None, 810, 2420, 440, colour=(255, 205, 110),
                squash=0.34, rings=2, ticks=20, rune_seed=45)
    props.rising_rings(img, glow, 810, 2380, count=4)
    paste_traveller(img, glow, "planted", 810, 2540, 1620, stars_lit=4,
                    comp_at=(415, 905), comp_scale=1.0)
    sky.foreground_particles(img, seed=24, count=36)
    captions.chapter_caption(img, "IV", "THE SIGILS WAKE", 4)
    finish(img, glow, rot, 4)


def scene5():
    """The pyramid: chrome pyramid at gold dawn, traveller on a rock."""
    img = sky.nebula(505, "gold_dawn",
                     glow_spots=[(810, 950, 850, (255, 170, 90), 0.65),
                                 (300, 400, 500, (255, 120, 160), 0.45)]).convert("RGBA")
    glow, rot = fresh(), fresh()
    props.chrome_pyramid(img, 810, 1010, 545, 670)
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.ellipse([810 - 135, 340 - 135, 810 + 135, 340 + 135], fill=(255, 205, 92, 165))
    props.chrome_ring(img, 295, 1520, 165, 34, reflect=(255, 150, 84))
    props.chrome_ring(img, 1335, 1620, 205, 40, reflect=(255, 150, 84))
    props.crystal(img, glow, 195, 2680, 700, 110, tint=(255, 190, 120), lean=0.05)
    props.crystal(img, glow, 1425, 2680, 800, 120, tint=(120, 240, 230), lean=-0.05)
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(420, 2330), (1200, 2330), (985, 2570), (635, 2570)], fill=(38, 26, 80, 255))
    d.polygon([(420, 2330), (1200, 2330), (1085, 2405), (535, 2405)], fill=(96, 70, 160, 255))
    d.line([(420, 2330), (1200, 2330)], fill=(255, 196, 86, 255), width=8)
    # beam from the traveller's raised orb up to the pyramid apex
    d.polygon([(1120, 1420), (1160, 1400), (845, 360), (795, 360)],
              fill=(120, 240, 255, 70))
    props.sigil(img, glow, None, 810, 2360, 335, colour=(255, 205, 110),
                squash=0.22, rings=2, ticks=22, rune_seed=55)
    paste_traveller(img, glow, "raised", 810, 2350, 1280, stars_lit=5,
                    comp_at=(1240, 1580), comp_scale=1.0)
    sky.foreground_particles(img, seed=25, count=34)
    captions.chapter_caption(img, "V", "THE PYRAMID", 5)
    finish(img, glow, rot, 5)


def scene6():
    """The approach: from behind, walking to the half-open gate."""
    img = sky.nebula(606, "deep_blue",
                     glow_spots=[(810, 1300, 800, (110, 170, 255), 0.6),
                                 (810, 1500, 380, (255, 230, 160), 0.7)]).convert("RGBA")
    glow, rot = fresh(), fresh()
    sky.planet(img, 255, 295, 115)
    props.star_gate(img, glow, 810, 2380, 435, 1520, open_frac=0.55)
    props.crystal(img, glow, 145, 2620, 1100, 140, tint=(120, 200, 255), lean=0.05)
    props.crystal(img, glow, 1475, 2620, 1000, 130, tint=(170, 160, 255), lean=-0.05)
    props.ground(img, 2380, glow_colour=(255, 230, 170))
    paste_traveller(img, glow, "walking", 810, 2700, 1560, back=True, stars_lit=6,
                    comp_at=(1085, 1430), comp_scale=0.9)
    sky.foreground_particles(img, seed=26, count=36)
    captions.chapter_caption(img, "VI", "THE APPROACH", 6)
    finish(img, glow, rot, 6)


def scene7():
    """Crowned in starlight: close-up, the seven-star crown."""
    img = sky.nebula(707, "violet_gold",
                     glow_spots=[(810, 700, 900, (255, 200, 110), 0.7),
                                 (810, 1500, 700, (150, 90, 255), 0.6)]).convert("RGBA")
    glow, rot = fresh(), fresh()
    props.sigil(img, glow, rot, 810, 830, 600, colour=(255, 210, 120),
                ticks=28, rune_seed=77)
    props.chrome_ring(img, 810, 830, 715, 42, reflect=(255, 196, 86))
    props.chrome_ring(img, 235, 2120, 155, 32)
    props.chrome_ring(img, 1395, 2170, 175, 36)
    props.ground(img, 2560, glow_colour=(255, 205, 110))
    paste_traveller(img, glow, "planted", 810, 2700, 2220, crowned=True,
                    stars_lit=7, comp_at=(355, 1020), comp_scale=1.1)
    sky.foreground_particles(img, seed=27, count=38)
    captions.chapter_caption(img, "VII", "CROWNED IN STARLIGHT", 7)
    finish(img, glow, rot, 7, rot_centre=(810, 830))


def scene8():
    """Finale: front-facing before the open gate, cloak fully lit."""
    img = sky.nebula(808, "aurora",
                     glow_spots=[(810, 1100, 1000, (150, 110, 255), 0.6),
                                 (810, 1450, 430, (255, 240, 190), 0.8),
                                 (250, 500, 550, (70, 230, 215), 0.5)]).convert("RGBA")
    glow, rot = fresh(), fresh()
    sky.aurora_ribbons(img, seed=12, bands=3)
    sky.planet(img, 1355, 330, 165)
    props.star_gate(img, glow, 810, 2420, 505, 1680, open_frac=1.0)
    props.chrome_ring(img, 275, 1320, 175, 36, reflect=(90, 255, 190))
    props.chrome_ring(img, 1355, 1470, 195, 40, reflect=(90, 255, 190))
    props.crystal(img, glow, 135, 2660, 900, 120, tint=(120, 240, 230), lean=0.05)
    props.crystal(img, glow, 1485, 2660, 850, 115, tint=(255, 170, 220), lean=-0.05)
    props.ground(img, 2420, glow_colour=(255, 240, 190))
    props.sigil(img, glow, None, 810, 2620, 560, colour=(255, 220, 140),
                squash=0.3, rings=2, ticks=26, rune_seed=88)
    paste_traveller(img, glow, "planted", 790, 2640, 1920, stars_lit=8,
                    smile=1.0, comp_at=(1210, 700), comp_scale=1.3)
    sky.foreground_particles(img, seed=28, count=42)
    captions.finale_card(img)
    finish(img, glow, rot, 8)


def main():
    import sys
    os.makedirs(BUILD, exist_ok=True)
    scenes = (scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8)
    wanted = [int(a) for a in sys.argv[1:]] or list(range(1, 9))
    for n in wanted:
        scenes[n - 1]()
    with open(os.path.join(BUILD, "rot-centres.json"), "w") as f:
        json.dump(ROT_CENTRES, f)


if __name__ == "__main__":
    main()
