// Drawing: Direct2D into a swap chain that DirectComposition hands to Windows' compositor (premultiplied alpha,
// so the glass shows through everywhere we don't paint).
use std::mem::ManuallyDrop;
use windows::core::*;
use windows::Foundation::Numerics::Matrix3x2;
use windows::Win32::Foundation::*;
use windows::Win32::Graphics::Direct2D::Common::*;
use windows::Win32::Graphics::Direct2D::*;
use windows::Win32::Graphics::Direct3D::*;
use windows::Win32::Graphics::Direct3D11::*;
use windows::Win32::Graphics::DirectComposition::*;
use windows::Win32::Graphics::DirectWrite::*;
use windows::Win32::Graphics::Dxgi::Common::*;
use windows::Win32::Graphics::Dxgi::*;
use windows::Win32::Graphics::Imaging::*;
use windows::Win32::System::Com::*;

pub struct Item {
    pub icon: Option<ID2D1Bitmap1>,
    pub x: f32,
    pub y: f32,
    pub size: f32,
    pub running: bool,
    pub active: bool,
}

pub struct Scene {
    pub left: f32,
    pub top: f32,
    pub width: f32,
    pub height: f32,
    pub items: Vec<Item>,
    pub clock: String,
    pub clock_x: f32,
    pub dpi: f32,
}

pub struct Gfx {
    pub dc: ID2D1DeviceContext,
    swap: IDXGISwapChain1,
    _dcomp: IDCompositionDevice,
    _target: IDCompositionTarget,
    _visual: IDCompositionVisual,
    pub wic: IWICImagingFactory,
    text: IDWriteTextFormat,
}

fn col(r: f32, g: f32, b: f32, a: f32) -> D2D1_COLOR_F {
    D2D1_COLOR_F { r, g, b, a }
}

impl Gfx {
    pub fn new(hwnd: HWND, w: u32, h: u32) -> Result<Self> {
        unsafe {
            let mut d3d = None;
            let flags = D3D11_CREATE_DEVICE_BGRA_SUPPORT;
            if D3D11CreateDevice(None, D3D_DRIVER_TYPE_HARDWARE, None, flags, None, D3D11_SDK_VERSION, Some(&mut d3d), None, None).is_err() {
                // no usable graphics card (old PC, remote desktop): Windows' software renderer
                D3D11CreateDevice(None, D3D_DRIVER_TYPE_WARP, None, flags, None, D3D11_SDK_VERSION, Some(&mut d3d), None, None)?;
            }
            let d3d = d3d.unwrap();
            let dxgi: IDXGIDevice = d3d.cast()?;
            let factory: ID2D1Factory1 = D2D1CreateFactory(D2D1_FACTORY_TYPE_SINGLE_THREADED, None)?;
            let dc = factory.CreateDevice(&dxgi)?.CreateDeviceContext(D2D1_DEVICE_CONTEXT_OPTIONS_NONE)?;
            let dxf: IDXGIFactory2 = CreateDXGIFactory2(DXGI_CREATE_FACTORY_FLAGS(0))?;
            let desc = DXGI_SWAP_CHAIN_DESC1 {
                Width: w.max(1),
                Height: h.max(1),
                Format: DXGI_FORMAT_B8G8R8A8_UNORM,
                SampleDesc: DXGI_SAMPLE_DESC { Count: 1, Quality: 0 },
                BufferUsage: DXGI_USAGE_RENDER_TARGET_OUTPUT,
                BufferCount: 2,
                SwapEffect: DXGI_SWAP_EFFECT_FLIP_SEQUENTIAL,
                AlphaMode: DXGI_ALPHA_MODE_PREMULTIPLIED,
                ..Default::default()
            };
            let swap = dxf.CreateSwapChainForComposition(&dxgi, &desc, None)?;
            let dcomp: IDCompositionDevice = DCompositionCreateDevice(&dxgi)?;
            let target = dcomp.CreateTargetForHwnd(hwnd, true)?;
            let visual = dcomp.CreateVisual()?;
            visual.SetContent(&swap)?;
            target.SetRoot(&visual)?;
            dcomp.Commit()?;
            let wic: IWICImagingFactory = CoCreateInstance(&CLSID_WICImagingFactory, None, CLSCTX_INPROC_SERVER)?;
            let dw: IDWriteFactory = DWriteCreateFactory(DWRITE_FACTORY_TYPE_SHARED)?;
            let text = dw.CreateTextFormat(w!("Segoe UI Variable Display"), None, DWRITE_FONT_WEIGHT_SEMI_BOLD, DWRITE_FONT_STYLE_NORMAL, DWRITE_FONT_STRETCH_NORMAL, 15.0, w!("en-us"))?;
            text.SetTextAlignment(DWRITE_TEXT_ALIGNMENT_CENTER)?;
            text.SetParagraphAlignment(DWRITE_PARAGRAPH_ALIGNMENT_CENTER)?;
            let g = Gfx { dc, swap, _dcomp: dcomp, _target: target, _visual: visual, wic, text };
            g.bind()?;
            Ok(g)
        }
    }

