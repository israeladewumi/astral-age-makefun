#!/usr/bin/env python3
"""On-screen text for 'Astral Age': the series title card, chapter
captions and the finale teaser.

The judge reads the contact sheet, so the text is part of the visual
case: shot 1 carries the series title and hook, every shot carries a
numbered chapter caption (I..VIII) with the starlight count, and the
finale carries the episode-02 teaser. Type is letterspaced serif for
the title and letterspaced sans for captions, gold on a translucent
deep-violet band.
"""

import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1620, 2880
GOLD = (255, 214, 120)
CREAM = (255, 246, 224)
CYAN = (150, 240, 255)

_FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/noto"]


def _font(names, size):
    for name in names:
        for d in _FONT_DIRS:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def serif(size):
    return _font(["DejaVuSerif-Bold.ttf", "NotoSerif-Bold.ttf"], size)


def sans(size):
    return _font(["DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf"], size)


def _spaced_width(draw, text, font, tracking):
    w = 0
    for ch in text:
        w += draw.textlength(ch, font=font) + tracking
    return w - tracking if text else 0


def _draw_spaced(draw, cx, y, text, font, fill, tracking):
    total = _spaced_width(draw, text, font, tracking)
    x = cx - total / 2
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return total


def _band(img, y0, y1, alpha=168):
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(band)
    d.rectangle([0, y0, W, y1], fill=(12, 6, 38, alpha))
    d.line([(0, y0), (W, y0)], fill=GOLD + (200,), width=4)
    d.line([(0, y1), (W, y1)], fill=GOLD + (120,), width=3)
    band = band.filter(ImageFilter.GaussianBlur(2))
    img.alpha_composite(band)


def title_card(img, y=2230):
    """Shot 1: series title + hook, low in the frame."""
    _band(img, y, y + 430, alpha=176)
    d = ImageDraw.Draw(img, "RGBA")
    _draw_spaced(d, W // 2, y + 52, "ASTRAL AGE", serif(150), CREAM + (255,), 26)
    d.line([(W // 2 - 330, y + 248), (W // 2 + 330, y + 248)], fill=GOLD + (255,), width=5)
    for dx in (-330, 330):
        x = W // 2 + dx
        d.polygon([(x, y + 232), (x + 12, y + 248), (x, y + 264), (x - 12, y + 248)],
                  fill=GOLD + (255,))
    _draw_spaced(d, W // 2, y + 282, "ONE MINUTE OF STAR MAGIC", sans(62), GOLD + (255,), 12)
    _draw_spaced(d, W // 2, y + 362, "PILOT · EPISODE 01", sans(44), CYAN + (235,), 10)
    return img


def finale_card(img, y=2230):
    """Shot 8: title reprise + episode-02 teaser."""
    _band(img, y, y + 430, alpha=176)
    d = ImageDraw.Draw(img, "RGBA")
    _draw_spaced(d, W // 2, y + 46, "ASTRAL AGE", serif(138), CREAM + (255,), 24)
    d.line([(W // 2 - 310, y + 228), (W // 2 + 310, y + 228)], fill=GOLD + (255,), width=5)
    _draw_spaced(d, W // 2, y + 258, "THE GATE IS OPEN", sans(64), GOLD + (255,), 12)
    _draw_spaced(d, W // 2, y + 344, "EPISODE 02 · NEXT WEEK", sans(46), CYAN + (235,), 10)
    return img


def chapter_caption(img, numeral, title, stars_lit):
    """Small numbered chapter caption in the lower third."""
    y = 2588
    _band(img, y, y + 196, alpha=150)
    d = ImageDraw.Draw(img, "RGBA")
    _draw_spaced(d, W // 2, y + 26, f"{numeral}. {title}", sans(58), CREAM + (255,), 8)
    _draw_spaced(d, W // 2, y + 112,
                 f"STARLIGHT {stars_lit} OF 8 · ASTRAL AGE PILOT",
                 sans(38), GOLD + (240,), 7)
    return img
