"""Glassify animated wallpaper: a page drawn behind the desktop icons (Glassify.exe --wall <name|file>).

It uses the same trick as other live-wallpaper apps, without injecting anything: Progman is asked to create the
WorkerW layer that sits between the wallpaper and the icons, and our window becomes its child. When a program
covers the whole screen (a game, a full-screen video) or the PC runs on battery saver, the animation pauses.
Closing this process gives the normal wallpaper back at once.
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import sys
import threading
import time

import webview

FROZEN = getattr(sys, "frozen", False)
ROOT = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.abspath(__file__))
RES = getattr(sys, "_MEIPASS", ROOT)
DATA = os.path.join(os.environ["LOCALAPPDATA"], "Glassify")
STOP_FILE = os.path.join(DATA, "wall.stop")
SWITCH_FILE = os.path.join(DATA, "wall.switch")
# keep playing behind the icons: Chromium would otherwise treat the wallpaper (covered by other windows) as hidden
# and pause videos and animations after a moment
os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = ("--disable-features=CalculateNativeWinOcclusion "
                                                       "--disable-backgrounding-occluded-windows --disable-renderer-backgrounding "
                                                       "--disable-background-timer-throttling --autoplay-policy=no-user-gesture-required")
u32 = ctypes.windll.user32
k32 = ctypes.windll.kernel32
EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
MUTEX = "Local\\GlassifyWall"


def is_running():
    h = k32.OpenMutexW(0x00100000, False, MUTEX)
    if h:
        k32.CloseHandle(h)
        return True
    return False


def workerw():
    """The WorkerW window behind the desktop icons (created on request by Progman)."""
    progman = u32.FindWindowW("Progman", None)
    res = wt.DWORD()
    u32.SendMessageTimeoutW(progman, 0x052C, 0xD, 0x1, 0, 1000, ctypes.byref(res))
    found = []

    def each(h, _):
        if u32.FindWindowExW(h, None, "SHELLDLL_DefView", None):
            w = u32.FindWindowExW(None, h, "WorkerW", None)
            if w:
                found.append(w)
        return True

    u32.EnumWindows(EnumProc(each), 0)
    if found:
        return found[0]
    # Windows 11 24H2+: the layer is a child of Progman
    return u32.FindWindowExW(progman, None, "WorkerW", None) or progman


def covered():
    """True while the foreground window fills its whole screen (games, full-screen video)."""
    fg = u32.GetForegroundWindow()
    if not fg:
        return False
    cls = ctypes.create_unicode_buffer(64)
    u32.GetClassNameW(fg, cls, 64)
    if cls.value in ("Progman", "WorkerW", "Shell_TrayWnd"):
        return False
    r = wt.RECT()
    u32.GetWindowRect(fg, ctypes.byref(r))
    return r.left <= 0 and r.top <= 0 and r.right >= u32.GetSystemMetrics(0) and r.bottom >= u32.GetSystemMetrics(1)


def saver_on():
    class SPS(ctypes.Structure):
        _fields_ = [("ac", ctypes.c_byte), ("flag", ctypes.c_byte), ("pct", ctypes.c_byte), ("saver", ctypes.c_byte), ("life", wt.DWORD), ("full", wt.DWORD)]
    s = SPS()
    return bool(k32.GetSystemPowerStatus(ctypes.byref(s)) and s.saver)


MEDIA = os.path.join(DATA, "backgrounds")
PLAYER = """<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;height:100%;overflow:hidden;background:#000}
video,img{position:fixed;inset:0;width:100vw;height:100vh;object-fit:cover}</style></head><body><script>
const f = __FILE__, vid = /\\.(mp4|webm|mkv|mov)$/i.test(f);
const el = document.createElement(vid ? 'video' : 'img');
if (vid) { el.muted = true; el.loop = true; el.autoplay = true; el.playsInline = true; }
el.src = encodeURIComponent(f); document.body.appendChild(el);
let want = true;
window.pause = p => { want = !p; if (vid) p ? el.pause() : el.play(); };
// if Windows/Chromium pauses the video by itself (window covered, focus moved), start it again
if (vid) setInterval(() => { if (want && el.paused) el.play().catch(() => {}); }, 1000);
</script></body></html>"""


LIVE = """<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;height:100%;overflow:hidden;background:#000}
#cam{position:fixed;left:50%;top:50%;width:177.78vh;height:56.25vw;min-width:100vw;min-height:100vh;transform:translate(-50%,-50%);border:0;pointer-events:none}
#calm{position:fixed;inset:0;display:none;background:linear-gradient(120deg,#16113a,#2a1a5e,#0d3a5a,#16113a);background-size:400% 400%;animation:a 30s ease infinite}
@keyframes a{50%{background-position:100% 50%}}</style></head><body>
<iframe id="cam" allow="autoplay; encrypted-media" src="https://www.youtube-nocookie.com/embed/__ID__?autoplay=1&mute=1&controls=0&playsinline=1&rel=0&iv_load_policy=3&disablekb=1&modestbranding=1&loop=1&playlist=__ID__"></iframe>
<div id="calm"></div><script>
// the internet went away: switch to a calm local background and let Glassify tell the user
let lost = false;
function goCalm() { if (lost) return; lost = true; document.getElementById('cam').remove(); document.getElementById('calm').style.display = 'block';
  const tell = () => window.pywebview && pywebview.api ? pywebview.api.lost() : setTimeout(tell, 300); tell(); }
