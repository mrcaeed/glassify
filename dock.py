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


ABM_NEW, ABM_REMOVE, ABM_QUERYPOS, ABM_SETPOS, ABE_BOTTOM = 0, 1, 2, 3, 3
ABM_GETTASKBARPOS = 5
EDGES = {"left": 0, "top": 1, "right": 2, "bottom": 3}
_appbar = {"on": False, "h": 0, "edge": "bottom"}
EDGE = {"now": "bottom"}           # the screen edge the dock sits on (follows the Windows taskbar unless the user picked one)


def windows_taskbar_edge():
    """Where the user put the Windows taskbar: bottom, top, left or right."""
    abd = APPBARDATA(cbSize=ctypes.sizeof(APPBARDATA))
    if shell32.SHAppBarMessage(ABM_GETTASKBARPOS, ctypes.byref(abd)):
        return {v: k for k, v in EDGES.items()}.get(abd.uEdge, "bottom")
    return "bottom"


_TINT = {"key": None, "rgb": ""}


def wallpaper_tint():
    """The main colour of the desktop picture ("#rrggbb"), so glass designs can take on the wallpaper's colour."""
    try:
        buf = ctypes.create_unicode_buffer(520)
        u32.SystemParametersInfoW(0x0073, 520, buf, 0)                    # SPI_GETDESKWALLPAPER
        path = buf.value
        if not path or not os.path.exists(path):
            path = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Themes", "TranscodedWallpaper")
        key = (path, os.path.getmtime(path))
        if key != _TINT["key"]:
            from PIL import Image
            im = Image.open(path).convert("RGB")
            im.draft("RGB", (64, 64)); im = im.resize((24, 24))
            px = list(im.getdata())
            # a little more colour than the plain average, so grey-ish mixes still give a tint
            r, g, b = (sum(c[i] for c in px) / len(px) for i in range(3))
            m = (r + g + b) / 3
            r, g, b = (max(0, min(255, int(m + (v - m) * 1.6))) for v in (r, g, b))
            _TINT.update(key=key, rgb="#%02x%02x%02x" % (r, g, b))
    except Exception:
        pass
    return _TINT["rgb"]


def dock_edge(choice):
    return choice if choice in EDGES else windows_taskbar_edge()


def appbar(hwnd, reserve, edge="bottom"):
    """Keep `reserve` pixels at the bottom of the screen for the dock, like the Windows taskbar does,
    so maximised windows stop above it instead of going under it. reserve=0 gives the space back."""
    abd = APPBARDATA(cbSize=ctypes.sizeof(APPBARDATA), hWnd=hwnd)
    if reserve <= 0:
        if _appbar["on"]:
            shell32.SHAppBarMessage(ABM_REMOVE, ctypes.byref(abd))
            _appbar.update(on=False, h=0)
        return
    if _appbar["on"] and _appbar["h"] == reserve and _appbar["edge"] == edge:
        return
    if not _appbar["on"]:
        shell32.SHAppBarMessage(ABM_NEW, ctypes.byref(abd))
        _appbar["on"] = True
    sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
    abd.uEdge = EDGES.get(edge, ABE_BOTTOM)
    abd.rc = {"bottom": wt.RECT(0, sh - reserve, sw, sh), "top": wt.RECT(0, 0, sw, reserve),
              "left": wt.RECT(0, 0, reserve, sh), "right": wt.RECT(sw - reserve, 0, sw, sh)}.get(edge, wt.RECT(0, sh - reserve, sw, sh))
    shell32.SHAppBarMessage(ABM_QUERYPOS, ctypes.byref(abd))
    if edge == "top":
        abd.rc.bottom = abd.rc.top + reserve
    elif edge == "left":
        abd.rc.right = abd.rc.left + reserve
    elif edge == "right":
        abd.rc.left = abd.rc.right - reserve
    else:
        abd.rc.top = abd.rc.bottom - reserve
    shell32.SHAppBarMessage(ABM_SETPOS, ctypes.byref(abd))
    _appbar["h"] = reserve; _appbar["edge"] = edge


def work_area():
    """The primary screen's work area: what a maximised window fills."""
    r = wt.RECT()
    u32.SystemParametersInfoW(0x0030, 0, ctypes.byref(r), 0)            # SPI_GETWORKAREA
    return r


_FULL = {"at": 0}


def keep_full_screen(before, own_h, log=None):
    """While the dock runs, programs must open and maximise over the whole screen. That only holds while the Windows
    taskbar is on auto-hide (a hidden taskbar that is not on auto-hide still keeps its strip at the bottom).
    Auto-hide can be lost: Glassy started with Windows before Explorer was ready, Explorer restarted, or the setting
    was switched off in Settings. Checked every couple of seconds and put right at once."""
    st = taskbar_state()
    if not st & ABS_AUTOHIDE:
        set_taskbar_state(st | before | ABS_AUTOHIDE)
        if log:
            log("taskbar auto-hide was off (state %d): switched back on" % st)
    sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
    wa = work_area()
    import time
    tb = windows_taskbar_edge()                       # the strip the (hidden) Windows taskbar may still keep
    short = {"bottom": wa.bottom < sh - 2, "top": wa.top > 2, "left": wa.left > 2, "right": wa.right < sw - 2}.get(tb, False)
    if short and not own_h and time.time() - _FULL["at"] > 30:   # at most twice a minute: never fight another bar
        _FULL["at"] = time.time()
        # still a reserved strip where the Windows taskbar was: give it to the programs (Windows moves maximised
        # windows to fill it). Explorer recalculates it on its own whenever its taskbar really changes.
        full = wt.RECT(0 if tb == "left" else wa.left, 0 if tb == "top" else wa.top,
                       sw if tb == "right" else wa.right, sh if tb == "bottom" else wa.bottom)
        u32.SystemParametersInfoW(0x002F, 0, ctypes.byref(full), 0x02)    # SPI_SETWORKAREA, SPIF_SENDCHANGE
        if log:
            log("work area ended at %d of %d: set to the full screen" % (wa.bottom, sh))


_IGNORE = {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Windows.UI.Core.CoreWindow", "NotifyIconOverflowWindow",
           "TopLevelWindowForOverflowXamlIsland", "XamlExplorerHostIslandWindow", "#32768"}


def dock_covered(own, left, right, top, bottom=None):
    """True when any open program window reaches down into the dock's strip (maximised or just tall),
    so the dock steps aside and the program is fully usable down to the bottom of the screen."""
    hit = []
    sw = u32.GetSystemMetrics(0)
    cb = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def each(h, _):
        if h == own or not u32.IsWindowVisible(h) or u32.IsIconic(h) or _cloaked(h):
            return True
        ex = u32.GetWindowLongW(h, GWL_EXSTYLE)
        if ex & WS_EX_TOOLWINDOW and not ex & WS_EX_APPWINDOW:
            return True
        c = ctypes.create_unicode_buffer(64)
        u32.GetClassNameW(h, c, 64)
        if c.value in _IGNORE or c.value.startswith("GlassifyDock"):
            return True
        if not u32.GetWindowTextLengthW(h):
            return True
        r = wt.RECT()
        if dwm.DwmGetWindowAttribute(h, 9, ctypes.byref(r), ctypes.sizeof(r)) != 0:
            u32.GetWindowRect(h, ctypes.byref(r))
        if r.right - r.left < 120 or r.bottom - r.top < 80:
            return True
        if r.left <= 0 and r.top <= 0 and r.right >= sw and r.bottom >= u32.GetSystemMetrics(1) and c.value in ("Progman", "WorkerW"):
            return True
        if r.bottom > top + 2 and r.right > left + 2 and r.left < right - 2 and (bottom is None or r.top < bottom - 2):
            hit.append(h)
            return False
        return True

    u32.EnumWindows(cb(each), 0)
    return bool(hit)

def taskbars():
    """The Windows taskbar on every screen."""
    found = []
    cb = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def each(h, _):
        c = ctypes.create_unicode_buffer(64)
        u32.GetClassNameW(h, c, 64)
        if c.value in ("Shell_TrayWnd", "Shell_SecondaryTrayWnd"):
            found.append(h)
        return True

    u32.EnumWindows(cb(each), 0)
    return found


_TB = {"list": [], "at": 0}
u32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
u32.SetWindowLongPtrW.argtypes = [wt.HWND, ctypes.c_int, ctypes.c_ssize_t]


def ghost_taskbar(on):
    """An invisible (alpha 0) but present Windows taskbar: its tray can open the hidden-icons panel without the
    taskbar itself ever showing. Always switched back to fully opaque before it is shown or hidden for real."""
    h = u32.FindWindowW("Shell_TrayWnd", None)
    if not h:
        return
    ex = u32.GetWindowLongPtrW(h, -20)
    if on:
        u32.SetWindowLongPtrW(h, -20, ex | 0x80000 | 0x20)       # layered + click-through: the mouse never reaches it
        u32.SetLayeredWindowAttributes(h, 0, 1, 2)                # 1/255: invisible, but Windows still builds its buttons
        u32.ShowWindow(h, 8)                                      # SW_SHOWNA
    elif ex & 0x80000:
        u32.SetLayeredWindowAttributes(h, 0, 255, 2)
        u32.SetWindowLongPtrW(h, -20, ex & ~0x80000 & ~0x20)


OPEN_TRAY = r"""
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$tb = [Windows.Automation.AutomationElement]::FromHandle([IntPtr]%d)
$c = New-Object Windows.Automation.PropertyCondition([Windows.Automation.AutomationElement]::AutomationIdProperty, 'SystemTrayIcon')
foreach ($b in $tb.FindAll([Windows.Automation.TreeScope]::Descendants, $c)) {
  if ($b.Current.ControlType -eq [Windows.Automation.ControlType]::Button) {
    ($b.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern)).Invoke(); break } }
"""

