"""Glass icon set for Janyar — original design.

  python glass_icons.py gen <outdir>               -> all folder / system / file-type icons
  python glass_icons.py app <in.png> <out.ico>     -> wrap an app icon into a glass tile
  python glass_icons.py sheet <icondir> <out.png>  -> preview sheet
"""
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 1024
SIZES = [(256, 256), (128, 128), (64, 64), (48, 48), (40, 40), (32, 32), (24, 24), (20, 20), (16, 16)]

# palette: icy cyan -> violet aurora
CYAN = (110, 220, 255)
BLUE = (95, 150, 255)
VIOLET = (150, 110, 255)
PINK = (240, 120, 220)

# colour themes: every system/folder icon is built from these
THEMES = {
    "aurora": {"name": "Aurora Ice", "accent": "#6E73FF",
               "back": ((120, 120, 255, 215), (70, 70, 190, 225)), "front": ((120, 215, 255, 165), (110, 120, 255, 190)),
               "tile": ((115, 210, 255, 175), (125, 95, 255, 200)), "glow": (110, 220, 255), "orb": (240, 120, 220)},
    "gold": {"name": "Black Gold", "accent": "#C9A23A",
             "back": ((110, 90, 45, 225), (45, 36, 18, 235)), "front": ((255, 222, 140, 150), (170, 120, 35, 195)),
             "tile": ((255, 220, 140, 150), (110, 75, 15, 210)), "glow": (255, 205, 110), "orb": (255, 150, 50)},
    "emerald": {"name": "Emerald", "accent": "#1FB58A",
                "back": ((40, 150, 115, 215), (15, 85, 65, 225)), "front": ((130, 255, 205, 160), (30, 165, 125, 190)),
                "tile": ((125, 255, 210, 160), (20, 130, 100, 205)), "glow": (120, 255, 210), "orb": (90, 200, 255)},
    "rose": {"name": "Rose Quartz", "accent": "#D9529F",
             "back": ((200, 85, 155, 215), (115, 40, 100, 225)), "front": ((255, 175, 215, 160), (200, 80, 160, 190)),
             "tile": ((255, 185, 220, 160), (170, 70, 200, 205)), "glow": (255, 165, 220), "orb": (255, 200, 120)},
    "frost": {"name": "Frost", "accent": "#8A9BB8",
              "back": ((160, 170, 195, 215), (95, 105, 130, 225)), "front": ((245, 248, 255, 150), (170, 185, 210, 180)),
              "tile": ((240, 245, 255, 150), (140, 150, 180, 195)), "glow": (220, 235, 255), "orb": (180, 200, 255)},
}
THEME = THEMES["aurora"]
MATERIAL = "clear"      # "clear": see-through crystal glass, "frosted": milky glass


def set_material(m):
    global MATERIAL
    MATERIAL = m if m in ("clear", "frosted") else "clear"


def theme_from_hex(hexcol):
    """A full glass theme from one colour (custom-RRGGBB)."""
    import colorsys
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)

    def c(l, s=None, hue=0.0):
        rr_, gg, bb = colorsys.hls_to_rgb((hh + hue) % 1, max(0, min(1, l)), max(0, min(1, ss if s is None else s)))
        return (int(rr_ * 255), int(gg * 255), int(bb * 255))

    sat = max(ss, 0.35)
    return {"name": "Custom", "accent": "#" + h.upper(),
            "back": (c(0.62, sat) + (215,), c(0.36, sat) + (225,)),
            "front": (c(0.80, sat, -0.04) + (160,), c(0.55, sat) + (190,)),
            "tile": (c(0.80, sat, -0.05) + (165,), c(0.45, sat, 0.04) + (205,)),
            "glow": c(0.82, sat, -0.05), "orb": c(0.70, sat, 0.12)}


def set_theme(name):
    global THEME
    if name and name.startswith("custom-"):
        THEME = theme_from_hex(name[7:])
    else:
        THEME = THEMES.get(name, THEMES["aurora"])


# ---------------------------------------------------------------- helpers
def blank(mode="RGBA"):
    return Image.new(mode, (S, S), 0)


def vgrad(c1, c2, y0=0, y1=S):
    """Vertical RGBA gradient over the whole canvas, c1 at y0 -> c2 at y1."""
    g = Image.linear_gradient("L").resize((S, max(1, y1 - y0)))
    m = blank("L")
    m.paste(g, (0, y0))
    if y1 < S:
        m.paste(255, (0, y1, S, S))
    a = Image.new("RGBA", (S, S), c1)
    b = Image.new("RGBA", (S, S), c2)
    return Image.composite(b, a, m)


