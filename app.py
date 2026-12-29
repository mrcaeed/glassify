"""Glassify: make Windows look like glass.  (UI: ui/index.html, engine: engine/, system changes: scripts/)"""
import base64
import hashlib
import ctypes
import io
import json
import locale
import os
import subprocess
import sys
import threading
import winreg

import mimetypes

# A windowed build has no console: stdout/stderr are None and the built-in web server dies on its
# first log line. Give it somewhere to write.
if sys.stdout is None or sys.stderr is None:
    _log_dir = os.path.join(os.environ["LOCALAPPDATA"], "Glassify")
    os.makedirs(_log_dir, exist_ok=True)
    _console = open(os.path.join(_log_dir, "app-console.log"), "w", encoding="utf-8", buffering=1)
    sys.stdout = sys.stdout or _console
    sys.stderr = sys.stderr or _console

import webview

from updater import Updater

# Python reads file types from the Windows registry; on some PCs .css/.js are mapped to text/plain,
# which WebView2 refuses to use. Pin the right types.
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("image/png", ".png")
mimetypes.add_type("image/jpeg", ".jpg")

APP_VERSION = "1.3.12"
SAFE_GPU = False          # compatibility display mode (WebView2 without the graphics card), set in main()
FROZEN = getattr(sys, "frozen", False)
ROOT = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.abspath(__file__))
RES = getattr(sys, "_MEIPASS", ROOT)
SCRIPTS = os.path.join(ROOT, "scripts")
DATA = os.path.join(os.environ["LOCALAPPDATA"], "Glassify")
SETTINGS = os.path.join(DATA, "settings.json")
PROFILES = os.path.join(RES, "profiles", "apps.json")
DEFAULTS = {
    "theme": "aurora", "accent": "#6E73FF", "lang": "", "material": "clear", "appStyle": "bubble", "iconOpacity": 100, "glyphColor": "#FFFFFF", "sysStyle": "bubble", "sysOpacity": 100, "sysGlyphColor": "#FFFFFF", "folderColor": "#6E73FF",
    "features": {"theme": True, "wallpaper": False, "system": True, "folders": True, "filetypes": True, "thumbs": False, "shortcuts": True,
                 "auto": True, "windows": False, "taskbar": False},
    "taskbarStyle": "LiquidGlass2", "windowEffect": "acrylicblur",
}
THEMES = {
    "aurora": {"name": "Aurora Ice", "accent": "#6E73FF"}, "gold": {"name": "Black Gold", "accent": "#C9A23A"},
    "emerald": {"name": "Emerald", "accent": "#1FB58A"}, "rose": {"name": "Rose Quartz", "accent": "#D9529F"},
    "frost": {"name": "Frost", "accent": "#8A9BB8"},
}
CREATE_NO_WINDOW = 0x08000000
os.makedirs(DATA, exist_ok=True)
import renderguard
renderguard.capture_webview_log(DATA)


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def write_settings(data):
    """Write settings.json in one step (temp file + rename): the taskbar and wallpaper read it all the time."""
    tmp = SETTINGS + ".%d.tmp" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    for _ in range(20):
        try:
            os.replace(tmp, SETTINGS)
            return
        except PermissionError:
            import time
            time.sleep(0.05)
    os.replace(tmp, SETTINGS)


def load_settings():
    s = json.loads(json.dumps(DEFAULTS))
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            user = json.load(f)
        feats = user.pop("features", {})
        s.update(user)
        s["features"].update(feats)
    except Exception:
        pass
    if not s.get("lang"):
        s["lang"] = LANG_IDS.get(ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF, "en")
    return s


def windows_build():
    try:
        k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
        b = int(winreg.QueryValueEx(k, "CurrentBuild")[0])
        return b
    except Exception:
        return 0


def journal_counts():
    out = {}
    for n in ("registry", "folders", "shortcuts"):
        p = os.path.join(DATA, "state", n + ".json")
        try:
            with open(p, encoding="utf-8-sig") as f:
                d = json.load(f)
            out[n] = len(d) if isinstance(d, list) else (1 if d else 0)
        except Exception:
            out[n] = 0
    return out


# Wikimedia refuses programs that do not say who they are (HTTP 429): name the app and where to reach us
WIKI_UA = "Glassy/%s (https://github.com/mrcaeed/glassify; Windows wallpaper app)" % APP_VERSION