# right-click on an app: the real Windows menu of that app (jump list), from its button on the invisible taskbar
NATIVE_MENU = r"""
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Add-Type -Namespace GD -Name K -MemberDefinition '[DllImport("user32.dll")] public static extern void keybd_event(byte v, byte s, uint f, UIntPtr e);'
$c = New-Object Windows.Automation.PropertyCondition([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::Button)
while ($true) {
  $line = [Console]::In.ReadLine(); if ($line -eq $null) { break }
  $p = $line.Split('|'); $want = $p[1]; $exe = $p[2]; $best = $null
  try {
    $tb = [Windows.Automation.AutomationElement]::FromHandle([IntPtr][int64]$p[0])
    if ($want -eq '__tray__') {
      # the ^ button (hidden icons): the left-most tray button; the taskbar needs a moment to build its buttons
      for ($i = 0; $i -lt 50 -and -not $best; $i++) {
        $best = @($tb.FindAll([Windows.Automation.TreeScope]::Descendants, $c) | Where-Object { $_.Current.AutomationId -eq 'SystemTrayIcon' } | Sort-Object { $_.Current.BoundingRectangle.X }) | Select-Object -First 1
        if (-not $best) { Start-Sleep -Milliseconds 80 }
      }
      if ($best) { ($best.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern)).Invoke(); [Console]::Out.WriteLine('ok') } else { $all = $tb.FindAll([Windows.Automation.TreeScope]::Descendants, [Windows.Automation.Condition]::TrueCondition).Count; [Console]::Out.WriteLine('no ' + $all) }
      [Console]::Out.Flush(); continue
    }
    for ($i = 0; $i -lt 50 -and -not $best; $i++) {
      $btns = @($tb.FindAll([Windows.Automation.TreeScope]::Descendants, $c) | Where-Object { "$($_.Current.AutomationId)".StartsWith('Appid:') })
      # the app's own name first (web apps share chrome.exe), then its program file
      if ($want) { $best = $btns | Where-Object { $n = $_.Current.Name; $n -eq $want -or $n.StartsWith($want + ' - ') } | Select-Object -First 1 }
      if (-not $best -and $exe) { $best = $btns | Where-Object { $_.Current.AutomationId.ToLower().EndsWith('\' + $exe) } | Select-Object -First 1 }
      if (-not $best) { Start-Sleep -Milliseconds 80 }
    }
    if ($best) {
      $best.SetFocus(); Start-Sleep -Milliseconds 60
      [GD.K]::keybd_event(0x10, 0, 0, [UIntPtr]::Zero); [GD.K]::keybd_event(0x79, 0, 0, [UIntPtr]::Zero)
      [GD.K]::keybd_event(0x79, 0, 2, [UIntPtr]::Zero); [GD.K]::keybd_event(0x10, 0, 2, [UIntPtr]::Zero)
      [Console]::Out.WriteLine('ok')
    } else { [Console]::Out.WriteLine('no') }
  } catch { [Console]::Out.WriteLine('no') }
  [Console]::Out.Flush()
}
"""
_menu_helper = None


def proc_name(pid):
    """The program file name of a process (lower case), "" if it can't be read."""
    h = k32.OpenProcess(0x1000, False, pid)              # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(520); n = wt.DWORD(520)
        return os.path.basename(buf.value).lower() if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)) else ""
    finally:
        k32.CloseHandle(h)


# the Windows panels that belong to the taskbar: hidden icons and jump lists (Explorer), quick settings and
# notifications (ShellExperienceHost on Windows 11, the action center on Windows 10)
SHELL_HOSTS = ("explorer.exe", "shellexperiencehost.exe", "shellhost.exe")


def shell_popups():
    """Visible top-level windows of the Windows shell: the hidden-icons panel, jump lists, quick settings, notifications."""
    tb = u32.FindWindowW("Shell_TrayWnd", None)
    names = {}
    out = {}

    def cb(h, _):
        if not u32.IsWindowVisible(h) or h == tb:
            return True
        pid = wt.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if pid.value not in names:
            names[pid.value] = proc_name(pid.value)
        if names[pid.value] not in SHELL_HOSTS:
            return True
        cls = ctypes.create_unicode_buffer(128); u32.GetClassNameW(h, cls, 128)
        if cls.value in ("Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Progman", "WorkerW", "CabinetWClass"):
            return True
        r = wt.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
        w, ht = r.right - r.left, r.bottom - r.top
        if 40 < w < u32.GetSystemMetrics(0) * 0.8 and 40 < ht <= u32.GetSystemMetrics(1):
            out[h] = (r.left, r.top, w, ht, cls.value)
        return True
    u32.EnumWindows(ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)(cb), 0)
    return out


def place_popup(before, anchor, edge, wait=1.6, hold=0.9):
    """Windows opens its panels (hidden icons, an app's jump list) by its own invisible taskbar, often far from where
    the user clicked on our taskbar. Find the panel that just opened and move it next to the button that was clicked."""
    import time
    if not anchor:
        return
    ax, ay, aw, ah = anchor
    sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
    end, moved = time.time() + wait, {}
    while time.time() < end:
        for h, (x, y, w, ht, cls) in shell_popups().items():
            if h in before and before[h][:4] == (x, y, w, ht) and h not in moved:
                continue
            if edge == "top":
                nx, ny = ax + aw // 2 - w // 2, ay + ah + 8
            elif edge == "left":
                nx, ny = ax + aw + 8, ay + ah // 2 - ht // 2
            elif edge == "right":
                nx, ny = ax - w - 8, ay + ah // 2 - ht // 2
            else:
                nx, ny = ax + aw // 2 - w // 2, ay - ht - 8
            nx, ny = max(4, min(sw - w - 4, nx)), max(4, min(sh - ht - 4, ny))
            if (x, y) != (nx, ny):
                u32.SetWindowPos(h, None, nx, ny, 0, 0, 0x0001 | 0x0004 | 0x0010)   # NOSIZE|NOZORDER|NOACTIVATE
                if h not in moved:
                    dlog("popup %s moved to %d,%d" % (cls, nx, ny))
            moved[h] = 1
        if moved and time.time() > end - wait + hold:
            break
        time.sleep(0.03)


def dlog(msg):
    """A short diagnostics log (%LOCALAPPDATA%\\Glassify\\dock.log), kept under 200 KB."""
    try:
        p = os.path.join(DATA, "dock.log")
        if os.path.exists(p) and os.path.getsize(p) > 200_000:
            os.replace(p, p + ".old")
        import time
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%H:%M:%S ") + str(msg) + "\n")
    except Exception:
        pass


def native_menu_helper():
    """One PowerShell kept waiting in the background (started once), so a right-click opens the menu at once."""
    global _menu_helper
    if _menu_helper is None or _menu_helper.poll() is not None:
        err = open(os.path.join(DATA, "dock-helper.log"), "a", encoding="utf-8", errors="replace")
        _menu_helper = subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", NATIVE_MENU],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True, bufsize=1,
                                        creationflags=CREATE_NO_WINDOW)
        dlog("helper started pid %s" % _menu_helper.pid)
    return _menu_helper

# the touch keyboard button of the Windows tray (2nd tray button on Windows 11); falls back to the On-Screen Keyboard
OPEN_KEYBOARD = r"""
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$tb = [Windows.Automation.AutomationElement]::FromHandle([IntPtr]%d)
$c = New-Object Windows.Automation.PropertyCondition([Windows.Automation.AutomationElement]::AutomationIdProperty, 'SystemTrayIcon')
$hit = $false
foreach ($b in $tb.FindAll([Windows.Automation.TreeScope]::Descendants, $c)) {
  if ($b.Current.Name -match 'Touch keyboard|keyboard|صفحه.?کلید|Klavye|Tastatur|clavier|teclado|tastiera|لوحة') {
    ($b.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern)).Invoke(); $hit = $true; break } }
if (-not $hit) { Start-Process osk.exe }
"""


def touch_keyboard():
    """Open (or close) the Windows touch keyboard at once through ITipInvocation::Toggle, the call the Windows tray
    button makes itself. Returns False if Windows has no touch keyboard here (the caller falls back)."""
    import time
    import uuid

    class GUID(ctypes.Structure):
        _fields_ = [("b", ctypes.c_ubyte * 16)]

    def guid(s):
        g = GUID()
        ctypes.memmove(ctypes.byref(g), uuid.UUID(s).bytes_le, 16)
        return g
    ole32 = ctypes.windll.ole32
    ole32.CoInitializeEx(None, 2)                                  # COINIT_APARTMENTTHREADED (this thread only)
    ole32.CoCreateInstance.restype = ctypes.c_long
    clsid, iid = guid("4ce576fa-83dc-4f88-951c-9d0782b4e376"), guid("37c994e7-432b-4834-a2f7-dce1f13b834b")
    for attempt in range(2):
        p = ctypes.c_void_p()
        hr = ole32.CoCreateInstance(ctypes.byref(clsid), None, 0x17, ctypes.byref(iid), ctypes.byref(p))   # CLSCTX_ALL
        if hr == 0 and p.value:
            vt = ctypes.cast(p, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
            toggle = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wt.HWND)(vt[3])
            release = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vt[2])
            hr = toggle(p, u32.GetDesktopWindow())
            release(p)
            return hr == 0
        if attempt == 0:                                           # the keyboard service is not running yet: start it
            tip = os.path.join(os.environ.get("CommonProgramFiles", r"C:\Program Files\Common Files"), r"microsoft shared\ink\TabTip.exe")
            if not os.path.exists(tip):
                return False
            os.startfile(tip)
            time.sleep(0.4)
    return False


def show_taskbar(show):
    """Auto-hide alone still lets the Windows taskbar slide up under the dock, so it is hidden fully while the dock runs.
    The taskbar windows are looked up at most every 3 seconds (this runs several times a second)."""
    import time
    if show or time.time() - _TB["at"] > 3:
        _TB.update(list=taskbars(), at=time.time())
    if show:
        ghost_taskbar(False)
        for h in _TB["list"]:
            if not u32.IsWindowVisible(h):
                u32.ShowWindow(h, 5)                  # SW_SHOW
        return
    # while the dock runs, the main Windows taskbar stays present but invisible and click-through ("ghost"): Windows
    # keeps its buttons ready, so the hidden-icons button and the apps' own right-click menus answer at once.
    # Taskbars on other screens are simply hidden.
    main = u32.FindWindowW("Shell_TrayWnd", None)
    for h in _TB["list"]:
        if h == main:
            ex = u32.GetWindowLongPtrW(h, -20)
            if (ex & 0x80020) != 0x80020 or not u32.IsWindowVisible(h):
                ghost_taskbar(True)
        elif u32.IsWindowVisible(h):
            u32.ShowWindow(h, 0)                      # SW_HIDE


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


EnumChild = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)


