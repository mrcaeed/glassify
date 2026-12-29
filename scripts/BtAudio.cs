// Connect or disconnect a paired Bluetooth audio device (headphones, speakers), the way Windows' own Sound and
// Bluetooth pages do it: the device's audio driver takes a one-shot "reconnect" or "disconnect" request.
// Written for Windows PowerShell 5's built-in C# compiler (old C#: no newer syntax).
using System;
using System.Runtime.InteropServices;

public static class BtAudio {
  [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class MMDeviceEnumeratorCo { }

  [ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IMMDeviceEnumerator {
    [PreserveSig] int EnumAudioEndpoints(int dataFlow, int stateMask, out IMMDeviceCollection devices);
    [PreserveSig] int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice ep);
    [PreserveSig] int GetDevice([MarshalAs(UnmanagedType.LPWStr)] string id, out IMMDevice dev);
  }
  [ComImport, Guid("0BD7A1BE-7A1A-44DB-8397-CC5392387B5E"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IMMDeviceCollection { [PreserveSig] int GetCount(out int n); [PreserveSig] int Item(int i, out IMMDevice d); }
  [ComImport, Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IMMDevice {
    [PreserveSig] int Activate(ref Guid iid, int ctx, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o);
    [PreserveSig] int OpenPropertyStore(int access, out IPropertyStore ps);
    [PreserveSig] int GetId([MarshalAs(UnmanagedType.LPWStr)] out string id);
  }
  [ComImport, Guid("886d8eeb-8cf2-4446-8d02-cdba1dbdcf99"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IPropertyStore {
    [PreserveSig] int GetCount(out int c);
    [PreserveSig] int GetAt(int i, out PROPERTYKEY k);
    [PreserveSig] int GetValue(ref PROPERTYKEY k, out PROPVARIANT v);
  }
  [StructLayout(LayoutKind.Sequential)] struct PROPERTYKEY { public Guid fmtid; public int pid; }
  [StructLayout(LayoutKind.Explicit)] struct PROPVARIANT { [FieldOffset(0)] public short vt; [FieldOffset(8)] public IntPtr p; [FieldOffset(16)] public IntPtr p2; }

  [ComImport, Guid("2A07407E-6497-4A18-9787-32F79BD0D98F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IDeviceTopology {
    [PreserveSig] int GetConnectorCount(out int n);
    [PreserveSig] int GetConnector(int i, out IConnector c);
  }
  [ComImport, Guid("9c2c4058-23f5-41de-877a-df3af236a09e"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IConnector {
    [PreserveSig] int GetType(out int t);
    [PreserveSig] int GetDataFlow(out int f);
    [PreserveSig] int ConnectTo(IConnector c);
    [PreserveSig] int Disconnect();
    [PreserveSig] int IsConnected([MarshalAs(UnmanagedType.Bool)] out bool b);
    [PreserveSig] int GetConnectedTo(out IConnector c);
    [PreserveSig] int GetConnectorIdConnectedTo([MarshalAs(UnmanagedType.LPWStr)] out string id);
    [PreserveSig] int GetDeviceIdConnectedTo([MarshalAs(UnmanagedType.LPWStr)] out string id);
  }
  [StructLayout(LayoutKind.Sequential)] struct KSPROPERTY { public Guid Set; public int Id; public int Flags; }
  [ComImport, Guid("28F54685-06FD-11D2-B27A-00A0C9223196"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IKsControl {
    [PreserveSig] int KsProperty(ref KSPROPERTY p, int len, IntPtr data, int dataLen, out int ret);
  }

  static readonly Guid BtAudioSet = new Guid("7FA06C40-B8F6-4C7E-8556-E8C33A12E54D");   // KSPROPSETID_BtAudio
  static readonly PROPERTYKEY FriendlyName = new PROPERTYKEY { fmtid = new Guid("a45c254e-df1c-4efd-8020-67d146a850e0"), pid = 14 };   // the device's own name

  static string Name(IMMDevice d) {
    try {
      IPropertyStore ps; if (d.OpenPropertyStore(0, out ps) != 0) return "";
      PROPERTYKEY k = FriendlyName; PROPVARIANT v;
      if (ps.GetValue(ref k, out v) != 0 || v.vt != 31) return "";
      return Marshal.PtrToStringUni(v.p) ?? "";
    } catch { return ""; }
  }

  // The audio drivers of one Bluetooth device: found by its address (in the driver's id) or by its name.
  // connect: true = reconnect, false = disconnect. Returns how many drivers took the request.
  public static int Run(string mac, string name, bool connect) {
    mac = (mac ?? "").Replace(":", "").Replace("-", "").ToLowerInvariant();
    name = (name ?? "").ToLowerInvariant();
    var en = (IMMDeviceEnumerator)new MMDeviceEnumeratorCo();
    var done = new System.Collections.Generic.HashSet<string>();
    int n = 0;
    for (int flow = 0; flow < 2; flow++) {               // speakers/headphones, then microphones
      IMMDeviceCollection col; if (en.EnumAudioEndpoints(flow, 0xF, out col) != 0) continue;   // every state: unplugged too
      int cnt; col.GetCount(out cnt);
      for (int i = 0; i < cnt; i++) {
        try {
          IMMDevice ep; if (col.Item(i, out ep) != 0) continue;
          Guid tid = typeof(IDeviceTopology).GUID; object o;
          if (ep.Activate(ref tid, 23, IntPtr.Zero, out o) != 0) continue;
          var topo = (IDeviceTopology)o; IConnector c; if (topo.GetConnector(0, out c) != 0) continue;
          string filter; if (c.GetDeviceIdConnectedTo(out filter) != 0 || filter == null) continue;
          string f = filter.ToLowerInvariant();
          if (!(f.Contains("bth"))) continue;              // not a Bluetooth driver
          bool match = (mac.Length == 12 && f.Contains(mac)) || (name.Length > 0 && Name(ep).ToLowerInvariant().Contains(name));
          if (!match || !done.Add(f)) continue;
          IMMDevice fd; if (en.GetDevice(filter, out fd) != 0) continue;
          Guid kid = typeof(IKsControl).GUID; object ko;
          if (fd.Activate(ref kid, 23, IntPtr.Zero, out ko) != 0) continue;
          var p = new KSPROPERTY { Set = BtAudioSet, Id = connect ? 0 : 1, Flags = 1 };   // ONESHOT_RECONNECT / ONESHOT_DISCONNECT, GET
          int ret; int hr = ((IKsControl)ko).KsProperty(ref p, Marshal.SizeOf(typeof(KSPROPERTY)), IntPtr.Zero, 0, out ret);
          if (hr == 0 || hr == unchecked((int)0x80070490) /* already in that state */) n++;
        } catch { }
      }
    }
    return n;
  }
}