class Api:
    def __init__(self):
        self._window = None
        self._busy = False

    # ---------------------------------------------------------------- state
    def get_state(self):
        s = load_settings()
        j = journal_counts()
        return {
            "version": APP_VERSION, "settings": s, "themes": THEMES, "admin": is_admin(),
            "build": windows_build(), "applied": j, "isApplied": any(j.values()),
            "windhawk": os.path.exists(r"C:\Program Files\Windhawk\windhawk.exe"),
            "autostart": self.get_autostart(), "paused": self.is_paused(), "dock": self.dock_running(),
            "update": self._updater.last if self._updater else {"state": "idle"},
            "autoUpdate": load_settings().get("autoUpdate", True),
            "safeGpu": SAFE_GPU,
        }

    _ui_ready = False

    def ui_ready(self):
        """The page calls this as soon as its script runs: the window is working."""
        self._ui_ready = True
        return True

    def save_settings(self, s):
        cur = load_settings()
        cur.update({k: v for k, v in s.items() if k != "features"})
        cur["features"].update(s.get("features", {}))
        write_settings(cur)
        return True

    def get_wallpaper(self):
        """Current desktop wallpaper as a small data URL, for the live preview."""
        try:
            from PIL import Image
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop")
            path = winreg.QueryValueEx(k, "WallPaper")[0]
            im = Image.open(path).convert("RGB")
            im.thumbnail((1280, 800))
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=82)
            return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
        except Exception:
            return ""

    def app_previews(self):
        """Glass versions of a few of the user's own apps (taskbar pins), rendered in the background."""
        threading.Thread(target=self._app_previews, daemon=True).start()
        return True

    def _app_previews(self):
        try:
            sys.path.insert(0, os.path.join(RES, "engine"))
            import glass_icons as g
            src = os.path.join(DATA, "icons", "apps", "src")
            pins = os.path.join(os.environ["APPDATA"], r"Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar")
            outdir = os.path.join(DATA, "preview")
            os.makedirs(outdir, exist_ok=True)
            items = []
            # prefer originals Glassify already saved; otherwise grab the pinned apps' icons
            pngs = sorted((os.path.join(src, f) for f in os.listdir(src) if f.endswith(".png")), key=os.path.getmtime)[-40:] if os.path.isdir(src) else []
            if not pngs and os.path.isdir(pins):
                grab = os.path.join(SCRIPTS, "IconGrab.cs")
                ps = ("Add-Type -ReferencedAssemblies System.Drawing -Path '%s'; Get-ChildItem '%s' -Filter *.lnk | Select-Object -First 10 | "
                      "ForEach-Object { [void][IconGrab]::Save($_.FullName, (Join-Path '%s' ($_.BaseName + '.src.png')), 256) }") % (grab, pins, outdir)
                subprocess.run(["powershell", "-NoProfile", "-Command", ps], creationflags=CREATE_NO_WINDOW, timeout=60)
                pngs = [os.path.join(outdir, f) for f in os.listdir(outdir) if f.endswith(".src.png")]
            for p in pngs[:10]:
                out = os.path.join(outdir, os.path.basename(p).replace(".src.png", "") + ".glass.png")
                try:
                    if not os.path.exists(out):
                        g.glass_material(p).resize((128, 128), g.Image.LANCZOS).save(out)
                    items.append({"before": self._data_url(p), "after": self._data_url(out)})
                except Exception:
                    pass
            self._window.evaluate_js("window.onAppPreviews && onAppPreviews(%s)" % json.dumps(items))
        except Exception as e:
            self._window.evaluate_js("console.log(%s)" % json.dumps("previews: " + str(e)))

    @staticmethod
    def _data_url(p):
        with open(p, "rb") as f:
            return "data:image/png;base64," + base64.b64encode(f.read()).decode()

    # ---------------------------------------------------------------- apps page
    def _ps(self, script, *args, timeout=600):
        env = dict(os.environ, GLASSIFY_DATA=DATA)
        if not FROZEN:
            env["GLASSIFY_PY"] = sys.executable
        r = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(SCRIPTS, script), *args],
                           capture_output=True, env=env, creationflags=CREATE_NO_WINDOW, timeout=timeout)
        return r.stdout.decode("utf-8", "replace")

    @staticmethod
    def _thumb(path, size=56):
        if not path or not os.path.exists(path):
            return ""
        try:
            from PIL import Image
            im = Image.open(path)
            if path.lower().endswith(".ico"):
                im.size = max(im.info.get("sizes", [(256, 256)]))
            im = im.convert("RGBA")
            im.thumbnail((size, size), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, "PNG")
            return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
        except Exception:
            return ""

    def list_apps(self):
        out = self._ps("list-apps.ps1")
        try:
            apps = json.loads(out[out.index("["):])
        except Exception:
            return []
        for a in apps:
            a["before"] = self._thumb(a.get("before"))
            a["after"] = self._thumb(a.get("after"))
        return apps

    def set_app_style(self, paths, style):
        s = load_settings()
        ov = s.get("appOverrides") or {}
        for p in paths:
            if style:
                ov[p] = style
            else:
                ov.pop(p, None)
        s["appOverrides"] = ov
        write_settings(s)
        return True

    def style_samples(self, theme=None):
        """A few of the user's own apps drawn in every icon style, with the current opacity and symbol colour."""
        sys.path.insert(0, os.path.join(RES, "engine"))
        import glass_styles as gs
        s = load_settings()
        op = int(s.get("iconOpacity", 100))
        col = (s.get("glyphColor") or "#FFFFFF").lstrip("#")
        rgb = tuple(int(col[i:i + 2], 16) for i in (0, 2, 4)) if len(col) == 6 else (255, 255, 255)
        prev = os.path.join(DATA, "preview")
        os.makedirs(prev, exist_ok=True)
        # sample apps: the taskbar pins (their names also find the brand symbols)
        samples = [f for f in os.listdir(prev) if f.endswith(".src.png")]
        if len(samples) < 3:
            pins = os.path.join(os.environ["APPDATA"], r"Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar")
            grab = os.path.join(SCRIPTS, "IconGrab.cs")
            ps = ("Add-Type -ReferencedAssemblies System.Drawing -Path '%s'; Get-ChildItem -LiteralPath '%s' -Filter *.lnk | Select-Object -First 12 | "
                  "ForEach-Object { [void][IconGrab]::Save($_.FullName, (Join-Path '%s' ($_.BaseName + '.src.png')), 256) }") % (grab, pins, prev)
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], creationflags=CREATE_NO_WINDOW, timeout=90)
            samples = [f for f in os.listdir(prev) if f.endswith(".src.png")]
        # prefer apps that have a brand symbol, so the samples show the archive at work
        import svgicon
        samples.sort(key=lambda f: 0 if svgicon.find(f[:-8]) else 1)
        samples = samples[:3]
        out = {}
        for st in gs.STYLES:
            pics = []
            for f in samples:
                name = f[:-8]
                p = os.path.join(prev, "s-%s-%s-%d-%s.png" % (st, hashlib.md5(name.encode()).hexdigest()[:8], op, col))
                if not os.path.exists(p):
                    gs.render(os.path.join(prev, f), st, op, rgb, name).resize((96, 96), gs.Image.LANCZOS).save(p)
                pics.append(self._thumb(p, 96))
            out[st] = pics
        return out
    def sys_style_samples(self):
        """Folder, music folder and This PC in each style, with the chosen colours (for the Look page cards)."""
        sys.path.insert(0, os.path.join(RES, "engine"))
        import glass_styles as gs
        s = load_settings()
        prev = os.path.join(DATA, "preview")
        os.makedirs(prev, exist_ok=True)
        op = int(s.get("sysOpacity", 100))
        gc, fc = (s.get("sysGlyphColor") or "#FFFFFF").lstrip("#"), (s.get("folderColor") or "#6E73FF").lstrip("#")
        rgb = lambda h, d: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if len(h) == 6 else d
        out = {}
        for st in gs.STYLES:
            pics = []
            for kind, g, n in (("folder", None, "folder"), ("folder", "music", "music"), ("tile", "monitor", "this-pc")):
                p = os.path.join(prev, "sys-%s-%s-%d-%s-%s.png" % (n, st, op, gc, fc))
                if not os.path.exists(p):
                    gs.render_system(kind, g, st, op, rgb(gc, (255, 255, 255)), rgb(fc, (110, 115, 255))).resize((96, 96), gs.Image.LANCZOS).save(p)
                pics.append(self._thumb(p, 96))
            out[st] = pics
        return out

    def clear_overrides(self, keep_off=True):
        """One style for every app: forget single-app choices, but keep the apps the user asked to leave as they are."""
        s = load_settings()
        ov = s.get("appOverrides") or {}
        s["appOverrides"] = {k: v for k, v in ov.items() if keep_off and v == "off"}
        write_settings(s)     # save_settings merges, so write the trimmed dict directly
        return True

    _sys_keys = ["folder", "music", "film", "downloads", "documents", "pictures", "games", "code", "this-pc", "recycle-full", "network", "file-audio"]

    def preview_icons(self):
        """Everything the live preview shows, drawn with the current settings (cached by setting)."""
        sys.path.insert(0, os.path.join(RES, "engine"))
        import glass_styles as gs
        import glass_icons as gi
        s = load_settings()
        prev = os.path.join(DATA, "preview")
        os.makedirs(prev, exist_ok=True)
        st, op = s.get("sysStyle", "bubble"), int(s.get("sysOpacity", 100))
        gc, fc = (s.get("sysGlyphColor") or "#FFFFFF").lstrip("#"), (s.get("folderColor") or "#6E73FF").lstrip("#")
        rgb = lambda h, d: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if len(h) == 6 else d
        out = {"sys": {}, "apps": []}
        glyphs = dict(gi.FOLDERS); glyphs.update(gi.TILES)
        for n in self._sys_keys:
            kind = "folder" if n in gi.FOLDERS else "tile"
            p = os.path.join(prev, "sys-%s-%s-%d-%s-%s.png" % (n, st, op, gc, fc))
            if not os.path.exists(p):
                gs.render_system(kind, glyphs[n], st, op, rgb(gc, (255, 255, 255)), rgb(fc, (110, 115, 255))).resize((96, 96), gs.Image.LANCZOS).save(p)
            out["sys"][n] = self._thumb(p, 96)
        ast, aop = s.get("appStyle", "bubble"), int(s.get("iconOpacity", 100))
        agc = (s.get("glyphColor") or "#FFFFFF").lstrip("#")
        srcs = sorted(f for f in os.listdir(prev) if f.endswith(".src.png"))[:8]
        for f in srcs:
            name = f[:-8]
            p = os.path.join(prev, "app-%s-%s-%d-%s.png" % (hashlib.md5(name.encode()).hexdigest()[:8], ast, aop, agc))
            if not os.path.exists(p):
                gs.render(os.path.join(prev, f), ast, aop, rgb(agc, (255, 255, 255)), name).resize((96, 96), gs.Image.LANCZOS).save(p)
            out["apps"].append({"name": name, "after": self._thumb(p, 96), "before": self._thumb(os.path.join(prev, f), 96)})
        return out

    def wallpaper_preview(self, theme):
        sys.path.insert(0, os.path.join(RES, "engine"))
        import glass_icons as g
        p = os.path.join(DATA, "preview", "wall-%s.jpg" % theme)
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            g.wallpaper(p, theme, 960, 600)
        with open(p, "rb") as f:
            return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()

    def custom_theme(self, hexcol):
        """Render the icon set for a custom glass colour; returns {name: data-url}."""
        name = "custom-" + hexcol.lstrip("#").upper()
        mat = load_settings().get("material", "clear")
        outdir = os.path.join(DATA, "preview", name + "-" + mat)
        if not os.path.exists(os.path.join(outdir, "folder.png")):
            sys.path.insert(0, os.path.join(RES, "engine"))
            import glass_icons as g
            g.set_material(mat)
            g.gen(outdir, name, png=True, workers=1 if FROZEN else None)
        return {"theme": name, "icons": {f[:-4]: self._thumb(os.path.join(outdir, f), 128) for f in os.listdir(outdir) if f.endswith(".png")}}

    # ---------------------------------------------------------------- actions
    def run(self, action, only=None):
        if self._busy:
            return False
        self._busy = True
        threading.Thread(target=self._run, args=(action, only), daemon=True).start()
        return True

    def _run(self, action, only):
        script = os.path.join(SCRIPTS, "restore.ps1" if action == "restore" else "apply.ps1")
        args = ["-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", script]
        if action == "restore" and only:
            args += ["-Only", ",".join(only)]
        if action == "apps":   # just the app icons
            args += ["-Features", "shortcuts"]
        # never restart Explorer: that made the desktop, the taskbar and a moving wallpaper vanish for seconds.
        # Windows is told to redraw its icons instead (Update-Shell without -RestartExplorer).
        args += ["-NoRestart"]
        # progress comes back through a fresh, randomly named file (works for an elevated child too)
        prog = os.path.join(DATA, "tmp", "progress-%s.txt" % os.urandom(8).hex())
        os.makedirs(os.path.dirname(prog), exist_ok=True)
        args += ["-ProgressFile", prog]
        ok = False
        try:
            code = run_elevated("powershell.exe", args, on_tick=lambda: self._pump_progress(prog))
            self._pump_progress(prog)
            ok = code == 0
        except Exception as e:
            self._js("console.log(%s)" % json.dumps(str(e)))
        finally:
            self._busy = False
            self._seen = 0
            try:
                os.remove(prog)
            except OSError:
                pass
            self._js("onFinished(%s, %s)" % (json.dumps(action), json.dumps(ok)))
            if ok:
                self.notify("Glassy", L("restored" if action == "restore" else "done"))

    _seen = 0

    def _pump_progress(self, prog):
        try:
            with open(prog, encoding="utf-8-sig") as f:
                lines = f.read().splitlines()
        except OSError:
            return
        for line in lines[self._seen:]:
            pct, _, msg = line.partition(" ")
            if pct.isdigit():
                self._js("onProgress(%s, %s)" % (int(pct), json.dumps(msg)))
        self._seen = len(lines)

    def _js(self, code):
        try:
            self._window.evaluate_js(code)
        except Exception:
            pass

    # ---------------------------------------------------------------- tray & start with Windows
    def get_autostart(self):
        try:
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY)
            winreg.QueryValueEx(k, "Glassify")
            return True
        except OSError:
            return False

    def set_autostart(self, on):
        k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY)
        if on:
            exe = sys.executable if FROZEN else '"%s" "%s"' % (sys.executable, os.path.abspath(__file__))
            winreg.SetValueEx(k, "Glassify", 0, winreg.REG_SZ, ('"%s"' % exe if FROZEN else exe) + " --tray")
        else:
            try:
                winreg.DeleteValue(k, "Glassify")
            except OSError:
                pass
        s = load_settings(); s["autostart"] = bool(on); self.save_settings(s)
        return self.get_autostart()

    def set_paused(self, paused):
        flag = os.path.join(DATA, "paused.flag")
        if paused:
            open(flag, "w").close()
        elif os.path.exists(flag):
            os.remove(flag)
        if self._tray:
            self._tray.update_menu()
        return paused

    # ---------------------------------------------------------------- Glassify Dock (own taskbar)
    _dock_proc = None

    def dock_running(self):
        if self._dock_proc and self._dock_proc.poll() is None:
            return True
        try:
            import dock
            return dock.is_running()
        except Exception:
            return False

    # ---------------------------------------------------------------- backgrounds
    _BG_CATS = {"nature": "Category:Featured_pictures_of_landscapes", "mountains": "Category:Featured_pictures_of_mountains",
                "flowers": "Category:Featured_pictures_of_flowers", "plants": "Category:Featured_pictures_of_plants",
                "animals": "Category:Featured_pictures_of_animals", "cities": "Category:Featured_pictures_of_cityscapes",
                "space": "Category:Featured_pictures_of_astronomy", "sea": "Category:Featured_pictures_of_coasts",
                "beaches": "Category:Featured_pictures_of_beaches", "waterfalls": "Category:Featured_pictures_of_waterfalls",
                "rain": "search:rain", "night": "search:night", "snow": "search:snow winter", "sunset": "search:sunset",
                "forest": "search:forest", "clouds": "search:clouds sky", "underwater": "search:underwater",
                "autumn": "search:autumn", "deserts": "search:desert", "lakes": "search:lake", "aurora": "search:aurora",
                "milkyway": "search:milky way", "islands": "search:island", "canyons": "search:canyon", "volcanoes": "search:volcano",
                "fields": "search:field meadow", "castles": "search:castle", "architecture": "search:architecture interior",
                "bridges": "search:bridge", "lighthouses": "search:lighthouse", "birds": "search:bird", "insects": "search:insect"}
    ANIMATED = ["aurora", "liquid", "bubbles", "ocean", "rain", "starfield", "particles"]

    def copy_text(self, text):
        """Clipboard fallback for the donate addresses (plain ASCII)."""
        if not all(32 < ord(c) < 127 for c in text):
            return False
        subprocess.run(["clip"], input=text.encode("ascii"), creationflags=CREATE_NO_WINDOW)
        return True

    # ---------------------------------------------------------------- backup / restore of the user's choices
    BACKUP_PARTS = {
        "look": ["theme", "accent", "material", "sysStyle", "sysOpacity", "sysGlyphColor", "folderColor", "winGlass", "menuGlass",
                 "features.theme", "features.wallpaper", "features.system", "features.folders", "features.filetypes", "features.thumbs"],
        "apps": ["appStyle", "iconOpacity", "glyphColor", "appOverrides", "features.shortcuts"],
        "taskbar": ["dock", "dockStyle", "dockOpacity", "dockSize", "dockHide", "dockAutoHide", "dockRound", "dockCompact", "dockBlur", "dockMedia", "dockOrder", "dockEdge"],
        "background": ["background"],
        "app": ["lang", "autostart", "autoUpdate", "features.auto"],
    }

    def backup_export(self, parts):
        """Write the chosen parts of the settings to a .glassify file the user picks (any drive, USB stick...)."""
        import webview as wv, datetime
        s = load_settings()
        out = {}
        for part in parts:
            for key in self.BACKUP_PARTS.get(part, []):
                if key.startswith("features."):
                    v = (s.get("features") or {}).get(key[9:])
                else:
                    v = s.get(key)
                if v is not None:
                    out[key] = v
        doc = {"app": "Glassify", "format": 1, "version": APP_VERSION, "created": datetime.datetime.now().isoformat(timespec="seconds"),
               "parts": list(parts), "settings": out}
        name = "Glassify backup %s.glassify" % datetime.date.today().isoformat()
        r = self._window.create_file_dialog(wv.SAVE_DIALOG, save_filename=name, file_types=("Glassify backup (*.glassify)",))
        if not r:
            return {"ok": False, "cancel": True}
        path = r if isinstance(r, str) else r[0]
        if not path.lower().endswith(".glassify"):
            path += ".glassify"
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)
        return {"ok": True, "path": path, "count": len(out)}

    def backup_import(self, known):
        """Read a .glassify file and bring every setting in it back. Things this version no longer has (a removed
        design, a missing picture...) are skipped and reported instead of breaking anything."""
        import webview as wv
        r = self._window.create_file_dialog(wv.OPEN_DIALOG, file_types=("Glassify backup (*.glassify)", "All files (*.*)"))
        if not r:
            return {"ok": False, "cancel": True}
        try:
            with open(r[0], encoding="utf-8") as fh:
                doc = json.load(fh)
            assert doc.get("app") == "Glassify" and isinstance(doc.get("settings"), dict)
        except Exception:
            return {"ok": False, "error": "notbackup"}
        allowed = {k for keys in self.BACKUP_PARTS.values() for k in keys}
        known = known or {}
        s = load_settings()
        applied, skipped = [], []
        for key, v in doc["settings"].items():
            if key not in allowed:
                skipped.append({"key": key, "why": "unknown"}); continue
            if key == "dockStyle" and known.get("designs") and v not in known["designs"]:
                skipped.append({"key": key, "value": v, "why": "design"}); continue
            if key == "appStyle" and known.get("styles") and v not in known["styles"]:
                skipped.append({"key": key, "value": v, "why": "style"}); continue
            if key == "background" and isinstance(v, dict) and v.get("kind"):
                val = v.get("value", "")
                ok = (v["kind"] == "photo" and os.path.isfile(val)) or (v["kind"] == "animated" and (os.path.isfile(val) or os.path.isfile(os.path.join(RES, "ui", "wall", str(val) + ".html"))))
                if not ok:
                    skipped.append({"key": key, "value": os.path.basename(str(val)), "why": "file"}); continue
            if key.startswith("features."):
                s.setdefault("features", {})[key[9:]] = v
            else:
                s[key] = v
            applied.append(key)
        write_settings(s)
        # things that take effect right away
        try:
            if "winGlass" in applied or "menuGlass" in applied:
                import glasswin
                glasswin.configure(s.get("winGlass", 0), s.get("menuGlass", 0))
            if "background" in applied:
                bg = s.get("background") or {}
                if bg.get("kind") == "animated":
                    self.bg_set_animated(bg["value"])
                elif bg.get("kind") == "photo":
                    self._set_wallpaper(bg["value"])
            if "dock" in applied:
                self.set_dock(bool(s.get("dock")))
            if "autostart" in applied:
                self.set_autostart(bool(s.get("autostart")))
        except Exception as e:
            self.log("backup apply: %s" % e)
        return {"ok": True, "applied": applied, "skipped": skipped, "from": doc.get("version", "?"), "created": doc.get("created", "")}

    def get_messages(self):
        """News we publish for everyone through the online catalog, newest first, with the ones already closed left out."""
        try:
            import catalog
            seen = set(load_settings().get("seenMessages") or [])
            return [m for m in catalog.load().get("messages", []) if m["id"] not in seen]
        except Exception:
            return []

    def close_message(self, mid):
        s = load_settings(); seen = list(s.get("seenMessages") or [])
        if mid not in seen:
            seen.append(mid)
        s["seenMessages"] = seen[-200:]; self.save_settings(s)
        return True

    def open_link(self, url):
        if isinstance(url, str) and url.startswith("https://"):
            os.startfile(url)
        return True

    def get_catalog(self):
        """New designs and photo categories published after this version (see catalog.py)."""
        try:
            import catalog
            c = catalog.load()
            return {"designs": c.get("designs", []), "css": c.get("css", ""), "photoCategories": c.get("photoCategories", {}), "cams": c.get("cams", [])}
        except Exception:
            return {"designs": [], "css": "", "photoCategories": {}}

    # ---------------------------------------------------------------- online moving backgrounds (free-licence videos)
    _VID_CATS = {"rain": "rain", "storm": "thunderstorm lightning", "sea": "sea waves ocean", "underwater": "underwater coral fish",
                 "nature": "nature landscape", "forest": "forest trees", "mountains": "mountains aerial", "waterfall": "waterfall",
                 "snow": "snow falling", "clouds": "clouds timelapse", "sunset": "sunset", "aurora": "aurora borealis", "night": "night city lights",
                 "city": "city timelapse", "space": "space stars galaxy", "earth": "earth from space ISS", "fire": "fire flames",
                 "animals": "wildlife animals", "birds": "birds flying", "flowers": "flowers blooming", "cars": "cars driving road",
                 "trains": "train railway", "abstract": "abstract animation", "beach": "beach waves sand", "lakes": "lake",
                 "desert": "desert dunes", "volcano": "volcano eruption lava", "autumn": "autumn leaves", "fireworks": "fireworks",
                 "jellyfish": "jellyfish", "drone": "aerial drone", "timelapse": "timelapse"}

    def bg_recent_download(self, since):
        """The newest video saved in the Downloads folder after `since` (the Stars & fandom tab waits for it)."""
        import time
        try:
            since = float(since)
        except (TypeError, ValueError):
            return {}
        folders = []
        try:
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders")
            folders.append(os.path.expandvars(winreg.QueryValueEx(k, "{374DE290-123F-4565-9164-39C4925E467B}")[0]))
        except OSError:
            pass
        folders.append(os.path.join(os.path.expanduser("~"), "Downloads"))
        best = None
        for d in dict.fromkeys(folders):
            try:
                for e in os.scandir(d):
                    if e.is_file() and e.name.lower().endswith((".mp4", ".webm", ".mov", ".mkv", ".gif")):
                        st = e.stat()
                        if st.st_mtime > since and st.st_size > 300_000 and (best is None or st.st_mtime > best[0]):
                            best = (st.st_mtime, e.path, e.name, st.st_size)
            except OSError:
                pass
        if not best or time.time() - best[0] < 2:          # still being written
            return {}
        return {"path": best[1], "name": best[2], "size": best[3]}

    def _commons(self, q):
        """One Wikimedia Commons API call, made sturdy: busy or dropped answers are tried again (up to 4 times,
        waiting a little longer each time), and good answers are kept on disk for 12 hours, so going back to a
        category is instant and works even when the connection is bad."""
        import urllib.request, urllib.parse, hashlib, time as _t
        url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q)
        cdir = os.path.join(DATA, "cache", "commons"); os.makedirs(cdir, exist_ok=True)
        name = hashlib.sha1(url.encode()).hexdigest()[:20] + ".json"
        cf = os.path.join(cdir, name)
        try:
            if _t.time() - os.path.getmtime(cf) < 12 * 3600:
                with open(cf, encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        # every category's first pages come with Glassy (fetched when it was built): show those at once and get
        # fresh ones in the background for next time, so a slow or blocked connection never leaves the page empty
        built = os.path.join(RES, "ui", "data", "commons", name)
        if os.path.exists(built) and not os.environ.get("GLASSY_BUNDLE_CACHE") and not getattr(self, "_bg_refresh", False):
            def later():
                self._bg_refresh = True
                try:
                    self._commons(q)
                except Exception:
                    pass
                finally:
                    self._bg_refresh = False
            if not os.path.exists(cf):
                threading.Thread(target=later, daemon=True).start()
            try:
                with open(built, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        err = "no answer"
        for i, wait in enumerate((0, 1.5, 3, 5)):
            _t.sleep(wait)
            try:
                req = urllib.request.Request(url, headers={"User-Agent": WIKI_UA})
                with urllib.request.urlopen(req, timeout=20 + 10 * i) as r:
                    data = json.loads(r.read().decode("utf-8"))
                if "error" in data or not ("query" in data or "batchcomplete" in data):
                    err = str(data.get("error", {}).get("code", "bad answer")); continue      # busy server: try again
                if (data.get("query") or {}).get("pages"):
                    if os.environ.get("GLASSY_BUNDLE_CACHE"):            # the build: keep it inside the app
                        os.makedirs(os.environ["GLASSY_BUNDLE_CACHE"], exist_ok=True)
                        with open(os.path.join(os.environ["GLASSY_BUNDLE_CACHE"], name), "w", encoding="utf-8") as f:
                            json.dump(data, f, ensure_ascii=False)
                    try:
                        with open(cf + ".tmp", "w", encoding="utf-8") as f:
                            json.dump(data, f)
                        os.replace(cf + ".tmp", cf)
                    except OSError:
                        pass
                return data
            except Exception as e:
                err = str(e)
        try:                                            # nothing new: an older copy is better than nothing
            with open(cf, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
        raise OSError(err)

    def bg_videos(self, key, cont=""):
        """Landscape videos with free licences from Wikimedia Commons, each with a 1080p (or 720p) web version."""
        import urllib.request, urllib.parse, re
        if key.startswith("q:"):
            words = "".join(ch for ch in key[2:] if ch.isalnum() or ch in " -")[:60].strip()
        else:
            words = self._VID_CATS.get(key, "")
        if not words:
            return {"items": [], "cont": ""}
        q = {"action": "query", "format": "json", "generator": "search", "gsrsearch": words + " filetype:video", "gsrnamespace": "6",
             "gsrlimit": "40", "prop": "videoinfo", "viprop": "url|size|derivatives|extmetadata", "viurlwidth": "480",
             "viextmetadatafilter": "Artist|LicenseShortName"}
        if cont:
            q["gsroffset"] = cont
        try:
            data = self._commons(q)
        except Exception as e:
            return {"items": [], "cont": "", "error": str(e)}
        items = []
        for p in (data.get("query") or {}).get("pages", {}).values():
            vi = (p.get("videoinfo") or [{}])[0]
            w, h = vi.get("width", 0), vi.get("height", 0)
            if w < 1280 or w < h * 1.3:
                continue
            ders = {d.get("transcodekey"): d.get("src") for d in vi.get("derivatives") or []}
            src = ders.get("720p.vp9.webm") or ders.get("720p.webm") or ders.get("480p.vp9.webm") or ders.get("1080p.vp9.webm")
            if not src or not vi.get("thumburl"):
                continue
            md = vi.get("extmetadata") or {}
            artist = re.sub("<[^>]+>", "", (md.get("Artist") or {}).get("value", ""))[:60]
            items.append({"thumb": vi["thumburl"], "url": src, "preview": ders.get("240p.vp9.webm") or ders.get("480p.vp9.webm") or src,
                          "title": p.get("title", "")[5:],
                          "credit": "%s · %s" % (artist or "Wikimedia Commons", (md.get("LicenseShortName") or {}).get("value", ""))})
        c = data.get("continue") or {}
        return {"items": items, "cont": str(c.get("gsroffset") or "")}

    def bg_set_video(self, url):
        """Start downloading the web version (in the background) and play it behind the icons when it is done.
        The page gets bgProgress(percent) while it downloads and bgDone(ok) at the end; the app stays usable."""
        if not isinstance(url, str) or not url.startswith("https://upload.wikimedia.org/"):
            return False
        self._dl_id = getattr(self, "_dl_id", 0) + 1
        threading.Thread(target=self._video_job, args=(url, self._dl_id), daemon=True).start()
        return True

    def _video_job(self, url, job):
        import urllib.request, hashlib, re, time
        d = os.path.join(DATA, "backgrounds"); os.makedirs(d, exist_ok=True)
        out = os.path.join(d, "v-" + hashlib.md5(url.encode()).hexdigest()[:16] + ".webm")
        ok = os.path.exists(out)
        if not ok:
            # smaller copies first: they arrive much faster and look the same behind the icons
            tries = []
            m = re.match(r"(https://upload\.wikimedia\.org/wikipedia/commons/)transcoded/(\w/\w\w/)([^/]+)/[^/]+$", url)
            if m:
                base = url[:url.rfind("/") + 1] + m.group(3)
                tries = [base + "." + k for k in ("720p.vp9.webm", "720p.webm", "480p.vp9.webm", "1080p.vp9.webm", "480p.webm")]
            if url not in tries:
                tries.append(url)
            tmp = out + ".part"
            for u in tries:
                if job != self._dl_id:
                    return                                    # the user picked another one
                try:
                    req = urllib.request.Request(u, headers={"User-Agent": WIKI_UA})
                    with urllib.request.urlopen(req, timeout=25) as r, open(tmp, "wb") as fh:
                        total = int(r.headers.get("Content-Length") or 0)
                        if total > 450 * 1024 * 1024:                # a very long film: try a smaller copy instead
                            raise ValueError("too large (%d MB)" % (total >> 20))
                        got, last = 0, 0
                        while True:
                            chunk = r.read(256 * 1024)
                            if not chunk:
                                break
                            if job != self._dl_id:
                                raise InterruptedError
                            fh.write(chunk); got += len(chunk)
                            if got > 450 * 1024 * 1024:
                                raise ValueError("too large")
                            if time.time() - last > 0.3:
                                last = time.time()
                                pct = int(got * 100 / total) if total else -1
                                self._js("bgProgress(%d, %d)" % (pct, got // (1024 * 1024)))
                    if total and got < total:
                        raise IOError("incomplete")
                    os.replace(tmp, out)
                    ok = True
                    break
                except InterruptedError:
                    break
                except Exception as e:
                    self.log("video %s: %s" % (u[-50:], e))
                    if getattr(e, "code", 0) == 429:
                        time.sleep(3)
            try:
                os.remove(tmp)
            except OSError:
                pass
        if job != self._dl_id:
            return
        if ok:
            ok = self.bg_set_animated(out)
        self._js("bgDone(%s)" % ("true" if ok else "false"))

    # ---------------------------------------------------------------- live preview of the real background
    def _media_server(self):
        """A tiny web server on this PC only (127.0.0.1) for the backgrounds folder, so the preview on the right can
        show exactly the page the desktop shows: the same video, scene or camera."""
        if getattr(self, "_media_port", 0):
            return self._media_port
        import http.server, functools
        d = os.path.join(DATA, "backgrounds"); os.makedirs(d, exist_ok=True)

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=d))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self._media_port = srv.server_address[1]
        return self._media_port

    def bg_preview(self):
        """What the desktop shows now: {"kind": "page", "url": ...} for a moving background, else {"kind": "picture"}."""
        bg = load_settings().get("background") or {}
        try:
            import wall
            if bg.get("kind") in ("animated", "live") and wall.is_running():
                arg = ("live:" + bg["value"]) if bg["kind"] == "live" else bg["value"]
                page, _ = wall.page_for(arg)
                return {"kind": "page", "url": "http://127.0.0.1:%d/%s?t=%d" % (self._media_server(), os.path.basename(page), int(__import__("time").time() * 1000))}
        except Exception as e:
            self.log("preview: %s" % e)
        return {"kind": "picture", "wall": self.get_wallpaper()}

    def bg_photos(self, cat, cont=""):
        """High-quality free photos (Wikimedia Commons featured pictures, free licences): wide ones only."""
        import urllib.request, urllib.parse
        if cat.startswith("q:"):                       # the search box: words, among all featured pictures
            words = "".join(ch for ch in cat[2:] if ch.isalnum() or ch in " -")[:60].strip()
            src = ("search:" + words) if words else None
        else:
            src = self._BG_CATS.get(cat) or self.get_catalog()["photoCategories"].get(cat)
        if not src:
            return {"items": [], "cont": ""}
        q = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": "480",
             "iiextmetadatafilter": "Artist|LicenseShortName"}
        if src.startswith("search:"):
            q.update(generator="search", gsrsearch=src[7:] + " incategory:Featured_pictures_on_Wikimedia_Commons filetype:bitmap", gsrnamespace="6", gsrlimit="40")
            if cont:
                q["gsroffset"] = cont
        else:
            q.update(generator="categorymembers", gcmtitle=src, gcmtype="file", gcmlimit="40", gcmsort="timestamp", gcmdir="desc")
            if cont:
                q["gcmcontinue"] = cont
        try:
            data = self._commons(q)
        except Exception as e:
            return {"items": [], "cont": "", "error": str(e)}
        items = []
        for p in (data.get("query") or {}).get("pages", {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            w, h = ii.get("width", 0), ii.get("height", 0)
            full = (ii.get("url") or "").split("?")[0]
            if not full or w < 1920 or w < h * 1.2 or not full.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            thumb = ii.get("thumburl") or ""
            import re as _re
            # a 4K copy (sharp on any screen, a few MB) instead of the huge original
            big = _re.sub(r"/\d+px-", "/3840px-", thumb.split("?")[0]) if w > 3840 and thumb else full
            md = ii.get("extmetadata") or {}
            import re
            artist = re.sub("<[^>]+>", "", (md.get("Artist") or {}).get("value", ""))[:60]
            items.append({"thumb": thumb, "url": big, "w": w, "h": h, "title": p.get("title", "")[5:],
                          "credit": "%s · %s" % (artist or "Wikimedia Commons", (md.get("LicenseShortName") or {}).get("value", ""))})
        c = data.get("continue") or {}
        return {"items": items, "cont": str(c.get("gcmcontinue") or c.get("gsroffset") or "")}

    def _remember_wallpaper(self):
        """Before Glassify changes the wallpaper the first time, keep the user's own one so Restore can put it back."""
        p = os.path.join(DATA, "state", "bg-original.json")
        if os.path.exists(p):
            return
        try:
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop")
            cur = {n: winreg.QueryValueEx(k, n)[0] for n in ("WallPaper", "WallpaperStyle", "TileWallpaper")}
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                json.dump(cur, f)
        except Exception as e:
            self.log("bg remember: %s" % e)

    def _set_wallpaper(self, path):
        self._remember_wallpaper()
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(k, "WallpaperStyle", 0, winreg.REG_SZ, "10")        # fill
        winreg.SetValueEx(k, "TileWallpaper", 0, winreg.REG_SZ, "0")
        ctypes.windll.user32.SystemParametersInfoW(0x0014, 0, path, 0x01 | 0x02)

    def bg_set_photo(self, url):
        """Download the full-size photo once and make it the wallpaper (stops an animated one)."""
        import urllib.request, hashlib
        if not url.startswith(("https://upload.wikimedia.org/", "https://thumb.wikimedia.org/")):
            return False
        d = os.path.join(DATA, "backgrounds"); os.makedirs(d, exist_ok=True)
        out = os.path.join(d, hashlib.md5(url.encode()).hexdigest()[:16] + (os.path.splitext(url.split("?")[0])[1].lower() or ".jpg"))
        if not os.path.exists(out):
            req = urllib.request.Request(url, headers={"User-Agent": WIKI_UA})
            tmp = out + ".part"
            with urllib.request.urlopen(req, timeout=40) as r, open(tmp, "wb") as f:
                f.write(r.read())
            os.replace(tmp, out)
        self.bg_stop()
        self._set_wallpaper(out)
        s = load_settings(); s["background"] = {"kind": "photo", "value": out}; self.save_settings(s)
        return True

    def online(self):
        """A quick, real check (not just "a network cable is in"): can we reach the internet right now?"""
        import socket
        for host in (("1.1.1.1", 443), ("8.8.8.8", 443), ("www.youtube.com", 443)):
            try:
                socket.create_connection(host, timeout=3).close()
                return True
            except OSError:
                continue
        return False

    def bg_set_live(self, vid):
        """A live camera from somewhere in the world. Needs the internet the whole time."""
        vid = "".join(c for c in str(vid) if c.isalnum() or c in "-_")[:11]
        if len(vid) != 11:
            return {"ok": False}
        if not self.online():
            return {"ok": False, "offline": True}
        s = load_settings(); s["background"] = {"kind": "live", "value": vid}; self.save_settings(s)
        self._show_wall("live:" + vid)
        return {"ok": True}

    def _show_wall(self, arg):
        """Show an animated background: a running wallpaper switches in place, otherwise one is started."""
        import wall
        if wall.is_running():
            tmp = os.path.join(DATA, "wall.switch.tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write(arg)
            os.replace(tmp, os.path.join(DATA, "wall.switch"))
        else:
            start_wall(self, arg)

    def bg_set_animated(self, name):
        scene = "".join(c for c in name if c.isalnum() or c in "-_")
        if not (scene == name and os.path.isfile(os.path.join(RES, "ui", "wall", scene + ".html"))) and not os.path.isfile(name):
            return False
        s = load_settings(); s["background"] = {"kind": "animated", "value": name}; self.save_settings(s)
        self._show_wall(name)
        return True

    def bg_pick_file(self):
        """The user's own picture or video (games, films... whatever they like)."""
        import webview as wv
        r = self._window.create_file_dialog(wv.OPEN_DIALOG, file_types=("Pictures and videos (*.jpg;*.jpeg;*.png;*.webp;*.bmp;*.mp4;*.webm;*.gif)",))
        if not r:
            return False
        path = r[0]
        if path.lower().endswith((".mp4", ".webm", ".gif")):
            return self.bg_set_animated(path)
        self.bg_stop()
        self._set_wallpaper(path)
        s = load_settings(); s["background"] = {"kind": "photo", "value": path}; self.save_settings(s)
        return True

    def bg_stop(self):
        try:
            import wall
            if wall.is_running():
                open(os.path.join(DATA, "wall.stop"), "w").close()
                import time
                for _ in range(30):
                    if not wall.is_running():
                        break
                    time.sleep(0.2)
        except Exception:
            pass
        s = load_settings()
        if (s.get("background") or {}).get("kind") in ("animated", "live"):
            s["background"] = {}; self.save_settings(s)
        return True

    def bg_restore(self):
        """Back to the wallpaper the user had before Glassify."""
        self.bg_stop()
        p = os.path.join(DATA, "state", "bg-original.json")
        try:
            with open(p, encoding="utf-8") as f:
                cur = json.load(f)
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", 0, winreg.KEY_SET_VALUE)
            for n in ("WallpaperStyle", "TileWallpaper"):
                if n in cur:
                    winreg.SetValueEx(k, n, 0, winreg.REG_SZ, str(cur[n]))
            ctypes.windll.user32.SystemParametersInfoW(0x0014, 0, cur.get("WallPaper", ""), 0x01 | 0x02)
            os.remove(p)
        except Exception:
            pass
        s = load_settings(); s["background"] = {}; self.save_settings(s)
        return True

    def set_winglass(self, explorer, menus):
        """See-through File Explorer windows and menus (0 = off, else how solid they stay, in %)."""
        s = load_settings(); s["winGlass"] = int(explorer); s["menuGlass"] = int(menus); self.save_settings(s)
        try:
            import glasswin
            glasswin.configure(explorer, menus)
        except Exception as e:
            self.log("winglass: %s" % e)
        return True

    # ---------------------------------------------------------------- "Default" on a page: that part back to Windows' own
    _RESET = {"look": (["theme", "wallpaper", "system", "folders", "filetypes", "thumbs"],
                       ["theme", "accent", "material", "sysStyle", "sysOpacity", "sysGlyphColor", "folderColor"]),
              "icons": (["system", "folders", "shortcuts", "filetypes", "thumbs"], []),
              "apps": (["shortcuts"], ["appStyle", "iconOpacity", "glyphColor"])}
    _DOCK_KEYS = ("dockStyle", "dockOpacity", "dockSize", "dockHide", "dockAutoHide", "dockRound", "dockCompact", "dockBlur", "dockMedia", "dockOrder", "dockEdge")

    def reset_section(self, section):
        """Default + Apply on one page. Settings go back to their defaults and the features of that page are switched
        off; returns the parts that restore.ps1 must put back (the page then runs it with run("restore", parts))."""
        s = load_settings()
        if section == "taskbar":
            for k in self._DOCK_KEYS:
                s.pop(k, None)
            s["dock"] = False
            write_settings(s)
            self.set_dock(False)
            return {"restore": []}
        if section == "bg":
            self.bg_restore()
            return {"restore": []}
        feats, keys = self._RESET.get(section, ([], []))
        for f in feats:
            s["features"][f] = False
        for k in keys:
            s[k] = DEFAULTS[k]
        if section == "look":
            s["winGlass"] = s["menuGlass"] = 0
            try:
                import glasswin
                glasswin.configure(0, 0)
            except Exception as e:
                self.log("winglass: %s" % e)
        if section == "apps":
            s["appOverrides"] = {}
        write_settings(s)
        return {"restore": feats if journal_counts() and any(journal_counts().values()) else []}

    # ---------------------------------------------------------------- desktop widgets
    def widgets_list(self):
        import widgets
        return widgets.load_list()

    def widget_add(self, kind, skin="glass", shape="round"):
        import widgets
        wid = widgets.add_widget(kind, skin or "glass", shape or "round")
        start_widgets()                      # a running widgets process picks the new one up by itself
        return wid

    def widget_remove(self, wid):
        import widgets
        widgets.remove_widget(wid)
        return True

    def dock_widgets(self, keys=None, at=None):
        """The small widgets on Glassy's taskbar, and where on the bar they sit (start, end or tray)."""
        s = load_settings()
        if keys is not None:
            s["dockWidgets"] = [k for k in keys if k in ("weather", "usd", "eur", "coin", "cpu", "ram", "battery", "date")][:8]
        if at in ("start", "end", "tray"):
            s["dockWidgetsAt"] = at
        if keys is not None or at is not None:
            self.save_settings(s)
        return {"keys": s.get("dockWidgets") or [], "at": s.get("dockWidgetsAt", "tray"), "dock": bool(s.get("dock"))}

    def widget_news(self, key=None):
        import widgets
        s = load_settings()
        if key in widgets.NEWS_FEEDS:
            s["widgetNews"] = key; self.save_settings(s)
        return {"key": s.get("widgetNews") or "zoomit", "all": [[k, v[0]] for k, v in widgets.NEWS_FEEDS.items()]}

    def widget_glass(self, v=None):
        """How see-through the widgets are: 0 = almost clear glass, 100 = the look's full colour."""
        s = load_settings()
        if v is None:
            return int(s.get("widgetGlass", 100))
        s["widgetGlass"] = max(0, min(100, int(v))); self.save_settings(s)
        return True

    def widget_city(self, city=None):
        s = load_settings()
        if city is None:
            return s.get("widgetCity", "")
        s["widgetCity"] = str(city)[:80]; self.save_settings(s)
        return True

    def set_dock(self, on):
        s = load_settings(); s["dock"] = bool(on); self.save_settings(s)
        if on and not self.dock_running():
            start_dock(self)
        elif not on and self.dock_running():
            open(os.path.join(DATA, "dock.stop"), "w").close()      # the dock closes itself and gives the taskbar back
            import time
            import dock
            for _ in range(40):
                if not dock.is_running():
                    break
                time.sleep(0.2)
            else:
                if self._dock_proc:
                    self._dock_proc.kill()
                dock.restore_taskbar_if_needed()
        return self.dock_running()

    def is_paused(self):
        return os.path.exists(os.path.join(DATA, "paused.flag"))
    def log(self, msg):
        with open(os.path.join(DATA, "ui.log"), "a", encoding="utf-8") as f:
            f.write(str(msg) + "\n")

    def open_path(self, what):
        target = {"data": DATA, "log": os.path.join(DATA, "glassify.log")}.get(what, DATA)
        os.startfile(target)

    def open_url(self, url):
        if url.startswith("https://"):
            os.startfile(url)

    def window_action(self, what):
        if what == "close":
            if self._tray:            # keep running next to the clock
                self._window.hide()
            else:
                self.quit()
        elif what == "min":
            self._window.minimize()

    _tray = None
    _quitting = False
    _updater = None

    # ---------------------------------------------------------------- notifications & updates
    def notify(self, title, message):
        """A Windows notification from the icon next to the clock."""
        try:
            if self._tray:
                self._tray.notify(message, title)
        except Exception:
            pass

    def check_update(self):
        return self._updater.check() if self._updater else {"state": "off"}

    def install_update(self):
        return bool(self._updater and self._updater.install(lambda exe, args: run_elevated(exe, args)))

    def set_auto_update(self, on):
        s = load_settings(); s["autoUpdate"] = bool(on); self.save_settings(s)
        return bool(on)

    def _on_update_ready(self, info):
        self.notify("Glassy " + info["version"], L("ready"))
        self._js("window.onUpdateReady && onUpdateReady(%s, %s)" % (json.dumps(info["version"]), json.dumps(info.get("notes") or {})))
        if self._tray:
            self._tray.update_menu()

    def restore_on_exit(self):
        _restore_on_exit(self)

    def quit(self):
        self._quitting = True
        if self.dock_running():
            self.set_dock(False)
            s = load_settings(); s["dock"] = True; self.save_settings(s)   # it comes back next time
        try:
            self._window.hide()
        except Exception:
            pass
        self.restore_on_exit()
        if self._tray:
            try:
                self._tray.stop()
            except Exception:
                pass
        self._window.destroy()


EXIT_FLAG = os.path.join(DATA, "exit-restored.flag")


def _restore_on_exit(api):
    """Exit leaves nothing of Glassy behind: icons, folders, colours, wallpaper, see-through windows and the helper
    that glasses new apps all go back to Windows' own. The user's choices stay in settings.json, and the next start
    puts them back (see reapply_after_exit)."""
    try:
        import glasswin
        glasswin.stop()                                  # File Explorer windows solid again
    except Exception as e:
        api.log("exit winglass: %s" % e)
    try:
        import wall
        if wall.is_running():
            open(os.path.join(DATA, "wall.stop"), "w").close()
    except Exception:
        pass
    for f in ("taskbar-glass.off", "taskbar-tint.off"):  # older versions' half-way restore: not needed any more
        try:
            os.remove(os.path.join(DATA, f))
        except OSError:
            pass
    j = journal_counts()
    bg_saved = os.path.exists(os.path.join(DATA, "state", "bg-original.json"))
    if not (any(j.values()) or bg_saved):
        return
    api.notify("Glassy", L("exiting"))
    own = []                                              # the user's own colour settings, to check after the restore
    try:
        with open(os.path.join(DATA, "state", "registry.json"), encoding="utf-8-sig") as f:
            for r in json.load(f) or []:
                if str(r.get("Path", "")).endswith("Themes\\Personalize") and r.get("Existed") and r.get("Kind") == "DWord":
                    own.append((r["Name"], int(r["Value"])))
    except Exception:
        pass
    args = ["-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", os.path.join(SCRIPTS, "restore.ps1"), "-NoRestart"]
    try:
        code = run_elevated("powershell.exe", args)
        if code == 1223:                                  # no to the admin prompt: put back at least what needs no admin
            code = subprocess.call(["powershell.exe"] + args, creationflags=CREATE_NO_WINDOW, timeout=300)
        api.log("exit restore: %s" % code)
        restart_explorer(api)
        if own:                                           # Windows can write its theme colours again while the
            import time                                   # wallpaper changes: the user's own values win
            for _ in range(3):
                time.sleep(1)
                k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, PERSONALIZE)
                for n, v in own:
                    winreg.SetValueEx(k, n, 0, winreg.REG_DWORD, v)
                winreg.CloseKey(k)
            res = ctypes.c_ulong()
            ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "ImmersiveColorSet", 0x0002, 1000, ctypes.byref(res))
        open(EXIT_FLAG, "w").close()
    except Exception as e:
        api.log("exit restore: %s" % e)


def restart_explorer(api):
    """The Windows taskbar keeps the glass pictures of its pinned apps until File Explorer starts again with an empty
    icon cache: on Exit it is restarted once (as the user, never as admin)."""
    import time, glob
    try:
        subprocess.call(["taskkill", "/f", "/im", "explorer.exe"], creationflags=CREATE_NO_WINDOW, timeout=20)
        time.sleep(1.5)
        for f in glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Explorer", "iconcache_*.db")):
            try:
                os.remove(f)
            except OSError:
                pass
        time.sleep(1.5)
        running = b"explorer.exe" in subprocess.run(["tasklist", "/fi", "imagename eq explorer.exe"], capture_output=True,
                                                     creationflags=CREATE_NO_WINDOW).stdout.lower()
        if not running:                                   # Windows usually starts it again by itself
            subprocess.Popen([os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "explorer.exe")])
        api.log("explorer restarted (was back by itself: %s)" % running)
    except Exception as e:
        api.log("explorer restart: %s" % e)


def reapply_after_exit(api):
    """Glassy was closed with Exit, which gave Windows its own look back: put the user's choices on again."""
    if not os.path.exists(EXIT_FLAG):
        return
    try:
        os.remove(EXIT_FLAG)
    except OSError:
        pass
    s = load_settings()
    try:
        bg = s.get("background") or {}
        if bg.get("kind") == "photo" and os.path.exists(bg.get("value", "")):
            api._set_wallpaper(bg["value"])
    except Exception as e:
        api.log("reapply bg: %s" % e)
    if any((s.get("features") or {}).get(f) for f in ("theme", "wallpaper", "system", "folders", "filetypes", "thumbs", "shortcuts", "auto")):
        import time
        for _ in range(100):                              # the page shows the progress
            if api._ui_ready:
                break
            time.sleep(0.2)
        time.sleep(1)
        api.log("reapply after exit")
        if api.run("apply"):
            api._js("window.busy && (busy(true), onProgress(2, tr('applying')))")


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
TINT_FLAG = os.path.join(DATA, "taskbar-tint.off")
PERSONALIZE = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"


def taskbar_icons(on, wait=False):
    """Quit: the apps pinned to the Windows taskbar show their own icons again; next start: glass again.
    (scripts/taskbar-icons.ps1; the journal is kept, so Restore still works.)"""
    if on and not os.path.exists(os.path.join(DATA, "taskbar-glass.off")):
        return
    try:
        p = subprocess.Popen(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File",
                              os.path.join(SCRIPTS, "taskbar-icons.ps1"), "-Mode", "on" if on else "off"], creationflags=CREATE_NO_WINDOW)
        if wait:
            p.wait(timeout=90)
    except Exception as e:
        try:
            with open(os.path.join(DATA, "ui.log"), "a", encoding="utf-8") as f:
                f.write("taskbar icons: %s\n" % e)
        except OSError:
            pass


def taskbar_tint(on):
    """The "Transparency & colours" feature colours Start and the Windows taskbar with the theme. When Glassy is
    closed from the tray, the Windows taskbar must look exactly as before Glassy: that colour is taken off (the
    user's own value, kept in the journal), and put back the next time Glassy starts. The journal is not changed,
    so Restore still works as before."""
    orig = None
    try:
        with open(os.path.join(DATA, "state", "registry.json"), encoding="utf-8-sig") as f:
            reg = json.load(f)
        for r in reg if isinstance(reg, list) else [reg]:
            if r.get("Name") == "ColorPrevalence" and str(r.get("Path", "")).endswith("Themes\\Personalize"):
                orig = r
                break
    except Exception:
        return False
    if orig is None:                          # Glassy never coloured the taskbar: nothing to do
        if os.path.exists(TINT_FLAG):
            os.remove(TINT_FLAG)
        return False
    if not on:
        k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, PERSONALIZE)
        if orig.get("Existed"):
            winreg.SetValueEx(k, "ColorPrevalence", 0, winreg.REG_DWORD, int(orig.get("Value") or 0))
        else:
            try:
                winreg.DeleteValue(k, "ColorPrevalence")
            except OSError:
                pass
        open(TINT_FLAG, "w").close()
    else:
        if not os.path.exists(TINT_FLAG):
            return False
        os.remove(TINT_FLAG)
        if not load_settings()["features"].get("theme"):
            return False
        k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, PERSONALIZE)
        winreg.SetValueEx(k, "ColorPrevalence", 0, winreg.REG_DWORD, 1)
    # tell Explorer: the taskbar and Start repaint in their new colour at once, no restart
    res = ctypes.c_size_t()
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "ImmersiveColorSet", 0x0002, 1000, ctypes.byref(res))
    return True


