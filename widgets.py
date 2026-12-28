"""Glassy desktop widgets: small glass windows (clock, calendar, weather, music, system...) that sit on the desktop.

Runs as its own process (Glassify.exe --widgets). The list of widgets lives in %LOCALAPPDATA%\\Glassify\\widgets.json:
[{"id", "kind", "skin", "x", "y", "w", "h"}]. The Glassy window adds widgets to that file; this process watches it,
opens and closes widget windows to match, keeps them on the desktop (behind other windows) and remembers where they
were dragged to. The page that draws a widget is ui/widgets.html.
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import shutil
import sys
import threading
import time
import urllib.parse
import urllib.request

import webview

FROZEN = getattr(sys, "frozen", False)
ROOT = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.abspath(__file__))
RES = getattr(sys, "_MEIPASS", ROOT)
DATA = os.path.join(os.environ["LOCALAPPDATA"], "Glassify")
LIST = os.path.join(DATA, "widgets.json")
NOTES = os.path.join(DATA, "widget-notes.json")
SETTINGS = os.path.join(DATA, "settings.json")
MUTEX = "GlassifyWidgetsMutex"
os.makedirs(DATA, exist_ok=True)

u32 = ctypes.windll.user32
k32 = ctypes.windll.kernel32

# size of each kind of widget (logical pixels), as drawn by widgets.css
SIZES = {"s": (170, 170), "m": (360, 170), "l": (360, 360)}
KIND_SIZE = {"clock": "m", "analog": "s", "flip": "m", "date": "s", "calendar": "l", "weather": "m", "music": "m",
             "system": "m", "battery": "s", "notes": "m", "countdown": "m", "world": "m", "quote": "m",
             "orbit": "s", "binary": "m", "cpugraph": "m", "terminal": "m", "reactor": "s", "rates": "m", "news": "l",
             "radar": "s", "speedo": "m", "pulse": "m", "hexstats": "m", "spectrum": "m", "globe": "s",
             "hafez": "l", "football": "l", "prayer": "m", "moon": "s", "timer": "m", "uptime": "s", "year": "s"}
SKINS = ("glass", "smoke", "neon", "aurora", "sunset", "ocean", "paper", "mono", "hud", "holo", "matrix", "cyber", "carbon", "chrome", "circuit", "plasma", "stealth")


def log(msg):
    try:
        with open(os.path.join(DATA, "widgets.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + str(msg) + "\n")
    except OSError:
        pass


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def load_list():
    out = []
    for w in read_json(LIST, []):
        if isinstance(w, dict) and w.get("kind") in KIND_SIZE and w.get("id"):
            out.append(w)
    return out


# ------------------------------------------------------------------ list changes (also used by the Glassy window)
SHAPES = ["round", "square", "circle", "squircle", "leaf", "hexagon", "diamond", "triangle"]


def add_widget(kind, skin="glass", shape="round"):
    """Put a new widget on the desktop; returns its id. New widgets line up along the right side of the screen."""
    ws = load_list()
    sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
    w, h = SIZES[KIND_SIZE.get(kind, "m")]
    y = 40 + sum(SIZES[KIND_SIZE[x["kind"]]][1] + 16 for x in ws if x.get("x", 0) > sw - 420) if ws else 40
    if y + h > sh - 80:
        y = 40 + (len(ws) * 30) % 300
    wid = "%s-%d" % (kind, int(time.time() * 1000) % 10 ** 9)
    ws.append({"id": wid, "kind": kind, "skin": skin if skin in SKINS else "glass", "shape": shape if shape in SHAPES else "round", "x": sw - w - 40, "y": y})
    write_json(LIST, ws)
    return wid


def remove_widget(wid):
    write_json(LIST, [w for w in load_list() if w["id"] != wid])


def is_running():
    h = k32.OpenMutexW(0x00100000, False, MUTEX)
    if h:
        k32.CloseHandle(h)
        return True
    return False


# ------------------------------------------------------------------ data for the widgets
class FILETIME(ctypes.Structure):
    _fields_ = [("lo", wt.DWORD), ("hi", wt.DWORD)]


class MEMSTAT(ctypes.Structure):
    _fields_ = [("dwLength", wt.DWORD), ("dwMemoryLoad", wt.DWORD), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


class POWER(ctypes.Structure):
    _fields_ = [("ACLineStatus", ctypes.c_ubyte), ("BatteryFlag", ctypes.c_ubyte), ("BatteryLifePercent", ctypes.c_ubyte),
                ("SystemStatusFlag", ctypes.c_ubyte), ("BatteryLifeTime", wt.DWORD), ("BatteryFullLifeTime", wt.DWORD)]


_cpu_last = [None]


def cpu_percent():
    idle, kern, user = FILETIME(), FILETIME(), FILETIME()
    k32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(user))
    v = lambda f: (f.hi << 32) | f.lo
    now = (v(idle), v(kern) + v(user))
    last, _cpu_last[0] = _cpu_last[0], now
    if not last or now[1] == last[1]:
        return 0
    return max(0, min(100, round(100 * (1 - (now[0] - last[0]) / (now[1] - last[1])))))


def stats():
    m = MEMSTAT(); m.dwLength = ctypes.sizeof(MEMSTAT)
    k32.GlobalMemoryStatusEx(ctypes.byref(m))
    try:
        du = shutil.disk_usage(os.environ.get("SystemDrive", "C:") + "\\")
        disk = round(100 * du.used / du.total)
    except OSError:
        disk = 0
    p = POWER(); k32.GetSystemPowerStatus(ctypes.byref(p))
    has_battery = p.BatteryFlag != 128 and p.BatteryLifePercent != 255
    return {"cpu": cpu_percent(), "ram": m.dwMemoryLoad, "disk": disk,
            "battery": p.BatteryLifePercent if has_battery else None, "charging": p.ACLineStatus == 1}


_weather = {"at": 0, "data": None}


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Glassy-widgets"})
    with urllib.request.urlopen(req, timeout=12) as r:
        return json.loads(r.read().decode("utf-8"))


def weather():
    """Today and the next days from Open-Meteo (free, no account). The city comes from Glassy's settings (Tehran)."""
    if _weather["data"] and time.time() - _weather["at"] < 20 * 60:
        return _weather["data"]
    s = read_json(SETTINGS, {})
    city = (s.get("widgetCity") or "Tehran").strip()
    lang = "fa" if s.get("lang", "fa") == "fa" else "en"
    try:
        g = fetch_json("https://geocoding-api.open-meteo.com/v1/search?count=1&language=%s&name=%s" % (lang, urllib.parse.quote(city)))
        place = (g.get("results") or [None])[0]
        if not place:
            return {"error": "city"}
        f = fetch_json("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&current=temperature_2m,weather_code"
                       "&daily=weather_code,temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=5"
                       % (place["latitude"], place["longitude"]))
        d = f["daily"]
        data = {"city": place.get("name", city), "t": f["current"]["temperature_2m"], "code": f["current"]["weather_code"],
                "hi": round(d["temperature_2m_max"][0]), "lo": round(d["temperature_2m_min"][0]),
                "days": [[d["weather_code"][i], round(d["temperature_2m_max"][i]), round(d["temperature_2m_min"][i])] for i in range(1, 5)]}
        _weather.update(at=time.time(), data=data)
        return data
    except Exception as e:
        log("weather: %s" % e)
        return _weather["data"]


