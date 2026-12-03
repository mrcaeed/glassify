"""Keeps Glassy's window from ever being an empty box that can't be closed.

The window is frameless: its title bar, close button and every page are drawn by Microsoft Edge WebView2.
On some PCs (old or unusual graphics drivers, a broken WebView2 Runtime) WebView2 starts but draws nothing,
and the user is left with a dark panel and no way to close it. This module:

  * watches the start: the page must report in (ui_ready) and something must really be on the screen;
  * on the first failure switches to compatibility mode (WebView2 without the graphics card, own profile
    folder) and restarts Glassy once by itself;
  * if that fails too, draws a plain Windows panel inside the window, with what went wrong, ways to fix it,
    and a working Close button.
"""
import ctypes
import ctypes.wintypes as wt
import logging
import os
import subprocess
import sys
import threading
import time

SAFE_ARGS = "--disable-features=ElasticOverscroll --disable-gpu --disable-gpu-compositing"
WEBVIEW2_URL = "https://go.microsoft.com/fwlink/p/?LinkId=2124703"
UI_TIMEOUT = 25          # seconds the page gets to load once the window is on screen

_errors = []             # warnings/errors from pywebview (e.g. "WebView2 initialization failed ...")

TXT = {
    "title": {"en": "Glassy couldn't draw its window", "fa": "Glassy نتوانست پنجره‌اش را نمایش دهد",
              "tr": "Glassy penceresini çizemedi", "ar": "تعذّر على Glassy عرض نافذته", "az": "Glassy pəncərəsini göstərə bilmədi",
              "es": "Glassy no pudo dibujar su ventana", "it": "Glassy non è riuscito a disegnare la finestra",
              "pt": "O Glassy não conseguiu desenhar a janela", "de": "Glassy konnte sein Fenster nicht anzeigen",
              "fr": "Glassy n'a pas pu afficher sa fenêtre"},
    "body": {"en": "The Microsoft Edge WebView2 Runtime or the display driver on this PC did not start correctly, so the window stayed empty. "
                   "Glassy already tried its compatibility mode. Repairing WebView2 or updating Windows usually fixes it.",
             "fa": "Microsoft Edge WebView2 یا درایور گرافیک این کامپیوتر درست اجرا نشد و پنجره خالی ماند. "
                   "Glassy حالت سازگار را هم امتحان کرد. معمولاً تعمیر WebView2 یا به‌روزرسانی ویندوز مشکل را حل می‌کند.",
             "tr": "Bu bilgisayardaki Microsoft Edge WebView2 veya ekran sürücüsü düzgün başlamadı, pencere boş kaldı. "
                   "Glassy uyumluluk modunu da denedi. WebView2'yi onarmak veya Windows'u güncellemek genellikle sorunu çözer.",
             "ar": "لم يعمل Microsoft Edge WebView2 أو برنامج تشغيل الشاشة على هذا الكمبيوتر بشكل صحيح، فبقيت النافذة فارغة. "
                   "جرّب Glassy وضع التوافق أيضًا. عادةً يحل إصلاح WebView2 أو تحديث ويندوز المشكلة.",
             "az": "Bu kompüterdə Microsoft Edge WebView2 və ya ekran drayveri düzgün başlamadı, pəncərə boş qaldı. "
                   "Glassy uyğunluq rejimini də sınadı. WebView2-ni bərpa etmək və ya Windows-u yeniləmək adətən problemi həll edir.",
             "es": "Microsoft Edge WebView2 o el controlador de pantalla de este PC no se iniciaron bien y la ventana quedó vacía. "
                   "Glassy ya probó su modo de compatibilidad. Reparar WebView2 o actualizar Windows suele solucionarlo.",
             "it": "Microsoft Edge WebView2 o il driver video di questo PC non si sono avviati correttamente e la finestra è rimasta vuota. "
                   "Glassy ha già provato la modalità di compatibilità. Riparare WebView2 o aggiornare Windows di solito risolve.",
             "pt": "O Microsoft Edge WebView2 ou o driver de vídeo deste PC não iniciou corretamente e a janela ficou vazia. "
                   "O Glassy já tentou o modo de compatibilidade. Reparar o WebView2 ou atualizar o Windows costuma resolver.",
             "de": "Microsoft Edge WebView2 oder der Grafiktreiber dieses PCs ist nicht richtig gestartet, das Fenster blieb leer. "
                   "Glassy hat den Kompatibilitätsmodus schon versucht. WebView2 reparieren oder Windows aktualisieren hilft meistens.",
             "fr": "Microsoft Edge WebView2 ou le pilote graphique de ce PC n'a pas démarré correctement et la fenêtre est restée vide. "
                   "Glassy a déjà essayé son mode de compatibilité. Réparer WebView2 ou mettre à jour Windows règle généralement le problème."},
    "repair": {"en": "Repair WebView2", "fa": "تعمیر WebView2", "tr": "WebView2'yi onar", "ar": "إصلاح WebView2", "az": "WebView2-ni bərpa et",
               "es": "Reparar WebView2", "it": "Ripara WebView2", "pt": "Reparar WebView2", "de": "WebView2 reparieren", "fr": "Réparer WebView2"},
    "winupd": {"en": "Windows Update", "fa": "به‌روزرسانی ویندوز", "tr": "Windows Update", "ar": "تحديث ويندوز", "az": "Windows Update",
               "es": "Windows Update", "it": "Windows Update", "pt": "Windows Update", "de": "Windows Update", "fr": "Windows Update"},
    "retry": {"en": "Try again", "fa": "دوباره امتحان کن", "tr": "Tekrar dene", "ar": "حاول مجددًا", "az": "Yenidən cəhd et",
              "es": "Reintentar", "it": "Riprova", "pt": "Tentar de novo", "de": "Erneut versuchen", "fr": "Réessayer"},
    "logs": {"en": "Open log folder", "fa": "پوشه گزارش‌ها", "tr": "Günlük klasörü", "ar": "مجلد السجلات", "az": "Jurnal qovluğu",
             "es": "Carpeta de registros", "it": "Cartella dei log", "pt": "Pasta de registros", "de": "Protokollordner", "fr": "Dossier des journaux"},
    "anyway": {"en": "Continue anyway", "fa": "ادامه بده", "tr": "Yine de devam et", "ar": "المتابعة على أي حال", "az": "Yenə də davam et",
               "es": "Continuar igualmente", "it": "Continua comunque", "pt": "Continuar mesmo assim", "de": "Trotzdem fortfahren", "fr": "Continuer quand même"},
    "close": {"en": "Close Glassy", "fa": "بستن Glassy", "tr": "Glassy'ı kapat", "ar": "إغلاق Glassy", "az": "Glassy-ni bağla",
              "es": "Cerrar Glassy", "it": "Chiudi Glassy", "pt": "Fechar o Glassy", "de": "Glassy schließen", "fr": "Fermer Glassy"},
    "safe": {"en": "Compatibility display mode", "fa": "حالت نمایش سازگار", "tr": "Uyumlu görüntü modu", "ar": "وضع العرض المتوافق",
             "az": "Uyğun görüntü rejimi", "es": "Modo de pantalla compatible", "it": "Modalità di visualizzazione compatibile",
             "pt": "Modo de exibição compatível", "de": "Kompatibler Anzeigemodus", "fr": "Mode d'affichage compatible"},
}


