// The apps on the bar: the ones pinned to the Windows taskbar, then any other program with an open window.
use std::cell::RefCell;
use std::collections::HashMap;
use windows::core::*;
use windows::Win32::Foundation::*;
use windows::Win32::Graphics::Direct2D::ID2D1Bitmap1;
use windows::Win32::Graphics::Dwm::*;
use windows::Win32::Graphics::Gdi::DeleteObject;
use windows::Win32::Graphics::Imaging::*;
use windows::Win32::System::Com::*;
use windows::Win32::System::SystemInformation::GetLocalTime;
use windows::Win32::System::Threading::*;
use windows::Win32::UI::Input::KeyboardAndMouse::*;
use windows::Win32::UI::Shell::*;
use windows::Win32::UI::WindowsAndMessaging::*;

use crate::gfx::Gfx;

#[derive(Clone)]
pub struct App {
    pub key: String,  // what groups windows: the program's path, lower case
    pub path: String, // what a click starts when nothing is open: the pinned shortcut or the program
    pub icon: Option<ID2D1Bitmap1>,
    pub windows: Vec<isize>,
    pub active: bool,
    pub pinned: bool,
}

thread_local! {
    static LNK: RefCell<HashMap<String, String>> = RefCell::new(HashMap::new());     // shortcut -> program
    static ICONS: RefCell<HashMap<String, Option<ID2D1Bitmap1>>> = RefCell::new(HashMap::new());
}

fn wide(s: &str) -> Vec<u16> {
    s.encode_utf16().chain(std::iter::once(0)).collect()
}

fn pinned_dir() -> String {
    std::env::var("APPDATA").unwrap_or_default() + r"\Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar"
}

fn lnk_target(lnk: &str) -> String {
    if let Some(t) = LNK.with(|m| m.borrow().get(lnk).cloned()) {
        return t;
    }
    let t = unsafe {
        (|| -> Result<String> {
            let sl: IShellLinkW = CoCreateInstance(&ShellLink, None, CLSCTX_INPROC_SERVER)?;
            let pf: IPersistFile = sl.cast()?;
            let w = wide(lnk);
            pf.Load(PCWSTR(w.as_ptr()), STGM_READ)?;
            let mut buf = [0u16; 520];
            sl.GetPath(&mut buf, std::ptr::null_mut(), 0)?;
            let n = buf.iter().position(|&c| c == 0).unwrap_or(0);
            Ok(String::from_utf16_lossy(&buf[..n]).to_lowercase())
        })()
        .unwrap_or_default()
    };
    LNK.with(|m| m.borrow_mut().insert(lnk.to_string(), t.clone()));
    t
}

fn icon_of(g: &Gfx, key: &str, file: &str, hwnd: Option<HWND>) -> Option<ID2D1Bitmap1> {
    if let Some(b) = ICONS.with(|m| m.borrow().get(key).cloned()) {
        return b;
    }
    let b = unsafe {
        let from_file = (|| -> Option<ID2D1Bitmap1> {
            if file.is_empty() {
                return None;
            }
            let w = wide(file);
            let f: IShellItemImageFactory = SHCreateItemFromParsingName(PCWSTR(w.as_ptr()), None).ok()?;
            let hbm = f.GetImage(SIZE { cx: 96, cy: 96 }, SIIGBF_ICONONLY | SIIGBF_BIGGERSIZEOK).ok()?;
            let src = g.wic.CreateBitmapFromHBITMAP(hbm, None, WICBitmapUsePremultipliedAlpha);
            let _ = DeleteObject(hbm);
            g.bitmap(&src.ok()?.cast().ok()?)
        })();
        from_file.or_else(|| {
            // no file to ask (store apps): the window's own icon
            let h = hwnd?;
            let mut r = 0usize;
            let _ = SendMessageTimeoutW(h, WM_GETICON, WPARAM(ICON_BIG as usize), LPARAM(0), SMTO_ABORTIFHUNG, 200, Some(&mut r));
            if r == 0 {
                r = GetClassLongPtrW(h, GCLP_HICON);
            }
            if r == 0 {
                return None;
            }
            let src = g.wic.CreateBitmapFromHICON(HICON(r as _)).ok()?;
            g.bitmap(&src.cast().ok()?)
        })
    };
    ICONS.with(|m| m.borrow_mut().insert(key.to_string(), b.clone()));
    b
}

fn exe_of(h: HWND) -> String {
    unsafe {
        let mut pid = 0u32;
        GetWindowThreadProcessId(h, Some(&mut pid));
        let Ok(p) = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, false, pid) else { return String::new() };
        let mut buf = [0u16; 520];
        let mut n = buf.len() as u32;
        let ok = QueryFullProcessImageNameW(p, PROCESS_NAME_WIN32, PWSTR(buf.as_mut_ptr()), &mut n).is_ok();
        let _ = CloseHandle(p);
        if ok { String::from_utf16_lossy(&buf[..n as usize]).to_lowercase() } else { String::new() }
    }
}