_rates = {"at": 0, "data": None}
RATE_SYMBOLS = (("usd", "دلار", "Dollar"), ("eur", "یورو", "Euro"), ("gbp", "پوند", "Pound"), ("coin-emami", "سکه امامی", "Emami coin"))


def rates():
    """Iran's free-market prices (Toman) and the day's change, from priceto.day (free, no key, taken from tgju.org)."""
    if _rates["data"] and time.time() - _rates["at"] < 10 * 60:
        return _rates["data"]
    out = []
    for sym, fa, en in RATE_SYMBOLS:
        try:
            r = fetch_json("https://api.priceto.day/v1/change/irr/%s?period=1d" % sym)
            ch = (r.get("changes") or [{}])[0]
            out.append({"sym": sym, "fa": fa, "en": en, "price": round(r["price"] / 10),
                        "change": ch.get("change"), "time": r.get("time")})
        except Exception as e:
            try:                                  # no day's change for it today: the price alone
                r = fetch_json("https://api.priceto.day/v1/latest/irr/%s" % sym)
                out.append({"sym": sym, "fa": fa, "en": en, "price": round(r["price"] / 10), "change": None, "time": r.get("time")})
            except Exception as e2:
                log("rates %s: %s / %s" % (sym, e, e2))
    if out:
        _rates.update(at=time.time(), data=out)
    return out or _rates["data"] or []


