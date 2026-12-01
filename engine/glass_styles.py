"""New 'the icon itself is glass' renderers (explorations).

All work on the app's own icon (RGBA PNG) and return a 512x512 RGBA image.
  liquid  - Liquid Glass: each colour area of the icon becomes its own tinted pane of glass, lit from the top-left
  crystal - Crystal: a clear, colourless glass sculpture of the icon (light and refraction only, a hint of colour)
  neon    - Neon Glass: dark see-through glass with glowing coloured edges, like glass tubes
  lens    - Lens: the original colours stay, the icon becomes translucent and gets a domed lens highlight
"""
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

N = 512


def _load(src, box=430):
    ic = Image.open(src).convert("RGBA")
    bb = ic.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()
    if bb:
        ic = ic.crop(bb)
    k = box / max(ic.size)
    ic = ic.resize((max(1, int(ic.width * k)), max(1, int(ic.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (N, N))
    out.paste(ic, ((N - ic.width) // 2, (N - ic.height) // 2))
    return out


def _solid(rgb, mask):
    im = Image.new("RGBA", (N, N), tuple(rgb) + (255,))
    im.putalpha(mask)
    return im


def _scale(mask, f):
    return mask.point(lambda v: min(255, int(v * f)))


def _light(alpha, depth=6, blur=5):
    """Directional light from the top-left on a shape: returns (highlight, shade) masks along its edges."""
    a = alpha.filter(ImageFilter.GaussianBlur(blur))
    up = ImageChops.offset(a, depth, depth)
    down = ImageChops.offset(a, -depth, -depth)
    hi = ImageChops.multiply(ImageChops.subtract(a, up), alpha)
    sh = ImageChops.multiply(ImageChops.subtract(a, down), alpha)
    return hi, sh


def _rim(alpha, width=3):
    inner = alpha.filter(ImageFilter.MinFilter(2 * width + 1))
    return ImageChops.subtract(alpha, inner)


def _shadow(alpha, strength=0.35, off=10, blur=14):
    s = ImageChops.offset(alpha.filter(ImageFilter.GaussianBlur(blur)), 0, off)
    return _solid((0, 0, 12), _scale(s, strength))


def _gloss(alpha):
    """A soft curved reflection across the upper part of the shape."""
    bb = alpha.getbbox() or (0, 0, N, N)
    x0, y0, x1, y1 = bb
    w, h = x1 - x0, y1 - y0
    m = Image.new("L", (N, N))
    ImageDraw.Draw(m).ellipse((x0 - w * 0.3, y0 - h * 0.75, x1 + w * 0.3, y0 + h * 0.42), fill=255)
    grad = Image.linear_gradient("L").resize((N, max(1, int(h * 0.45))))
    g = Image.new("L", (N, N))
    g.paste(ImageOps.invert(grad), (0, y0))
    m = ImageChops.multiply(ImageChops.multiply(m, alpha.filter(ImageFilter.MinFilter(9))), g)
    return m


def _layers(ic, n=5):
    """Split the icon into its main colour areas: [(rgb, mask), ...] largest first."""
    a = ic.getchannel("A").point(lambda v: 255 if v > 90 else 0)
    rgb = ic.convert("RGB")
    q = rgb.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: n * 3]
    idx = q.convert("L") if False else q
    out = []
    for i in range(n):
        m = idx.point(lambda v, i=i: 255 if v == i else 0, mode="L")
        m = ImageChops.multiply(m, a).filter(ImageFilter.MedianFilter(5))
        area = sum(m.histogram()[128:])
        if area > 400:
            out.append((area, tuple(pal[i * 3: i * 3 + 3]), m))
    out.sort(key=lambda t: -t[0])
    return [(c, m) for _, c, m in out]


def liquid(src):
    ic = _load(src)
    a = ic.getchannel("A").point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.GaussianBlur(1))
    out = Image.new("RGBA", (N, N))
    out = Image.alpha_composite(out, _shadow(a, 0.30))
    # the whole silhouette: barely-there clear glass
    out = Image.alpha_composite(out, _solid((235, 242, 255), _scale(a, 0.10)))
    for i, (c, m) in enumerate(_layers(ic)):
        lift = 4 if i else 0
        m2 = ImageChops.offset(m, -lift, -lift) if lift else m
        tint = tuple(min(255, int(v * 0.9 + 30)) for v in c)
        out = Image.alpha_composite(out, _solid(tint, _scale(m2, 0.48)))
        hi, sh = _light(m2, depth=5, blur=4)
        out = Image.alpha_composite(out, _solid(tuple(int(v * 0.45) for v in c), _scale(sh, 1.4)))
        out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(hi, 1.8)))
        out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_rim(m2, 2), 0.55)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_gloss(a), 0.42)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_rim(a, 3), 0.9)))
    return out