def _store_exe(hwnd):
    """Store apps (Calculator, Settings, ...) draw inside ApplicationFrameHost; the real program is a child window."""
    found = []

    def cb(c, _):
        e = _exe_of(c)
        if e and not e.lower().endswith("\\applicationframehost.exe"):
            found.append(e)
            return False
        return True

    u32.EnumChildWindows(hwnd, EnumChild(cb), 0)
    return found[0] if found else ""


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
        store = ""
        if exe.lower().endswith("\\applicationframehost.exe"):
            store = t.value.split(" - ")[-1].strip()       # "Calculator", "Settings", ...
            exe = _store_exe(h) or exe + "|" + store
        out.append({"hwnd": int(h), "title": t.value, "exe": exe, "min": bool(u32.IsIconic(h)), "store": store})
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


def window_thumb(hwnd, width=240):
    """A small picture of a window (like the Windows taskbar's hover previews), as a data URL; "" if it can't be drawn."""
    try:
        from PIL import Image
        import io
        gdi = ctypes.windll.gdi32
        h = wt.HWND(hwnd)
        if u32.IsIconic(h):
            return ""                                        # a minimised window has no picture to show
        r = wt.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
        w, ht = r.right - r.left, r.bottom - r.top
        if w < 20 or ht < 20:
            return ""
        hdc = u32.GetWindowDC(h); mdc = gdi.CreateCompatibleDC(hdc); bmp = gdi.CreateCompatibleBitmap(hdc, w, ht)
        old = gdi.SelectObject(mdc, bmp)
        ok = u32.PrintWindow(h, mdc, 2)                      # PW_RENDERFULLCONTENT: browsers and modern apps too
        class BIH(ctypes.Structure):
            _fields_ = [("biSize", wt.DWORD), ("biWidth", ctypes.c_long), ("biHeight", ctypes.c_long), ("biPlanes", wt.WORD), ("biBitCount", wt.WORD),
                        ("biCompression", wt.DWORD), ("biSizeImage", wt.DWORD), ("a", ctypes.c_long), ("b", ctypes.c_long), ("c", wt.DWORD), ("d", wt.DWORD)]
        bi = BIH(ctypes.sizeof(BIH), w, -ht, 1, 32, 0, 0, 0, 0, 0, 0)
        buf = ctypes.create_string_buffer(w * ht * 4)
        gdi.GetDIBits(mdc, bmp, 0, ht, buf, ctypes.byref(bi), 0)
        gdi.SelectObject(mdc, old); gdi.DeleteObject(bmp); gdi.DeleteDC(mdc); u32.ReleaseDC(h, hdc)
        if not ok:
            return ""
        im = Image.frombuffer("RGBA", (w, ht), buf.raw, "raw", "BGRA", 0, 1).convert("RGB")
        im.thumbnail((width, int(width * 0.75)))
        out = io.BytesIO(); im.save(out, "JPEG", quality=78)
        return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode()
    except Exception:
        return ""


# ------------------------------------------------------------------ icons (rendered once, cached)
_URLS = {}          # key -> data url, kept in memory so polling never re-reads files
_KEYS = {}          # (path, style signature) -> key


def icon_keys(paths):
    """{path: key} for exe/lnk/AUMID paths. New icons are grabbed in one PowerShell call and rendered once;
    the page asks for a key's picture only the first time it sees it (see DockApi.icons)."""
    sig = "%s|%s|%s" % (STYLE.get("style"), STYLE.get("color"), STYLE.get("round"))
    todo = [p for p in paths if p and (p, sig) not in _KEYS]
    if not todo:
        return {p: _KEYS[(p, sig)] for p in paths if p}
    for p, f in icon_files(todo).items():
        f = styled(p, f)
        if f and os.path.exists(f):
            k = hashlib.md5((f + sig).encode()).hexdigest()[:16]
            if k not in _URLS:
                with open(f, "rb") as fh:
                    _URLS[k] = "data:image/png;base64," + base64.b64encode(fh.read()).decode()
            _KEYS[(p, sig)] = k
        else:
            _KEYS[(p, sig)] = ""
    return {p: _KEYS.get((p, sig), "") for p in paths if p}


def _src(p):
    """What the shell should draw: a Store app (AUMID) lives in shell:AppsFolder."""
    return "shell:AppsFolder\\" + p[6:] if p.startswith("aumid:") else p.split("|")[0]


def _own_icons():
    """{lnk path (lower case): its own icon "file,index"} from Glassify's journal: shortcuts that Glassify made glass
    must show the app's real, colourful icon in the dock (the dock styles it itself), never the glass one."""
    try:
        with open(os.path.join(DATA, "state", "shortcuts.json"), encoding="utf-8-sig") as f:
            return {str(e.get("Path", "")).lower(): str(e.get("Icon") or "") for e in (json.load(f) or []) if e.get("Path")}
    except Exception:
        return {}


def icon_files(paths):
    """{path: raw png} for exe/lnk/AUMID paths; missing ones are grabbed in one PowerShell call."""
    want = {p: os.path.join(ICONS, hashlib.md5(("own4|" + p.lower()).encode()).hexdigest() + ".png") for p in paths if p}
    missing = [(p, f) for p, f in want.items() if not os.path.exists(f)]
    if missing:
        own = _own_icons()
        rows = []
        for p, f in missing:
            src = _src(p)
            ic = own.get(src.lower()) if src.lower().endswith(".lnk") else None
            if ic is None and src.lower().endswith(".lnk") and "glassify" in lnk_icon(src).lower():
                ic = ""                                   # glassed but not in the journal: use the program itself
            if ic is None:
                rows.append("S\t%s\t%s" % (src, f))      # the shell's own picture
            elif ic.split(",")[0].strip():
                rows.append("F\t%s\t%s\t%s" % (ic, f, src))   # the shortcut's own icon file
            else:
                rows.append("T\t%s\t%s" % (src, f))      # the program the shortcut opens
        grab = os.path.join(ROOT, "scripts", "IconGrab.cs")
        lst = os.path.join(ICONS, "todo-%s.txt" % os.urandom(6).hex())
        with open(lst, "w", encoding="utf-8") as fh:
            fh.write("\n".join(rows))
        ps = ("Add-Type -ReferencedAssemblies System.Drawing -Path '%s'; $sh = New-Object -ComObject WScript.Shell; "
              "Get-Content -LiteralPath '%s' -Encoding UTF8 | ForEach-Object { $a = $_.Split([char]9); try { "
              "if ($a[0] -eq 'F') { $i = $a[1].LastIndexOf(','); $file = [Environment]::ExpandEnvironmentVariables($a[1].Substring(0, $i)); "
              "if (-not [IconGrab]::SaveFromFile($file, [int]$a[1].Substring($i + 1), $a[2])) { [void][IconGrab]::Save($file, $a[2], 256) } } "
              "elseif ($a[0] -eq 'T') { $t = $sh.CreateShortcut($a[1]).TargetPath; if (-not [IconGrab]::Save($(if ($t) { $t } else { $a[1] }), $a[2], 256) -and $t) { [void][IconGrab]::SaveFromFile($t, 0, $a[2]) } } "
              "else { [void][IconGrab]::Save($a[1], $a[2], 256) } } catch { } "
              # the app's own icon could not be read: the shell's picture of the shortcut is still better than nothing
              "if (-not (Test-Path -LiteralPath $a[2])) { try { [void][IconGrab]::Save($(if ($a[0] -eq 'F') { $a[3] } else { $a[1] }), $a[2], 256) } catch { } } "
              # still nothing (a picture without transparency is refused): the program's first icon, with its mask
              "if (-not (Test-Path -LiteralPath $a[2])) { try { $t = if ($a[1] -like '*.lnk') { $sh.CreateShortcut($a[1]).TargetPath } else { $a[1] }; if ($t -and (Test-Path -LiteralPath $t)) { [void][IconGrab]::SaveFromFile($t, 0, $a[2]) } } catch { } } }") % (grab, lst)
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], creationflags=CREATE_NO_WINDOW, timeout=120)
        try:
            os.remove(lst)
        except OSError:
            pass
    return want


def lnk_icon(lnk):
    """The icon a shortcut shows now ("file,index"), read straight from the .lnk file (no PowerShell)."""
    try:
        import struct
        with open(lnk, "rb") as f:
            d = f.read(65536)
        flags = struct.unpack_from("<I", d, 20)[0]
        if not flags & 0x40:                              # HasIconLocation
            return ""
        pos = 76
        if flags & 0x01:                                  # HasLinkTargetIDList
            pos += 2 + struct.unpack_from("<H", d, pos)[0]
        if flags & 0x02:                                  # HasLinkInfo
            pos += struct.unpack_from("<I", d, pos)[0]
        uni = flags & 0x80
        out = ""
        for bit in (0x04, 0x08, 0x10, 0x20, 0x40):        # name, relative path, working dir, arguments, icon location
            if flags & bit:
                n = struct.unpack_from("<H", d, pos)[0]; pos += 2
                raw = d[pos:pos + n * (2 if uni else 1)]; pos += n * (2 if uni else 1)
                out = raw.decode("utf-16-le" if uni else "mbcs", "replace")
        return out
    except Exception:
        return ""


STYLE = {}          # filled from settings: the icon look the user picked on the Apps page
NAMES = {}          # path -> app name, so symbols (ChatGPT, Calculator, ...) can be found by name