# news sources the user can pick from (Persian first); BBC Persian may need a VPN inside Iran
NEWS_FEEDS = {
    "zoomit": ("زومیت (تکنولوژی)", "https://www.zoomit.ir/feed/"),
    "digiato": ("دیجیاتو (تکنولوژی)", "https://digiato.com/feed"),
    "isna": ("ایسنا", "https://www.isna.ir/rss"),
    "khabaronline": ("خبرآنلاین", "https://www.khabaronline.ir/rss"),
    "bbcpersian": ("بی‌بی‌سی فارسی", "https://feeds.bbci.co.uk/persian/rss.xml"),
    "verge": ("The Verge (tech)", "https://www.theverge.com/rss/index.xml"),
}
_news = {"at": 0, "key": "", "data": None}


_hafez = {"at": 0, "data": None}


def hafez(new=False):
    """A Hafez ghazal at random (a fal), from Ganjoor, the Persian poetry library: verses and a link to the poem's page
    with its explanation. A fal stays for the day unless you ask for a new one."""
    if _hafez["data"] and not new and time.strftime("%Y%m%d") == _hafez.get("day"):
        return _hafez["data"]
    try:
        r = fetch_json("https://api.ganjoor.net/api/ganjoor/hafez/faal")
        verses = [v.get("text", "") for v in (r.get("verses") or []) if v.get("text")]
        if not verses and r.get("plainText"):
            verses = [x for x in r["plainText"].splitlines() if x.strip()]
        url = r.get("fullUrl") or r.get("urlSlug") or ""
        if url and not url.startswith("http"):
            url = "https://ganjoor.net" + url
        data = {"title": r.get("title") or r.get("fullTitle") or "", "verses": verses[:40], "url": url or "https://ganjoor.net/hafez/ghazal"}
        _hafez.update(at=time.time(), data=data, day=time.strftime("%Y%m%d"))
        log("hafez %s (%d)" % (data["title"], len(verses)))
        return data
    except Exception as e:
        log("hafez: %s" % e)
        return _hafez["data"]


# football: ESPN's public scoreboards (no key), today and tomorrow, for the big leagues and Iran's league
LEAGUES = [("irn.1", "لیگ برتر ایران", "Iran Pro League"), ("uefa.champions", "لیگ قهرمانان", "Champions League"),
           ("eng.1", "لیگ برتر انگلیس", "Premier League"), ("esp.1", "لالیگا", "LaLiga"), ("ita.1", "سری آ", "Serie A"),
           ("ger.1", "بوندسلیگا", "Bundesliga"), ("fra.1", "لوشامپیونه", "Ligue 1"), ("afc.champions", "لیگ نخبگان آسیا", "AFC Champions League")]
_foot = {"at": 0, "data": None}


