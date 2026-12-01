"""Brand symbols from Simple Icons (CC0, https://simpleicons.org) for the glass styles.

- find(name, exe) -> slug of the matching brand symbol, or None
- mask(slug, size) -> 'L' image of the symbol (white = symbol), rendered from its SVG path
Only single-path, 24x24 SVGs (what Simple Icons ships) are supported; holes use the even-odd rule.
"""
import json
import math
import os
import re
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
BASE = next((p for p in (os.path.join(HERE, "simple-icons"), os.path.join(HERE, "..", "vendor", "simple-icons"),
                         os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vendor", "simple-icons")) if os.path.isdir(p)), None)
_index = None
# our own symbols (PNG masks, white = symbol), e.g. Naviru
GLYPHS = next((p for p in (os.path.join(HERE, "glyphs"), os.path.join(HERE, "..", "vendor", "glyphs"),
                           os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vendor", "glyphs")) if os.path.isdir(p)), None)

# a few Windows app names that differ from the brand title
ALIASES = {
    "google chrome": "googlechrome", "microsoft edge": "microsoftedge", "file explorer": "windowsexplorer",
    "telegram desktop": "telegram", "adobe photoshop": "adobephotoshop", "photoshop": "adobephotoshop", "adobe illustrator": "adobeillustrator",
    "adobe premiere pro": "adobepremierepro", "adobe after effects": "adobeaftereffects", "adobe acrobat": "adobeacrobatreader",
    "acrobat reader": "adobeacrobatreader", "word": "microsoftword", "excel": "microsoftexcel", "powerpoint": "microsoftpowerpoint",
    "outlook": "microsoftoutlook", "onenote": "microsoftonenote", "teams": "microsoftteams", "battle.net": "battledotnet",
    "vlc media player": "vlcmediaplayer", "7-zip": "7zip", "obs studio": "obsstudio", "whatsapp": "whatsapp", "spotify": "spotify",
    "discord": "discord", "steam": "steam", "zoom": "zoom", "anydesk": "anydesk", "teamviewer": "teamviewer", "winrar": "winrar",
    "brave": "brave", "firefox": "firefoxbrowser", "mozilla firefox": "firefoxbrowser", "opera": "opera", "notepad++": "notepadplusplus",
    "git bash": "git", "windows terminal": "windowsterminal", "powershell": "powershell", "openvpn connect": "openvpn", "wireguard": "wireguard",
    "capcut": "capcut", "chatgpt": "openai", "claude": "claude", "epic games launcher": "epicgames", "ea app": "ea", "ubisoft connect": "ubisoft",
    "android studio": "androidstudio", "pycharm": "pycharm", "intellij idea": "intellijidea", "docker desktop": "docker", "postman": "postman",
    "figma": "figma", "notion": "notion", "slack": "slack", "skype": "skype", "dropbox": "dropbox", "google drive": "googledrive", "onedrive": "microsoftonedrive",
    "qbittorrent": "qbittorrent", "utorrent": "utorrent", "blender": "blender", "unity hub": "unity", "audacity": "audacity", "gimp": "gimp", "inkscape": "inkscape",
}


# apps that come with Windows: our own symbols (drawn by glass_icons), "gl:<glyph>"
WINDOWS_APPS = {
    "core temp": "thermo", "coretemp": "thermo", "hwmonitor": "thermo", "cpu-z": "chart", "speccy": "thermo", "msi afterburner": "chart", "chatgpt": "chat", "openai": "chat", "copilot": "chat", "microsoft copilot": "chat", "notepad": "note", "calculator": "calc", "settings": "gear", "paint": "brush", "paint 3d": "brush", "snipping tool": "scissors",
    "photos": "pic", "camera": "camera", "clock": "clock", "alarms & clock": "clock", "terminal": "terminal", "windows terminal": "terminal",
    "command prompt": "terminal", "windows powershell": "terminal", "powershell": "terminal", "microsoft store": "bag", "store": "bag",
    "mail": "mail", "outlook (new)": "mail", "calendar": "calendar", "task manager": "chart", "control panel": "sliders",
    "sound recorder": "mic", "voice recorder": "mic", "media player": "play", "windows media player": "play", "file explorer": "folder2", "windows explorer": "folder2", "windows sandbox client": "monitor",
    "microsoft edge": "globe", "edge": "globe", "this pc": "monitor", "recycle bin": "bin", "word": "doc", "excel": "chart",
    "powerpoint": "play", "onenote": "note", "microsoft teams": "user", "teams": "user", "visual studio code": "code", "vs code": "code",
    "remote desktop connection": "monitor", "character map": "text", "disk cleanup": "bin", "registry editor": "apps", "services": "gear",
    "event viewer": "doc", "system information": "monitor", "resource monitor": "chart", "performance monitor": "chart", "task scheduler": "clock",
    "computer management": "gear", "windows defender firewall with advanced security": "user", "speech recognition": "mic",
}


def _norm(s):
    return re.sub(r"[^a-z0-9+]", "", (s or "").lower().replace("+", "plus").replace(".", "dot").replace("&", "and"))


def _load_index():
    global _index
    if _index is not None:
        return _index
    _index = {}
    if not BASE:
        return _index
    for f in os.listdir(BASE):
        if f.endswith(".svg"):
            _index[f[:-4]] = f[:-4]
    if GLYPHS:
        for f in os.listdir(GLYPHS):
            if f.endswith(".png"):
                _index[_norm(f[:-4])] = "png:" + f[:-4]
    meta = os.path.join(BASE, "_titles.json")
    if os.path.exists(meta):
        for title, slug in json.load(open(meta, encoding="utf-8")).items():
            _index.setdefault(_norm(title), slug)
    return _index


def find(name, exe=""):
    idx = _load_index()
    if not idx:
        return None
    cands = []
    n = (name or "").strip().lower()
    n = re.sub(r"\s*(\(.*?\)|x64|x86|64-bit|32-bit|\d{4}|\d+(\.\d+)+)\s*", " ", n).strip()
    if n in WINDOWS_APPS:
        return "gl:" + WINDOWS_APPS[n]
    if n in ALIASES:
        cands.append(ALIASES[n])
    cands += [_norm(n), _norm(n.split(" ")[0]) if " " in n else None]
    if exe:
        cands.append(_norm(os.path.splitext(os.path.basename(exe))[0]))
    for c in cands:
        if c and c in idx:
            return idx[c]
    return None


# ------------------------------------------------------------------ tiny SVG path rasteriser
_TOK = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def _arc(x1, y1, rx, ry, phi, fa, fs, x2, y2, n=16):
    """Points along an SVG elliptical arc (endpoint parameterisation)."""
    if rx == 0 or ry == 0:
        return [(x2, y2)]
    phi = math.radians(phi)
    c, s = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = c * dx + s * dy, -s * dx + c * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0, num / den)) if den else 0
    if fa == fs:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx, cy = c * cxp - s * cyp + (x1 + x2) / 2, s * cxp + c * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    elif fs and dt < 0:
        dt += 2 * math.pi
    pts = []
    steps = max(4, int(abs(dt) / (math.pi / n)))
    for i in range(1, steps + 1):
        t = t1 + dt * i / steps
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((c * x - s * y + cx, s * x + c * y + cy))
    return pts


_NUM = re.compile(r"[\s,]*([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)")
_CMD = re.compile(r"[\s,]*([MmLlHhVvCcSsQqTtAaZz])")
_FLAG = re.compile(r"[\s,]*([01])")


def _subpaths(d):
    """Scan the path string directly: arc flags may be written without separators ("a1 1 0 01.5.5")."""
    pos, cmd = 0, None
    x = y = sx = sy = 0.0
    lcx = lcy = None   # last control point (for S/T)
    cur, out = [], []

    def num():
        nonlocal pos
        m = _NUM.match(d, pos)
        pos = m.end()
        return float(m.group(1))

    def flag():
        nonlocal pos
        m = _FLAG.match(d, pos)
        pos = m.end()
        return int(m.group(1))

    def cubic(p0, p1, p2, p3, n=12):
        return [((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0],
                 (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]) for t in (k / n for k in range(1, n + 1))]

    def quad(p0, p1, p2, n=10):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
                for t in (k / n for k in range(1, n + 1))]

    while True:
        mc = _CMD.match(d, pos)
        if mc:
            cmd = mc.group(1); pos = mc.end()
            if cmd in "Zz":
                if cur:
                    out.append(cur)
                cur = []; x, y = sx, sy; lcx = lcy = None
                continue
        elif not _NUM.match(d, pos) or cmd is None:
            break
        rel = cmd.islower()
        C = cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if C == "M":
            if cur:
                out.append(cur)
            x, y = ox + num(), oy + num(); sx, sy = x, y; cur = [(x, y)]
            cmd = "l" if rel else "L"; lcx = lcy = None
        elif C == "L":
            x, y = ox + num(), oy + num(); cur.append((x, y)); lcx = lcy = None
        elif C == "H":
            x = ox + num(); cur.append((x, y)); lcx = lcy = None
        elif C == "V":
            y = (y if rel else 0.0) + num(); cur.append((x, y)); lcx = lcy = None
        elif C == "C":
            x1, y1, x2, y2, xe, ye = ox + num(), oy + num(), ox + num(), oy + num(), ox + num(), oy + num()
            cur += cubic((x, y), (x1, y1), (x2, y2), (xe, ye)); lcx, lcy = x2, y2; x, y = xe, ye
        elif C == "S":
            x1, y1 = (2 * x - lcx, 2 * y - lcy) if lcx is not None else (x, y)
            x2, y2, xe, ye = ox + num(), oy + num(), ox + num(), oy + num()
            cur += cubic((x, y), (x1, y1), (x2, y2), (xe, ye)); lcx, lcy = x2, y2; x, y = xe, ye
        elif C == "Q":
            x1, y1, xe, ye = ox + num(), oy + num(), ox + num(), oy + num()
            cur += quad((x, y), (x1, y1), (xe, ye)); lcx, lcy = x1, y1; x, y = xe, ye
        elif C == "T":
            x1, y1 = (2 * x - lcx, 2 * y - lcy) if lcx is not None else (x, y)
            xe, ye = ox + num(), oy + num()
            cur += quad((x, y), (x1, y1), (xe, ye)); lcx, lcy = x1, y1; x, y = xe, ye
        elif C == "A":
            rx, ry, ph = num(), num(), num()
            fa, fs = flag(), flag()
            xe, ye = ox + num(), oy + num()
            cur += _arc(x, y, rx, ry, ph, fa, fs, xe, ye); x, y = xe, ye; lcx = lcy = None
    if cur:
        out.append(cur)
    return out


def mask(slug, size=512, pad=0.0):
    if slug.startswith("gl:"):
        import glass_icons as gi
        name = slug[3:]
        if name == "folder2":
            m = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(m)
            d.rounded_rectangle((272, 340, 500, 420), 30, fill=255); d.rounded_rectangle((272, 385, 752, 690), 40, fill=255)
        else:
            m = gi.glyph_mask(name, 512, 512, int(1024 * (1 - 2 * pad)))
        return m.resize((size, size), Image.LANCZOS)
    if slug.startswith("png:"):
        m = Image.open(os.path.join(GLYPHS, slug[4:] + ".png")).convert("L")
        bb = m.getbbox() or (0, 0, m.width, m.height)
        g = m.crop(bb)
        box = int(size * (1 - 2 * pad))
        k = box / max(g.size)
        g = g.resize((max(1, int(g.width * k)), max(1, int(g.height * k))), Image.LANCZOS)
        out = Image.new("L", (size, size))
        out.paste(g, ((size - g.width) // 2, (size - g.height) // 2))
        return out
    path = os.path.join(BASE, slug + ".svg")
    svg = open(path, encoding="utf-8").read()
    d = re.search(r'<path[^>]*\sd="([^"]+)"', svg).group(1)
    k = size * (1 - 2 * pad) / 24.0
    off = size * pad
    m = Image.new("1", (size, size), 0)
    for sp in _subpaths(d):
        if len(sp) < 3:
            continue
        one = Image.new("1", (size, size), 0)
        ImageDraw.Draw(one).polygon([(off + px * k, off + py * k) for px, py in sp], fill=1)
        m = ImageChops.logical_xor(m, one)      # even-odd: overlapping sub-paths cut holes
    return m.convert("L")