    fn bind(&self) -> Result<()> {
        unsafe {
            let surface: IDXGISurface = self.swap.GetBuffer(0)?;
            let props = D2D1_BITMAP_PROPERTIES1 {
                pixelFormat: D2D1_PIXEL_FORMAT { format: DXGI_FORMAT_B8G8R8A8_UNORM, alphaMode: D2D1_ALPHA_MODE_PREMULTIPLIED },
                dpiX: 96.0,
                dpiY: 96.0,
                bitmapOptions: D2D1_BITMAP_OPTIONS_TARGET | D2D1_BITMAP_OPTIONS_CANNOT_DRAW,
                colorContext: ManuallyDrop::new(None),
            };
            let bmp = self.dc.CreateBitmapFromDxgiSurface(&surface, Some(&props))?;
            self.dc.SetTarget(&bmp);
            Ok(())
        }
    }

    pub fn resize(&self, w: u32, h: u32) -> Result<()> {
        unsafe {
            self.dc.SetTarget(None);
            self.swap.ResizeBuffers(2, w.max(1), h.max(1), DXGI_FORMAT_B8G8R8A8_UNORM, DXGI_SWAP_CHAIN_FLAG(0))?;
        }
        self.bind()
    }

    /// A WIC picture (from an icon) as a bitmap Direct2D can draw.
    pub fn bitmap(&self, src: &IWICBitmapSource) -> Option<ID2D1Bitmap1> {
        unsafe {
            let conv = self.wic.CreateFormatConverter().ok()?;
            conv.Initialize(src, &GUID_WICPixelFormat32bppPBGRA, WICBitmapDitherTypeNone, None, 0.0, WICBitmapPaletteTypeMedianCut).ok()?;
            self.dc.CreateBitmapFromWicBitmap(&conv, None).ok()
        }
    }

    pub fn draw(&self, s: &Scene) -> Result<()> {
        unsafe {
            let dc = &self.dc;
            dc.BeginDraw();
            dc.Clear(Some(&col(0.0, 0.0, 0.0, 0.0)));
            dc.SetTransform(&Matrix3x2 { M11: s.dpi, M12: 0.0, M21: 0.0, M22: s.dpi, M31: 0.0, M32: 0.0 });
            let bar = D2D1_ROUNDED_RECT { rect: D2D_RECT_F { left: s.left, top: s.top, right: s.left + s.width, bottom: s.top + s.height }, radiusX: 22.0, radiusY: 22.0 };
            // a light sheen over the blur, and a thin bright edge: reads as glass
            let fill = dc.CreateSolidColorBrush(&col(1.0, 1.0, 1.0, 0.10), None)?;
            dc.FillRoundedRectangle(&bar, &fill);
            let edge = dc.CreateSolidColorBrush(&col(1.0, 1.0, 1.0, 0.28), None)?;
            let inner = D2D1_ROUNDED_RECT { rect: D2D_RECT_F { left: s.left + 0.5, top: s.top + 0.5, right: s.left + s.width - 0.5, bottom: s.top + s.height - 0.5 }, radiusX: 21.5, radiusY: 21.5 };
            dc.DrawRoundedRectangle(&inner, &edge, 1.0, None);
            let dot = dc.CreateSolidColorBrush(&col(1.0, 1.0, 1.0, 0.85), None)?;
            let dot_active = dc.CreateSolidColorBrush(&col(0.55, 0.62, 1.0, 1.0), None)?;
            for it in &s.items {
                let r = D2D_RECT_F { left: it.x, top: it.y, right: it.x + it.size, bottom: it.y + it.size };
                match &it.icon {
                    Some(b) => dc.DrawBitmap(b, Some(&r), 1.0, D2D1_INTERPOLATION_MODE_HIGH_QUALITY_CUBIC, None, None),
                    None => dc.FillRoundedRectangle(&D2D1_ROUNDED_RECT { rect: r, radiusX: it.size * 0.22, radiusY: it.size * 0.22 }, &fill),
                }
                if it.running {
                    let cx = it.x + it.size / 2.0;
                    let e = D2D1_ELLIPSE { point: D2D_POINT_2F { x: cx, y: s.top + s.height - 5.5 }, radiusX: if it.active { 7.0 } else { 2.4 }, radiusY: 2.4 };
                    dc.FillEllipse(&e, if it.active { &dot_active } else { &dot });
                }
            }
            let txt: Vec<u16> = s.clock.encode_utf16().collect();
            let white = dc.CreateSolidColorBrush(&col(1.0, 1.0, 1.0, 0.95), None)?;
            let tr = D2D_RECT_F { left: s.clock_x, top: s.top, right: s.clock_x + 70.0, bottom: s.top + s.height };
            dc.DrawText(&txt, &self.text, &tr, &white, D2D1_DRAW_TEXT_OPTIONS_NONE, DWRITE_MEASURING_MODE_NATURAL);
            dc.EndDraw(None, None)?;
            self.swap.Present(1, DXGI_PRESENT(0)).ok()
        }
    }
}