def football():
    live = any(m["state"] == "in" for m in (_foot["data"] or []))
    if _foot["data"] is not None and time.time() - _foot["at"] < (90 if live else 15 * 60):
        return _foot["data"]
    day = time.strftime("%Y%m%d"); tom = time.strftime("%Y%m%d", time.localtime(time.time() + 86400))
    out, ok = [], False
    for code, fa, en in LEAGUES:
        evs = []
        for d in (day, tom):                      # one day per call (a range was refused)
            try:
                evs += fetch_json("https://site.api.espn.com/apis/site/v2/sports/soccer/%s/scoreboard?dates=%s" % (code, d)).get("events") or []
                ok = True
            except Exception as e:
                log("football %s %s: %s" % (code, d, e))
        for ev in evs:
            try:
                c = ev["competitions"][0]; st = ev.get("status", {}).get("type", {})
                teams = {t.get("homeAway"): t for t in c.get("competitors", [])}
                h, a = teams.get("home", {}), teams.get("away", {})
                out.append({"league": fa, "leagueEn": en, "date": ev.get("date", ""), "state": st.get("state", "pre"),
                            "clock": ev.get("status", {}).get("displayClock", ""), "detail": st.get("shortDetail", ""),
                            "home": h.get("team", {}).get("shortDisplayName", ""), "away": a.get("team", {}).get("shortDisplayName", ""),
                            "hs": h.get("score", ""), "as": a.get("score", ""),
                            "hl": h.get("team", {}).get("logo", ""), "al": a.get("team", {}).get("logo", "")})
            except Exception:
                pass
    order = {"in": 0, "pre": 1, "post": 2}
    out.sort(key=lambda m: (order.get(m["state"], 3), m["date"]))
    if ok:
        _foot.update(at=time.time(), data=out[:30])
        log("football %d matches" % len(out))
    return _foot["data"] or []


_prayer = {"at": 0, "key": None, "data": None}


def prayer():
    """Today's prayer times (azan) for the weather city, from AlAdhan (free), Tehran's Geophysics method."""
    city = (read_json(SETTINGS, {}).get("widgetCity") or "Tehran").strip()
    if _prayer["data"] and _prayer["key"] == (city, time.strftime("%Y%m%d")):
        return _prayer["data"]
    try:
        r = fetch_json("https://api.aladhan.com/v1/timingsByAddress?method=7&address=" + urllib.parse.quote(city))
        t = r["data"]["timings"]
        data = {"city": city, "times": {k: t[k][:5] for k in ("Fajr", "Sunrise", "Dhuhr", "Sunset", "Maghrib", "Isha") if k in t}}
        _prayer.update(at=time.time(), key=(city, time.strftime("%Y%m%d")), data=data)
        return data
    except Exception as e:
        log("prayer: %s" % e)
        return _prayer["data"]


