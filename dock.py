"""Glassify Dock: Glassify's own taskbar (pinned apps + open windows), drawn in HTML so it can take any design.

Runs as its own window at the bottom of the screen. While it runs, the Windows taskbar is set to auto-hide;
it is put back exactly as it was when the dock closes.
"""
import base64
import ctypes
import ctypes.wintypes as wt
import hashlib
import json
import os
import subprocess
import sys
import threading

import webview

FROZEN = getattr(sys, "frozen", False)
ROOT = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.abspath(__file__))
RES = getattr(sys, "_MEIPASS", ROOT)
DATA = os.path.join(os.environ["LOCALAPPDATA"], "Glassify")
ICONS = os.path.join(DATA, "dock-icons")
SETTINGS = os.path.join(DATA, "settings.json")
PINS = os.path.join(os.environ["APPDATA"], r"Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar")
CREATE_NO_WINDOW = 0x08000000
os.makedirs(ICONS, exist_ok=True)

u32 = ctypes.windll.user32
k32 = ctypes.windll.kernel32
dwm = ctypes.windll.dwmapi
shell32 = ctypes.windll.shell32


# ------------------------------------------------------------------ Windows taskbar auto-hide
class APPBARDATA(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("hWnd", wt.HWND), ("uCallbackMessage", wt.UINT), ("uEdge", wt.UINT),
                ("rc", wt.RECT), ("lParam", wt.LPARAM)]


ABM_GETSTATE, ABM_SETSTATE, ABS_AUTOHIDE, ABS_ALWAYSONTOP = 4, 10, 1, 2


def taskbar_state():
    abd = APPBARDATA(cbSize=ctypes.sizeof(APPBARDATA))
    return shell32.SHAppBarMessage(ABM_GETSTATE, ctypes.byref(abd))


def set_taskbar_state(state):
    abd = APPBARDATA(cbSize=ctypes.sizeof(APPBARDATA), hWnd=u32.FindWindowW("Shell_TrayWnd", None), lParam=state)
    shell32.SHAppBarMessage(ABM_SETSTATE, ctypes.byref(abd))


# ------------------------------------------------------------------ open windows
EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
GWL_EXSTYLE, WS_EX_TOOLWINDOW, WS_EX_APPWINDOW = -20, 0x80, 0x40000


def _exe_of(hwnd):
    pid = wt.DWORD()
    u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    h = k32.OpenProcess(0x1000, False, pid.value)          # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        n = wt.DWORD(1024)
        return buf.value if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)) else ""
    finally:
        k32.CloseHandle(h)


def _cloaked(hwnd):
    v = ctypes.c_int(0)
    dwm.DwmGetWindowAttribute(hwnd, 14, ctypes.byref(v), 4)  # DWMWA_CLOAKED
    return v.value != 0


def open_windows(own):
    out = []

    def cb(h, _):
        if h in own or not u32.IsWindowVisible(h) or u32.GetWindow(h, 4) or _cloaked(h):   # GW_OWNER
            return True
        ex = u32.GetWindowLongW(h, GWL_EXSTYLE)
        if ex & WS_EX_TOOLWINDOW and not ex & WS_EX_APPWINDOW:
            return True
        n = u32.GetWindowTextLengthW(h)
        if n == 0:
            return True
        t = ctypes.create_unicode_buffer(n + 1)
        u32.GetWindowTextW(h, t, n + 1)
        exe = _exe_of(h)
        if exe.lower().endswith(("\\explorer.exe",)) and t.value in ("Program Manager",):
            return True
        out.append({"hwnd": int(h), "title": t.value, "exe": exe, "min": bool(u32.IsIconic(h))})
        return True

    u32.EnumWindows(EnumProc(cb), 0)
    return out


def activate(hwnd):
    hwnd = wt.HWND(hwnd)
    if u32.GetForegroundWindow() == hwnd.value and not u32.IsIconic(hwnd):
        u32.ShowWindow(hwnd, 6)                               # SW_MINIMIZE
        return
    if u32.IsIconic(hwnd):
        u32.ShowWindow(hwnd, 9)                               # SW_RESTORE
    u32.keybd_event(0x12, 0, 0, 0); u32.keybd_event(0x12, 0, 2, 0)   # lets us take the foreground
    u32.SetForegroundWindow(hwnd)


