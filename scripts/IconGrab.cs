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

    // icon number `index` (or -resourceId) from an exe/dll/ico, as a 256px PNG with real alpha
    public static bool SaveFromFile(string file, int index, string png)
    {
        var h = new IntPtr[1]; var id = new int[1];
        uint got = PrivateExtractIcons(file, index, 256, 256, h, id, 1, 0);
        if (got == 0 || got == 0xFFFFFFFF || h[0] == IntPtr.Zero) return false;
        try
        {
            ICONINFO ii; GetIconInfo(h[0], out ii);
            try { return SaveHbm(ii.hbmColor, png, false); }
            finally { DeleteObject(ii.hbmColor); DeleteObject(ii.hbmMask); }
        }
        finally { DestroyIcon(h[0]); }
    }

    static bool SaveHbm(IntPtr hbm, string png, bool bottomUp)
    {
        BITMAP bm = new BITMAP();
        GetObject(hbm, Marshal.SizeOf(typeof(BITMAP)), ref bm);
        if (bm.bmBits == IntPtr.Zero)
        {
            using (var tmp = Image.FromHbitmap(hbm)) { tmp.Save(png, ImageFormat.Png); }
            return true;
        }
        using (var b = new Bitmap(bm.bmWidth, bm.bmHeight, PixelFormat.Format32bppArgb))
        {
            var d = b.LockBits(new Rectangle(0, 0, bm.bmWidth, bm.bmHeight), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
            int stride = bm.bmWidthBytes; byte[] row = new byte[stride];
            for (int y = 0; y < bm.bmHeight; y++)
            {
                int sy = bottomUp ? bm.bmHeight - 1 - y : y;
                Marshal.Copy(new IntPtr(bm.bmBits.ToInt64() + (long)sy * stride), row, 0, stride);
                Marshal.Copy(row, 0, new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), Math.Min(stride, d.Stride));
            }
            b.UnlockBits(d);
            b.Save(png, ImageFormat.Png);
        }
        return true;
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
            BITMAP bm = new BITMAP();
            GetObject(hbm, Marshal.SizeOf(typeof(BITMAP)), ref bm);
            using (var b = new Bitmap(bm.bmWidth, bm.bmHeight, PixelFormat.Format32bppArgb))
            {
                var d = b.LockBits(new Rectangle(0, 0, bm.bmWidth, bm.bmHeight), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
                int stride = bm.bmWidthBytes;
                byte[] row = new byte[stride];
                for (int y = 0; y < bm.bmHeight; y++)
                {
                    // DIB section from the shell is bottom-up when height is positive
                    Marshal.Copy(new IntPtr(bm.bmBits.ToInt64() + (long)(bm.bmHeight - 1 - y) * stride), row, 0, stride);
                    Marshal.Copy(row, 0, new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), Math.Min(stride, d.Stride));
                }
                b.UnlockBits(d);
                b.Save(png, ImageFormat.Png);
            }
            return true;
        }
        finally { DeleteObject(hbm); }
    }
}