def run_elevated(exe, args, on_tick=None):
    """Run a program, asking for admin rights only if we don't have them. Returns its exit code."""
    import ctypes.wintypes as wt
    params = subprocess.list2cmdline(args)
    if is_admin():
        p = subprocess.Popen([exe] + args, creationflags=CREATE_NO_WINDOW)
        while p.poll() is None:
            if on_tick:
                on_tick()
            threading.Event().wait(0.4)
        return p.returncode

    class SEI(ctypes.Structure):
        _fields_ = [("cbSize", wt.DWORD), ("fMask", ctypes.c_ulong), ("hwnd", wt.HWND), ("lpVerb", wt.LPCWSTR),
                    ("lpFile", wt.LPCWSTR), ("lpParameters", wt.LPCWSTR), ("lpDirectory", wt.LPCWSTR), ("nShow", ctypes.c_int),
                    ("hInstApp", wt.HINSTANCE), ("lpIDList", ctypes.c_void_p), ("lpClass", wt.LPCWSTR), ("hkeyClass", wt.HKEY),
                    ("dwHotKey", wt.DWORD), ("hIcon", wt.HANDLE), ("hProcess", wt.HANDLE)]
    sei = SEI(cbSize=ctypes.sizeof(SEI), fMask=0x40, lpVerb="runas", lpFile=exe, lpParameters=params, nShow=0)
    if not ctypes.windll.shell32.ShellExecuteExW(ctypes.byref(sei)):
        return 1223   # the user said no to the UAC prompt
    k32 = ctypes.windll.kernel32
    while k32.WaitForSingleObject(sei.hProcess, 400) == 0x102:   # WAIT_TIMEOUT
        if on_tick:
            on_tick()
    code = wt.DWORD()
    k32.GetExitCodeProcess(sei.hProcess, ctypes.byref(code))
    k32.CloseHandle(sei.hProcess)
    return code.value