class _Capture(logging.Handler):
    def __init__(self, path):
        super().__init__(logging.DEBUG)
        self.path = path

    def emit(self, record):
        try:
            msg = record.getMessage()
            if record.exc_info:
                msg += " | " + logging.Formatter().formatException(record.exc_info).splitlines()[-1]
            if record.levelno >= logging.WARNING:
                _errors.append(msg[:600])
                del _errors[:-5]
            with open(self.path, "a", encoding="utf-8") as f:
                f.write("%s %s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), record.levelname, msg))
        except Exception:
            pass


def capture_webview_log(data_dir):
    """pywebview reports WebView2 start-up failures only to its logger: keep them in webview.log."""
    lg = logging.getLogger("pywebview")
    lg.addHandler(_Capture(os.path.join(data_dir, "webview.log")))
    if lg.level == logging.NOTSET or lg.level > logging.INFO:
        lg.setLevel(logging.INFO)


def prepare(safe, data_dir):
    """Call before webview.start(). In compatibility mode WebView2 draws without the graphics card."""
    if safe:
        os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = SAFE_ARGS
        _inject_args()
        return os.path.join(data_dir, "webview2")       # its own profile folder (not in %TEMP%)
    return None


def _inject_args():
    """pywebview sets WebView2's AdditionalBrowserArguments itself, which overrides the environment variable.
    It reads settings['ALLOW_FILE_URLS'] right after setting them: add our switches at that moment."""
    import webview
    from webview.util import ImmutableDict

    class _Settings(ImmutableDict):
        def __getitem__(self, key):
            if key == "ALLOW_FILE_URLS":
                try:
                    props = sys._getframe(1).f_locals.get("props")
                    cur = str(props.AdditionalBrowserArguments or "") if props is not None else None
                    if cur is not None and "--disable-gpu " not in cur + " ":
                        props.AdditionalBrowserArguments = (cur + " " + SAFE_ARGS.replace("--disable-features=ElasticOverscroll ", "")).strip()
                except Exception:
                    pass
            return super().__getitem__(key)

    webview.settings.__class__ = _Settings


# ------------------------------------------------------------------ what is on the screen
class _BIH(ctypes.Structure):
    _fields_ = [("biSize", wt.DWORD), ("biWidth", ctypes.c_long), ("biHeight", ctypes.c_long), ("biPlanes", wt.WORD),
                ("biBitCount", wt.WORD), ("biCompression", wt.DWORD), ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", ctypes.c_long),
                ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", wt.DWORD), ("biClrImportant", wt.DWORD)]


def _api():
    u, g = ctypes.windll.user32, ctypes.windll.gdi32
    u.WindowFromPoint.argtypes = [wt.POINT]
    u.WindowFromPoint.restype = ctypes.c_void_p
    u.GetAncestor.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    u.GetAncestor.restype = ctypes.c_void_p
    for f in (u.IsWindowVisible, u.IsIconic, u.GetWindowRect):
        f.argtypes = [ctypes.c_void_p] + ([ctypes.POINTER(wt.RECT)] if f is u.GetWindowRect else [])
    u.GetDC.argtypes = [ctypes.c_void_p]
    u.GetDC.restype = ctypes.c_void_p
    u.ReleaseDC.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    g.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
    g.CreateCompatibleDC.restype = ctypes.c_void_p
    g.CreateCompatibleBitmap.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    g.CreateCompatibleBitmap.restype = ctypes.c_void_p
    g.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    g.SelectObject.restype = ctypes.c_void_p
    g.BitBlt.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, wt.DWORD]
    g.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
    g.DeleteObject.argtypes = [ctypes.c_void_p]
    g.DeleteDC.argtypes = [ctypes.c_void_p]
    return u, g


_last_reason = ""


def screen_blank(hwnd):
    """True if the window shows one flat colour on screen (nothing drawn), False if something is drawn,
    None if it can't be judged now (hidden, minimised or mostly covered by other windows)."""
    global _last_reason
    u, g = _api()
    if not u.IsWindowVisible(hwnd) or u.IsIconic(hwnd):
        _last_reason = "hidden"
        return None
    rc = wt.RECT()
    u.GetWindowRect(hwnd, ctypes.byref(rc))
    w, h = rc.right - rc.left, rc.bottom - rc.top
    if w < 200 or h < 150:
        return None
    pts = []
    for iy in range(1, 18):
        for ix in range(1, 26):
            x, y = w * ix // 26, h * iy // 18
            top = u.WindowFromPoint(wt.POINT(rc.left + x, rc.top + y))
            if top and (u.GetAncestor(top, 2) or top) == hwnd:        # GA_ROOT: the point really shows our window
                pts.append((x, y))
    if len(pts) < 17 * 25 // 2:
        _last_reason = "%d of %d points visible, rect %d,%d %dx%d" % (len(pts), 17 * 25, rc.left, rc.top, w, h)
        return None
    sdc = u.GetDC(None)
    mdc = g.CreateCompatibleDC(sdc)
    bmp = g.CreateCompatibleBitmap(sdc, w, h)
    old = g.SelectObject(mdc, bmp)
    try:
        g.BitBlt(mdc, 0, 0, w, h, sdc, rc.left, rc.top, 0x00CC0020)      # SRCCOPY: what the user sees
        bih = _BIH(biSize=ctypes.sizeof(_BIH), biWidth=w, biHeight=-h, biPlanes=1, biBitCount=32)
        buf = (ctypes.c_ubyte * (w * h * 4))()
        if not g.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bih), 0):
            return None
    finally:
        g.SelectObject(mdc, old)
        g.DeleteObject(bmp)
        g.DeleteDC(mdc)
        u.ReleaseDC(None, sdc)
    lo, hi = [255] * 3, [0] * 3
    for x, y in pts:
        i = (y * w + x) * 4
        for c in range(3):
            v = buf[i + c]
            lo[c] = min(lo[c], v)
            hi[c] = max(hi[c], v)
    spread = max(hi[c] - lo[c] for c in range(3))
    _last_reason = "colour spread %d" % spread
    return spread <= 12