def dgrad(c1, c2):
    """Diagonal gradient top-left -> bottom-right."""
    g = Image.linear_gradient("L").resize((S * 2, S * 2)).rotate(45, resample=Image.BICUBIC)
    m = g.crop((S // 2, S // 2, S // 2 + S, S // 2 + S))
    return Image.composite(Image.new("RGBA", (S, S), c2), Image.new("RGBA", (S, S), c1), m)


def with_mask(img, mask):
    out = img.copy()
    out.putalpha(ImageChops.multiply(img.getchannel("A"), mask))
    return out


def erode(mask, px):
    m = mask
    while px > 0:
        k = min(px, 6)
        m = m.filter(ImageFilter.MinFilter(2 * k + 1))
        px -= k
    return m


def bbox(mask):
    return mask.getbbox() or (0, 0, S, S)


def rr(box, r):
    m = blank("L")
    ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255)
    return m


def clear_glass(mask, top, bottom, rim=10, shadow=True, base=None):
    """See-through crystal glass: almost clear body, dense tinted edges (glass thickness),
    a sharp diagonal reflection, specular dots and a bright rim."""
    x0, y0, x1, y1 = bbox(mask)
    w, h = x1 - x0, y1 - y0
    layer = base if base is not None else blank()
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(22))
        sh = ImageChops.offset(sh, 0, 18).point(lambda v: int(v * 0.22))
        layer = Image.alpha_composite(layer, with_mask(Image.new("RGBA", (S, S), (6, 8, 24, 255)), sh))
    t2 = top[:3] + (int(top[3] * 0.20),)
    b2 = bottom[:3] + (int(bottom[3] * 0.30),)
    layer = Image.alpha_composite(layer, with_mask(vgrad(t2, b2, y0, y1), mask))
    # thickness: the glass looks denser and more coloured towards its edges
    thick = max(18, int(min(w, h) * 0.07))
    band = ImageChops.subtract(mask, erode(mask, thick)).filter(ImageFilter.GaussianBlur(thick * 0.45))
    band = ImageChops.multiply(band, mask)
    deep = vgrad(tuple(min(255, int(c * 1.05)) for c in top[:3]) + (255,), tuple(int(c * 0.8) for c in bottom[:3]) + (255,), y0, y1)
    layer = Image.alpha_composite(layer, with_mask(deep, band.point(lambda v: int(v * 0.80))))
    # refraction line just inside the edge
    inner = erode(mask, rim)
    line = ImageChops.subtract(inner, erode(inner, 5)).filter(ImageFilter.GaussianBlur(2))
    layer = Image.alpha_composite(layer, with_mask(Image.new("RGBA", (S, S), (10, 12, 40, 255)), line.point(lambda v: int(v * 0.30))))
    # light pooling at the bottom edge (caustic)
    caus = ImageChops.subtract(mask, ImageChops.offset(inner, 0, -int(h * 0.06))).filter(ImageFilter.GaussianBlur(10))
    caus = ImageChops.multiply(caus, mask)
    layer = Image.alpha_composite(layer, with_mask(Image.new("RGBA", (S, S), tuple(min(255, c + 90) for c in bottom[:3]) + (255,)), caus.point(lambda v: int(v * 0.75))))
    # sharp diagonal reflection streak across the upper-left
    streak = blank("L")
    d = ImageDraw.Draw(streak)
    d.polygon([(x0 - w * 0.1, y0 + h * 0.55), (x0 + w * 0.55, y0 - h * 0.1), (x0 + w * 0.78, y0 - h * 0.1), (x0 - w * 0.1, y0 + h * 0.80)], fill=255)
    streak = ImageChops.multiply(streak.filter(ImageFilter.GaussianBlur(4)), inner)
    layer = Image.alpha_composite(layer, with_mask(dgrad((255, 255, 255, 120), (255, 255, 255, 10)), streak))
    top_gloss = blank("L")
    ImageDraw.Draw(top_gloss).rounded_rectangle((x0 + w * 0.06, y0 + h * 0.03, x1 - w * 0.06, y0 + h * 0.20), int(h * 0.09), fill=255)
    top_gloss = ImageChops.multiply(top_gloss.filter(ImageFilter.GaussianBlur(6)), inner)
    layer = Image.alpha_composite(layer, with_mask(vgrad((255, 255, 255, 150), (255, 255, 255, 0), y0, y0 + int(h * 0.22)), top_gloss))
    # specular dots
    sp = blank("L")
    r1 = max(6, int(min(w, h) * 0.035))
    ImageDraw.Draw(sp).ellipse((x0 + w * 0.12 - r1, y0 + h * 0.12 - r1, x0 + w * 0.12 + r1, y0 + h * 0.12 + r1), fill=255)
    ImageDraw.Draw(sp).ellipse((x1 - w * 0.14 - r1 * 0.6, y1 - h * 0.14 - r1 * 0.6, x1 - w * 0.14 + r1 * 0.6, y1 - h * 0.14 + r1 * 0.6), fill=200)
    layer = Image.alpha_composite(layer, with_mask(Image.new("RGBA", (S, S), (255, 255, 255, 255)), ImageChops.multiply(sp.filter(ImageFilter.GaussianBlur(3)), inner)))
    # bright rim
    edge = ImageChops.subtract(mask, erode(mask, max(5, rim - 3)))
    layer = Image.alpha_composite(layer, with_mask(vgrad((255, 255, 255, 255), (255, 255, 255, 150), y0, y1), edge))
    return layer


def glass(mask, top, bottom, gloss=0.55, rim=10, shadow=True, base=None):
    """Glass body for `mask` (clear crystal or frosted, see MATERIAL). top/bottom are RGBA tints."""
    if MATERIAL == "clear":
        return clear_glass(mask, top, bottom, rim=rim, shadow=shadow, base=base)
    x0, y0, x1, y1 = bbox(mask)
    layer = base if base is not None else blank()
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(26))
        sh = ImageChops.offset(sh, 0, 22).point(lambda v: int(v * 0.42))
        layer = Image.alpha_composite(layer, with_mask(Image.new("RGBA", (S, S), (8, 10, 30, 255)), sh))
    body = with_mask(vgrad(top, bottom, y0, y1), mask)
    layer = Image.alpha_composite(layer, body)
    # soft inner glow along the bottom (light passing through the glass)
    inner = erode(mask, rim)
    glow = ImageChops.subtract(mask, ImageChops.offset(inner, 0, -int((y1 - y0) * 0.10)))
    glow = glow.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.55))
    glow = ImageChops.multiply(glow, mask)
    layer = Image.alpha_composite(layer, with_mask(Image.new("RGBA", (S, S), (190, 240, 255, 255)), glow))
    # glossy reflection: big ellipse over the upper part
    h = y1 - y0
    w = x1 - x0
    refl = blank("L")
    ImageDraw.Draw(refl).ellipse((x0 - w * 0.35, y0 - h * 0.95, x1 + w * 0.15, y0 + h * 0.46), fill=255)
    refl = ImageChops.multiply(refl, inner)
    fade = vgrad((255, 255, 255, int(255 * gloss)), (255, 255, 255, 0), y0, y0 + int(h * 0.5))
    layer = Image.alpha_composite(layer, with_mask(fade, refl))
    # rim light
    edge = ImageChops.subtract(mask, inner)
    rimc = vgrad((255, 255, 255, 235), (255, 255, 255, 70), y0, y1)
    layer = Image.alpha_composite(layer, with_mask(rimc, edge))
    return layer


def glyph_layer(layer, gmask, glow=None):
    glow = glow or THEME["glow"]
    if MATERIAL == "clear":   # keep the glyph readable on any background behind clear glass
        dark = gmask.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, int(v * 0.55)))
        layer = Image.alpha_composite(layer, with_mask(Image.new("RGBA", (S, S), (8, 10, 30, 255)), dark))
    """White glass glyph with a coloured neon glow."""
    g = gmask.filter(ImageFilter.GaussianBlur(22)).point(lambda v: min(255, int(v * 1.3)))
    layer = Image.alpha_composite(layer, with_mask(Image.new("RGBA", (S, S), glow + (255,)), g))
    x0, y0, x1, y1 = bbox(gmask)
    fill = vgrad((255, 255, 255, 250), (225, 238, 255, 235), y0, y1)
    return Image.alpha_composite(layer, with_mask(fill, gmask))


