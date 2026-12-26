using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class IconGrab
{
    [ComImport, Guid("bcc18b79-ba16-442f-80c4-8a59c30c463b"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IShellItemImageFactory { [PreserveSig] int GetImage(SIZE size, int flags, out IntPtr phbm); }

    [StructLayout(LayoutKind.Sequential)] struct SIZE { public int cx, cy; }
    [StructLayout(LayoutKind.Sequential)] struct BITMAP { public int bmType, bmWidth, bmHeight, bmWidthBytes; public ushort bmPlanes, bmBitsPixel; public IntPtr bmBits; }

    [DllImport("shell32.dll", CharSet = CharSet.Unicode, PreserveSig = false)]
    static extern void SHCreateItemFromParsingName(string path, IntPtr pbc, [MarshalAs(UnmanagedType.LPStruct)] Guid riid, [MarshalAs(UnmanagedType.Interface)] out IShellItemImageFactory ppv);
    [DllImport("gdi32.dll")] static extern int GetObject(IntPtr h, int c, ref BITMAP bm);
    [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr h);

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    static extern uint PrivateExtractIcons(string file, int index, int cx, int cy, IntPtr[] icons, int[] ids, uint n, uint flags);
    [DllImport("user32.dll")] static extern bool DestroyIcon(IntPtr h);
    [StructLayout(LayoutKind.Sequential)] struct ICONINFO { public bool fIcon; public int x, y; public IntPtr hbmMask, hbmColor; }
    [DllImport("user32.dll")] static extern bool GetIconInfo(IntPtr h, out ICONINFO ii);

    [StructLayout(LayoutKind.Sequential)] struct BITMAPINFOHEADER { public int biSize, biWidth, biHeight; public short biPlanes, biBitCount; public int biCompression, biSizeImage, biXPelsPerMeter, biYPelsPerMeter, biClrUsed, biClrImportant; }
    [DllImport("gdi32.dll")] static extern int GetDIBits(IntPtr hdc, IntPtr hbm, uint start, uint lines, byte[] bits, ref BITMAPINFOHEADER bi, uint usage);
    [DllImport("user32.dll")] static extern IntPtr GetDC(IntPtr h);
    [DllImport("user32.dll")] static extern int ReleaseDC(IntPtr h, IntPtr dc);

    // the pixels of any bitmap (device bitmap or DIB) as top-down 32-bit BGRA
    static byte[] Bits(IntPtr hbm, out int w, out int h)
    {
        BITMAP bm = new BITMAP(); GetObject(hbm, Marshal.SizeOf(typeof(BITMAP)), ref bm);
        w = bm.bmWidth; h = Math.Abs(bm.bmHeight);
        var bi = new BITMAPINFOHEADER { biSize = Marshal.SizeOf(typeof(BITMAPINFOHEADER)), biWidth = w, biHeight = -h, biPlanes = 1, biBitCount = 32 };
        var px = new byte[w * h * 4];
        IntPtr dc = GetDC(IntPtr.Zero);
        try { if (GetDIBits(dc, hbm, 0, (uint)h, px, ref bi, 0) == 0) return null; } finally { ReleaseDC(IntPtr.Zero, dc); }
        return px;
    }

    // write BGRA pixels as a PNG with real transparency; premultiplied pixels are turned back into plain colours
    static void SavePng(byte[] px, int w, int h, bool premultiplied, string png)
    {
        if (premultiplied)
            for (int k = 0; k < px.Length; k += 4)
            {
                int a = px[k + 3];
                if (a > 0 && a < 255) { px[k] = (byte)Math.Min(255, px[k] * 255 / a); px[k + 1] = (byte)Math.Min(255, px[k + 1] * 255 / a); px[k + 2] = (byte)Math.Min(255, px[k + 2] * 255 / a); }
                else if (a == 0) { px[k] = px[k + 1] = px[k + 2] = 0; }
            }
        using (var b = new Bitmap(w, h, PixelFormat.Format32bppArgb))
        {
            var d = b.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
            for (int y = 0; y < h; y++) Marshal.Copy(px, y * w * 4, new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), w * 4);
            b.UnlockBits(d);
            b.Save(png, ImageFormat.Png);
        }
    }

    static bool NoAlpha(byte[] px) { for (int k = 3; k < px.Length; k += 4) if (px[k] != 0) return false; return true; }

    // an icon handle as a PNG: colour pixels with their alpha; old icons without alpha get it from their mask
    // (this is what removes the black or coloured square that showed behind Chrome, Edge, Firefox...)
    static bool SaveIcon(IntPtr hicon, string png)
    {
        ICONINFO ii; if (!GetIconInfo(hicon, out ii)) return false;
        try
        {
            int w = 0, h = 0; var px = ii.hbmColor != IntPtr.Zero ? Bits(ii.hbmColor, out w, out h) : null;
            if (px == null) return false;
            if (NoAlpha(px))
            {
                int mw = 0, mh = 0; var mask = ii.hbmMask != IntPtr.Zero ? Bits(ii.hbmMask, out mw, out mh) : null;
                for (int k = 0; k < px.Length; k += 4)
                    px[k + 3] = (byte)(mask != null && k < mask.Length && mask[k] != 0 ? 0 : 255);   // mask white = see-through
            }
            SavePng(px, w, h, false, png);
            return true;
        }
        finally { if (ii.hbmColor != IntPtr.Zero) DeleteObject(ii.hbmColor); if (ii.hbmMask != IntPtr.Zero) DeleteObject(ii.hbmMask); }
    }

    // icon number `index` (or -resourceId) from an exe/dll/ico, as a 256px PNG with real alpha
    public static bool SaveFromFile(string file, int index, string png)
    {
        var h = new IntPtr[1]; var id = new int[1];
        uint got = PrivateExtractIcons(file, index, 256, 256, h, id, 1, 0);
        if (got == 0 || got == 0xFFFFFFFF || h[0] == IntPtr.Zero) return false;
        try { return SaveIcon(h[0], png); }
        finally { DestroyIcon(h[0]); }
    }

    // SIIGBF_ICONONLY = 0x4, SIIGBF_BIGGERSIZEOK = 0x1
    public static bool Save(string path, string png, int size)
    {
        IShellItemImageFactory f;
        SHCreateItemFromParsingName(path, IntPtr.Zero, typeof(IShellItemImageFactory).GUID, out f);
        IntPtr hbm;
        int hr = f.GetImage(new SIZE { cx = size, cy = size }, 0x4 | 0x1, out hbm);
        if (hr != 0 || hbm == IntPtr.Zero) return false;
        try
        {
            int w, h; var px = Bits(hbm, out w, out h);
            if (px == null || NoAlpha(px)) return false;            // no transparency: let the caller try the icon itself
            SavePng(px, w, h, true, png);
            return true;
        }
        finally { DeleteObject(hbm); }
    }
}