fn is_app_window(h: HWND, own: HWND) -> bool {
    unsafe {
        if h == own || !IsWindowVisible(h).as_bool() || !GetWindow(h, GW_OWNER).unwrap_or_default().is_invalid() {
            return false;
        }
        let ex = GetWindowLongW(h, GWL_EXSTYLE) as u32;
        if ex & WS_EX_TOOLWINDOW.0 != 0 && ex & WS_EX_APPWINDOW.0 == 0 {
            return false;
        }
        if GetWindowTextLengthW(h) == 0 {
            return false;
        }
        let mut cloaked = 0u32;
        let _ = DwmGetWindowAttribute(h, DWMWA_CLOAKED, &mut cloaked as *mut _ as _, 4);
        cloaked == 0
    }
}

pub fn list(own: HWND, g: &Gfx, old: &[App]) -> Vec<App> {
    let mut out: Vec<App> = Vec::new();
    // pinned, in the Windows taskbar's folder (sorted by name: Windows keeps its own order in the registry)
    if let Ok(rd) = std::fs::read_dir(pinned_dir()) {
        let mut l: Vec<String> = rd.flatten().map(|e| e.path().to_string_lossy().to_string()).filter(|p| p.to_lowercase().ends_with(".lnk")).collect();
        l.sort();
        for lnk in l {
            let t = lnk_target(&lnk);
            let key = if t.is_empty() { lnk.to_lowercase() } else { t };
            let icon = icon_of(g, &key, &lnk, None);
            out.push(App { key, path: lnk, icon, windows: vec![], active: false, pinned: true });
        }
    }
    // windows, top of the stack first
    let mut wins: Vec<HWND> = Vec::new();
    unsafe extern "system" fn cb(h: HWND, l: LPARAM) -> BOOL {
        (*(l.0 as *mut Vec<HWND>)).push(h);
        TRUE
    }
    unsafe {
        let _ = EnumWindows(Some(cb), LPARAM(&mut wins as *mut _ as isize));
    }
    let fg = unsafe { GetForegroundWindow() };
    let mut extra: Vec<App> = Vec::new();
    for h in wins.into_iter().filter(|&h| is_app_window(h, own)) {
        let exe = exe_of(h);
        let key = if exe.is_empty() || exe.ends_with("applicationframehost.exe") { format!("hwnd:{}", h.0 as isize) } else { exe.clone() };
        let slot = out.iter_mut().chain(extra.iter_mut()).find(|a| a.key == key);
        match slot {
            Some(a) => a.windows.push(h.0 as isize),
            None => {
                let icon = icon_of(g, &key, if key.starts_with("hwnd:") { "" } else { &exe }, Some(h));
                extra.push(App { key, path: exe, icon, windows: vec![h.0 as isize], active: false, pinned: false });
            }
        }
    }
    // keep programs where they were on the bar (no jumping around when focus changes)
    extra.sort_by_key(|a| old.iter().position(|o| o.key == a.key).unwrap_or(usize::MAX));
    out.extend(extra);
    for a in &mut out {
        a.active = a.windows.contains(&(fg.0 as isize));
    }
    out
}

pub fn activate(a: &App) {
    unsafe {
        if a.windows.is_empty() {
            let w = wide(&a.path);
            ShellExecuteW(None, w!("open"), PCWSTR(w.as_ptr()), None, None, SW_SHOWNORMAL);
            return;
        }
        let fg = GetForegroundWindow();
        let h = HWND(a.windows[0] as _);
        if a.windows.contains(&(fg.0 as isize)) && !IsIconic(fg).as_bool() {
            let _ = ShowWindow(fg, SW_MINIMIZE); // clicking the app in front puts it away, like Windows
            return;
        }
        if IsIconic(h).as_bool() {
            let _ = ShowWindow(h, SW_RESTORE);
        }
        if !SetForegroundWindow(h).as_bool() {
            // Windows only lets the program with the last input bring a window forward: a tap of Alt counts
            keybd_event(VK_MENU.0 as u8, 0, KEYBD_EVENT_FLAGS(0), 0);
            keybd_event(VK_MENU.0 as u8, 0, KEYEVENTF_KEYUP, 0);
            let _ = SetForegroundWindow(h);
        }
    }
}

pub fn clock() -> String {
    let t = unsafe { GetLocalTime() };
    format!("{:02}:{:02}", t.wHour, t.wMinute)
}