# ---------------------------------------------------------------- glyphs
# every glyph draws into an L mask, centred at (cx, cy) with size `s`
def _P(cx, cy, s):
    return lambda u, v: (cx + u * s / 2, cy + v * s / 2)


def _w(s, k=0.11):
    return max(2, int(s * k))


def g_doc(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.085)
    d.line([p(-0.55, -0.85), p(0.2, -0.85), p(0.6, -0.45), p(0.6, 0.85), p(-0.55, 0.85), p(-0.55, -0.85)], fill=255, width=w, joint="curve")
    d.line([p(0.2, -0.85), p(0.2, -0.45), p(0.6, -0.45)], fill=255, width=w, joint="curve")
    for i, y in enumerate((-0.1, 0.22, 0.54)):
        d.line([p(-0.3, y), p(0.35 if i < 2 else 0.1, y)], fill=255, width=w)


def g_down(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s)
    d.line([p(0, -0.85), p(0, 0.25)], fill=255, width=w)
    d.line([p(-0.42, -0.15), p(0, 0.27), p(0.42, -0.15)], fill=255, width=w, joint="curve")
    d.line([p(-0.8, 0.3), p(-0.8, 0.8), p(0.8, 0.8), p(0.8, 0.3)], fill=255, width=w, joint="curve")


def g_pic(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.085)
    x0, y0 = p(-0.85, -0.7); x1, y1 = p(0.85, 0.7)
    d.rounded_rectangle((x0, y0, x1, y1), int(s * 0.12), outline=255, width=w)
    d.polygon([p(-0.6, 0.5), p(-0.15, -0.05), p(0.15, 0.3), p(0.35, 0.1), p(0.62, 0.5)], fill=255)
    a, b = p(0.25, -0.42), p(0.5, -0.17)
    d.ellipse((a[0], a[1], b[0], b[1]), fill=255)


def g_music(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.1)
    for hx in (-0.45, 0.55):
        a, b = p(hx - 0.32, 0.42), p(hx + 0.22, 0.82)
        d.ellipse((a[0], a[1], b[0], b[1]), fill=255)
    d.line([p(-0.15, 0.6), p(-0.15, -0.6)], fill=255, width=w)
    d.line([p(0.72, 0.6), p(0.72, -0.82)], fill=255, width=w)
    d.polygon([p(-0.2, -0.6), p(0.77, -0.86), p(0.77, -0.6), p(-0.2, -0.34)], fill=255)


def g_play(d, cx, cy, s):
    p = _P(cx, cy, s)
    d.polygon([p(-0.45, -0.75), p(0.75, 0), p(-0.45, 0.75)], fill=255)
    d.line([p(-0.45, -0.75), p(0.75, 0), p(-0.45, 0.75), p(-0.45, -0.75)], fill=255, width=_w(s, 0.12), joint="curve")


def g_film(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    x0, y0 = p(-0.85, -0.7); x1, y1 = p(0.85, 0.7)
    d.rounded_rectangle((x0, y0, x1, y1), int(s * 0.1), fill=255)
    hole = s * 0.12
    for i in range(5):
        u = -0.62 + i * 0.31
        for v in (-0.52, 0.52):
            c = p(u, v)
            d.rounded_rectangle((c[0] - hole / 2, c[1] - hole / 2.6, c[0] + hole / 2, c[1] + hole / 2.6), int(hole * 0.2), fill=0)
    a, b = p(-0.62, -0.28), p(0.62, 0.28)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.05), fill=0)
    d.polygon([p(-0.14, -0.2), p(0.2, 0), p(-0.14, 0.2)], fill=255)


def g_layout(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.085)
    a, b = p(-0.85, -0.7), p(0.85, 0.45)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.1), outline=255, width=w)
    d.line([p(-0.3, 0.8), p(0.3, 0.8)], fill=255, width=w)
    d.line([p(0, 0.45), p(0, 0.8)], fill=255, width=w)


def g_monitor(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.085)
    a, b = p(-0.9, -0.72), p(0.9, 0.42)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.1), outline=255, width=w)
    a, b = p(-0.66, -0.48), p(0.66, 0.18)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.05), fill=150)
    d.polygon([p(-0.15, 0.42), p(0.15, 0.42), p(0.22, 0.72), p(-0.22, 0.72)], fill=255)
    d.line([p(-0.45, 0.8), p(0.45, 0.8)], fill=255, width=w)


def g_game(d, cx, cy, s):
    p = _P(cx, cy, s)
    a, b = p(-0.92, -0.5), p(0.92, 0.55)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.26), fill=255)
    for u in (-0.6, 0.6):
        a, b = p(u - 0.3, 0.1), p(u + 0.3, 0.75)
        d.ellipse((a[0], a[1], b[0], b[1]), fill=255)
    w = _w(s, 0.09)
    d.line([p(-0.62, -0.18), p(-0.62, 0.22)], fill=0, width=w)
    d.line([p(-0.82, 0.02), p(-0.42, 0.02)], fill=0, width=w)
    for u, v in ((0.45, 0.05), (0.7, -0.15)):
        a, b = p(u - 0.09, v - 0.09), p(u + 0.09, v + 0.09)
        d.ellipse((a[0], a[1], b[0], b[1]), fill=0)


def g_apps(d, cx, cy, s):
    p = _P(cx, cy, s)
    for u in (-0.45, 0.45):
        for v in (-0.45, 0.45):
            a, b = p(u - 0.33, v - 0.33), p(u + 0.33, v + 0.33)
            d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.09), fill=255 if (u, v) != (0.45, -0.45) else 0, outline=255, width=_w(s, 0.08))


def g_code(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.1)
    d.line([p(-0.4, -0.5), p(-0.85, 0), p(-0.4, 0.5)], fill=255, width=w, joint="curve")
    d.line([p(0.4, -0.5), p(0.85, 0), p(0.4, 0.5)], fill=255, width=w, joint="curve")
    d.line([p(0.15, -0.72), p(-0.15, 0.72)], fill=255, width=w)


def g_check(d, cx, cy, s):
    p = _P(cx, cy, s)
    d.line([p(-0.7, 0.02), p(-0.2, 0.5), p(0.75, -0.55)], fill=255, width=_w(s, 0.14), joint="curve")


def g_star(d, cx, cy, s):
    p = _P(cx, cy, s)
    pts = []
    for i in range(10):
        r = 0.9 if i % 2 == 0 else 0.4
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(p(r * math.cos(a), r * math.sin(a) + 0.05))
    d.polygon(pts, fill=255)