# texts shown outside the window (tray menu, notifications) in the 10 interface languages
TXT = {
    "open": {"en": "Open Glassy", "fa": "باز کردن Glassy", "tr": "Glassy'ı aç", "ar": "فتح Glassy", "az": "Glassify-ı aç", "es": "Abrir Glassy", "it": "Apri Glassy", "pt": "Abrir o Glassy", "de": "Glassy öffnen", "fr": "Ouvrir Glassy"},
    "pause": {"en": "Pause automatic mode", "fa": "توقف حالت خودکار", "tr": "Otomatik modu duraklat", "ar": "إيقاف الوضع التلقائي مؤقتًا", "az": "Avtomatik rejimi dayandır", "es": "Pausar el modo automático", "it": "Metti in pausa la modalità automatica", "pt": "Pausar o modo automático", "de": "Automatikmodus pausieren", "fr": "Mettre en pause le mode automatique"},
    "autostart": {"en": "Start with Windows", "fa": "اجرا با ویندوز", "tr": "Windows ile başlat", "ar": "التشغيل مع ويندوز", "az": "Windows ilə başlat", "es": "Iniciar con Windows", "it": "Avvia con Windows", "pt": "Iniciar com o Windows", "de": "Mit Windows starten", "fr": "Démarrer avec Windows"},
    "update": {"en": "Install update ", "fa": "نصب نسخهٔ ", "tr": "Güncellemeyi kur ", "ar": "تثبيت التحديث ", "az": "Yeniləməni quraşdır ", "es": "Instalar actualización ", "it": "Installa aggiornamento ", "pt": "Instalar atualização ", "de": "Update installieren ", "fr": "Installer la mise à jour "},
    "restore": {"en": "Restore everything", "fa": "برگرداندن همه‌چیز", "tr": "Her şeyi geri yükle", "ar": "استعادة كل شيء", "az": "Hər şeyi bərpa et", "es": "Restaurar todo", "it": "Ripristina tutto", "pt": "Restaurar tudo", "de": "Alles wiederherstellen", "fr": "Tout restaurer"},
    "quit": {"en": "Quit", "fa": "خروج", "tr": "Çıkış", "ar": "خروج", "az": "Çıxış", "es": "Salir", "it": "Esci", "pt": "Sair", "de": "Beenden", "fr": "Quitter"},
    "done": {"en": "Done! Windows is glass now.", "fa": "تمام شد! ویندوزت شیشه‌ای شد.", "tr": "Bitti! Windows artık cam.", "ar": "تم! ويندوز أصبح زجاجيًا.", "az": "Hazırdır! Windows artıq şüşədir.", "es": "¡Hecho! Windows ya es de cristal.", "it": "Fatto! Ora Windows è di vetro.", "pt": "Pronto! O Windows agora é de vidro.", "de": "Fertig! Windows ist jetzt aus Glas.", "fr": "Terminé ! Windows est en verre."},
    "restored": {"en": "Everything is back.", "fa": "همه‌چیز برگشت.", "tr": "Her şey geri geldi.", "ar": "عاد كل شيء.", "az": "Hər şey geri qayıtdı.", "es": "Todo ha vuelto.", "it": "Tutto è tornato com'era.", "pt": "Tudo voltou.", "de": "Alles ist zurück.", "fr": "Tout est revenu."},
    "ready": {"en": "A new version is downloaded. Open Glassy and click Update to install it.", "fa": "نسخهٔ جدید دانلود شد. برای نصب، Glassy را باز کن و «به‌روزرسانی» را بزن.",
              "tr": "Yeni sürüm indirildi. Kurmak için Glassy'ı aç ve Güncelle'ye tıkla.", "ar": "تم تنزيل إصدار جديد. افتح Glassy وانقر تحديث لتثبيته.", "az": "Yeni versiya yükləndi. Quraşdırmaq üçün Glassify-ı aç və Yenilə düyməsini bas.",
              "es": "Se descargó una versión nueva. Abre Glassy y pulsa Actualizar para instalarla.", "it": "È stata scaricata una nuova versione. Apri Glassy e fai clic su Aggiorna per installarla.",
              "pt": "Uma nova versão foi baixada. Abra o Glassy e clique em Atualizar para instalar.", "de": "Eine neue Version ist geladen. Öffne Glassy und klicke auf Aktualisieren.", "fr": "Une nouvelle version est téléchargée. Ouvrez Glassy et cliquez sur Mettre à jour."},
}
TXT["liveoff"] = {"en": "Your internet connection dropped, so the live camera stopped. A calm background is showing instead.",
                  "fa": "اینترنتت قطع شد، برای همین دوربین زنده متوقف شد و یک بک‌گراند ساده جایش گذاشته شد.",
                  "tr": "İnternet bağlantın kesildi, canlı kamera durdu. Yerine sade bir arka plan gösteriliyor.",
                  "ar": "انقطع اتصال الإنترنت، فتوقفت الكاميرا المباشرة وظهرت خلفية هادئة بدلًا منها.",
                  "az": "İnternet bağlantın kəsildi, canlı kamera dayandı. Əvəzində sadə fon göstərilir.",
                  "es": "Se cortó tu conexión a internet, así que la cámara en vivo se detuvo. Se muestra un fondo tranquilo.",
                  "it": "La connessione a internet è caduta, quindi la webcam dal vivo si è fermata. Al suo posto c'è uno sfondo semplice.",
                  "pt": "Sua internet caiu, então a câmera ao vivo parou. Um fundo simples está sendo mostrado no lugar.",
                  "de": "Deine Internetverbindung ist weg, deshalb wurde die Live-Kamera gestoppt. Stattdessen läuft ein ruhiger Hintergrund.",
                  "fr": "Votre connexion internet a été coupée, la caméra en direct s'est arrêtée. Un fond calme la remplace."}