def uptime_s():
    k32.GetTickCount64.restype = ctypes.c_ulonglong
    return int(k32.GetTickCount64() // 1000)


def news():
    """The latest headlines of the chosen source (RSS or Atom)."""
    import xml.etree.ElementTree as ET
    key = read_json(SETTINGS, {}).get("widgetNews") or "zoomit"
    if key not in NEWS_FEEDS:
        key = "zoomit"
    if _news["data"] and _news["key"] == key and time.time() - _news["at"] < 15 * 60:
        return _news["data"]
    name, url = NEWS_FEEDS[key]
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Glassy-widgets"})
        with urllib.request.urlopen(req, timeout=12) as r:
            root = ET.fromstring(r.read())
        items = []
        for it in root.iter():
            tag = it.tag.split("}")[-1]
            if tag not in ("item", "entry"):
                continue
            t = l = ""
            for c in it:
                ct = c.tag.split("}")[-1]
                if ct == "title":
                    t = (c.text or "").strip()
                elif ct == "link":
                    l = (c.text or c.get("href") or "").strip()
            if t:
                items.append({"title": t[:160], "link": l if l.startswith(("http://", "https://")) else ""})
            if len(items) >= 8:
                break
        data = {"source": name, "items": items}
        _news.update(at=time.time(), key=key, data=data)
        return data
    except Exception as e:
        log("news %s: %s" % (key, e))
        return _news["data"] if _news["key"] == key else {"source": name, "items": [], "error": True}


# ------------------------------------------------------------------ the page's API
class Api:
    def __init__(self, wid):
        self._id = wid

    def config(self):
        """Which widget this window shows: kind, look, size and language."""
        w = next((x for x in load_list() if x["id"] == self._id), None) or {"kind": "clock"}
        return {"w": w["kind"], "s": w.get("skin", "glass"), "id": self._id, "z": w.get("scale", 1), "sh": w.get("shape", "round"),
                "lang": read_json(SETTINGS, {}).get("lang", "fa"), "g": int(read_json(SETTINGS, {}).get("widgetGlass", 100))}

    def loaded(self, kind):
        log("drawn %s %s" % (self._id, kind))
        return True

    def stats(self):
        return stats()

    def weather(self):
        return weather()

    def media(self):
        try:
            import media
            media.start(log)
            return media.now()
        except Exception as e:
            log("media: %s" % e)
            return None

    def media_cmd(self, cmd):
        try:
            import media
            media.start(log)
            return media.command(cmd)
        except Exception as e:
            log("media cmd: %s" % e)
            return False

    def rates(self):
        return rates()

    def news(self):
        return news()

    def hafez(self, new=False):
        return hafez(bool(new))

    def football(self):
        return football()

    def prayer(self):
        return prayer()

    def uptime(self):
        return uptime_s()

    def open_link(self, url):
        if isinstance(url, str) and url.startswith(("http://", "https://")):
            os.startfile(url)
        return True

    def set_scale(self, wid, scale):
        ws = load_list()
        for w in ws:
            if w["id"] == (wid or self._id):
                w["scale"] = max(0.6, min(2.2, round(float(scale), 2)))
        write_json(LIST, ws)
        return True

    def note(self, wid):
        return read_json(NOTES, {}).get(wid or self._id, None)

    def save_note(self, wid, text):
        n = read_json(NOTES, {}); n[wid or self._id] = str(text)[:20000]
        write_json(NOTES, n)
        return True

    def set_shape(self, wid, shape):
        ws = load_list()
        for w in ws:
            if w["id"] == (wid or self._id) and shape in SHAPES:
                w["shape"] = shape
        write_json(LIST, ws)
        return True

    def set_skin(self, wid, skin):
        ws = load_list()
        for w in ws:
            if w["id"] == (wid or self._id) and skin in SKINS:
                w["skin"] = skin
        write_json(LIST, ws)
        return True

    def remove(self, wid):
        remove_widget(wid or self._id)
        return True

    def backdrop(self):
        """The piece of the desktop picture behind this widget, blurred: real frosted glass on the desktop
        (a see-through window can't blur what is behind it by itself)."""
        h = HWNDS.get(self._id)
        if not h:
            return ""
        r = wt.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
        return wall_piece(r.left, r.top, r.right - r.left, r.bottom - r.top)


HWNDS = {}
_WALL = {"key": None, "im": None, "live": 0, "at": 0}


def wall_path():
    buf = ctypes.create_unicode_buffer(520)
    u32.SystemParametersInfoW(0x0073, 520, buf, 0)                     # SPI_GETDESKWALLPAPER
    p = buf.value
    if not p or not os.path.exists(p):
        p = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Themes", "TranscodedWallpaper")
    return p


def live_wall():
    """Glassy's own moving background (a window behind the desktop icons), if one is playing: its window."""
    found = []
    title = "Glassify Wallpaper"

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def each(h, _):
        b = ctypes.create_unicode_buffer(64)
        u32.GetWindowTextW(h, b, 64)
        if b.value == title:
            found.append(h); return False
        return True
    top = u32.FindWindowW(None, title)
    if top:
        return top
    for cls in ("WorkerW", "Progman"):
        h = 0
        while True:
            h = u32.FindWindowExW(None, h, cls, None)
            if not h:
                break
            u32.EnumChildWindows(h, each, 0)
            if found:
                return found[0]
    return 0


def grab(hwnd, sw, sh):
    """A picture of a window's current frame (works for the moving background's web page), or None."""
    from PIL import Image
    gdi = ctypes.windll.gdi32
    sdc = u32.GetDC(0); mdc = gdi.CreateCompatibleDC(sdc); bmp = gdi.CreateCompatibleBitmap(sdc, sw, sh)
    old = gdi.SelectObject(mdc, bmp)
    try:
        if not u32.PrintWindow(hwnd, mdc, 2):                          # PW_RENDERFULLCONTENT
            return None

        class BIH(ctypes.Structure):
            _fields_ = [("biSize", ctypes.c_uint32), ("biWidth", ctypes.c_int32), ("biHeight", ctypes.c_int32), ("biPlanes", ctypes.c_uint16),
                        ("biBitCount", ctypes.c_uint16), ("biCompression", ctypes.c_uint32), ("biSizeImage", ctypes.c_uint32),
                        ("x", ctypes.c_int32), ("y", ctypes.c_int32), ("u", ctypes.c_uint32), ("i", ctypes.c_uint32)]
        bi = BIH(ctypes.sizeof(BIH), sw, -sh, 1, 32, 0, 0, 0, 0, 0, 0)
        buf = ctypes.create_string_buffer(sw * sh * 4)
        gdi.SelectObject(mdc, old)
        if not gdi.GetDIBits(mdc, bmp, 0, sh, buf, ctypes.byref(bi), 0):
            return None
        im = Image.frombuffer("RGBA", (sw, sh), buf, "raw", "BGRA", 0, 1).convert("RGB")
        lo, hi = zip(*im.resize((32, 18)).getextrema())
        return im if max(hi) > 12 else None                            # all black: not drawn (yet)
    except Exception as e:
        log("grab: %s" % e)
        return None
    finally:
        gdi.SelectObject(mdc, old); gdi.DeleteObject(bmp); gdi.DeleteDC(mdc); u32.ReleaseDC(0, sdc)


def desktop_picture(sw, sh):
    """What is on the desktop behind the widgets, at half size: the moving background's current frame when one
    plays (refreshed every 15 s), otherwise the Windows wallpaper as Windows fills the screen with it."""
    from PIL import Image
    lw = live_wall()
    if lw:
        if _WALL.get("live") == lw and time.time() - _WALL.get("at", 0) < 15 and _WALL["im"] is not None:
            return _WALL["im"]
        im = grab(lw, sw, sh)
        if im is not None:
            im = im.resize((max(1, sw // 2), max(1, sh // 2)))
            _WALL.update(key=None, im=im, live=lw, at=time.time())
            return im
    p = wall_path()
    key = (p, os.path.getmtime(p), sw, sh)
    if key != _WALL["key"]:
        im = Image.open(p).convert("RGB")
        k = max(sw / im.width, sh / im.height)                          # "Fill": cover the screen, centred
        im = im.resize((max(1, round(im.width * k / 2)), max(1, round(im.height * k / 2))))
        ox, oy = (im.width - sw / 2) / 2, (im.height - sh / 2) / 2
        im = im.crop((round(ox), round(oy), round(ox + sw / 2), round(oy + sh / 2)))
        _WALL.update(key=key, im=im, live=0)
    return _WALL["im"]


def wall_piece(x, y, w, h, pad=40):
    """The desktop picture under the rectangle x, y, w, h (with `pad` pixels more on every side, so the page's
    blur has something to blur at the edges). The page blurs it as much as the Glass slider says."""
    try:
        import base64, io
        sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
        im = desktop_picture(sw, sh)
        l, t = max(0, x - pad), max(0, y - pad)                          # not past the screen's edges
        r, b = min(sw, x + w + pad), min(sh, y + h + pad)
        piece = im.crop((round(l / 2), round(t / 2), round(r / 2), round(b / 2)))
        buf = io.BytesIO(); piece.save(buf, "JPEG", quality=82)
        return {"u": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(),
                "l": x - l, "t": y - t, "r": r - x - w, "b": b - y - h}
    except Exception as e:
        log("backdrop: %s" % e)
        return ""


def see_through(win, h):
    """Like the dock: the window itself is invisible, only the page's rounded widget shows (no grey box)."""
    try:
        class MARGINS(ctypes.Structure):
            _fields_ = [("l", ctypes.c_int), ("r", ctypes.c_int), ("t", ctypes.c_int), ("b", ctypes.c_int)]
        dwm = ctypes.windll.dwmapi
        dwm.DwmExtendFrameIntoClientArea(h, ctypes.byref(MARGINS(-1, -1, -1, -1)))

        class ACCENT(ctypes.Structure):
            _fields_ = [("state", ctypes.c_int), ("flags", ctypes.c_int), ("color", ctypes.c_uint), ("anim", ctypes.c_int)]

        class WCAD(ctypes.Structure):
            _fields_ = [("attr", ctypes.c_int), ("data", ctypes.c_void_p), ("size", ctypes.c_size_t)]
        acc = ACCENT(2, 2, 0, 0)
        data = WCAD(19, ctypes.cast(ctypes.pointer(acc), ctypes.c_void_p), ctypes.sizeof(acc))
        u32.SetWindowCompositionAttribute(h, ctypes.byref(data))
        corner = ctypes.c_int(1)                                       # no Windows corners: the page rounds them
        dwm.DwmSetWindowAttribute(h, 33, ctypes.byref(corner), 4)
        from System import Action
        from System.Drawing import Color
        form = win.native
        form.Invoke(Action(lambda: setattr(form, "BackColor", Color.Black)))
        log("see-through %s" % h)
    except Exception as e:
        log("see-through: %s" % e)


# ------------------------------------------------------------------ the windows
GWL_EXSTYLE, WS_EX_TOOLWINDOW, WS_EX_APPWINDOW, WS_EX_NOACTIVATE = -20, 0x80, 0x40000, 0x08000000
HWND_BOTTOM = ctypes.c_void_p(1)
SWP_NOSIZE, SWP_NOMOVE, SWP_NOACTIVATE = 0x1, 0x2, 0x10


def hwnd_of(win):
    try:
        return win.native.Handle.ToInt32()
    except Exception:
        return 0


def to_desktop(h):
    """No taskbar button, and behind every other window: on the desktop, above the wallpaper."""
    ex = u32.GetWindowLongW(h, GWL_EXSTYLE)
    want = (ex | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW
    if want != ex:
        u32.SetWindowLongW(h, GWL_EXSTYLE, want)
    u32.SetWindowPos(h, HWND_BOTTOM, 0, 0, 0, 0, SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE)


def fix_size(h, kind, scale=1.0):
    """Windows takes a frame's worth off a frameless window: give it exactly the widget's size (at the screen's scale)."""
    try:
        k = u32.GetDpiForWindow(h) / 96.0
    except Exception:
        k = 1.0
    w, hh = SIZES[KIND_SIZE[kind]]
    k *= scale
    r = wt.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
    W, H = round(w * k), round(hh * k)
    if (r.right - r.left, r.bottom - r.top) != (W, H):
        u32.SetWindowPos(h, None, 0, 0, W, H, SWP_NOMOVE | SWP_NOACTIVATE | 0x4)      # SWP_NOZORDER


def page_url(w):
    """The plain page, served like the dock's; it asks config() which widget it is."""
    return os.path.join(RES, "ui", "widgets.html")


def make_window(w):
    sw, sh = SIZES[KIND_SIZE[w["kind"]]]
    sc = float(w.get("scale", 1) or 1)
    sw, sh = round(sw * sc), round(sh * sc)
    x = min(max(0, int(w.get("x", 40))), u32.GetSystemMetrics(0) - 60)
    y = min(max(0, int(w.get("y", 40))), u32.GetSystemMetrics(1) - 60)
    return webview.create_window("Glassy widget", page_url(w), js_api=Api(w["id"]), width=sw, height=sh, x=x, y=y,
                                 frameless=True, transparent=True, easy_drag=True, resizable=False, focus=False,
                                 background_color="#000000", on_top=False)


def main():
    global _mutex
    _mutex = k32.CreateMutexW(None, False, MUTEX)
    if k32.GetLastError() == 183:                     # one widgets process is enough
        return
    ws = load_list()
    if not ws:
        return
    wins = {w["id"]: (make_window(w), dict(w)) for w in ws}

    def keeper():
        last_mtime, last_rect, sized = 0, {}, {}
        glass = [None, None]                          # settings.json time, widget glass value
        while True:
            time.sleep(1)
            try:
                mt = os.path.getmtime(LIST) if os.path.exists(LIST) else 0
                if mt != last_mtime:                  # the list changed: open new widgets, close removed ones, new looks
                    last_mtime = mt
                    want = {w["id"]: w for w in load_list()}
                    for wid in list(wins):
                        if wid not in want:
                            wins.pop(wid)[0].destroy(); HWNDS.pop(wid, None); sized.pop(wid, None)
                    for wid, w in want.items():
                        if wid not in wins:
                            wins[wid] = (make_window(w), dict(w))
                        elif (w.get("skin"), w.get("shape")) != (wins[wid][1].get("skin"), wins[wid][1].get("shape")):
                            wins[wid][0].evaluate_js("location.reload()")
                            wins[wid][1].update(skin=w.get("skin"), shape=w.get("shape"))
                        if wid in wins:
                            wins[wid][1]["scale"] = float(w.get("scale", 1) or 1)
                    if not wins:
                        os._exit(0)
                st = os.path.getmtime(SETTINGS) if os.path.exists(SETTINGS) else 0
                if st != glass[0]:                    # the glass slider in Glassy moved: every widget follows
                    glass[0] = st
                    g = int(read_json(SETTINGS, {}).get("widgetGlass", 100))
                    if glass[1] is not None and g != glass[1]:
                        for win, _w in wins.values():
                            win.evaluate_js("window.setGlass && setGlass(%d)" % g)
                    glass[1] = g
                fg = u32.GetForegroundWindow()
                moved, moved_ids = False, set()
                for wid, (win, w) in wins.items():
                    h = hwnd_of(win)
                    if not h:
                        continue
                    sc = float(w.get("scale", 1) or 1)
                    if wid not in sized:              # new: invisible window, only the widget shows
                        HWNDS[wid] = h; see_through(win, h)
                    if sized.get(wid) != sc:          # new, or made bigger / smaller
                        if wid in sized:
                            moved_ids.add(wid)
                        fix_size(h, w["kind"], sc); sized[wid] = sc
                    if h != fg:                       # the one being dragged stays up until it is let go
                        to_desktop(h)
                    r = wt.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
                    if (r.left, r.top) != last_rect.get(wid) and r.right > r.left:
                        if wid in last_rect:
                            moved = True; moved_ids.add(wid)
                        last_rect[wid] = (r.left, r.top)
                for wid in moved_ids:                 # new place or size: the glass shows what is behind it now
                    if wid in wins:
                        wins[wid][0].evaluate_js("window.bdRefresh && bdRefresh()")
                if moved:                             # remember where widgets were dragged to
                    cur = load_list()
                    for w in cur:
                        if w["id"] in last_rect:
                            w["x"], w["y"] = last_rect[w["id"]]
                    write_json(LIST, cur)
                    last_mtime = os.path.getmtime(LIST)
            except Exception as e:
                log("keeper: %s" % e)

    # less memory: all widget pages share one page process, and no background downloads by the web engine
    os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = ("--renderer-process-limit=1 --disable-background-networking "
                                                           "--disable-component-update --disable-features=msSmartScreenProtection,msEdgeShoppingAssistant,msWebOOUI,msPdfOOUI")
    webview.start(lambda: threading.Thread(target=keeper, daemon=True).start(), gui="edgechromium",
                  storage_path=os.path.join(DATA, "webview-widgets"))


_mutex = None

if __name__ == "__main__":
    main()