def g_bin(d, cx, cy, s, full=False):
    p = _P(cx, cy, s); w = _w(s, 0.085)
    d.line([p(-0.8, -0.5), p(0.8, -0.5)], fill=255, width=w)
    d.line([p(-0.25, -0.5), p(-0.2, -0.75), p(0.2, -0.75), p(0.25, -0.5)], fill=255, width=w, joint="curve")
    d.line([p(-0.62, -0.38), p(-0.5, 0.85), p(0.5, 0.85), p(0.62, -0.38)], fill=255, width=w, joint="curve")
    for u in (-0.22, 0.22):
        d.line([p(u, -0.15), p(u * 0.9, 0.6)], fill=255, width=_w(s, 0.07))
    if full:
        for (u, v, r) in ((-0.3, -0.98, 0.2), (0.15, -1.05, 0.24), (0.45, -0.9, 0.17)):
            a, b = p(u - r, v - r), p(u + r, v + r)
            d.ellipse((a[0], a[1], b[0], b[1]), fill=255)


def g_globe(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.075)
    a, b = p(-0.85, -0.85), p(0.85, 0.85)
    d.ellipse((a[0], a[1], b[0], b[1]), outline=255, width=w)
    a, b = p(-0.38, -0.85), p(0.38, 0.85)
    d.ellipse((a[0], a[1], b[0], b[1]), outline=255, width=w)
    d.line([p(-0.85, 0), p(0.85, 0)], fill=255, width=w)
    d.line([p(-0.72, -0.42), p(0.72, -0.42)], fill=255, width=w)
    d.line([p(-0.72, 0.42), p(0.72, 0.42)], fill=255, width=w)


def g_user(d, cx, cy, s):
    p = _P(cx, cy, s)
    a, b = p(-0.36, -0.88), p(0.36, -0.16)
    d.ellipse((a[0], a[1], b[0], b[1]), fill=255)
    a, b = p(-0.8, 0.0), p(0.8, 1.5)
    d.pieslice((a[0], a[1], b[0], b[1]), 180, 360, fill=255)


def g_sliders(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    for v, k in ((-0.55, -0.3), (0, 0.4), (0.55, -0.05)):
        d.line([p(-0.82, v), p(0.82, v)], fill=255, width=w)
        a, b = p(k - 0.17, v - 0.17), p(k + 0.17, v + 0.17)
        d.ellipse((a[0], a[1], b[0], b[1]), fill=255)


def g_drive(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    a, b = p(-0.88, -0.35), p(0.88, 0.45)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.12), outline=255, width=w)
    a, b = p(0.48, -0.06), p(0.64, 0.1)
    d.ellipse((a[0], a[1], b[0], b[1]), fill=255)
    d.line([p(-0.6, 0.02), p(0.1, 0.02)], fill=255, width=w)


def g_win(d, cx, cy, s):
    p = _P(cx, cy, s)
    for u in (-0.42, 0.42):
        for v in (-0.42, 0.42):
            a, b = p(u - 0.36, v - 0.36), p(u + 0.36, v + 0.36)
            d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.04), fill=255)


def g_zip(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.085)
    a, b = p(-0.75, -0.85), p(0.75, 0.85)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.1), outline=255, width=w)
    for i in range(5):
        v = -0.7 + i * 0.22
        u = -0.1 if i % 2 == 0 else 0.1
        a, b = p(u - 0.1, v - 0.07), p(u + 0.1, v + 0.07)
        d.rectangle((a[0], a[1], b[0], b[1]), fill=255)
    a, b = p(-0.2, 0.25), p(0.2, 0.6)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.05), fill=255)


def g_text(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.09)
    for v, e in ((-0.6, 0.8), (-0.2, 0.8), (0.2, 0.8), (0.6, 0.35)):
        d.line([p(-0.8, v), p(e, v)], fill=255, width=w)


def g_pdf(d, cx, cy, s):
    g_doc(d, cx, cy, s)


def g_gear(d, cx, cy, s):
    p = _P(cx, cy, s)
    pts = []
    for i in range(48):
        a = i * 2 * math.pi / 48
        r = 0.88 if (i // 3) % 2 == 0 else 0.68
        pts.append(p(r * math.cos(a), r * math.sin(a)))
    d.polygon(pts, fill=255)
    a, b = p(-0.3, -0.3), p(0.3, 0.3)
    d.ellipse((a[0], a[1], b[0], b[1]), fill=0)


# ---- symbols for the apps that come with Windows (our own drawings, no logos)
def g_calc(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    a, b = p(-0.62, -0.85), p(0.62, 0.85)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.12), outline=255, width=w)
    a, b = p(-0.42, -0.65), p(0.42, -0.3)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.04), fill=255)
    for i in range(3):
        for j in range(3):
            c = p(-0.3 + i * 0.3, -0.02 + j * 0.27)
            r = s * 0.055
            d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=255)


def g_note(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    a, b = p(-0.6, -0.8), p(0.6, 0.85)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.1), outline=255, width=w)
    for i in range(3):
        c = p(-0.35 + i * 0.35, -0.8)
        d.line([c, (c[0], c[1] - s * 0.12)], fill=255, width=w)
    for v in (-0.3, 0.05, 0.4):
        d.line([p(-0.38, v), p(0.38, v)], fill=255, width=w)


def g_brush(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.13)
    d.line([p(0.7, -0.75), p(-0.15, 0.15)], fill=255, width=w)
    a, b = p(-0.75, 0.05), p(-0.05, 0.8)
    d.ellipse((a[0], a[1], b[0], b[1]), fill=255)


def g_scissors(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    for u in (-0.42, 0.42):
        a, b = p(u - 0.24, 0.32), p(u + 0.24, 0.8)
        d.ellipse((a[0], a[1], b[0], b[1]), outline=255, width=w)
    d.line([p(-0.3, 0.38), p(0.45, -0.8)], fill=255, width=w)
    d.line([p(0.3, 0.38), p(-0.45, -0.8)], fill=255, width=w)


def g_camera(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    a, b = p(-0.85, -0.45), p(0.85, 0.7)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.14), outline=255, width=w)
    a, b = p(-0.3, -0.7), p(0.3, -0.42)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.05), fill=255)
    a, b = p(-0.32, -0.2), p(0.32, 0.44)
    d.ellipse((a[0], a[1], b[0], b[1]), outline=255, width=w)