TXT["exiting"] = {"en": "Putting Windows back exactly as it was before Glassy...", "fa": "در حال برگرداندن ویندوز به حالت قبل از Glassy...",
                  "tr": "Windows, Glassy'den önceki haline döndürülüyor...", "ar": "جارٍ إعادة ويندوز كما كان قبل Glassy...",
                  "az": "Windows Glassy-dən əvvəlki halına qaytarılır...", "es": "Devolviendo Windows a como estaba antes de Glassy...",
                  "it": "Riporto Windows com'era prima di Glassy...", "pt": "Voltando o Windows ao que era antes do Glassy...",
                  "de": "Windows wird wie vor Glassy wiederhergestellt...", "fr": "Windows revient à son état d'avant Glassy..."}
LANG_IDS = {0x29: "fa", 0x1F: "tr", 0x01: "ar", 0x2C: "az", 0x0A: "es", 0x10: "it", 0x16: "pt", 0x07: "de", 0x0C: "fr"}


def L(key):
    lang = load_settings().get("lang") or "en"
    return TXT[key].get(lang) or TXT[key]["en"]

def start_wall(api, name):
    args = [sys.executable, "--wall", name] if FROZEN else [sys.executable, os.path.join(ROOT, "wall.py"), name]
    api._wall_proc = subprocess.Popen(args, creationflags=CREATE_NO_WINDOW)