def debox(raw):
    """Some icons come out of Windows without their see-through parts: a pure black square around the picture
    (sometimes inside a see-through margin). Pure black that touches the outside is made see-through, and the dark
    fringe next to it is faded, so Chrome, Edge, Firefox... sit on the glass with no box. Icons whose own background
    is a dark colour (not pure black) are left alone."""
    try:
        from PIL import Image
        out = os.path.join(ICONS, "d2-" + os.path.basename(raw))
        if os.path.exists(out):
            return out
        im = Image.open(raw).convert("RGBA")
        w, h = im.size
        px = im.load()
        empty = lambda p: p[3] < 12 or (p[3] > 200 and max(p[:3]) <= 10)
        seen = bytearray(w * h)
        stack = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
        black = 0
        while stack:
            x, y = stack.pop()
            k = y * w + x
            if seen[k] or not empty(px[x, y]):
                continue
            seen[k] = 1
            if px[x, y][3] >= 12:
                black += 1
            if x > 0: stack.append((x - 1, y))
            if x < w - 1: stack.append((x + 1, y))
            if y > 0: stack.append((x, y - 1))
            if y < h - 1: stack.append((x, y + 1))
        if black < w * h * 0.03:                         # no black box: keep the icon as it is
            return raw
        for y in range(h):
            for x in range(w):
                if seen[y * w + x]:
                    px[x, y] = (0, 0, 0, 0)
        for y in range(h):                               # fade the dark edge pixels around the cut
            for x in range(w):
                if seen[y * w + x]:
                    continue
                r, g, b, a = px[x, y]
                m = max(r, g, b)
                if m < 90 and any(0 <= x + dx < w and 0 <= y + dy < h and seen[(y + dy) * w + x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = (r, g, b, min(a, m * 3))
        im.save(out)
        return out
    except Exception:
        return raw


def styled(path, raw):
    """The dock shows icons in the same style as the rest of Windows (bubble, fade, ...)."""
    raw = debox(raw) if os.path.exists(raw) else raw
    st = STYLE.get("style", "")
    if st in ("", "original", "default", "classic"):
        raw = normalized(raw)
        return rounded(raw) if STYLE.get("round") else raw
    try:
        sys.path.insert(0, os.path.join(RES, "engine"))
        import glass_styles as gs
        if st not in gs.STYLES:
            return raw
        col = STYLE.get("color", "#FFFFFF").lstrip("#")
        rgb = tuple(int(col[i:i + 2], 16) for i in (0, 2, 4)) if len(col) == 6 else (255, 255, 255)
        key = hashlib.md5(("r5|%s|%s|%s|%s|%s|%s" % (path.lower(), st, STYLE.get("opacity", 100), col, NAMES.get(path, ""), STYLE.get("round"))).encode()).hexdigest()
        out = os.path.join(ICONS, "s-" + key + ".png")
        if os.path.exists(out):
            return out
        name = NAMES.get(path) or os.path.splitext(os.path.basename(path.split("|")[0]))[0]
        exe = "" if path.startswith("aumid:") else path.split("|")[0]
        src = raw if os.path.exists(raw) else None
        if src is None and not (st == "bubble" and gs.brand_glyph(name, exe) is not None):
            return raw
        if src is None:                                        # a symbol is enough for the bubble
            src = os.path.join(ICONS, "blank.png")
            if not os.path.exists(src):
                from PIL import Image
                Image.new("RGBA", (64, 64), (255, 255, 255, 255)).save(src)
        im = gs.render(src, st, int(STYLE.get("opacity", 100)), rgb, name, exe)
        im = im.resize((128, 128))
        if STYLE.get("round") and st not in ("bubble",):
            im = _round(im)
        im.save(out)
        return out
    except Exception:
        return raw


def _round(im):
    """Any icon inside a clear glass circle (the "Round icons" option)."""
    from PIL import Image, ImageDraw, ImageFilter
    n = im.width
    disc = Image.new("L", (n, n)); ImageDraw.Draw(disc).ellipse((2, 2, n - 3, n - 3), fill=255)
    out = Image.new("RGBA", (n, n))
    glass = Image.new("RGBA", (n, n), (255, 255, 255, 46)); glass.putalpha(disc.point(lambda v: v * 46 // 255))
    out.alpha_composite(glass)
    bb = im.getchannel("A").getbbox() or (0, 0, n, n)
    ic = im.crop(bb); k = (n * 0.62) / max(ic.size); ic = ic.resize((max(1, int(ic.width * k)), max(1, int(ic.height * k))), Image.LANCZOS)
    out.alpha_composite(ic, ((n - ic.width) // 2, (n - ic.height) // 2))
    out.putalpha(Image.composite(out.getchannel("A"), Image.new("L", (n, n)), disc))
    rim = Image.new("RGBA", (n, n)); ImageDraw.Draw(rim).ellipse((2, 2, n - 3, n - 3), outline=(255, 255, 255, 150), width=2)
    out.alpha_composite(rim)
    return out


def normalized(raw):
    """Every icon fills the same space: the empty margin some programs leave around their picture (a little for
    Chrome, a lot for Core Temp and old tools) is cut, so all icons look the same size side by side."""
    try:
        from PIL import Image
        im = Image.open(raw).convert("RGBA")
        bb = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        if not bb or max(bb[2] - bb[0], bb[3] - bb[1]) >= im.width * 0.94:
            return raw
        out = os.path.join(ICONS, "n2-" + os.path.basename(raw))
        if not os.path.exists(out):
            ic = im.crop(bb); k = 122 / max(ic.size)
            ic = ic.resize((max(1, int(ic.width * k)), max(1, int(ic.height * k))), Image.LANCZOS)
            c = Image.new("RGBA", (128, 128)); c.alpha_composite(ic, ((128 - ic.width) // 2, (128 - ic.height) // 2)); c.save(out)
        return out
    except Exception:
        return raw


def rounded(raw):
    try:
        out = os.path.join(ICONS, "r-" + os.path.basename(raw))
        if not os.path.exists(out) and os.path.exists(raw):
            from PIL import Image
            _round(Image.open(raw).convert("RGBA").resize((128, 128))).save(out)
        return out
    except Exception:
        return raw


def lnk_target(lnk):
    try:
        import pythoncom  # noqa: F401  (not required)
    except Exception:
        pass
    ps = "(New-Object -ComObject WScript.Shell).CreateShortcut('%s').TargetPath" % lnk.replace("'", "''")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, creationflags=CREATE_NO_WINDOW)
    return r.stdout.strip()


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


_LAST_SETTINGS = {}


def load_settings():
    """The user's settings. If the file is being written at this very moment, the last good copy is used,
    so the taskbar never flips to the default design for a moment."""
    import time
    global _LAST_SETTINGS
    for _ in range(3):
        try:
            with open(SETTINGS, encoding="utf-8") as f:
                _LAST_SETTINGS = json.load(f)
                return _LAST_SETTINGS
        except FileNotFoundError:
            return _LAST_SETTINGS or {}
        except Exception:
            time.sleep(0.05)
    return _LAST_SETTINGS


def _pretty(exe, title):
    """A readable app name: the file description of the program (e.g. "WhatsApp", "ChatGPT"), else its file name."""
    base = os.path.splitext(os.path.basename(exe.split("|")[0]))[0]
    if base.lower() == "glassify":
        return "Glassy"
    try:
        ver = ctypes.windll.version
        n = ver.GetFileVersionInfoSizeW(exe, None)
        if n:
            buf = ctypes.create_string_buffer(n)
            ver.GetFileVersionInfoW(exe, 0, n, buf)
            p, ln = ctypes.c_void_p(), wt.UINT()
            if ver.VerQueryValueW(buf, "\\VarFileInfo\\Translation", ctypes.byref(p), ctypes.byref(ln)) and ln.value >= 4:
                lang = ctypes.cast(p, ctypes.POINTER(ctypes.c_ushort * 2)).contents
                q = "\\StringFileInfo\\%04x%04x\\FileDescription" % (lang[0], lang[1])
                if ver.VerQueryValueW(buf, q, ctypes.byref(p), ctypes.byref(ln)) and ln.value > 1:
                    d = ctypes.wstring_at(p, ln.value - 1).strip()
                    if d and len(d) < 40:
                        return d
    except Exception:
        pass
    return base or title


def lang_code(lid):
    """"FA", "EN"... for a keyboard language id."""
    buf = ctypes.create_unicode_buffer(9)
    return buf.value.upper() if k32.GetLocaleInfoW(lid, 0x59, buf, 9) else ""      # LOCALE_SISO639LANGNAME


def ordered(apps, order):
    """The user's own order (icons dragged left or right). Apps the user never moved keep their place after them."""
    if not order:
        return apps
    pos = {k: i for i, k in enumerate(order)}
    n = len(order)
    return [a for _, a in sorted(((pos.get(a["id"], n + i), a) for i, a in enumerate(apps)), key=lambda t: t[0])]



def _run_text(args):
    r = subprocess.run(args, capture_output=True, creationflags=CREATE_NO_WINDOW, timeout=15)
    raw = r.stdout
    for enc in ("utf-8", "mbcs", "cp437"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("latin-1", "replace")


def wifi_profiles():
    """Networks this PC has joined before (their names; netsh labels change with the Windows language)."""
    names = []
    for line in _run_text(["netsh", "wlan", "show", "profiles"]).splitlines():
        if ":" in line and line.startswith("    "):
            n = line.split(":", 1)[1].strip()
            if n:
                names.append(n)
    return names


def wifi_scan():
    """(connected network, [{ssid, signal, secure, known}]) from netsh, without depending on its language."""
    import re
    ssid = ""
    for line in _run_text(["netsh", "wlan", "show", "interfaces"]).splitlines():
        m = re.match(r"^\s*SSID\s*:\s*(.*)$", line)
        if m:
            ssid = m.group(1).strip()
    nets, cur = [], None
    for line in _run_text(["netsh", "wlan", "show", "networks", "mode=bssid"]).splitlines():
        m = re.match(r"^SSID \d+\s*:\s*(.*)$", line)
        if m:
            cur = {"ssid": m.group(1).strip(), "signal": 0, "secure": True}
            if cur["ssid"]:
                nets.append(cur)
            continue
        if cur is None:
            continue
        m = re.search(r":\s*(\d+)\s*%", line)
        if m and not cur["signal"]:
            cur["signal"] = int(m.group(1))
        if re.search(r":\s*Open\s*$", line):
            cur["secure"] = False
    known = set(wifi_profiles())
    seen, out = set(), []
    for n in sorted(nets, key=lambda n: -n["signal"]):
        if n["ssid"] in seen:
            continue
        seen.add(n["ssid"]); n["known"] = n["ssid"] in known; out.append(n)
    return ssid, out[:12]


def _winrt(fn, timeout=12):
    """Run a WinRT coroutine in a fresh thread (its own apartment and event loop), so it never hangs a COM thread."""
    import asyncio
    box = {}

    def go():
        try:
            box["v"] = asyncio.run(fn())
        except Exception as e:
            box["e"] = e
    t = threading.Thread(target=go, daemon=True); t.start(); t.join(timeout)
    if "e" in box:
        raise box["e"]
    return box.get("v")


def _unbox(props, key):
    """A value from a WinRT property bag, as a plain Python value."""
    try:
        v = props.lookup(key) if props.has_key(key) else None
    except Exception:
        return None
    if v is None:
        return None
    import winrt.system as ws
    for f in ("unbox_boolean", "unbox_string", "unbox_string_array"):
        try:
            return getattr(ws, f)(v)
        except Exception:
            pass
    try:
        from winrt.windows.foundation import IPropertyValue
        pv = IPropertyValue._from(v)
        for g in ("get_boolean", "get_string"):
            try:
                return getattr(pv, g)()
            except Exception:
                pass
    except Exception:
        pass
    return None


RADIO_KIND = {"wifi": 1, "bt": 3}


def radios():
    """{"wifi": on?, "bt": on?} for the radios this PC has (a desktop PC may have neither)."""
    async def go():
        from winrt.windows.devices.radios import Radio
        out = {}
        for r in await Radio.get_radios_async():
            k = {1: "wifi", 3: "bt"}.get(int(r.kind))
            if k and k not in out:
                out[k] = int(r.state) == 1                  # RadioState.On
        return out
    return _winrt(go) or {}


def set_radio(kind, on):
    async def go():
        from winrt.windows.devices.radios import Radio, RadioState
        await Radio.request_access_async()
        n = 0
        for r in await Radio.get_radios_async():
            if int(r.kind) == RADIO_KIND[kind]:
                await r.set_state_async(RadioState.ON if on else RadioState.OFF); n += 1
        return n
    return _winrt(go)


BT_AQS = ('(System.Devices.Aep.ProtocolId:="{e0cbf06c-cd8b-4647-bb8a-263b43f0f974}" OR '
          'System.Devices.Aep.ProtocolId:="{bb7bb05e-5972-42b5-94fc-76eaa7084d49}") AND '
          'System.Devices.Aep.IsPaired:=System.StructuredQueryType.Boolean#True')


def bt_devices():
    """Paired Bluetooth devices: name, address, connected?, kind (audio / input / phone / other)."""
    async def go():
        from winrt.windows.devices.enumeration import DeviceInformation, DeviceInformationKind
        keys = ["System.Devices.Aep.IsConnected", "System.Devices.Aep.DeviceAddress", "System.Devices.Aep.Category"]
        res = await DeviceInformation.find_all_async(BT_AQS, keys, DeviceInformationKind.ASSOCIATION_ENDPOINT)
        out, seen = [], set()
        for d in res:
            p = d.properties
            addr = (_unbox(p, keys[1]) or d.id[-17:]).lower()
            cat = " ".join(_unbox(p, keys[2]) or []).lower() if not isinstance(_unbox(p, keys[2]), str) else _unbox(p, keys[2]).lower()
            n = (d.name or "").strip()
            if not n or (addr, n) in seen:
                continue
            seen.add((addr, n))
            low = (n + " " + cat).lower()
            kind = ("audio" if any(w in low for w in ("audio", "headphone", "headset", "speaker", "buds", "airpods", "earbud", "sound", "jbl"))
                    else "input" if any(w in low for w in ("input", "mouse", "keyboard", "gamepad", "controller", "pen"))
                    else "phone" if any(w in low for w in ("phone", "galaxy", "iphone", "pixel", "xiaomi", "redmi")) else "other")
            out.append({"id": d.id, "name": n, "addr": addr, "on": bool(_unbox(p, keys[0])), "kind": kind})
        out.sort(key=lambda x: (not x["on"], x["name"].lower()))
        return out
    return _winrt(go) or []


def bt_audio(addr, name, connect):
    """Connect or disconnect a Bluetooth audio device like Windows does (scripts/BtAudio.cs). Returns drivers touched."""
    cs = os.path.join(ROOT, "scripts", "BtAudio.cs")
    q = lambda v: "'" + str(v).replace("'", "''") + "'"
    ps = "Add-Type -Path %s; [BtAudio]::Run(%s, %s, $%s)" % (q(cs), q(addr), q(name), "true" if connect else "false")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], capture_output=True, text=True,
                       creationflags=CREATE_NO_WINDOW, timeout=40)
    try:
        return int((r.stdout or "0").strip().splitlines()[-1])
    except Exception:
        dlog("bt audio: %s %s" % (r.stdout[-200:], r.stderr[-300:]))
        return 0


def _radio_manager():
    """Windows' airplane-mode switch (the same COM object its Quick Settings uses)."""
    import comtypes
    import comtypes.client
    from ctypes import POINTER, c_int, c_ulong
    from comtypes import GUID, COMMETHOD, HRESULT, IUnknown
    try:
        comtypes.CoInitialize()
    except OSError:
        pass

    class IRadioManager(IUnknown):
        _iid_ = GUID("{DB3AFBFB-08E6-46C6-AA70-BF9A34C30AB7}")
        _methods_ = [
            COMMETHOD([], HRESULT, "IsRMSupported", (["out"], POINTER(c_ulong), "state")),
            COMMETHOD([], HRESULT, "GetUIRadioInstances", (["out"], POINTER(POINTER(IUnknown)), "inst")),
            COMMETHOD([], HRESULT, "GetSystemRadioState", (["out"], POINTER(c_int), "enabled"), (["out"], POINTER(c_int), "a"), (["out"], POINTER(c_int), "b")),
            COMMETHOD([], HRESULT, "SetSystemRadioState", (["in"], c_int, "enabled")),
        ]
    return comtypes.client.CreateObject(GUID("{581333F6-28DB-41BE-BC7A-FF201F12F3F6}"), interface=IRadioManager,
                                        clsctx=comtypes.CLSCTX_LOCAL_SERVER)


def airplane():
    try:
        st = _radio_manager().GetSystemRadioState()
        return not bool(st[0] if isinstance(st, (tuple, list)) else st)
    except Exception as e:
        dlog("airplane: %s" % e)
        return None


def set_airplane(on):
    _radio_manager().SetSystemRadioState(0 if on else 1)
    return True


def _endpoint_volume():
    """The speakers' volume control (Windows Core Audio through pycaw)."""
    import comtypes
    try:
        comtypes.CoInitialize()
    except OSError:
        pass
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    d = AudioUtilities.GetSpeakers()
    ev = getattr(d, "EndpointVolume", None)
    if ev is not None:
        return ev
    from comtypes import CLSCTX_ALL
    iface = d.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return ctypes.cast(iface, ctypes.POINTER(IAudioEndpointVolume))


class DockApi:
    def __init__(self):
        self._window = None
        self._pins = None
        self._own = set()
        self._peek = False
        self._rect = (0, 0, 0, 0)

    def settings(self):
        s = load_settings()
        return {"style": s.get("dockStyle", "clear"), "opacity": s.get("dockOpacity", 35), "size": s.get("dockSize", 40),
                "lang": s.get("lang", "en"), "accent": s.get("accent", "#6E73FF"), "blur": bool(s.get("dockBlur", False)),
                "compact": bool(s.get("dockCompact", False)), "autohide": bool(s.get("dockAutoHide", False)),
                "hide": s.get("dockHide") or ("always" if s.get("dockAutoHide") else "smart"),
                "media": bool(s.get("dockMedia", True)), "edge": EDGE["now"], "tint": wallpaper_tint(),
                "minis": [k for k in (s.get("dockWidgets") or []) if isinstance(k, str)][:8], "minisAt": s.get("dockWidgetsAt", "tray")}

    def minis(self, keys):
        """Data for the small widgets on the taskbar (weather, prices, CPU...), from the desktop widgets' own code."""
        import widgets
        keys, out = set(keys or []), {}
        try:
            if keys & {"cpu", "ram", "battery"}:
                out["stats"] = widgets.stats()
            if "weather" in keys:
                out["weather"] = widgets.weather()
            if keys & {"usd", "eur", "coin"}:
                out["rates"] = widgets.rates()
        except Exception as e:
            dlog("minis: %s" % e)
        return out

    def _anchor(self, rect):
        """A button on our page (client pixels) as a rectangle on the screen."""
        try:
            h = next(iter(self._own))
            r = wt.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
            x, y, w, ht = [int(v) for v in rect]
            return (r.left + x, r.top + y, w, ht)
        except Exception:
            return None

    def peek(self, rect=None):
        """The ^ button: the hidden-icons panel, opened next to that button (not where Windows would put it)."""
        self._peek_at = self._anchor(rect) if rect else None
        self._peek = True
        return True

    def pins(self):
        """Apps pinned to the Windows taskbar, in the taskbar's own order, Store apps (WhatsApp, Calculator...) included.
        Read again every 30 seconds in case the user pins or unpins something."""
        import time
        # a new pin (or unpin) shows within a couple of seconds: Windows rewrites its list of pins in the registry
        if time.time() - getattr(self, "_fav_at", 0) > 2:
            self._fav_at = time.time()
            try:
                import winreg
                k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\Taskband")
                fav = hash(winreg.QueryValueEx(k, "Favorites")[0])
            except OSError:
                fav = 0
            try:
                fav ^= hash(tuple(sorted(os.listdir(PINS))))
            except OSError:
                pass
            if fav != getattr(self, "_fav", None):
                if getattr(self, "_fav", None) is not None:
                    self._pins = None
                self._fav = fav
        if self._pins is None or time.time() - getattr(self, "_pins_at", 0) > 30:
            self._pins_at = time.time()
            self._pins = self._read_pins()
        return self._pins

    def _read_pins(self):
        lnks = self._lnk_pins()
        try:
            import winreg
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\Taskband")
            blob = winreg.QueryValueEx(k, "Favorites")[0]
        except OSError:
            blob = b""
        import re
        pos = {}
        for off in (0, 1):
            s = blob[off:].decode("utf-16-le", "ignore")
            for m in re.finditer(r"[A-Za-z0-9.\-]+_[a-z0-9]{13}![A-Za-z0-9.\-]+", s):
                pos.setdefault("aumid:" + m.group(0), m.start() * 2 + off)
            for p in lnks:
                i = s.find(os.path.basename(p["lnk"]))
                if i >= 0:
                    pos.setdefault(p["lnk"], i * 2 + off)
        names = self._start_names() if any(k.startswith("aumid:") for k in pos) else {}
        out = [dict(p, order=pos.get(p["lnk"], 10 ** 9)) for p in lnks]
        for k, o in pos.items():
            if k.startswith("aumid:"):
                aumid = k[6:]
                out.append({"name": names.get(aumid) or aumid.split("_")[0].split(".")[-1], "lnk": k, "target": "", "aumid": aumid, "order": o})
        out.sort(key=lambda p: p["order"])
        return out

    def _start_names(self):
        if getattr(self, "_names", None) is None:
            try:
                r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-StartApps | ConvertTo-Json -Compress"],
                                   capture_output=True, creationflags=CREATE_NO_WINDOW, timeout=60)
                self._names = {a["AppID"]: a["Name"] for a in json.loads(r.stdout.decode("utf-8") or "[]")}
            except Exception:
                self._names = {}
        return self._names

    def _lnk_pins(self):
        if True:
            ps = ("$ws = New-Object -ComObject WScript.Shell; @(Get-ChildItem -LiteralPath '%s' -Filter *.lnk | Sort-Object Name | "
                  "ForEach-Object { [pscustomobject]@{ name = $_.BaseName; lnk = $_.FullName; target = $ws.CreateShortcut($_.FullName).TargetPath } }) | ConvertTo-Json -Compress") % PINS
            try:
                r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + ps],
                                   capture_output=True, creationflags=CREATE_NO_WINDOW, timeout=60)
                data = json.loads(r.stdout.decode("utf-8") or "[]")
                return data if isinstance(data, list) else [data]
            except Exception:
                return []

    def state(self):
        """Pinned apps + open windows, grouped by program. Icons go as short keys; the page fetches each picture once."""
        pins = self.pins()
        wins = open_windows(self._own)
        s = load_settings()
        STYLE.update(style=s.get("appStyle", "bubble"), opacity=100, color=s.get("glyphColor", "#FFFFFF"),   # full strength in the dock
                     round=bool(s.get("dockRound", False)))
        ds = s.get("dockStyle") or ""
        if (ds.startswith("mac") and ds != "mac") or ds.startswith("gen-mac-"):
            STYLE.update(style="original", round=False)          # the Mac looks: each app's own colourful icon on a round plate
        for p in pins:
            NAMES[p["lnk"]] = p["name"]
        for w in wins:
            if w["exe"] not in NAMES:
                NAMES[w["exe"]] = w["store"] or _pretty(w["exe"], w["title"])
        keys = icon_keys([p["lnk"] for p in pins] + list({w["exe"] for w in wins}))
        apps, by_exe, by_pkg = [], {}, {}
        for p in pins:
            a = {"id": p["lnk"], "name": p["name"], "lnk": p["lnk"], "exe": p["target"], "icon": keys.get(p["lnk"], ""), "windows": [], "pinned": True}
            apps.append(a)
            if p.get("aumid"):
                by_pkg[p["aumid"].split("!")[0].split("_")[0].lower() + "_"] = a      # "5319275a.whatsappdesktop_"
            elif p["target"]:
                by_exe[p["target"].lower()] = a
            elif p["name"].lower() in ("file explorer", "explorer"):
                by_exe[os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "explorer.exe").lower()] = a
        for w in wins:
            ex = w["exe"].lower()
            a = by_exe.get(ex) or next((v for k, v in by_pkg.items() if "\\windowsapps\\" in ex and ("\\" + k) in ex), None)
            if not a:
                a = {"id": w["exe"], "name": NAMES.get(w["exe"]) or w["title"], "lnk": "", "exe": w["exe"].split("|")[0],
                     "icon": keys.get(w["exe"], ""), "windows": [], "pinned": False}
                apps.append(a)
                by_exe[ex] = a
            a["windows"].append({"hwnd": w["hwnd"], "title": w["title"], "min": w["min"]})
        fg = u32.GetForegroundWindow()
        for a in apps:
            a["active"] = any(w["hwnd"] == fg for w in a["windows"])
        return ordered(apps, s.get("dockOrder") or [])

    def save_order(self, ids):
        """Icons dragged to a new place: remember the order (kept for apps that are closed for now, too)."""
        ids = [str(i) for i in ids if isinstance(i, str)][:200]
        s = load_settings()
        old = [i for i in (s.get("dockOrder") or []) if i not in ids]
        s["dockOrder"] = ids + old[:100]
        write_settings(s)
        return True

    # ---------------------------------------------------------------- now playing (music bar)
    def media(self):
        if not load_settings().get("dockMedia", True):
            return None
        try:
            import media
            media.start(dlog)
            return media.now()
        except Exception as e:
            dlog("media: %s" % e)
            return None

    def media_cmd(self, cmd):
        try:
            import media
            return media.command(cmd)
        except Exception as e:
            dlog("media cmd: %s" % e)
            return False

    def extra_css(self):
        """Designs that arrived through the online catalog after this version was installed."""
        try:
            import catalog
            return catalog.load().get("css", "")
        except Exception:
            return ""

    def icons(self, keys):
        """The pictures for icon keys the page has not seen yet."""
        return {k: _URLS.get(k, "") for k in keys}

    def thumbs(self, hwnds):
        """Pictures of an app's windows for the hover preview (several windows: pick one, like on the Windows taskbar)."""
        return {str(h): window_thumb(int(h)) for h in (hwnds or [])[:8]}

    def focus_window(self, hwnd):
        h = wt.HWND(int(hwnd))
        if u32.IsIconic(h):
            u32.ShowWindow(h, 9)
        u32.keybd_event(0x12, 0, 0, 0); u32.keybd_event(0x12, 0, 2, 0)
        u32.SetForegroundWindow(h)
        return True

    def close_window(self, hwnd):
        u32.PostMessageW(wt.HWND(int(hwnd)), 0x0010, 0, 0)    # WM_CLOSE: the app may still ask to save
        return True

    def click(self, app):
        if app.get("windows"):
            activate(app["windows"][0]["hwnd"])
        elif app.get("lnk", "").startswith("aumid:"):
            os.startfile("shell:AppsFolder\\" + app["lnk"][6:])
        elif app.get("lnk"):
            os.startfile(app["lnk"])
        elif app.get("exe"):
            os.startfile(app["exe"])

    # ---------------------------------------------------------------- tray corner (Wi-Fi, sound, battery, language, clock)
    def tray(self):
        out = {"net": bool(ctypes.windll.wininet.InternetGetConnectedState(ctypes.byref(wt.DWORD()), 0)), "battery": None, "lang": ""}
        class SPS(ctypes.Structure):
            _fields_ = [("ac", ctypes.c_byte), ("flag", ctypes.c_byte), ("pct", ctypes.c_byte), ("saver", ctypes.c_byte), ("life", wt.DWORD), ("full", wt.DWORD)]
        sp = SPS()
        if k32.GetSystemPowerStatus(ctypes.byref(sp)) and not (sp.flag & 128) and 0 <= (sp.pct & 0xFF) <= 100:   # 128 = no battery
            out["battery"] = {"pct": sp.pct & 0xFF, "charging": sp.ac == 1}
        try:
            tid = u32.GetWindowThreadProcessId(self._user_window(), None)
            out["lang"] = lang_code(u32.GetKeyboardLayout(tid) & 0xFFFF)
        except Exception:
            pass
        out["muted"] = False
        return out

    def _keys(self, *vk):
        for v in vk:
            u32.keybd_event(v, 0, 0, 0)
        for v in reversed(vk):
            u32.keybd_event(v, 0, 2, 0)

    def _open_panel(self, keys, rect):
        """Open a Windows panel by its shortcut, then move it next to the button that was clicked on our taskbar."""
        pre = shell_popups()
        self._keys(*keys)
        at = self._anchor(rect) if rect else None
        if at:
            # these panels slide in with an animation and Windows may put them back once: keep them in place a little longer
            threading.Thread(target=place_popup, args=(pre, at, EDGE["now"], 2.5, 2.0), daemon=True).start()
        return True

    # ------------------------------------------------- Glassy's own glass panels (Wi-Fi, sound, brightness)
    # Windows 11 keeps its own Quick Settings and calendar panels in a shell layer that other programs can't move,
    # so they always open at the screen's corner. The dock draws its own panels instead, next to the button.
    def quick_state(self):
        """Wi-Fi networks, the volume and whether the screen brightness can be set, for the glass panel."""
        out = {"nets": [], "ssid": "", "vol": None, "mute": False}
        try:
            out["ssid"], out["nets"] = wifi_scan()
        except Exception:
            pass
        try:
            ev = _endpoint_volume()
            out["vol"] = round(ev.GetMasterVolumeLevelScalar() * 100)
            out["mute"] = bool(ev.GetMute())
        except Exception:
            pass
        return out

    def wifi_connect(self, ssid):
        """Join a network this PC already knows; new networks need a password, so Windows' own page opens."""
        try:
            known = wifi_profiles()
            if ssid in known:
                r = subprocess.run(["netsh", "wlan", "connect", "name=" + ssid], capture_output=True,
                                   creationflags=CREATE_NO_WINDOW, timeout=15)
                return "ok" if r.returncode == 0 else "fail"
        except Exception:
            pass
        os.startfile("ms-settings:network-wifi")
        return "settings"

    def radio_state(self):
        """Tiles of the glass panel: Wi-Fi, Bluetooth and airplane mode (None = this PC has no such switch)."""
        out = {"wifi": None, "bt": None, "air": None}
        try:
            out.update(radios())
        except Exception as e:
            dlog("radios: %s" % e)
        out["air"] = airplane()
        return out

    def radio_set(self, kind, on):
        try:
            if kind == "air":
                set_airplane(bool(on))
            else:
                set_radio(kind, bool(on))
            return True
        except Exception as e:
            dlog("radio set %s: %s" % (kind, e))
            os.startfile("ms-settings:" + {"wifi": "network-wifi", "bt": "bluetooth", "air": "network-airplanemode"}[kind])
            return False

    def bt_list(self):
        try:
            return bt_devices()
        except Exception as e:
            dlog("bt list: %s" % e)
            return None

    def bt_toggle(self, addr, name, connect):
        """Audio devices connect and disconnect right here; for others Windows has no switch: its page opens."""
        try:
            if bt_audio(addr, name, bool(connect)):
                return "ok"
        except Exception as e:
            dlog("bt toggle: %s" % e)
        os.startfile("ms-settings:bluetooth")
        return "settings"

    def set_volume(self, v, mute=None):
        try:
            ev = _endpoint_volume()
            if v is not None:
                ev.SetMasterVolumeLevelScalar(max(0.0, min(1.0, float(v) / 100)), None)
            if mute is not None:
                ev.SetMute(1 if mute else 0, None)
            return True
        except Exception:
            # no Core Audio here: fall back to the volume keys
            vk = 0xAD if mute is not None else (0xAF if (v or 0) >= 50 else 0xAE)
            self._keys(vk)
            return False

    def volume_step(self, d):
        """Mouse wheel over the sound button: volume up or down a little; returns the new volume."""
        try:
            ev = _endpoint_volume()
            v = max(0.0, min(1.0, ev.GetMasterVolumeLevelScalar() + float(d) / 100))
            ev.SetMasterVolumeLevelScalar(v, None)
            if v > 0 and ev.GetMute():
                ev.SetMute(0, None)
            return round(v * 100)
        except Exception:
            self._keys(0xAF if d > 0 else 0xAE)
            return None

    def brightness(self):
        """The built-in screen's brightness (laptops), or None for a desktop monitor."""
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "(Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightness -ErrorAction Stop | Select-Object -First 1).CurrentBrightness"],
                               capture_output=True, text=True, creationflags=CREATE_NO_WINDOW, timeout=10)
            return int(r.stdout.strip()) if r.stdout.strip().isdigit() else None
        except Exception:
            return None

    def set_brightness(self, v):
        v = max(0, min(100, int(v)))
        subprocess.Popen(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightnessMethods | "
                          "Invoke-CimMethod -MethodName WmiSetBrightness -Arguments @{Timeout=1; Brightness=%d}" % v],
                         creationflags=CREATE_NO_WINDOW)
        return True

    def open_settings(self, what):
        pages = {"wifi": "ms-settings:network-wifi", "bluetooth": "ms-settings:bluetooth", "sound": "ms-settings:sound",
                 "display": "ms-settings:display", "time": "ms-settings:dateandtime", "network": "ms-settings:network",
                 "bt-add": "ms-settings-connectabledevices:devicediscovery"}
        if what in pages:
            os.startfile(pages[what])
        elif what == "windows-quick":
            self._keys(0x5B, 0x41)                       # Windows' own Quick Settings, at its usual place
        elif what == "windows-notes":
            self._keys(0x5B, 0x4E)                       # Windows' notification centre
        return True

    def quick_settings(self, rect=None):
        return self._open_panel((0x5B, 0x41), rect)      # Win+A: Wi-Fi, Bluetooth, sound, brightness

    def native_menu(self, app, rect=None):
        """Right-click: show the app's own Windows menu (recent files, new window, pin...). False = not found."""
        import time
        self._menu_at = self._anchor(rect) if rect else None
        exe = os.path.basename((app.get("exe") or "").split("|")[0]).lower()
        if exe in ("explorer.exe", "applicationframehost.exe"):
            exe = ""
        self._native_failed = None
        self._native = ((app.get("name") or "")[:80], exe)
        for _ in range(160):                                 # wait for the watcher's answer (about a second)
            time.sleep(0.05)
            if self._native is None:
                return not self._native_failed
        return False

    def keyboard(self):
        """The Windows touch keyboard, at once. Only if Windows refuses the direct call, the (invisible) Windows tray
        button is pressed instead (slower: it needs PowerShell)."""
        try:
            if touch_keyboard():
                return True
        except Exception as e:
            dlog("keyboard: %s" % e)
        self._kbd = True
        return True

    def notifications(self, rect=None):
        return self._open_panel((0x5B, 0x4E), rect)      # Win+N: notifications and calendar

    def _user_window(self):
        """The window the user is working in (not the dock itself, which takes the focus when it is clicked)."""
        fg = u32.GetForegroundWindow()
        pid = wt.DWORD(); u32.GetWindowThreadProcessId(fg, ctypes.byref(pid))
        if fg and pid.value != os.getpid():
            self._last_fg = fg
        return getattr(self, "_last_fg", 0) or fg

    def switch_lang(self):
        """Next keyboard language for the app the user is typing in: Windows keeps one language per app, so the
        shortcut must reach that app, not the dock that was just clicked."""
        import time
        target = self._user_window()
        if target and target != u32.GetForegroundWindow():
            # hand the foreground back to that app (the click gave it to the dock); joining the input of the two
            # threads for a moment is what lets Windows accept the switch
            fg = u32.GetForegroundWindow()
            a = u32.GetWindowThreadProcessId(fg, None); b = k32.GetCurrentThreadId()
            u32.AttachThreadInput(b, a, True)
            u32.keybd_event(0x12, 0, 0, 0); u32.keybd_event(0x12, 0, 2, 0)
            u32.SetForegroundWindow(target); u32.BringWindowToTop(target)
            u32.AttachThreadInput(b, a, False)
            for _ in range(15):
                if u32.GetForegroundWindow() == target:
                    break
                time.sleep(0.02)
        # the next LANGUAGE: a PC may have two keyboards of one language (two Persian ones here), and Win+Space stops
        # on each; so press it until the language really changes. (Posting WM_INPUTLANGCHANGEREQUEST is ignored by
        # Chrome, Electron and many other apps, Win+Space works everywhere.)
        class GTI(ctypes.Structure):
            _fields_ = [("cb", wt.DWORD), ("flags", wt.DWORD), ("act", wt.HWND), ("focus", wt.HWND), ("cap", wt.HWND),
                        ("menu", wt.HWND), ("size", wt.HWND), ("caret", wt.HWND), ("rc", wt.RECT)]

        def lang_now():
            g = GTI(); g.cb = ctypes.sizeof(g)
            u32.GetGUIThreadInfo(0, ctypes.byref(g))
            return u32.GetKeyboardLayout(u32.GetWindowThreadProcessId(g.focus or u32.GetForegroundWindow(), None)) & 0xFFFF
        try:
            n = max(1, u32.GetKeyboardLayoutList(0, None))
            start = lang_now()
            for _ in range(n):
                self._keys(0x5B, 0x20)            # Win+Space: next keyboard layout
                for _ in range(25):
                    time.sleep(0.02)
                    if lang_now() != start:
                        dlog("lang %s -> %s" % (hex(start), hex(lang_now())))
                        return lang_code(lang_now())
            dlog("lang: no change from %s" % hex(start))
        except Exception as e:
            dlog("lang: %s" % e)
            self._keys(0x5B, 0x20)
        return True
    def app_action(self, app, action):
        """Right-click menu on a taskbar app."""
        wins = [w["hwnd"] for w in app.get("windows") or []]
        if action == "new":
            lnk = app.get("lnk") or ""
            if lnk.startswith("aumid:"):
                os.startfile("shell:AppsFolder\\" + lnk[6:])
            elif lnk:
                os.startfile(lnk)
            elif app.get("exe"):
                os.startfile(app["exe"])
        elif action == "close":
            for h in wins:
                u32.PostMessageW(wt.HWND(h), 0x0010, 0, 0)                 # WM_CLOSE: the app may still ask to save
        elif action == "minimize":
            for h in wins:
                u32.ShowWindow(wt.HWND(h), 6)
        elif action == "restore":
            for h in wins:
                u32.ShowWindow(wt.HWND(h), 9)
            if wins:
                activate(wins[0])
        elif action == "folder":
            exe = app.get("exe") or ""
            if exe and os.path.exists(exe):
                subprocess.Popen(["explorer.exe", "/select,", exe])
        elif action == "glassify":
            self.open_glassify()
        return True

    def start(self):
        u32.keybd_event(0x5B, 0, 0, 0); u32.keybd_event(0x5B, 0, 2, 0)   # Windows key: open Start

    def open_glassify(self):
        exe = os.path.join(ROOT, "Glassify.exe")
        os.startfile(exe if os.path.exists(exe) else sys.executable)

    def set_region(self, x, y, w, h, r, dock=None):
        """Only the dock itself takes mouse clicks; the rest of the strip passes them to the windows behind.
        `dock` is the dock's own rectangle (without the room left for labels), for showing and hiding it."""
        self._rect = (x, y, w, h)
        self._wide = not dock                          # a panel, menu or previews are open: keep the dock up
        if dock:
            self._dock = tuple(dock)
        try:
            hwnd = self._window.native.Handle.ToInt32()
            rgn = ctypes.windll.gdi32.CreateRoundRectRgn(int(x), int(y), int(x + w) + 1, int(y + h) + 1, int(r), int(r))
            u32.SetWindowRgn(hwnd, rgn, True)
        except Exception as e:
            print("region:", e)
        return True

    def set_blur(self, on):
        """Windows 11 only draws real blur behind the ACTIVE window, so a dock (never active) would turn black.
        The "frosted" look is therefore drawn by the page itself (milky glass, see body.frost in dock.css)."""
        return True

    def bar_rect(self, x, y, w, h, r):
        return True

    def _sync_blur(self):
        return None
    def save(self, key, value):
        s = load_settings()
        s[key] = value
        write_settings(s)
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