# ------------------------------------------------------------------ icons (rendered once, cached)
def icon_urls(paths):
    """{path: data-url} for exe/lnk paths; new ones are grabbed in one PowerShell call."""
    want = {p: os.path.join(ICONS, hashlib.md5(p.lower().encode()).hexdigest() + ".png") for p in paths if p}
    missing = [(p, f) for p, f in want.items() if not os.path.exists(f)]
    if missing:
        grab = os.path.join(ROOT, "scripts", "IconGrab.cs")
        lst = os.path.join(ICONS, "todo-%s.txt" % os.urandom(6).hex())
        with open(lst, "w", encoding="utf-8") as f:
            f.write("\n".join("%s|%s" % pf for pf in missing))
        ps = ("Add-Type -ReferencedAssemblies System.Drawing -Path '%s'; Get-Content -LiteralPath '%s' -Encoding UTF8 | "
              "ForEach-Object { $a = $_.Split('|'); [void][IconGrab]::Save($a[0], $a[1], 256) }") % (grab, lst)
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], creationflags=CREATE_NO_WINDOW, timeout=120)
        try:
            os.remove(lst)
        except OSError:
            pass
    out = {}
    for p, f in want.items():
        if os.path.exists(f):
            with open(f, "rb") as fh:
                out[p] = "data:image/png;base64," + base64.b64encode(fh.read()).decode()
    return out


def lnk_target(lnk):
    try:
        import pythoncom  # noqa: F401  (not required)
    except Exception:
        pass
    ps = "(New-Object -ComObject WScript.Shell).CreateShortcut('%s').TargetPath" % lnk.replace("'", "''")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, creationflags=CREATE_NO_WINDOW)
    return r.stdout.strip()


def load_settings():
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


class DockApi:
    def __init__(self):
        self._window = None
        self._pins = None
        self._own = set()

    def settings(self):
        s = load_settings()
        return {"style": s.get("dockStyle", "crystal"), "opacity": s.get("dockOpacity", 35), "size": s.get("dockSize", 48),
                "lang": s.get("lang", "en"), "accent": s.get("accent", "#6E73FF"), "blur": bool(s.get("dockBlur", False))}

    def pins(self):
        """Apps pinned to the Windows taskbar, in one PowerShell call (name, shortcut, target)."""
        if self._pins is None:
            ps = ("$ws = New-Object -ComObject WScript.Shell; @(Get-ChildItem -LiteralPath '%s' -Filter *.lnk | Sort-Object Name | "
                  "ForEach-Object { [pscustomobject]@{ name = $_.BaseName; lnk = $_.FullName; target = $ws.CreateShortcut($_.FullName).TargetPath } }) | ConvertTo-Json -Compress") % PINS
            try:
                r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + ps],
                                   capture_output=True, creationflags=CREATE_NO_WINDOW, timeout=60)
                data = json.loads(r.stdout.decode("utf-8") or "[]")
                self._pins = data if isinstance(data, list) else [data]
            except Exception:
                self._pins = []
        return self._pins

    def state(self):
        """Pinned apps + open windows, grouped by program, with icons."""
        pins = self.pins()
        wins = open_windows(self._own)
        urls = icon_urls([p["lnk"] for p in pins] + list({w["exe"] for w in wins}))
        apps, by_exe = [], {}
        for p in pins:
            a = {"name": p["name"], "lnk": p["lnk"], "exe": p["target"], "icon": urls.get(p["lnk"], ""), "windows": [], "pinned": True}
            apps.append(a)
            if p["target"]:
                by_exe[p["target"].lower()] = a
        for w in wins:
            a = by_exe.get(w["exe"].lower())
            if not a:
                a = {"name": os.path.splitext(os.path.basename(w["exe"]))[0] or w["title"], "lnk": "", "exe": w["exe"],
                     "icon": urls.get(w["exe"], ""), "windows": [], "pinned": False}
                apps.append(a)
                by_exe[w["exe"].lower()] = a
            a["windows"].append({"hwnd": w["hwnd"], "title": w["title"], "min": w["min"]})
        fg = u32.GetForegroundWindow()
        for a in apps:
            a["active"] = any(w["hwnd"] == fg for w in a["windows"])
        return apps

    def click(self, app):
        if app.get("windows"):
            activate(app["windows"][0]["hwnd"])
        elif app.get("lnk"):
            os.startfile(app["lnk"])
        elif app.get("exe"):
            os.startfile(app["exe"])

    def start(self):
        u32.keybd_event(0x5B, 0, 0, 0); u32.keybd_event(0x5B, 0, 2, 0)   # Windows key: open Start

    def open_glassify(self):
        exe = os.path.join(ROOT, "Glassify.exe")
        os.startfile(exe if os.path.exists(exe) else sys.executable)

    def set_region(self, x, y, w, h, r):
        """Only the dock itself takes mouse clicks; the rest of the strip passes them to the windows behind."""
        try:
            hwnd = self._window.native.Handle.ToInt32()
            rgn = ctypes.windll.gdi32.CreateRoundRectRgn(int(x), int(y), int(x + w) + 1, int(y + h) + 1, int(r), int(r))
            u32.SetWindowRgn(hwnd, rgn, True)
        except Exception as e:
            print("region:", e)
        return True

    def set_blur(self, on):
        try:
            set_accent(self._window.native.Handle.ToInt32(), bool(on))
        except Exception:
            pass
        return True

    def save(self, key, value):
        s = load_settings()
        s[key] = value
        with open(SETTINGS, "w", encoding="utf-8") as f:
            json.dump(s, f, indent=2)
        return True


