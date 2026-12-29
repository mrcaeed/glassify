// Glassy's native taskbar (first step of the Rust version).
// One small window, no browser engine: Direct2D draws into a DirectComposition surface, Windows' own compositor
// shows it, and the glass behind it is the system's acrylic blur. Memory: a few tens of MB instead of hundreds.
#![windows_subsystem = "windows"]

mod apps;
mod gfx;

use std::cell::RefCell;
use windows::core::*;
use windows::Win32::Foundation::*;
use windows::Win32::Graphics::Dwm::*;
use windows::Win32::Graphics::Gdi::*;
use windows::Win32::System::Com::*;
use windows::Win32::System::LibraryLoader::*;
use windows::Win32::UI::HiDpi::*;
use windows::Win32::UI::Input::KeyboardAndMouse::*;
use windows::Win32::UI::WindowsAndMessaging::*;

const ICON: f32 = 46.0; // icon size at rest (device-independent pixels)
const GAP: f32 = 10.0;
const PAD: f32 = 12.0;
const BAR_H: f32 = 74.0;
const MAG: f32 = 0.42; // how much bigger the icon under the mouse gets
const CLOCK_W: f32 = 70.0;
const T_REFRESH: usize = 1;
const T_ANIM: usize = 2;

struct State {
    hwnd: HWND,
    gfx: gfx::Gfx,
    apps: Vec<apps::App>,
    scale: Vec<f32>, // current size of each icon (1 = at rest), eased toward its target
    mouse: Option<f32>,
    dpi: f32,
    win_w: i32,
    win_h: i32,
    animating: bool,
    bar: (f32, f32), // left and width of the bar drawn last
    press: Option<usize>,
}

thread_local! { static ST: RefCell<Option<State>> = const { RefCell::new(None) }; }

fn with<R>(f: impl FnOnce(&mut State) -> R) -> Option<R> {
    ST.with(|s| s.borrow_mut().as_mut().map(f))
}

fn targets(st: &State) -> Vec<f32> {
    // the classic dock curve: the icon under the mouse is biggest, its neighbours a bit less
    let (left, _) = st.bar;
    let mut x = left + PAD;
    st.apps
        .iter()
        .map(|_| {
            let c = x + ICON / 2.0;
            x += ICON + GAP;
            match st.mouse {
                Some(m) => {
                    let d = ((m - c).abs() / (ICON * 2.6)).min(1.0);
                    1.0 + MAG * (0.5 + 0.5 * (d * std::f32::consts::PI).cos())
                }
                None => 1.0,
            }
        })
        .collect()
}

fn layout(st: &State) -> (f32, f32, Vec<(f32, f32)>) {
    // returns bar left, bar width and each icon's (left, size), centred in the window
    let sizes: Vec<f32> = st.scale.iter().map(|s| ICON * s).collect();
    let inner: f32 = sizes.iter().sum::<f32>() + GAP * (sizes.len().saturating_sub(1)) as f32;
    let w = PAD * 2.0 + inner + GAP + CLOCK_W;
    let win_w = st.win_w as f32 / st.dpi;
    let left = (win_w - w) / 2.0;
    let mut x = left + PAD;
    let icons = sizes
        .iter()
        .map(|&s| {
            let r = (x, s);
            x += s + GAP;
            r
        })
        .collect();
    (left, w, icons)
}

fn paint(st: &mut State) {
    let (left, w, icons) = layout(st);
    if (left - st.bar.0).abs() > 0.4 || (w - st.bar.1).abs() > 0.4 {
        st.bar = (left, w);
        set_shape(st.hwnd, left, w, st.dpi, st.win_h);
    }
    let h = st.win_h as f32 / st.dpi;
    let top = h - BAR_H;
    let mut items = Vec::new();
    for (i, (x, s)) in icons.iter().enumerate() {
        let a = &st.apps[i];
        items.push(gfx::Item { icon: a.icon.clone(), x: *x, y: h - 12.0 - s, size: *s, running: !a.windows.is_empty(), active: a.active });
    }
    let _ = st.gfx.draw(&gfx::Scene { left, top, width: w, height: BAR_H, items, clock: apps::clock(), clock_x: left + w - PAD - CLOCK_W, dpi: st.dpi });
}

