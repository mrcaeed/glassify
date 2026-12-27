"""See-through File Explorer windows and right-click menus, without touching Explorer itself.

Windows lets any program make another program's top-level window translucent (a "layered" window with an alpha
value). Glassify listens for new windows with an out-of-context WinEvent hook (no code is injected anywhere) and
sets that alpha on File Explorer windows and on menus. Nothing is written to disk: closing the window, turning the
option off, or quitting Glassify brings every window back to normal.
"""
import ctypes
import ctypes.wintypes as wt
import threading

u32 = ctypes.windll.user32
GWL_EXSTYLE, WS_EX_LAYERED, LWA_ALPHA = -20, 0x80000, 0x2
EVENT_OBJECT_SHOW, WINEVENT_OUTOFCONTEXT, WINEVENT_SKIPOWNPROCESS = 0x8002, 0x0, 0x2
WinEventProc = ctypes.WINFUNCTYPE(None, wt.HANDLE, wt.DWORD, wt.HWND, wt.LONG, wt.LONG, wt.DWORD, wt.DWORD)
EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
u32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
u32.SetWindowLongPtrW.argtypes = [wt.HWND, ctypes.c_int, ctypes.c_ssize_t]

EXPLORER = {"CabinetWClass"}                           # File Explorer windows
MENUS = {"#32768", "Xaml_WindowedPopupClass"}         # classic menus and the Windows 11 right-click menu

_cfg = {"explorer": 0, "menus": 0}                    # alpha 0..255; 0 = off
_done = set()


def _cls(h):
    b = ctypes.create_unicode_buffer(64)
    u32.GetClassNameW(h, b, 64)
    return b.value


def _apply(h, alpha):
    ex = u32.GetWindowLongPtrW(h, GWL_EXSTYLE)
    if alpha and alpha < 255:
        if not ex & WS_EX_LAYERED:
            u32.SetWindowLongPtrW(h, GWL_EXSTYLE, ex | WS_EX_LAYERED)
        u32.SetLayeredWindowAttributes(h, 0, alpha, LWA_ALPHA)
        _done.add(int(h))
    elif int(h) in _done:
        u32.SetLayeredWindowAttributes(h, 0, 255, LWA_ALPHA)
        u32.SetWindowLongPtrW(h, GWL_EXSTYLE, ex & ~WS_EX_LAYERED)
        _done.discard(int(h))


def _want(h):
    c = _cls(h)
    if c in EXPLORER:
        return _cfg["explorer"]
    if c in MENUS:
        return _cfg["menus"]
    return None


def _on_event(hook, event, hwnd, obj, child, thread, time):
    if obj != 0 or not hwnd:
        return
    try:
        a = _want(hwnd)
        if a is not None:
            _apply(hwnd, a)
    except Exception:
        pass


_proc = WinEventProc(_on_event)


def _sweep():
    """Apply the current setting to windows that are already open."""
    def each(h, _):
        a = _want(h)
        if a is not None:
            _apply(h, a)
        return True
    u32.EnumWindows(EnumProc(each), 0)


def configure(explorer_pct, menu_pct):
    """explorer_pct / menu_pct: 0 = off, else how solid the window stays (50..100 %)."""
    def alpha(p):
        p = int(p or 0)
        return 0 if p <= 0 or p >= 100 else int(255 * max(40, p) / 100)
    _cfg.update(explorer=alpha(explorer_pct), menus=alpha(menu_pct))
    _sweep()


def start(explorer_pct=0, menu_pct=0):
    configure(explorer_pct, menu_pct)

    def loop():
        u32.SetWinEventHook(EVENT_OBJECT_SHOW, EVENT_OBJECT_SHOW, None, _proc, 0, 0, WINEVENT_OUTOFCONTEXT | WINEVENT_SKIPOWNPROCESS)
        msg = wt.MSG()
        while u32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            u32.TranslateMessage(ctypes.byref(msg)); u32.DispatchMessageW(ctypes.byref(msg))

    threading.Thread(target=loop, daemon=True).start()


def stop():
    _cfg.update(explorer=0, menus=0)
    _sweep()