def start_widgets():
    """Glassy's desktop widgets run in their own process (Glassify.exe --widgets); it quits when none are left."""
    import widgets
    if widgets.is_running() or not widgets.load_list():
        return
    args = [sys.executable, "--widgets"] if FROZEN else [sys.executable, os.path.join(ROOT, "widgets.py")]
    subprocess.Popen(args, creationflags=CREATE_NO_WINDOW)


def start_dock(api):
    args = [sys.executable, "--dock"] if FROZEN else [sys.executable, os.path.join(ROOT, "dock.py")]
    api._dock_proc = subprocess.Popen(args, creationflags=CREATE_NO_WINDOW)


def toggle_safe_gpu(api):
    """Tray menu: switch compatibility display mode on or off; Glassy restarts to use it."""
    s = load_settings()
    s["gpuOff"] = not SAFE_GPU
    s.pop("renderCheck", None)
    api.save_settings(s)
    renderguard.restart(api, ["--safe-gpu"] if s["gpuOff"] else [], release_app_mutex, api.log)


def release_app_mutex():
    global _app_mutex
    if _app_mutex:
        ctypes.windll.kernel32.CloseHandle(_app_mutex)
        _app_mutex = None


_app_mutex = None


def start_tray(api, window):
    """Icon next to the clock: open, pause/resume automatic mode, restore, quit."""
    try:
        import pystray
        from PIL import Image
    except Exception:
        return None
    icon_img = Image.open(os.path.join(RES, "ui", "img", "logo.png"))
    T = (lambda en, f, key: L(key))

    def show(*_):
        window.show()
        window.restore()

    menu = pystray.Menu(
        pystray.MenuItem(T("Open Glassify", "", "open"), show, default=True),
        pystray.MenuItem(T("", "", "pause"), lambda *_: api.set_paused(not api.is_paused()),
                         checked=lambda item: api.is_paused()),
        pystray.MenuItem(T("", "", "autostart"), lambda *_: api.set_autostart(not api.get_autostart()),
                         checked=lambda item: api.get_autostart()),
        pystray.MenuItem(lambda item: T("", "", "update") + (api._updater.ready["version"] if api._updater and api._updater.ready else ""),
                         lambda *_: api.install_update(), visible=lambda item: bool(api._updater and api._updater.ready)),
        pystray.MenuItem(lambda item: renderguard.TXT["safe"].get(load_settings().get("lang") or "en") or renderguard.TXT["safe"]["en"],
                         lambda *_: toggle_safe_gpu(api), checked=lambda item: SAFE_GPU),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(T("", "", "restore"), lambda *_: (show(), api.run("restore"))),
        pystray.MenuItem(T("", "", "quit"), lambda *_: api.quit()),
    )
    tray = pystray.Icon("Glassify", icon_img, "Glassy", menu)
    tray.run_detached()
    return tray