def place(window, height, edge="bottom"):
    """The dock's window: a strip along its edge of the screen (the page draws the dock inside it)."""
    sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
    if edge in ("left", "right"):
        w = 440                                          # wide enough for window previews and panels beside the bar
        window.resize(w, sh)
        window.move(0 if edge == "left" else sw - w, 0)
    else:
        window.resize(sw, height)
        window.move(0, 0 if edge == "top" else sh - height)


STATE_FILE = os.path.join(DATA, "dock-taskbar.json")
STOP_FILE = os.path.join(DATA, "dock.stop")


def restore_taskbar_if_needed():
    """Called by Glassify at start: if a dock died without cleaning up, give the Windows taskbar back."""
    show_taskbar(True)
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            st = json.load(f)["state"]
        set_taskbar_state(st)
        os.remove(STATE_FILE)
        return True
    except Exception:
        return False


MUTEX = "Local\\GlassifyDock"


def is_running():
    """True while a Glassify taskbar runs (started from the window, the tray or by hand)."""
    h = k32.OpenMutexW(0x00100000, False, MUTEX)      # SYNCHRONIZE
    if h:
        k32.CloseHandle(h)
        return True
    return False


def main():
    global _mutex
    _mutex = k32.CreateMutexW(None, False, MUTEX)
    if k32.GetLastError() == 183:                      # ERROR_ALREADY_EXISTS: one taskbar is enough
        return
    api = DockApi()
    try:
        os.remove(STOP_FILE)
    except OSError:
        pass
    height = 470                                         # room above the bar for previews, labels and the glass panels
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
        pt = wt.POINT()
        hidden, peek_until, last_cfg, cfg, last_full, last_top = False, 0, 0, {}, 0, 0
        home = (0, u32.GetSystemMetrics(1) - height)
        try:
            native_menu_helper()                                 # ready before the first right-click
        except Exception:
            pass
        while True:
            time.sleep(0.12)
            if os.path.exists(STOP_FILE):
                try:
                    os.remove(STOP_FILE)
                except OSError:
                    pass
                win.destroy()
                return
            now = time.time()
            sh = u32.GetSystemMetrics(1)                         # read every time: resolution and scaling can change
            if now - last_cfg > 2:
                cfg, last_cfg = api.settings(), now
                edge = dock_edge(load_settings().get("dockEdge", "auto"))
                if edge != EDGE["now"]:                          # the user moved the taskbar (or picked another edge)
                    dlog("edge: %s -> %s" % (EDGE["now"], edge))
                    EDGE["now"] = edge
                    try:
                        appbar(win.native.Handle.ToInt32(), 0)
                        place(win, height, edge)
                    except Exception as e:
                        dlog("edge place: %s" % e)
                    hidden = False
                    cfg = api.settings()
            try:
                h = win.native.Handle.ToInt32()
            except Exception:
                continue
            u32.GetCursorPos(ctypes.byref(pt))
            api._user_window()                                  # remember the app the user works in
            cmdf = os.path.join(DATA, "dock.cmd")              # test hook: "peek" or "menu:<name>|<exe>"
            if os.path.exists(cmdf):
                try:
                    with open(cmdf, encoding="utf-8") as fh:
                        cmd = fh.read().strip()
                    os.remove(cmdf)
                    if cmd == "peek":
                        api._peek = True
                    elif cmd == "notop":                     # test: lose "always on top" like some full-screen programs cause
                        u32.SetWindowPos(h, ctypes.c_void_p(-2), 0, 0, 0, 0, 0x0013)
                        dlog("notop")
                    elif cmd == "lang":
                        api.switch_lang()
                    elif cmd == "kbd":
                        t0 = time.time(); r = touch_keyboard(); dlog("kbd direct=%s %.0f ms" % (r, (time.time() - t0) * 1000))
                    elif cmd == "media":
                        dlog("media now: %r" % (api.media(),))
                    elif cmd.startswith("qs:"):            # test hook: as if the Wi-Fi/sound button at x,y,w,h was clicked
                        api.quick_settings([int(v) for v in cmd[3:].split(",")])
                    elif cmd.startswith("peek:"):          # test hook: as if the ^ button at x,y,w,h (window pixels) was clicked
                        api.peek([int(v) for v in cmd[5:].split(",")])
                    elif cmd.startswith("menu:"):
                        api._native = tuple((cmd[5:] + "|").split("|")[:2])
                except Exception as e:
                    dlog("cmd: %s" % e)
            # 1) clock clicked: show the Windows taskbar until the mouse has left it for a moment
            if api._peek:
                api._peek, peek_until = False, now + 10
                ghost_taskbar(True)
                tb = u32.FindWindowW("Shell_TrayWnd", None)
                pre = shell_popups()
                u32.SetForegroundWindow(tb)                  # slides the (auto-hide, invisible) taskbar in: Windows builds its buttons
                try:
                    hp = native_menu_helper()
                    hp.stdin.write("%d|__tray__|\n" % tb); hp.stdin.flush()
                    ans = hp.stdout.readline().strip(); dlog("tray -> %r" % ans)
                    if ans == "ok":
                        threading.Thread(target=place_popup, args=(pre, getattr(api, "_peek_at", None), EDGE["now"]), daemon=True).start()
                    if ans != "ok":
                        raise RuntimeError("tray button not found")
                except Exception as e:
                    print("tray:", e)
                    subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", OPEN_TRAY % tb],
                                     creationflags=CREATE_NO_WINDOW)
            if getattr(api, "_native", None):
                name, exe = api._native
                ghost_taskbar(True)
                tb = u32.FindWindowW("Shell_TrayWnd", None)
                pre = shell_popups()
                u32.SetForegroundWindow(tb)                  # slides the (auto-hide, invisible) taskbar in: Windows builds its buttons
                try:
                    hp = native_menu_helper()
                    hp.stdin.write("%d|%s|%s\n" % (tb, name.replace("|", " "), exe.replace("|", " ")))
                    hp.stdin.flush()
                    ans = hp.stdout.readline().strip(); dlog("menu %r %r -> %r" % (name, exe, ans))
                    if ans == "ok":
                        threading.Thread(target=place_popup, args=(pre, getattr(api, "_menu_at", None), EDGE["now"]), daemon=True).start()
                    r = 0 if ans == "ok" else 1
                except Exception as e:
                    dlog("menu error: %s" % e)
                    r = 1
                if r == 0:
                    peek_until = time.time() + 12            # keep the (invisible) taskbar while the menu is open
                else:
                    api._native_failed = True
                api._native = None
            if getattr(api, "_kbd", False):
                api._kbd, peek_until = False, now + 4
                ghost_taskbar(True)
                tb = u32.FindWindowW("Shell_TrayWnd", None)
                u32.SetForegroundWindow(tb)                  # slides the (auto-hide, invisible) taskbar in: Windows builds its buttons
                subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", OPEN_KEYBOARD % tb],
                                 creationflags=CREATE_NO_WINDOW)
            if peek_until:
                if now < peek_until:
                    continue
                peek_until = 0
            show_taskbar(False)
            # 2) how the dock shares the bottom of the screen:
            #    "smart"  (default) programs use the whole screen; the dock slides away only while a window covers it
            #    "always" slides away whenever the mouse leaves it
            #    "never"  keeps its own strip, like the Windows taskbar (maximised windows stop above it)
            mode = cfg.get("hide", "smart")
            k = u32.GetDpiForWindow(h) / 96.0 if hasattr(u32, "GetDpiForWindow") else 1.0
            if mode == "never":
                size = int(cfg.get("size", 40))
                appbar(h, int((size + (22 if cfg.get("compact") else 34)) * k), EDGE["now"])
            else:
                appbar(h, 0)
            if now - last_full > 2:
                last_full = now
                try:
                    keep_full_screen(before, _appbar["h"], dlog)
                except Exception as e:
                    dlog("full screen: %s" % e)
            if mode == "never":
                if hidden:
                    slide(h, False); hidden = False
                continue
            # where the dock itself is on the screen (the page tells its rectangle inside the strip)
            sw = u32.GetSystemMetrics(0)
            e = EDGE["now"]
            x, y, w, hh = getattr(api, "_dock", None) or api._rect
            if not hidden:                                       # the strip is at home: remember where that is
                wr = wt.RECT(); u32.GetWindowRect(h, ctypes.byref(wr)); home = (wr.left, wr.top)
            ox, oy = home
            L, T, R, B = ox + x, oy + y, ox + x + w, oy + y + hh
            if e == "bottom":
                at_edge, B = pt.y >= sh - 2, sh
            elif e == "top":
                at_edge, T = pt.y <= 1, 0
            elif e == "left":
                at_edge, L = pt.x <= 1, 0
            else:
                at_edge, R = pt.x >= sw - 2, sw
            on_dock = not hidden and L - 8 <= pt.x <= R + 8 and T - 8 <= pt.y <= B + 8
            covered = mode == "always" or dock_covered(h, L, R, T, B)
            want = at_edge or on_dock or not covered or getattr(api, "_wide", False)
            if want and hidden:
                on_top(h)
                slide(h, False); hidden = False; api._away = 0; api._hidden = False; api._sync_blur()
                last_top = now
            elif want and now - last_top > 1:
                on_top(h)                                    # full-screen programs can push the dock behind them
                last_top = now
            elif not want and not hidden:
                if not getattr(api, "_away", 0):
                    api._away = now
                elif now - api._away > (0.8 if mode == "always" else 0.35):
                    api._hidden = True; api._sync_blur(); slide(h, True); hidden = True; api._away = 0
            if want:
                api._away = 0
    def on_top(h):
        """Back above every window, also when a full-screen program took "always on top" away."""
        u32.SetWindowPos(h, ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0013)          # HWND_TOPMOST, NOSIZE|NOMOVE|NOACTIVATE
        if u32.GetWindowLongW(h, GWL_EXSTYLE) & 0x8 == 0:
            u32.SetWindowPos(h, ctypes.c_void_p(-2), 0, 0, 0, 0, 0x0013)
            u32.SetWindowPos(h, ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0013)

    def slide(h, away):
        import time
        r = wt.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
        sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
        e = EDGE["now"]
        W, H = r.right - r.left, r.bottom - r.top
        home = {"bottom": (0, sh - H), "top": (0, 0), "left": (0, 0), "right": (sw - W, 0)}.get(e, (0, sh - H))
        gone = {"bottom": (0, sh), "top": (0, -H), "left": (-W, 0), "right": (sw, 0)}.get(e, (0, sh))
        for i in range(1, 9):
            k = i / 8.0
            k = k if away else 1 - k
            u32.SetWindowPos(h, 0, int(home[0] + (gone[0] - home[0]) * k), int(home[1] + (gone[1] - home[1]) * k), 0, 0,
                             0x0001 | 0x0004 | 0x0010)   # NOSIZE|NOZORDER|NOACTIVATE
            time.sleep(0.012)

    threading.Thread(target=watch_stop, daemon=True).start()

    def shown():
        EDGE["now"] = dock_edge(load_settings().get("dockEdge", "auto"))
        place(win, height, EDGE["now"])
        try:
            h = win.native.Handle.ToInt32()
            api._own.add(h)
            ex = u32.GetWindowLongW(h, GWL_EXSTYLE)
            u32.SetWindowLongW(h, GWL_EXSTYLE, (ex | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW)   # not in Alt+Tab
            # see-through window: the glass is drawn by the page itself
            class MARGINS(ctypes.Structure):
                _fields_ = [("l", ctypes.c_int), ("r", ctypes.c_int), ("t", ctypes.c_int), ("b", ctypes.c_int)]
            dwm.DwmExtendFrameIntoClientArea(h, ctypes.byref(MARGINS(-1, -1, -1, -1)))
            set_accent(h, False)                                      # the window stays clear; blur = BlurPane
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
        ghost_taskbar(False)
        try:
            appbar(win.native.Handle.ToInt32(), 0)
        except Exception:
            pass
        show_taskbar(True)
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
        show_taskbar(True)
        set_taskbar_state(before)
        try:
            os.remove(STATE_FILE)
        except OSError:
            pass


if __name__ == "__main__":
    main()