def g_clock(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.09)
    a, b = p(-0.82, -0.82), p(0.82, 0.82)
    d.ellipse((a[0], a[1], b[0], b[1]), outline=255, width=w)
    d.line([p(0, -0.5), p(0, 0), p(0.38, 0.22)], fill=255, width=w, joint="curve")


def g_terminal(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.09)
    a, b = p(-0.88, -0.7), p(0.88, 0.7)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.12), outline=255, width=w)
    d.line([p(-0.5, -0.25), p(-0.18, 0.02), p(-0.5, 0.29)], fill=255, width=w, joint="curve")
    d.line([p(0.02, 0.32), p(0.5, 0.32)], fill=255, width=w)


def g_bag(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    d.polygon([p(-0.72, -0.35), p(0.72, -0.35), p(0.62, 0.82), p(-0.62, 0.82)], fill=255)
    d.arc((p(-0.36, -0.85)[0], p(-0.36, -0.85)[1], p(0.36, -0.1)[0], p(0.36, -0.1)[1]), 180, 360, fill=255, width=w)
    for u in (-0.3, 0.3):
        c = p(u, -0.12); r = s * 0.05
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=0)


def g_mail(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    a, b = p(-0.88, -0.6), p(0.88, 0.6)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.1), outline=255, width=w)
    d.line([p(-0.8, -0.5), p(0, 0.1), p(0.8, -0.5)], fill=255, width=w, joint="curve")


def g_calendar(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    a, b = p(-0.8, -0.65), p(0.8, 0.82)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.12), outline=255, width=w)
    a, b = p(-0.8, -0.65), p(0.8, -0.3)
    d.rectangle((a[0], a[1], b[0], b[1]), fill=255)
    for u in (-0.4, 0.4):
        d.line([p(u, -0.85), p(u, -0.55)], fill=255, width=w)
    for i in range(3):
        for j in range(2):
            c = p(-0.45 + i * 0.45, 0.05 + j * 0.42); r = s * 0.06
            d.rectangle((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=255)


def g_chart(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.1)
    d.line([p(-0.85, 0.5), p(-0.4, -0.05), p(0.05, 0.25), p(0.8, -0.6)], fill=255, width=w, joint="curve")
    d.line([p(-0.85, 0.82), p(0.85, 0.82)], fill=255, width=_w(s, 0.07))


def g_mic(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.08)
    a, b = p(-0.28, -0.85), p(0.28, 0.25)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.14), fill=255)
    d.arc((p(-0.55, -0.35)[0], p(-0.55, -0.35)[1], p(0.55, 0.55)[0], p(0.55, 0.55)[1]), 0, 180, fill=255, width=w)
    d.line([p(0, 0.55), p(0, 0.85)], fill=255, width=w)


def g_thermo(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.09)
    a, b = p(-0.18, -0.75), p(0.18, 0.25)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.2), outline=255, width=w)
    a, b = p(-0.34, 0.12), p(0.34, 0.8)
    d.ellipse((a[0], a[1], b[0], b[1]), fill=255)
    d.line([p(0, 0.2), p(0, -0.3)], fill=255, width=w)
    for v in (-0.55, -0.3, -0.05):
        d.line([p(0.3, v), p(0.5, v)], fill=255, width=_w(s, 0.06))


def g_chat(d, cx, cy, s):
    p = _P(cx, cy, s); w = _w(s, 0.09)
    a, b = p(-0.85, -0.7), p(0.85, 0.45)
    d.rounded_rectangle((a[0], a[1], b[0], b[1]), int(s * 0.32), outline=255, width=w)
    d.polygon([p(-0.45, 0.35), p(-0.1, 0.4), p(-0.55, 0.85)], fill=255)
    for u in (-0.4, 0, 0.4):
        c = p(u, -0.12); r = s * 0.07
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=255)


GLYPHS = {
    "doc": g_doc, "down": g_down, "pic": g_pic, "music": g_music, "play": g_play, "film": g_film,
    "layout": g_layout, "monitor": g_monitor, "game": g_game, "apps": g_apps, "code": g_code,
    "check": g_check, "star": g_star, "bin": g_bin, "binfull": lambda d, x, y, s: g_bin(d, x, y, s, True),
    "globe": g_globe, "user": g_user, "sliders": g_sliders, "drive": g_drive, "win": g_win,
    "zip": g_zip, "text": g_text, "pdf": g_pdf, "gear": g_gear,
    "calc": g_calc, "note": g_note, "brush": g_brush, "scissors": g_scissors, "camera": g_camera, "clock": g_clock,
    "terminal": g_terminal, "bag": g_bag, "mail": g_mail, "calendar": g_calendar, "chart": g_chart, "mic": g_mic, "chat": g_chat, "thermo": g_thermo,
}


def glyph_mask(name, cx, cy, s):
    m = blank("L")
    GLYPHS[name](ImageDraw.Draw(m), cx, cy, s)
    return m


# ---------------------------------------------------------------- icon shapes
def folder(glyph=None, glow=None, open_=False):
    back = rr((86, 196, 938, 836), 72)
    tab = blank("L")
    ImageDraw.Draw(tab).rounded_rectangle((86, 140, 450, 300), 60, fill=255)
    back = ImageChops.lighter(back, tab)
    img = glass(back, THEME["back"][0], THEME["back"][1], gloss=0.35, rim=9)
    # sheet of paper inside
    paper = rr((150, 250 if not open_ else 210, 874, 700), 36)
    pa = (110, 70) if MATERIAL == "clear" else (215, 150)
    img = Image.alpha_composite(img, with_mask(vgrad((255, 255, 255, pa[0]), (220, 235, 255, pa[1]), 250, 700), paper))
    # front pane
    front = blank("L")
    if open_:
        ImageDraw.Draw(front).polygon([(150, 390), (990, 390), (900, 870), (60, 870)], fill=255)
        front = front.filter(ImageFilter.GaussianBlur(3))
    else:
        front = rr((66, 336, 958, 876), 72)
    img = glass(front, THEME["front"][0], THEME["front"][1], gloss=0.6, rim=11, base=img)
    if glyph:
        img = glyph_layer(img, glyph_mask(glyph, 512, 610, 340), glow)
    return img


def tile(glyph, top=None, bottom=None, glow=None, s=460):
    top = top or THEME["tile"][0]; bottom = bottom or THEME["tile"][1]
    m = rr((110, 110, 914, 914), 210)
    img = glass(m, top, bottom, gloss=0.6, rim=12)
    # aurora orb inside the glass
    orb = blank("L")
    ImageDraw.Draw(orb).ellipse((300, 380, 900, 980), fill=255)
    orb = ImageChops.multiply(orb.filter(ImageFilter.GaussianBlur(90)), erode(m, 14))
    img = Image.alpha_composite(img, with_mask(Image.new("RGBA", (S, S), THEME["orb"] + (255,)), orb.point(lambda v: int(v * 0.45))))
    if glyph:
        img = glyph_layer(img, glyph_mask(glyph, 512, 520, s), glow)
    return img


