using System;
using System.Runtime.InteropServices;

public static class GlassSafe
{
    [StructLayout(LayoutKind.Sequential)]
    struct BHFI
    {
        public uint attr;
        public System.Runtime.InteropServices.ComTypes.FILETIME c, a, w;
        public uint vol, sizeHi, sizeLo, links, idxHi, idxLo;
    }

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern IntPtr CreateFileW(string p, uint acc, uint share, IntPtr sa, uint disp, uint flags, IntPtr t);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool GetFileInformationByHandle(IntPtr h, out BHFI i);
    [DllImport("kernel32.dll")]
    static extern bool CloseHandle(IntPtr h);

    /// Number of hard links of a file (opened without following reparse points); 0 on error.
    public static uint Links(string path)
    {
        // FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, OPEN_EXISTING, share all
        IntPtr h = CreateFileW(path, 0, 7, IntPtr.Zero, 3, 0x02000000 | 0x00200000, IntPtr.Zero);
        if (h == new IntPtr(-1)) return 0;
        try { BHFI i; return GetFileInformationByHandle(h, out i) ? i.links : 0; }
        finally { CloseHandle(h); }
    }
}