addEventListener('offline', goCalm);
setInterval(() => { if (!navigator.onLine) goCalm(); }, 5000);
window.pause = p => {};
</script></body></html>"""


def page_for(arg):
    """Our own scenes live in ui/wall/<name>.html. A video or picture (the user's own, or one downloaded from the
    Backgrounds page) is played by a small page that sits next to it in %LOCALAPPDATA%\\Glassify\\backgrounds,
    so the built-in web server can serve both."""
    if arg.startswith("https://"):                   # an online video saved by its address: use the downloaded copy
        import hashlib
        arg = os.path.join(MEDIA, "v-" + hashlib.md5(arg.encode()).hexdigest()[:16] + ".webm")
    if arg.lower().endswith((".mp4", ".webm", ".mkv", ".mov", ".gif", ".jpg", ".jpeg", ".png", ".webp")) and os.path.isfile(arg):
        os.makedirs(MEDIA, exist_ok=True)
        src = os.path.abspath(arg)
        if os.path.dirname(src).lower() != os.path.abspath(MEDIA).lower():
            import shutil
            dst = os.path.join(MEDIA, os.path.basename(src))
            if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(src):
                shutil.copyfile(src, dst)
            src = dst
        page = os.path.join(MEDIA, "player.html")
        _write(page, PLAYER.replace("__FILE__", json.dumps(os.path.basename(src))))
        return page, ""
    if arg.startswith("live:"):                      # a live camera (YouTube embed, muted, no controls)
        vid = "".join(c for c in arg[5:] if c.isalnum() or c in "-_")[:11]
        os.makedirs(MEDIA, exist_ok=True)
        page = os.path.join(MEDIA, "live.html")
        _write(page, LIVE.replace("__ID__", vid))
        return page, ""
    # our own scenes are copied next to the others, so every background is served from one folder and the
    # running wallpaper can switch to another one in place (no flash of the old picture in between)
    name = "".join(c for c in arg if c.isalnum() or c in "-_") or "aurora"
    os.makedirs(MEDIA, exist_ok=True)
    src_dir = os.path.join(RES, "ui", "wall")
    for fn in ("wall.js", name + ".html"):
        s = os.path.join(src_dir, fn)
        if os.path.isfile(s):
            with open(s, encoding="utf-8") as fh:
                _write(os.path.join(MEDIA, fn), fh.read())
    return os.path.join(MEDIA, name + ".html"), ""


def _write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class WallApi:
    def __init__(self, media):
        self._media = media

    def lost(self):
        """The live camera lost the internet: Glassify shows a notification and the setting falls back."""
        try:
            with open(os.path.join(DATA, "notify.request"), "w", encoding="utf-8") as fh:
                fh.write("live-offline")
        except OSError:
            pass
        return True

    def media(self):
        """The user's own file for the player page, as a file:// URL."""
        return ("file:///" + self._media.replace("\\", "/")) if self._media else ""


def main(arg):
    global _mutex
    _mutex = k32.CreateMutexW(None, False, MUTEX)
    if k32.GetLastError() == 183:
        return
    try:
        os.remove(STOP_FILE)
    except OSError:
        pass
    page, media = page_for(arg)
    sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
    win = webview.create_window("Glassify Wallpaper", page, js_api=WallApi(media), width=sw, height=sh, x=0, y=0,
                                frameless=True, easy_drag=False, focus=False, background_color="#000000")

    def shown():
        try:
            h = win.native.Handle.ToInt32()
            u32.SetParent(h, workerw())
            u32.SetWindowPos(h, 0, 0, 0, sw, sh, 0x0010 | 0x0004)    # NOACTIVATE | NOZORDER
        except Exception as e:
            print("wall:", e)

        def watch():
            paused = None
            while True:
                time.sleep(0.4)
                if os.path.exists(STOP_FILE):
                    try:
                        os.remove(STOP_FILE)
                    except OSError:
                        pass
                    win.destroy()
                    return
                if os.path.exists(SWITCH_FILE):                 # another background was picked: change in place
                    try:
                        with open(SWITCH_FILE, encoding="utf-8") as fh:
                            nxt = fh.read().strip()
                        os.remove(SWITCH_FILE)
                        pg, _ = page_for(nxt)
                        win.evaluate_js("location.replace(%s)" % json.dumps(os.path.basename(pg) + "?t=%d" % int(time.time() * 1000)))
                        paused = None
                    except Exception as e:
                        print("switch:", e)
                p = covered() or saver_on()
                if p != paused:
                    paused = p
                    try:
                        win.evaluate_js("window.pause && pause(%s)" % json.dumps(p))
                    except Exception:
                        pass
        threading.Thread(target=watch, daemon=True).start()

    win.events.shown += shown
    webview.start(gui="edgechromium")
    # repaint the user's own wallpaper (set the SAME path again; never NULL or "", those would change it)
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop")
        cur = winreg.QueryValueEx(k, "WallPaper")[0]
        if cur and os.path.exists(cur):
            u32.SystemParametersInfoW(0x0014, 0, cur, 0x0)
    except Exception:
        pass


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "aurora")