def crystal(src):
    ic = _load(src)
    a = ic.getchannel("A").point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.GaussianBlur(1))
    lum = ic.convert("L")
    out = Image.new("RGBA", (N, N))
    out = Image.alpha_composite(out, _shadow(a, 0.25))
    # faint body, a whisper of the original colour
    body = Image.blend(ic.convert("RGB"), Image.new("RGB", (N, N), (225, 235, 255)), 0.75).convert("RGBA")
    body.putalpha(_scale(a, 0.22))
    out = Image.alpha_composite(out, body)
    # inner details become ridges in the glass (edges of the icon's own shapes)
    edges = ImageChops.multiply(lum.filter(ImageFilter.FIND_EDGES).point(lambda v: min(255, v * 3)), a.filter(ImageFilter.MinFilter(7)))
    hi_e, sh_e = _light(edges, depth=2, blur=1)
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(edges.filter(ImageFilter.GaussianBlur(1)), 0.55)))
    out = Image.alpha_composite(out, _solid((20, 30, 60), _scale(sh_e, 1.0)))
    hi, sh = _light(a, depth=8, blur=7)
    out = Image.alpha_composite(out, _solid((15, 25, 55), _scale(sh, 0.9)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(hi, 1.6)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_gloss(a), 0.55)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_rim(a, 3), 1.0)))
    return out


def neon(src):
    ic = _load(src)
    a = ic.getchannel("A").point(lambda v: 255 if v > 90 else 0)
    out = Image.new("RGBA", (N, N))
    out = Image.alpha_composite(out, _solid((10, 12, 28), _scale(a.filter(ImageFilter.GaussianBlur(2)), 0.45)))
    for c, m in _layers(ic):
        edge = _rim(m, 3)
        bright = tuple(min(255, int(v * 1.1 + 60)) for v in c)
        out = Image.alpha_composite(out, _solid(bright, _scale(edge.filter(ImageFilter.GaussianBlur(9)), 1.6)))
        out = Image.alpha_composite(out, _solid(bright, _scale(edge.filter(ImageFilter.GaussianBlur(3)), 1.4)))
        out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(edge, 0.85)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_gloss(a), 0.30)))
    return out


def lens(src):
    ic = _load(src)
    a = ic.getchannel("A")
    out = Image.new("RGBA", (N, N))
    out = Image.alpha_composite(out, _shadow(a.point(lambda v: 255 if v > 90 else 0), 0.3))
    body = ic.copy()
    body.putalpha(_scale(a, 0.72))
    out = Image.alpha_composite(out, body)
    hi, sh = _light(a.point(lambda v: 255 if v > 90 else 0), depth=7, blur=8)
    out = Image.alpha_composite(out, _solid((0, 0, 20), _scale(sh, 0.6)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(hi, 1.5)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_gloss(a), 0.6)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_rim(a.point(lambda v: 255 if v > 90 else 0), 2), 0.8)))
    return out


