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

APP_VERSION = "1.0.0"
FROZEN = getattr(sys, "frozen", False)
ROOT = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.abspath(__file__))
RES = getattr(sys, "_MEIPASS", ROOT)
SCRIPTS = os.path.join(ROOT, "scripts")
DATA = os.path.join(os.environ["LOCALAPPDATA"], "Glassify")
SETTINGS = os.path.join(DATA, "settings.json")
PROFILES = os.path.join(RES, "profiles", "apps.json")
DEFAULTS = {
    "theme": "aurora", "accent": "#6E73FF", "lang": "", "material": "clear", "appStyle": "bubble", "iconOpacity": 100, "glyphColor": "#FFFFFF",
    "features": {"theme": True, "wallpaper": False, "system": True, "folders": True, "filetypes": True, "shortcuts": True,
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


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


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
        s["lang"] = "fa" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x29 else "en"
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
        }

    def save_settings(self, s):
        cur = load_settings()
        cur.update({k: v for k, v in s.items() if k != "features"})
        cur["features"].update(s.get("features", {}))
        with open(SETTINGS, "w", encoding="utf-8") as f:
            json.dump(cur, f, indent=2)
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
        with open(SETTINGS, "w", encoding="utf-8") as f:
            json.dump(s, f, indent=2)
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
        if action == "apps":   # just the app icons, no Explorer restart
            args += ["-Features", "shortcuts", "-NoRestart"]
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
            fa = load_settings().get("lang") == "fa"
            if ok:
                self.notify("Glassify", ("همه‌چیز برگشت." if action == "restore" else "تمام شد! ویندوزت شیشه‌ای شد.") if fa
                            else ("Everything is back." if action == "restore" else "Done! Windows is glass now."))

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
        return bool(self._dock_proc and self._dock_proc.poll() is None)

    def set_dock(self, on):
        s = load_settings(); s["dock"] = bool(on); self.save_settings(s)
        if on and not self.dock_running():
            start_dock(self)
        elif not on and self.dock_running():
            open(os.path.join(DATA, "dock.stop"), "w").close()      # the dock closes itself and gives the taskbar back
            try:
                self._dock_proc.wait(8)
            except Exception:
                self._dock_proc.kill()
                import dock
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
        fa = load_settings().get("lang") == "fa"
        self.notify("Glassify " + info["version"],
                    ("نسخهٔ جدید دانلود شد. برای نصب، Glassify را باز کن و «به‌روزرسانی» را بزن." if fa
                     else "A new version is downloaded. Open Glassify and click Update to install it."))
        self._js("window.onUpdateReady && onUpdateReady(%s)" % json.dumps(info["version"]))
        if self._tray:
            self._tray.update_menu()

    def quit(self):
        self._quitting = True
        if self.dock_running():
            self.set_dock(False)
            s = load_settings(); s["dock"] = True; self.save_settings(s)   # it comes back next time
        if self._tray:
            try:
                self._tray.stop()
            except Exception:
                pass
        self._window.destroy()


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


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


def start_dock(api):
    args = [sys.executable, "--dock"] if FROZEN else [sys.executable, os.path.join(ROOT, "dock.py")]
    api._dock_proc = subprocess.Popen(args, creationflags=CREATE_NO_WINDOW)


def start_tray(api, window):
    """Icon next to the clock: open, pause/resume automatic mode, restore, quit."""
    try:
        import pystray
        from PIL import Image
    except Exception:
        return None
    icon_img = Image.open(os.path.join(RES, "ui", "img", "logo.png"))
    fa = load_settings().get("lang") == "fa"
    T = (lambda en, f: f if fa else en)

    def show(*_):
        window.show()
        window.restore()

    menu = pystray.Menu(
        pystray.MenuItem(T("Open Glassify", "باز کردن Glassify"), show, default=True),
        pystray.MenuItem(T("Pause automatic mode", "توقف حالت خودکار"), lambda *_: api.set_paused(not api.is_paused()),
                         checked=lambda item: api.is_paused()),
        pystray.MenuItem(T("Start with Windows", "اجرا با ویندوز"), lambda *_: api.set_autostart(not api.get_autostart()),
                         checked=lambda item: api.get_autostart()),
        pystray.MenuItem(lambda item: T("Install update ", "نصب نسخهٔ ") + (api._updater.ready["version"] if api._updater and api._updater.ready else ""),
                         lambda *_: api.install_update(), visible=lambda item: bool(api._updater and api._updater.ready)),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(T("Restore everything", "برگرداندن همه‌چیز"), lambda *_: (show(), api.run("restore"))),
        pystray.MenuItem(T("Quit", "خروج"), lambda *_: api.quit()),
    )
    tray = pystray.Icon("Glassify", icon_img, "Glassify", menu)
    tray.run_detached()
    return tray


def make_glass(window):
    """Acrylic backdrop + dark frame behind the transparent web view (Windows 11)."""
    try:
        hwnd = window.native.Handle.ToInt32()
        dwm = ctypes.windll.dwmapi

        class MARGINS(ctypes.Structure):
            _fields_ = [("l", ctypes.c_int), ("r", ctypes.c_int), ("t", ctypes.c_int), ("b", ctypes.c_int)]

        dark = ctypes.c_int(1)
        dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), 4)          # immersive dark mode
        backdrop = ctypes.c_int(3)                                           # acrylic
        dwm.DwmSetWindowAttribute(hwnd, 38, ctypes.byref(backdrop), 4)
        corner = ctypes.c_int(2)
        dwm.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner), 4)       # rounded corners
        m = MARGINS(-1, -1, -1, -1)
        dwm.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(m))
    except Exception as e:
        print("glass backdrop:", e)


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
    if "--dock" in sys.argv:          # the same exe runs Glassify's own taskbar
        import dock
        dock.main()
        return
    if not has_webview2():
        # the window is drawn with Microsoft Edge WebView2 (built into Windows 11); without it the UI can't render
        ctypes.windll.user32.MessageBoxW(None, "Glassify needs the Microsoft Edge WebView2 Runtime. The download page will open now.", "Glassify", 0x40)
        os.startfile("https://go.microsoft.com/fwlink/p/?LinkId=2124703")
        return
    api = Api()
    win = webview.create_window(
        "Glassify", os.path.join(RES, "ui", "index.html"), js_api=api,
        width=1280, height=820, min_size=(1060, 700), frameless=True, easy_drag=False,
        transparent=True, background_color="#000000",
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
    win.events.closing += on_closing
    api._tray = start_tray(api, win)
    import dock
    dock.restore_taskbar_if_needed()      # in case a dock was killed without cleaning up
    if load_settings().get("dock"):
        start_dock(api)
    api._updater = Updater(DATA, APP_VERSION, load_settings().get("updateUrl"), on_ready=api._on_update_ready, log=api.log)
    api._updater.start(enabled=lambda: load_settings().get("autoUpdate", True))
    webview.start(debug=("--debug" in sys.argv), gui="edgechromium")


if __name__ == "__main__":
    main()