def make_glass(window):
    """Dark frame and rounded corners (Windows 11). The glass itself is drawn by the page (glassBackdrop in app.js):
    Windows' own acrylic turns grey whenever another window is in front, and washes out see-through web pages."""
    try:
        hwnd = window.native.Handle.ToInt32()
        dwm = ctypes.windll.dwmapi
        dark = ctypes.c_int(1)
        dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), 4)          # immersive dark mode
        corner = ctypes.c_int(2)
        dwm.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner), 4)       # rounded corners
    except Exception as e:
        print("glass frame:", e)

def has_webview2():
    keys = [(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}")]
    for hive, sub in keys:
        try:
            v = winreg.QueryValueEx(winreg.OpenKey(hive, sub), "pv")[0]
            if v and v != "0.0.0.0":
                return True
        except OSError:
            pass
    return False


def main():
    if "--selftest-radio" in sys.argv:  # CI: the Bluetooth / Wi-Fi / airplane panel's Windows calls work in the built exe
        import dock
        out = []
        for name, fn in (("radios", dock.radios), ("bt", dock.bt_devices), ("air", dock.airplane)):
            try:
                out.append("%s ok %r" % (name, fn()))
            except Exception as e:
                out.append("%s error %r" % (name, e))
        with open(os.path.join(DATA, "selftest.log"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))
        return
    if "--dock" in sys.argv:          # the same exe runs Glassify's own taskbar
        import dock
        dock.main()
        return
    if "--widgets" in sys.argv:       # ...and the desktop widgets
        import widgets
        widgets.main()
        return
    if "--wall" in sys.argv:          # ...and the animated wallpaper
        import wall
        i = sys.argv.index("--wall")
        wall.main(sys.argv[i + 1] if len(sys.argv) > i + 1 else "aurora")
        return
    # one Glassify window only: a second start (desktop icon, Start menu, the taskbar's right-click) just brings
    # the running window to the front instead of opening another, empty one
    global _app_mutex
    _app_mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "Local\\GlassifyApp")
    if ctypes.windll.kernel32.GetLastError() == 183:
        if "--tray" not in sys.argv:
            os.makedirs(DATA, exist_ok=True)
            open(os.path.join(DATA, "show.request"), "w").close()
        return
    if not has_webview2():
        # the window is drawn with Microsoft Edge WebView2 (built into Windows 11); without it the UI can't render
        ctypes.windll.user32.MessageBoxW(None, "Glassy needs the Microsoft Edge WebView2 Runtime. The download page will open now.", "Glassy", 0x40)
        os.startfile("https://go.microsoft.com/fwlink/p/?LinkId=2124703")
        return
    global SAFE_GPU
    SAFE_GPU = "--safe-gpu" in sys.argv or bool(load_settings().get("gpuOff"))
    storage = renderguard.prepare(SAFE_GPU, DATA)
    api = Api()
    win = webview.create_window(
        "Glassy", os.path.join(RES, "ui", "index.html"), js_api=api,
        width=1280, height=820, min_size=(1060, 700), frameless=True, easy_drag=False,
        transparent=False, background_color="#10121E",
    )
    api._window = win
    hidden = "--tray" in sys.argv
    s = load_settings()
    if "autostart" not in json.load(open(SETTINGS, encoding="utf-8")) if os.path.exists(SETTINGS) else True:
        api.set_autostart(True)       # on by default; the user can switch it off in Settings or the tray menu

    def on_shown():
        make_glass(win)
        if hidden:
            win.hide()

    def on_closing():
        if api._tray and not api._quitting:
            win.hide()
            return False
        return True

    win.events.shown += on_shown
    def on_restored():
        # a see-through window can come back from the taskbar blank (white) until it is redrawn: nudge it
        try:
            import time
            from System import Action
            time.sleep(0.05)
            form = win.native
            wv = form.browser.webview

            def redraw():
                wv.Visible = False                  # re-attaches the web view to the window: it paints again at once
                wv.Visible = True
                wv.Focus()
            form.Invoke(Action(redraw))
            win.evaluate_js("document.body.style.transform='translateZ(0)';requestAnimationFrame(()=>document.body.style.transform='')")
        except Exception:
            pass
    win.events.restored += on_restored
    win.events.closing += on_closing

    def watch_show():                       # another start asked us to come to the front
        import time
        req = os.path.join(DATA, "show.request")
        while True:
            time.sleep(0.4)
            if os.path.exists(os.path.join(DATA, "quit.request")):      # "Quit" without the tray menu (tests, scripts)
                try:
                    os.remove(os.path.join(DATA, "quit.request"))
                except OSError:
                    pass
                api.quit()
                return
            nreq = os.path.join(DATA, "notify.request")
            if os.path.exists(nreq):
                try:
                    os.remove(nreq)
                except OSError:
                    pass
                # the live camera lost the internet: it already switched to a calm background; say why
                api.notify("Glassy", L("liveoff"))
            if os.path.exists(req):
                try:
                    os.remove(req)
                except OSError:
                    pass
                try:
                    win.show(); win.restore()
                    h = win.native.Handle.ToInt32()
                    ctypes.windll.user32.keybd_event(0x12, 0, 0, 0); ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)
                    ctypes.windll.user32.SetForegroundWindow(h)
                except Exception:
                    pass
    threading.Thread(target=watch_show, daemon=True).start()
    # never an empty window that can't be closed: check the page really shows, else compatibility mode / help panel
    threading.Thread(target=renderguard.watch, daemon=True, args=(
        api, win, SAFE_GPU, "--render-retry" in sys.argv, DATA, load_settings, lambda s: api.save_settings(s),
        lambda: load_settings().get("lang"), release_app_mutex, api.log)).start()
    api._tray = start_tray(api, win)
    try:
        taskbar_tint(True)                    # closed from the tray last time: the theme colour comes back
    except Exception as e:
        api.log("tint: %s" % e)
    taskbar_icons(True)                       # ...and the glass icons of the pinned apps (versions before 1.2.3)
    threading.Thread(target=reapply_after_exit, args=(api,), daemon=True).start()   # closed with Exit: put the look back on
    import dock
    dock.restore_taskbar_if_needed()      # in case a dock was killed without cleaning up
    if load_settings().get("dock"):
        start_dock(api)
    try:
        start_widgets()
    except Exception as e:
        api.log("widgets: %s" % e)
    def _catalog():                         # new designs / categories / news, checked once a day in the background
        try:
            import catalog
            test = load_settings().get("catalogUrl", "")            # only for trying news/designs before publishing
            if test.startswith("http://127.0.0.1:"):
                catalog.refresh(base=test, force=True)
            else:
                catalog.refresh()
            told = set(load_settings().get("notifiedMessages") or [])
            lang = load_settings().get("lang") or "en"
            for m in api.get_messages():
                if m["id"] in told:
                    continue
                api.notify((m["title"].get(lang) or m["title"].get("en") or "Glassy"), (m["text"].get(lang) or m["text"].get("en") or ""))
                told.add(m["id"])
            s = load_settings(); s["notifiedMessages"] = list(told)[-200:]; api.save_settings(s)
            import time
            time.sleep(3)                                            # let the window load first
            api._js("window.showNews && showNews()")
        except Exception as e:
            api.log("catalog: %s" % e)
    threading.Thread(target=_catalog, daemon=True).start()
    try:                                    # an animated wallpaper the user picked comes back after sign-in
        bg = load_settings().get("background") or {}
        if bg.get("kind") in ("animated", "live"):
            import wall
            if not wall.is_running():
                start_wall(api, ("live:" + bg["value"]) if bg["kind"] == "live" else bg.get("value", "aurora"))
    except Exception:
        pass
    try:                                    # see-through Explorer windows and menus, if the user turned it on
        import glasswin
        st = load_settings()
        glasswin.start(st.get("winGlass", 0), st.get("menuGlass", 0))
    except Exception:
        pass
    api._updater = Updater(DATA, APP_VERSION, load_settings().get("updateUrl"), on_ready=api._on_update_ready, log=api.log)
    api._updater.start(enabled=lambda: load_settings().get("autoUpdate", True))
    if storage:
        os.makedirs(storage, exist_ok=True)
    webview.start(debug=("--debug" in sys.argv), gui="edgechromium", storage_path=storage)


if __name__ == "__main__":
    main()