class ACCENT(ctypes.Structure):
    _fields_ = [("state", ctypes.c_int), ("flags", ctypes.c_int), ("color", ctypes.c_uint), ("anim", ctypes.c_int)]


class WCAD(ctypes.Structure):
    _fields_ = [("attr", ctypes.c_int), ("data", ctypes.c_void_p), ("size", ctypes.c_size_t)]


def set_accent(hwnd, blur):
    """Our own window only: fully see-through (clear glass) or blurred (frosted glass) behind the dock."""
    acc = ACCENT(4 if blur else 2, 2, 0x01000000 if blur else 0x00000000, 0)   # 4 = acrylic blur, 2 = transparent
    data = WCAD(19, ctypes.cast(ctypes.pointer(acc), ctypes.c_void_p), ctypes.sizeof(acc))   # WCA_ACCENT_POLICY
    u32.SetWindowCompositionAttribute(hwnd, ctypes.byref(data))


def place(window, height):
    sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
    window.resize(sw, height)
    window.move(0, sh - height)


STATE_FILE = os.path.join(DATA, "dock-taskbar.json")
STOP_FILE = os.path.join(DATA, "dock.stop")


def restore_taskbar_if_needed():
    """Called by Glassify at start: if a dock died without cleaning up, give the Windows taskbar back."""
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            st = json.load(f)["state"]
        set_taskbar_state(st)
        os.remove(STATE_FILE)
        return True
    except Exception:
        return False


def main():
    api = DockApi()
    try:
        os.remove(STOP_FILE)
    except OSError:
        pass
    height = 150
    win = webview.create_window("Glassify Dock", os.path.join(RES, "ui", "dock.html"), js_api=api,
                                width=1200, height=height, frameless=True, transparent=True, on_top=True,
                                easy_drag=False, background_color="#000000", focus=False)
    api._window = win
    if os.path.exists(STATE_FILE):            # a previous dock did not close cleanly: keep its original value
        with open(STATE_FILE, encoding="utf-8") as f:
            before = json.load(f)["state"]
    else:
        before = taskbar_state()
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"state": before}, f)

    def watch_stop():
        import time
        while True:
            time.sleep(0.7)
            if os.path.exists(STOP_FILE):
                try:
                    os.remove(STOP_FILE)
                except OSError:
                    pass
                win.destroy()
                return

    threading.Thread(target=watch_stop, daemon=True).start()

    def shown():
        place(win, height)
        try:
            h = win.native.Handle.ToInt32()
            api._own.add(h)
            ex = u32.GetWindowLongW(h, GWL_EXSTYLE)
            u32.SetWindowLongW(h, GWL_EXSTYLE, (ex | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW)   # not in Alt+Tab
            # see-through window: the glass is drawn by the page itself
            class MARGINS(ctypes.Structure):
                _fields_ = [("l", ctypes.c_int), ("r", ctypes.c_int), ("t", ctypes.c_int), ("b", ctypes.c_int)]
            dwm.DwmExtendFrameIntoClientArea(h, ctypes.byref(MARGINS(-1, -1, -1, -1)))
            set_accent(h, load_settings().get("dockBlur", False))
            # pywebview leaves the form's light grey behind the transparent page; black + extended frame = see-through
            from System import Action
            from System.Drawing import Color
            form = win.native
            form.Invoke(Action(lambda: setattr(form, "BackColor", Color.Black)))
            corner = ctypes.c_int(1)                                   # no rounded window corners
            dwm.DwmSetWindowAttribute(h, 33, ctypes.byref(corner), 4)
        except Exception:
            pass
        set_taskbar_state((before | ABS_AUTOHIDE))

    def closing():
        set_taskbar_state(before)       # the Windows taskbar comes back exactly as it was
        try:
            os.remove(STATE_FILE)
        except OSError:
            pass
        return True

    win.events.shown += shown
    win.events.closing += closing
    try:
        webview.start(gui="edgechromium", debug="--debug" in sys.argv)
    finally:
        set_taskbar_state(before)
        try:
            os.remove(STATE_FILE)
        except OSError:
            pass


if __name__ == "__main__":
    main()