fn set_shape(hwnd: HWND, left: f32, w: f32, dpi: f32, win_h: i32) {
    // the window only exists where the bar is: glass, clicks and shadow follow the bar's rounded shape
    unsafe {
        let top = win_h - (BAR_H * dpi) as i32;
        let r = (22.0 * dpi) as i32;
        let rgn = CreateRoundRectRgn((left * dpi) as i32, top, ((left + w) * dpi) as i32 + 1, win_h + 1, r * 2, r * 2);
        SetWindowRgn(hwnd, rgn, true);
    }
}

fn glass(hwnd: HWND) {
    // Windows' own acrylic blur behind the window (the same one the Start menu uses)
    #[repr(C)]
    struct Accent { state: u32, flags: u32, color: u32, anim: u32 }
    #[repr(C)]
    struct Data { attr: u32, data: *mut core::ffi::c_void, size: usize }
    unsafe {
        let Ok(user) = GetModuleHandleW(w!("user32.dll")) else { return };
        let Some(f) = GetProcAddress(user, s!("SetWindowCompositionAttribute")) else { return };
        let set: extern "system" fn(HWND, *mut Data) -> BOOL = std::mem::transmute(f);
        let mut a = Accent { state: 4, flags: 2, color: 0x30_20_20_20, anim: 0 }; // ACCENT_ENABLE_ACRYLICBLURBEHIND, tint ABGR
        let mut d = Data { attr: 19, data: &mut a as *mut _ as _, size: std::mem::size_of::<Accent>() };
        if !set(hwnd, &mut d).as_bool() {
            a.state = 3; // older Windows: plain blur
            set(hwnd, &mut d);
        }
        let pref = DWMWCP_DONOTROUND;
        let _ = DwmSetWindowAttribute(hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, &pref as *const _ as _, 4);
    }
}

fn place(hwnd: HWND, n: usize) -> (i32, i32, f32) {
    unsafe {
        let dpi = GetDpiForWindow(hwnd).max(96) as f32 / 96.0;
        let mut wa = RECT::default();
        let _ = SystemParametersInfoW(SPI_GETWORKAREA, 0, Some(&mut wa as *mut _ as _), SYSTEM_PARAMETERS_INFO_UPDATE_FLAGS(0));
        let max_w = (PAD * 2.0 + (n.max(1) as f32) * (ICON + GAP) + ICON * MAG * 3.0 + CLOCK_W + GAP) * dpi;
        let w = (max_w as i32).min(wa.right - wa.left);
        let h = ((BAR_H + 4.0) * dpi) as i32;
        let x = wa.left + (wa.right - wa.left - w) / 2;
        let y = wa.bottom - h - (8.0 * dpi) as i32;
        let _ = SetWindowPos(hwnd, HWND_TOPMOST, x, y, w, h, SWP_NOACTIVATE);
        (w, h, dpi)
    }
}

fn refresh(st: &mut State) {
    let fresh = apps::list(st.hwnd, &st.gfx, &st.apps);
    let changed = fresh.len() != st.apps.len();
    st.scale.resize(fresh.len(), 1.0);
    st.apps = fresh;
    if changed {
        let (w, h, dpi) = place(st.hwnd, st.apps.len());
        st.win_w = w;
        st.win_h = h;
        st.dpi = dpi;
        let _ = st.gfx.resize(w as u32, h as u32);
        st.bar = (0.0, 0.0);
    }
    paint(st);
}

fn animate(st: &mut State) -> bool {
    let t = targets(st);
    let mut moving = false;
    for (c, g) in st.scale.iter_mut().zip(t) {
        let d = g - *c;
        if d.abs() > 0.002 {
            *c += d * 0.28; // eases out: fast at first, then settles (60 frames a second)
            moving = true;
        } else {
            *c = g;
        }
    }
    paint(st);
    moving
}

fn start_anim(hwnd: HWND) {
    with(|st| {
        if !st.animating {
            st.animating = true;
            unsafe { SetTimer(hwnd, T_ANIM, 15, None) };
        }
    });
}

fn hit(st: &State, x: f32) -> Option<usize> {
    let (_, _, icons) = layout(st);
    icons.iter().position(|(l, s)| x >= *l - GAP / 2.0 && x < *l + *s + GAP / 2.0)
}