def _glyph_mask(ic):
    """The icon's symbol on its own: if the icon sits on a plate (square, circle...), keep what differs from it."""
    a = ic.getchannel("A").point(lambda v: 255 if v > 100 else 0)
    rgb = ic.convert("RGB")
    ring = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(15)))           # a thin band just inside the edge
    px = [rgb.getpixel((x, y)) for x in range(0, N, 4) for y in range(0, N, 4) if ring.getpixel((x, y)) > 128]
    bb = a.getbbox() or (0, 0, N, N)
    area = sum(a.histogram()[128:]) / float(max(1, (bb[2] - bb[0]) * (bb[3] - bb[1])))
    if px and area > 0.70:          # the icon fills its box: it stands on a plate (square, squircle or circle)
        px.sort(key=lambda c: c[0] + c[1] + c[2])
        plate = px[len(px) // 2]
        diff = ImageChops.difference(rgb, Image.new("RGB", (N, N), plate)).convert("L").point(lambda v: 255 if v > 60 else 0)
        g = ImageChops.multiply(diff, a.filter(ImageFilter.MinFilter(9)))
        g = g.filter(ImageFilter.MedianFilter(5))
        if sum(g.histogram()[128:]) > 0.02 * N * N:
            return g
    return a


def bubble(src, color=(255, 255, 255), shape="circle", glyph=None):
    """iOS-call-button look: a flat one-colour symbol on a clear, round piece of glass.
    `glyph` (an L mask, N x N) is a hand-drawn brand symbol; without it the symbol is cut out of the app's own icon."""
    if glyph is None:
        glyph = _glyph_mask(_load(src, 300))
    g = glyph.filter(ImageFilter.GaussianBlur(0.8))
    disc = Image.new("L", (N, N))
    box = (36, 36, N - 36, N - 36)
    if shape == "circle":
        ImageDraw.Draw(disc).ellipse(box, fill=255)
    else:
        ImageDraw.Draw(disc).rounded_rectangle(box, 120, fill=255)
    disc = disc.filter(ImageFilter.GaussianBlur(1))
    out = Image.new("RGBA", (N, N))
    out = Image.alpha_composite(out, _shadow(disc, 0.22, 8, 16))
    # nearly clear body, a little lighter towards the bottom like thick glass
    grad = Image.linear_gradient("L").resize((N, N)).point(lambda v: int(18 + v * 0.16))
    out = Image.alpha_composite(out, _solid((235, 240, 250), ImageChops.multiply(disc, grad)))
    # lens edge: bright on the upper-left, warm/cool refraction tints around the rim
    hi, sh = _light(disc, depth=10, blur=10)
    out = Image.alpha_composite(out, _solid((255, 214, 190), _scale(hi, 0.9)))
    out = Image.alpha_composite(out, _solid((190, 214, 255), _scale(sh, 0.8)))
    out = Image.alpha_composite(out, _solid((20, 20, 30), _scale(_rim(disc.filter(ImageFilter.MinFilter(5)), 2), 0.35)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(_rim(disc, 2), 0.95)))
    # soft swirl reflections inside, like the iOS glass
    sw = Image.new("L", (N, N))
    d = ImageDraw.Draw(sw)
    d.ellipse((120, 90, 330, 250), outline=255, width=10)
    d.ellipse((260, 230, 440, 400), outline=255, width=8)
    sw = ImageChops.multiply(sw.filter(ImageFilter.GaussianBlur(14)), disc.filter(ImageFilter.MinFilter(21)))
    out = Image.alpha_composite(out, _solid((255, 255, 255), _scale(sw, 0.22)))
    # the symbol: flat colour with a faint shadow so it reads on light backgrounds too
    out = Image.alpha_composite(out, _solid((0, 0, 0), _scale(ImageChops.offset(g, 0, 3).filter(ImageFilter.GaussianBlur(4)), 0.25)))
    out = Image.alpha_composite(out, _solid(color, g))
    return out


# ------------------------------------------------------------------ folders & system icons in the same styles
def _gm(name, cx, cy, s):
    """A glyph from the icon set (drawn at 1024) as an N x N mask."""
    import glass_icons as gi
    return gi.glyph_mask(name, cx * 2, cy * 2, s * 2).resize((N, N), Image.LANCZOS)


def _folder_shape():
    m = Image.new("L", (N, N))
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((52, 98, 228, 170), 28, fill=255)        # tab
    d.rounded_rectangle((52, 130, 460, 420), 34, fill=255)       # body
    return m


def flat_system(kind, glyph, rgb):
    """A clean flat icon (folder or round tile) in one colour with a white symbol: the base the glass styles start from."""
    rgb = tuple(rgb)
    dark = tuple(int(c * 0.72) for c in rgb)
    light = tuple(min(255, int(c + (255 - c) * 0.25)) for c in rgb)
    out = Image.new("RGBA", (N, N))
    if kind == "folder":
        back = _folder_shape()
        out = Image.alpha_composite(out, _solid(dark, back))
        front = Image.new("L", (N, N)); ImageDraw.Draw(front).rounded_rectangle((52, 176, 460, 420), 34, fill=255)
        grad = Image.linear_gradient("L").resize((N, N))
        body = Image.composite(Image.new("RGBA", (N, N), rgb + (255,)), Image.new("RGBA", (N, N), light + (255,)), grad)
        body.putalpha(front)
        out = Image.alpha_composite(out, body)
        if glyph and glyph != "OPEN":
            out = Image.alpha_composite(out, _solid((255, 255, 255), _gm(glyph, 256, 300, 150)))
    else:
        disc = Image.new("L", (N, N)); ImageDraw.Draw(disc).rounded_rectangle((60, 60, 452, 452), 110, fill=255)
        grad = Image.linear_gradient("L").resize((N, N))
        body = Image.composite(Image.new("RGBA", (N, N), dark + (255,)), Image.new("RGBA", (N, N), light + (255,)), grad)
        body.putalpha(disc)
        out = Image.alpha_composite(out, body)
        out = Image.alpha_composite(out, _solid((255, 255, 255), _gm(glyph, 256, 262, 230)))
    return out


def system_symbol(kind, glyph):
    """The one-colour symbol for the Bubble style: a folder outline with its sign cut out, or the tile's sign."""
    if kind == "folder":
        m = _folder_shape()
        m = Image.eval(m, lambda v: v)
        sh = m.resize((int(N * .62), int(N * .62)), Image.LANCZOS)
        out = Image.new("L", (N, N)); out.paste(sh, ((N - sh.width) // 2, (N - sh.height) // 2 + 6))
        if glyph and glyph != "OPEN":
            g = _gm(glyph, 256, 288, 92)
            out = ImageChops.subtract(out, g)
        return out
    return _gm(glyph, 256, 256, 190)


def render_system(kind, glyph, style="bubble", opacity=100, color=(255, 255, 255), base_rgb=(110, 115, 255)):
    import os as _os, tempfile
    flat = flat_system(kind, glyph, base_rgb)
    if style == "fade":
        im = flat
    elif style == "bubble":
        tmp = _os.path.join(tempfile.gettempdir(), "glassify-flat-%s.png" % _os.urandom(4).hex())
        flat.save(tmp)
        try:
            im = bubble(tmp, color, glyph=system_symbol(kind, glyph))
        finally:
            _os.remove(tmp)
    else:
        tmp = _os.path.join(tempfile.gettempdir(), "glassify-flat-%s.png" % _os.urandom(4).hex())
        flat.save(tmp)
        try:
            im = STYLES.get(style, liquid)(tmp)
        finally:
            _os.remove(tmp)
    if opacity < 100:
        k = max(0, min(100, opacity)) / 100.0
        im.putalpha(im.getchannel("A").point(lambda v: int(v * k)))
    return im


def fade(src):
    """No glass at all: the original icon, only lighter or stronger (see opacity in render)."""
    return _load(src)


STYLES = {"fade": fade, "bubble": bubble, "liquid": liquid, "crystal": crystal, "neon": neon, "lens": lens}


def brand_glyph(name, exe=""):
    """The Simple Icons symbol for this app, sized for the bubble, or None."""
    try:
        import svgicon
        slug = svgicon.find(name, exe)
        return svgicon.mask(slug, N, pad=0.30) if slug else None
    except Exception:
        return None


def render(src, style="liquid", opacity=100, color=(255, 255, 255), name="", exe=""):
    """Any style, then the whole icon faded to `opacity` percent (0 = invisible, 100 = full)."""
    if style == "bubble":
        im = bubble(src, color, glyph=brand_glyph(name, exe))
    else:
        im = STYLES.get(style, liquid)(src)
    if opacity < 100:
        k = max(0, min(100, opacity)) / 100.0
        im.putalpha(im.getchannel("A").point(lambda v: int(v * k)))
    return im