# ------------------------------------------------------------------ the watch
def watch(api, win, safe, retried, data_dir, load_settings, save_settings, lang, release_mutex, log):
    """Runs in a thread from the start of the app."""
    def hwnd():
        try:
            return int(win.native.Handle.ToInt64())
        except Exception:
            return 0

    def visible():
        h = hwnd()
        u, _ = _api()
        return bool(h and u.IsWindowVisible(h) and not u.IsIconic(h))

    if os.environ.get("GLASSY_SELFTEST_BLANK"):            # test hook: hide the page as a broken driver would
        def _hide():
            try:
                import clr  # noqa: F401  (makes the .NET namespaces importable)
                from System import Action
                time.sleep(1.5)
                win.native.Invoke(Action(lambda: setattr(win.native.browser.webview, "Visible", False)))
            except Exception as e:
                log("selftest: %s" % e)
        threading.Thread(target=_hide, daemon=True).start()

    # 1. the page must load and call ui_ready() within UI_TIMEOUT seconds of being on screen
    waited = 0.0
    while not api._ui_ready:
        time.sleep(0.25)
        if visible():
            waited += 0.25
        if waited >= UI_TIMEOUT:
            return _failed(api, win, safe, retried, "the page did not load in %ds" % UI_TIMEOUT, data_dir,
                           load_settings, save_settings, lang, release_mutex, log)
    if load_settings().get("renderCheck") is False:
        log("render: page ready (screen check off)")
        return
    # 2. something must really be drawn: three looks a second apart, once the window is visible and in front
    time.sleep(2.0)
    votes, tries = [], 0
    while len(votes) < 3 and tries < 1800:                 # the window may wait in the tray for a long time
        tries += 1
        r = None
        try:
            r = screen_blank(hwnd())
        except Exception as e:
            log("render check: %s" % e)
            return
        if r is None:
            if tries in (1, 10, 60):
                log("render check: window not visible or covered yet (%s)" % _last_reason)
            time.sleep(1.0)
            continue
        log("render check: %s (%s)" % ("blank" if r else "drawn", _last_reason))
        votes.append(r)
        if not r:
            log("render: ok%s" % (" (compatibility mode)" if safe else ""))
            return
        time.sleep(1.0)
    if votes and all(votes):
        _failed(api, win, safe, retried, "the window stayed empty on screen", data_dir,
                load_settings, save_settings, lang, release_mutex, log)