def app_tile(src, round_=False):
    """Glass tile (or bubble) in the theme colour that holds an existing app icon."""
    if round_:
        m = blank("L"); ImageDraw.Draw(m).ellipse((90, 90, 934, 934), fill=255)
    else:
        m = rr((90, 90, 934, 934), 220)
    top = THEME["tile"][0][:3] + (140,); bot = THEME["tile"][1][:3] + (175,)
    img = glass(m, top, bot, gloss=0.0, rim=12)
    ic = Image.open(src).convert("RGBA")
    bb = ic.getbbox()
    if bb:
        ic = ic.crop(bb)
    k = 630 / max(ic.size)
    ic = ic.resize((max(1, int(ic.width * k)), max(1, int(ic.height * k))), Image.LANCZOS)
    pos = ((S - ic.width) // 2, (S - ic.height) // 2 + 6)
    lay = blank()
    lay.paste(ic, pos)
    sh = lay.getchannel("A").filter(ImageFilter.GaussianBlur(18))
    sh = ImageChops.offset(sh, 0, 16).point(lambda v: int(v * 0.5))
    img = Image.alpha_composite(img, with_mask(Image.new("RGBA", (S, S), (10, 10, 40, 255)), sh))
    img = Image.alpha_composite(img, lay)
    # glass sheen over the whole tile, including the app icon
    inner = erode(m, 12)
    refl = blank("L")
    ImageDraw.Draw(refl).ellipse((-200, -560, 1100, 470), fill=255)
    refl = ImageChops.multiply(refl, inner)
    img = Image.alpha_composite(img, with_mask(vgrad((255, 255, 255, 120), (255, 255, 255, 0), 90, 480), refl))
    edge = ImageChops.subtract(m, inner)
    img = Image.alpha_composite(img, with_mask(vgrad((255, 255, 255, 235), (255, 255, 255, 80), 90, 934), edge))
    return img


def _load_src(src, box=780):
    ic = Image.open(src).convert("RGBA")
    bb = ic.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if bb:
        ic = ic.crop(bb)
    k = box / max(ic.size)
    ic = ic.resize((max(1, int(ic.width * k)), max(1, int(ic.height * k))), Image.LANCZOS)
    lay = blank()
    lay.paste(ic, ((S - ic.width) // 2, (S - ic.height) // 2))
    return lay


def _mean_color(img):
    a = img.getchannel("A")
    small = img.resize((32, 32), Image.BILINEAR)
    px = [small.getpixel((x, y)) for x in range(32) for y in range(32) if small.getpixel((x, y))[3] > 100]
    if not px:
        return (140, 160, 255)
    r = sum(p[0] for p in px) / len(px); g = sum(p[1] for p in px) / len(px); b = sum(p[2] for p in px) / len(px)
    # push towards a saturated, light glass tint
    m = max(r, g, b, 1)
    return tuple(int(min(255, c / m * 235)) for c in (r, g, b))


def glass_material(src):
    """Turn the app icon ITSELF into coloured glass: translucent body, thick tinted edges,
    specular gloss, rim light and a coloured caustic shadow. No frame."""
    ic = _load_src(src)
    a = ic.getchannel("A").point(lambda v: 255 if v > 128 else int(v * 1.6))
    tint = _mean_color(ic)
    x0, y0, x1, y1 = bbox(a)
    h = y1 - y0
    out = blank()
    # coloured caustic + soft shadow underneath
    sh = a.filter(ImageFilter.GaussianBlur(30))
    out = Image.alpha_composite(out, with_mask(Image.new("RGBA", (S, S), (5, 8, 25, 255)), ImageChops.offset(sh, 0, 26).point(lambda v: int(v * 0.35))))
    caus = ImageChops.offset(ic.filter(ImageFilter.GaussianBlur(28)), 0, 40)
    caus.putalpha(caus.getchannel("A").point(lambda v: int(v * 0.45)))
    out = Image.alpha_composite(out, caus)
    # glass body: the icon's own colours, lightened and see-through
    rgb = Image.blend(ic.convert("RGB"), Image.new("RGB", (S, S), (255, 255, 255)), 0.12 if MATERIAL != "clear" else 0.0)
    body = rgb.convert("RGBA")
    body.putalpha(a.point(lambda v: int(v * (0.40 if MATERIAL != "clear" else 0.24))))
    out = Image.alpha_composite(out, body)
    # thick glass edge: the border band looks denser and more saturated
    inner = erode(a, 26)
    band = ImageChops.subtract(a, inner).filter(ImageFilter.GaussianBlur(14))
    band = ImageChops.multiply(band, a)
    deep = Image.blend(ic.convert("RGB"), Image.new("RGB", (S, S), tint), 0.45).convert("RGBA")
    out = Image.alpha_composite(out, with_mask(deep, band.point(lambda v: int(v * (0.70 if MATERIAL != "clear" else 0.92)))))
    # details stay readable: lay the original's light parts (white glyphs etc.) back on top, frosted
    lum = ic.convert("L").point(lambda v: 0 if v < 170 else int((v - 170) * 3))
    lum = ImageChops.multiply(lum, a)
    out = Image.alpha_composite(out, with_mask(Image.new("RGBA", (S, S), (255, 255, 255, 255)), lum.point(lambda v: int(v * 0.55))))
    # inner light from below
    glow = ImageChops.subtract(a, ImageChops.offset(inner, 0, -int(h * 0.12)))
    glow = ImageChops.multiply(glow.filter(ImageFilter.GaussianBlur(16)), a).point(lambda v: int(v * 0.6))
    out = Image.alpha_composite(out, with_mask(Image.new("RGBA", (S, S), tuple(min(255, c + 60) for c in tint) + (255,)), glow))
    # specular gloss across the top
    w = x1 - x0
    refl = blank("L")
    ImageDraw.Draw(refl).ellipse((x0 - w * 0.4, y0 - h * 0.9, x1 + w * 0.2, y0 + h * 0.48), fill=255)
    refl = ImageChops.multiply(refl, erode(a, 10))
    out = Image.alpha_composite(out, with_mask(vgrad((255, 255, 255, 150), (255, 255, 255, 0), y0, y0 + int(h * 0.5)), refl))
    # small sparkle highlight on the upper-left edge
    sp = blank("L")
    ImageDraw.Draw(sp).ellipse((x0 + w * 0.08, y0 + h * 0.06, x0 + w * 0.32, y0 + h * 0.16), fill=255)
    sp = ImageChops.multiply(sp.filter(ImageFilter.GaussianBlur(10)), erode(a, 14))
    out = Image.alpha_composite(out, with_mask(Image.new("RGBA", (S, S), (255, 255, 255, 255)), sp.point(lambda v: int(v * 0.7))))
    # rim light
    edge = ImageChops.subtract(a, erode(a, 7))
    out = Image.alpha_composite(out, with_mask(vgrad((255, 255, 255, 240), (255, 255, 255, 90), y0, y1), edge))
    return out


def frost_glyph(src):
    """Mono frosted glass: the app's silhouette as tinted glass, details etched in white."""
    ic = _load_src(src, 760)
    a = ic.getchannel("A").point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(2))
    img = glass(a, THEME["front"][0], THEME["front"][1], gloss=0.55, rim=10)
    lum = ic.convert("L")
    edges = lum.filter(ImageFilter.FIND_EDGES).point(lambda v: min(255, v * 3))
    edges = ImageChops.multiply(edges.filter(ImageFilter.MaxFilter(5)), erode(a, 10)).filter(ImageFilter.GaussianBlur(1.5))
    img = Image.alpha_composite(img, with_mask(Image.new("RGBA", (S, S), (255, 255, 255, 255)), edges.point(lambda v: int(v * 0.85))))
    return img


STYLES = {"crystal": "g", "tile": "t", "bubble": "b", "frost": "f"}


def render_app(src, style="crystal"):
    if style == "tile":
        return app_tile(src)
    if style == "bubble":
        return app_tile(src, round_=True)
    if style == "frost":
        return frost_glyph(src)
    return glass_material(src)


def _replace_into(path, write):
    """Write to a fresh temp file, then rename over `path`: a planted link can't redirect the write."""
    tmp = "%s.%s.tmp" % (path, os.urandom(8).hex())
    write(tmp)
    os.replace(tmp, path)


def save_ico(img, path):
    img = img.resize((256, 256), Image.LANCZOS)
    _replace_into(path, lambda p: img.save(p, format="ICO", sizes=SIZES))


# ---------------------------------------------------------------- catalogue
FOLDERS = {
    "folder": None, "folder-open": "OPEN", "documents": "doc", "downloads": "down", "pictures": "pic",
    "music": "music", "videos": "play", "film": "film", "desktop": "layout", "games": "game",
    "apps": "apps", "code": "code", "done": "check", "favorites": "star",
}
TILES = {
    "this-pc": "monitor", "recycle-empty": "bin", "recycle-full": "binfull", "network": "globe",
    "user": "user", "control-panel": "sliders", "drive": "drive", "drive-system": "win", "settings": "gear",
    "file-audio": "music", "file-video": "play", "file-image": "pic", "file-text": "text",
    "file-doc": "doc", "file-archive": "zip", "file-code": "code", "file-app": "apps",
}


def _gen_one(job):
    theme, kind, name, g, out, png, material = job
    set_theme(theme)
    set_material(material)
    if kind == "folder":
        img = folder(open_=True) if g == "OPEN" else folder(g)
    else:
        img = tile(g)
    save_ico(img, os.path.join(out, name + ".ico"))
    if png:
        small = img.resize((128, 128), Image.LANCZOS)
        _replace_into(os.path.join(out, name + ".png"), lambda p: small.save(p, format="PNG"))
    return name


def gen(out, theme="aurora", png=False, workers=None):
    """All folder/system/file-type icons of one theme, built in parallel."""
    os.makedirs(out, exist_ok=True)
    jobs = [(theme, "folder", n, g, out, png, MATERIAL) for n, g in FOLDERS.items()] + [(theme, "tile", n, g, out, png, MATERIAL) for n, g in TILES.items()]
    if workers == 1:
        for j in jobs:
            print("ok", _gen_one(j))
        return
    from multiprocessing import Pool
    with Pool(workers or max(2, (os.cpu_count() or 4) - 1)) as p:
        for n in p.imap_unordered(_gen_one, jobs):
            print("ok", n, flush=True)


def wallpaper(out, theme="aurora", w=2560, h=1440):
    """An aurora wallpaper in the theme colours: deep background, soft light blobs, faint glass panes."""
    import random
    set_theme(theme)
    rnd = random.Random(hash(theme) & 0xFFFF)
    base = tuple(int(c * 0.10) for c in THEME["tile"][1][:3])
    img = Image.new("RGB", (w // 4, h // 4), base)
    d = ImageDraw.Draw(img)
    cols = [THEME["glow"], THEME["orb"], THEME["front"][1][:3], THEME["back"][0][:3], THEME["tile"][0][:3]]
    for i in range(9):
        c = cols[i % len(cols)]
        x, y, r = rnd.randint(0, w // 4), rnd.randint(0, h // 4), rnd.randint(h // 16, h // 7)
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v * 0.8) for v in c))
    img = img.filter(ImageFilter.GaussianBlur(h // 18)).resize((w, h), Image.BICUBIC)
    # a few tilted glass panes catching the light
    panes = Image.new("RGBA", (w, h))
    for i in range(3):
        pw, ph = int(w * rnd.uniform(0.16, 0.26)), int(h * rnd.uniform(0.26, 0.42))
        pane = Image.new("RGBA", (pw, ph))
        pd = ImageDraw.Draw(pane)
        pd.rounded_rectangle((0, 0, pw - 1, ph - 1), int(pw * 0.08), fill=(255, 255, 255, 16), outline=(255, 255, 255, 70), width=3)
        pd.rounded_rectangle((8, 8, pw - 9, int(ph * 0.35)), int(pw * 0.07), fill=(255, 255, 255, 14))
        pane = pane.rotate(rnd.uniform(-18, 18), expand=True, resample=Image.BICUBIC)
        panes.alpha_composite(pane, (rnd.randint(0, w - pane.width), rnd.randint(0, h - pane.height)))
    img = Image.alpha_composite(img.convert("RGBA"), panes).convert("RGB")
    _replace_into(out, lambda p: img.save(p, "JPEG", quality=92))


def _hex(h, default=(255, 255, 255)):
    h = (h or "").lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if len(h) == 6 else default


def _gen2_one(job):
    out, name, kind, glyph, style, opacity, ghex, bhex, png = job
    import glass_styles as gst
    img = gst.render_system(kind, glyph, style, int(opacity), _hex(ghex), _hex(bhex, (110, 115, 255)))
    save_ico(img, os.path.join(out, name + ".ico"))
    if png:
        small = img.resize((128, 128), Image.LANCZOS)
        _replace_into(os.path.join(out, name + ".png"), lambda p: small.save(p, format="PNG"))
    return name


def gen2(out, style="bubble", opacity=100, ghex="FFFFFF", bhex="6E73FF", png=False, workers=None):
    """Folder / system / file-type icons in the same styles as the app icons."""
    os.makedirs(out, exist_ok=True)
    jobs = [(out, n, "folder", g, style, opacity, ghex, bhex, png) for n, g in FOLDERS.items()]
    jobs += [(out, n, "tile", g, style, opacity, ghex, bhex, png) for n, g in TILES.items()]
    if workers == 1:
        for j in jobs:
            _gen2_one(j)
        return
    from multiprocessing import Pool
    with Pool(workers or max(2, (os.cpu_count() or 4) - 1)) as p:
        for n in p.imap_unordered(_gen2_one, jobs):
            print("ok", n, flush=True)


def _app_one(job):
    """job: src | out | style | theme | material | opacity | colour | app name | exe"""
    job = list(job) + [""] * (9 - len(job))
    src, out, style, theme, material, opacity, colour, name, exe = job[:9]
    style = style or "liquid"
    try:
        import glass_styles
        if style in glass_styles.STYLES:
            c = (colour or "FFFFFF").lstrip("#")
            rgb = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if len(c) == 6 else (255, 255, 255)
            img = glass_styles.render(src, style, int(opacity or 100), rgb, name, exe)
        else:   # the first generation of styles (crystal-in-frame, tile, bubble-in-frame, frost)
            set_theme(theme or "aurora")
            set_material(material or "clear")
            img = render_app(src, style)
        save_ico(img, out)
        return out
    except Exception as e:
        return "fail " + src + " " + str(e)

def apps(pairs, workers=None):
    """pairs: list of (src_png, out_ico)."""
    from multiprocessing import Pool
    with Pool(workers or max(2, (os.cpu_count() or 4) - 1)) as p:
        for r in p.imap_unordered(_app_one, pairs):
            print(r, flush=True)


def sheet(icondir, out, bgs=None):
    files = sorted(f for f in os.listdir(icondir) if f.endswith(".ico"))
    cols = 8
    rows = math.ceil(len(files) / cols)
    W, H = cols * 150 + 30, rows * 150 + 30
    panels = []
    for bg in bgs or []:
        b = Image.open(bg).convert("RGBA")
        k = max(W / b.width, H / b.height)
        b = b.resize((int(b.width * k) + 1, int(b.height * k) + 1)).crop((0, 0, W, H))
        panels.append(b)
    panels.append(vgrad((236, 240, 248, 255), (200, 210, 230, 255)).resize((W, H)))
    sheet_img = Image.new("RGBA", (W, H * len(panels)))
    for pi, b in enumerate(panels):
        sheet_img.paste(b, (0, pi * H))
        for i, f in enumerate(files):
            ic = Image.open(os.path.join(icondir, f)).convert("RGBA").resize((128, 128), Image.LANCZOS)
            x, y = 30 + (i % cols) * 150, 30 + (i // cols) * 150 + pi * H
            sheet_img.alpha_composite(ic, (x, y))
    sheet_img.save(out)


def main(argv):
    # --material=clear|frosted may appear anywhere
    for a in list(argv):
        if a.startswith("--material="):
            set_material(a.split("=", 1)[1])
            argv.remove(a)
    sys.argv = argv
    from multiprocessing import freeze_support
    freeze_support()
    cmd = sys.argv[1]
    if cmd == "gen":
        # gen <outdir> [theme] [--png]
        gen(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else "aurora", "--png" in sys.argv)
    elif cmd == "gen2":
        # gen2 <outdir> <style> <opacity> <glyphHex> <folderHex> [--png]
        gen2(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6], "--png" in sys.argv)
    elif cmd == "apps":
        # apps <listfile>  (lines: src.png|out.ico)
        pairs = [tuple(l.rstrip("\n").split("|")) for l in open(sys.argv[2], encoding="utf-8-sig") if "|" in l]
        apps(pairs)
    elif cmd == "wallpaper":
        # wallpaper <out.jpg> <theme> [w] [h]
        wallpaper(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 2560, int(sys.argv[5]) if len(sys.argv) > 5 else 1440)
    elif cmd == "themes":
        import json
        print(json.dumps({k: {"name": v["name"], "accent": v["accent"]} for k, v in THEMES.items()}))
    elif cmd == "app":
        # app <src.png> <out.ico> [style] [theme]
        set_theme(sys.argv[5] if len(sys.argv) > 5 else "aurora")
        save_ico(render_app(sys.argv[2], sys.argv[4] if len(sys.argv) > 4 else "crystal"), sys.argv[3])
    elif cmd == "apptile":
        save_ico(app_tile(sys.argv[2]), sys.argv[3])
    elif cmd == "restyle":
        # restyle every app icon from its saved original: restyle <srcdir> <icodir>
        for f in sorted(os.listdir(sys.argv[2])):
            if f.endswith(".png"):
                try:
                    save_ico(glass_material(os.path.join(sys.argv[2], f)), os.path.join(sys.argv[3], f[:-4] + ".ico"))
                except Exception as e:
                    print("fail", f, e)
        print("restyled")
    elif cmd == "demo":
        # demo <out.png> <bg> <png...>
        bg = Image.open(sys.argv[3]).convert("RGBA")
        n = len(sys.argv[4:])
        W, H = 40 + n * 200, 280
        k = max(W / bg.width, H / bg.height)
        bg = bg.resize((int(bg.width * k) + 1, int(bg.height * k) + 1)).crop((0, 0, W, H))
        for i, p in enumerate(sys.argv[4:]):
            bg.alpha_composite(Image.open(p).convert("RGBA").resize((96, 96), Image.LANCZOS), (40 + i * 200, 20))
            bg.alpha_composite(glass_material(p).resize((96, 96), Image.LANCZOS), (40 + i * 200, 150))
        bg.save(sys.argv[2])
    elif cmd == "sheet":
        sheet(sys.argv[2], sys.argv[3], sys.argv[4:])


if __name__ == "__main__":
    main(sys.argv)