extern "system" fn wndproc(hwnd: HWND, msg: u32, wp: WPARAM, lp: LPARAM) -> LRESULT {
    unsafe {
        match msg {
            WM_TIMER => {
                if wp.0 == T_REFRESH {
                    with(refresh);
                } else if wp.0 == T_ANIM {
                    let moving = with(animate).unwrap_or(false);
                    if !moving {
                        let _ = KillTimer(hwnd, T_ANIM);
                        with(|st| st.animating = false);
                    }
                }
                LRESULT(0)
            }
            WM_MOUSEMOVE => {
                let x = (lp.0 & 0xFFFF) as i16 as f32;
                let first = with(|st| {
                    let f = st.mouse.is_none();
                    st.mouse = Some(x / st.dpi);
                    f
                })
                .unwrap_or(false);
                if first {
                    let mut t = TRACKMOUSEEVENT { cbSize: std::mem::size_of::<TRACKMOUSEEVENT>() as u32, dwFlags: TME_LEAVE, hwndTrack: hwnd, dwHoverTime: 0 };
                    let _ = TrackMouseEvent(&mut t);
                }
                start_anim(hwnd);
                LRESULT(0)
            }
            0x02A3 => { // WM_MOUSELEAVE
                with(|st| st.mouse = None);
                start_anim(hwnd);
                LRESULT(0)
            }
            WM_LBUTTONDOWN => {
                let x = (lp.0 & 0xFFFF) as i16 as f32;
                with(|st| st.press = hit(st, x / st.dpi));
                LRESULT(0)
            }
            WM_LBUTTONUP => {
                let x = (lp.0 & 0xFFFF) as i16 as f32;
                let act = with(|st| {
                    let i = hit(st, x / st.dpi);
                    if i.is_some() && i == st.press { i.map(|i| st.apps[i].clone()) } else { None }
                })
                .flatten();
                if let Some(a) = act {
                    apps::activate(&a);
                    SetTimer(hwnd, T_REFRESH, 1000, None); // show the change right away, then every second
                    with(refresh);
                }
                LRESULT(0)
            }
            WM_MOUSEACTIVATE => LRESULT(MA_NOACTIVATE as isize),
            WM_DPICHANGED | WM_DISPLAYCHANGE | WM_SETTINGCHANGE => {
                with(|st| {
                    st.apps.clear();
                    refresh(st)
                });
                LRESULT(0)
            }
            WM_DESTROY => {
                PostQuitMessage(0);
                LRESULT(0)
            }
            _ => DefWindowProcW(hwnd, msg, wp, lp),
        }
    }
}

fn main() -> Result<()> {
    unsafe {
        let _ = SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
        CoInitializeEx(None, COINIT_APARTMENTTHREADED).ok()?;
        // one taskbar is enough
        let _m = windows::Win32::System::Threading::CreateMutexW(None, false, w!("GlassyNativeDock"))?;
        if GetLastError() == ERROR_ALREADY_EXISTS {
            return Ok(());
        }
        let inst = GetModuleHandleW(None)?;
        let cls = w!("GlassyNativeDock");
        let wc = WNDCLASSEXW {
            cbSize: std::mem::size_of::<WNDCLASSEXW>() as u32,
            lpfnWndProc: Some(wndproc),
            hInstance: inst.into(),
            lpszClassName: cls,
            hCursor: LoadCursorW(None, IDC_ARROW)?,
            ..Default::default()
        };
        RegisterClassExW(&wc);
        let hwnd = CreateWindowExW(
            WS_EX_NOREDIRECTIONBITMAP | WS_EX_TOOLWINDOW | WS_EX_TOPMOST | WS_EX_NOACTIVATE,
            cls,
            w!("Glassy native taskbar"),
            WS_POPUP,
            0, 0, 100, 100,
            None, None, inst, None,
        )?;
        glass(hwnd);
        let (w, h, dpi) = place(hwnd, 8);
        let g = gfx::Gfx::new(hwnd, w as u32, h as u32)?;
        ST.with(|s| {
            *s.borrow_mut() = Some(State { hwnd, gfx: g, apps: vec![], scale: vec![], mouse: None, dpi, win_w: w, win_h: h, animating: false, bar: (0.0, 0.0), press: None })
        });
        with(refresh);
        let _ = ShowWindow(hwnd, SW_SHOWNOACTIVATE);
        SetTimer(hwnd, T_REFRESH, 1000, None);
        let _ = GetKeyState(0); // (keeps the input queue ready for focus changes)
        let mut msg = MSG::default();
        while GetMessageW(&mut msg, None, 0, 0).as_bool() {
            let _ = TranslateMessage(&msg);
            DispatchMessageW(&msg);
        }
        Ok(())
    }
}