def _failed(api, win, safe, retried, reason, data_dir, load_settings, save_settings, lang, release_mutex, log):
    detail = reason + ("; " + _errors[-1] if _errors else "")
    log("render failed (%s): %s" % ("compatibility mode" if safe else "normal mode", detail))
    if not safe and not retried:
        s = load_settings()
        s["gpuOff"] = True
        save_settings(s)
        restart(api, ["--safe-gpu", "--render-retry"], release_mutex, log)
        return
    show_fallback(api, win, detail, data_dir, load_settings, save_settings, lang, release_mutex, log)


def restart(api, extra, release_mutex, log):
    keep = [a for a in sys.argv[1:] if a not in ("--tray", "--safe-gpu", "--render-retry")]
    exe = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.abspath(sys.argv[0])]
    try:
        release_mutex()
        subprocess.Popen(exe + keep + extra, close_fds=True)
    except Exception as e:
        log("restart: %s" % e)
    try:
        api.quit()
    except Exception:
        os._exit(0)


def show_fallback(api, win, detail, data_dir, load_settings, save_settings, lang, release_mutex, log):
    """A plain Windows panel over the empty page: always drawn, always closable."""
    lg = lang() or "en"
    t = lambda k: TXT[k].get(lg) or TXT[k]["en"]
    try:
        import clr
        clr.AddReference("System.Windows.Forms")
        clr.AddReference("System.Drawing")
        import System.Windows.Forms as WF
        from System import Action
        from System.Drawing import Color, Font, FontStyle, Size
        from System.Windows.Forms import Padding

        form = win.native
        rtl = lg in ("fa", "ar")

        def build():
            fg, dim = Color.FromArgb(240, 242, 255), Color.FromArgb(170, 176, 205)
            panel = WF.Panel()
            panel.Name = "glassyFallback"
            panel.Dock = WF.DockStyle.Fill
            panel.BackColor = Color.FromArgb(16, 18, 30)
            panel.Padding = Padding(48, 40, 48, 32)
            flow = WF.FlowLayoutPanel()
            flow.Dock = WF.DockStyle.Fill
            flow.FlowDirection = WF.FlowDirection.TopDown
            flow.WrapContents = False
            flow.AutoScroll = True
            if rtl:
                panel.RightToLeft = WF.RightToLeft.Yes
            width = max(420, form.ClientSize.Width - 110)

            def label(text, size, color, bold=False):
                lb = WF.Label()
                lb.Text = text
                lb.ForeColor = color
                lb.Font = Font("Segoe UI", size, FontStyle.Bold if bold else FontStyle.Regular)
                lb.AutoSize = True
                lb.MaximumSize = Size(width, 0)
                lb.Margin = Padding(0, 0, 0, 14)
                flow.Controls.Add(lb)
                return lb

            label("Glassy", 11, dim, True)
            label(t("title"), 20, fg, True)
            label(t("body"), 11, fg)
            label(detail, 8.5, dim)
            row = WF.FlowLayoutPanel()
            row.AutoSize = True
            row.WrapContents = True
            row.MaximumSize = Size(width, 0)
            row.Margin = Padding(0, 8, 0, 0)

            def button(text, fn, primary=False):
                b = WF.Button()
                b.Text = text
                b.AutoSize = True
                b.Padding = Padding(10, 4, 10, 4)
                b.Margin = Padding(0, 0, 10, 10)
                b.FlatStyle = WF.FlatStyle.Flat
                b.Font = Font("Segoe UI", 10.5)
                b.ForeColor = Color.White
                b.BackColor = Color.FromArgb(110, 115, 255) if primary else Color.FromArgb(40, 44, 66)
                b.FlatAppearance.BorderColor = Color.FromArgb(90, 96, 140)

                def click(sender, args):
                    try:
                        fn()
                    except Exception as e:
                        log("fallback button: %s" % e)
                b.Click += click
                row.Controls.Add(b)

            def anyway():
                s = load_settings()
                s["renderCheck"] = False
                save_settings(s)
                form.Controls.Remove(panel)

            def retry():
                s = load_settings()
                s["gpuOff"] = False
                save_settings(s)
                restart(api, [], release_mutex, log)

            button(t("repair"), lambda: os.startfile(WEBVIEW2_URL), True)
            button(t("winupd"), lambda: os.startfile("ms-settings:windowsupdate"))
            button(t("retry"), retry)
            button(t("logs"), lambda: os.startfile(data_dir))
            button(t("anyway"), anyway)
            button(t("close"), lambda: _quit(api))
            flow.Controls.Add(row)
            panel.Controls.Add(flow)

            # the window has no Windows title bar: let the panel move it
            def drag(sender, args):
                if args.Button == WF.MouseButtons.Left:
                    ctypes.windll.user32.ReleaseCapture()
                    ctypes.windll.user32.SendMessageW(ctypes.c_void_p(int(form.Handle.ToInt64())), 0xA1, 2, 0)
            panel.MouseDown += drag
            flow.MouseDown += drag
            form.Controls.Add(panel)
            panel.BringToFront()

        form.Invoke(Action(build))
        win.show()
        log("fallback panel shown")
    except Exception as e:
        log("fallback panel: %s" % e)
        ctypes.windll.user32.MessageBoxW(None, t("title") + "\n\n" + t("body") + "\n\n" + detail, "Glassy", 0x30)
        try:
            os.startfile(WEBVIEW2_URL)
        except Exception:
            pass
        _quit(api)


def _quit(api):
    try:
        api.quit()
    except Exception:
        pass
    threading.Timer(3.0, lambda: os._exit(0)).start()      # never leave a window nobody can close
