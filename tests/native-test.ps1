# The native (Rust) taskbar: it opens, shows the open programs, stays small in memory. Prints a picture of it
# into the log (base64 PNG between NATIVE-PNG markers), because the test pictures can't be downloaded from here.
param([string]$Exe)
$ErrorActionPreference = 'Continue'
$fail = @()
function Check($ok, $name) { if ($ok) { "PASS  $name" } else { "FAIL  $name"; $script:fail += $name } }
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @'
using System; using System.Runtime.InteropServices; using System.Text;
public static class NW {
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindow(string c, string t);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  public struct RECT { public int L, T, R, B; }
}
'@
$np = Start-Process notepad -PassThru
Start-Process explorer.exe $env:USERPROFILE
Start-Sleep 3
$p = Start-Process $Exe -PassThru
$h = [IntPtr]::Zero
for ($i = 0; $i -lt 20 -and $h -eq [IntPtr]::Zero; $i++) { Start-Sleep 1; $h = [NW]::FindWindow('GlassyNativeDock', 'Glassy native taskbar') }
Check ($h -ne [IntPtr]::Zero) 'N: native taskbar window opens'
Start-Sleep 3
Check (-not $p.HasExited) 'N: native taskbar keeps running'
$r = New-Object NW+RECT; [void][NW]::GetWindowRect($h, [ref]$r)
"N: window $($r.R - $r.L)x$($r.B - $r.T) at $($r.L),$($r.T)"
$p.Refresh()
"N: memory {0:N1} MB working set, {1:N1} MB private" -f ($p.WorkingSet64 / 1MB), ($p.PrivateMemorySize64 / 1MB)
Check ($p.WorkingSet64 -lt 120MB) 'N: native taskbar uses little memory'
function Snap($tag) {
  $w = [Math]::Max(1, $r.R - $r.L); $hh = [Math]::Max(1, $r.B - $r.T) + 40
  $bmp = New-Object Drawing.Bitmap $w, $hh
  $g = [Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($r.L, $r.T - 40, 0, 0, $bmp.Size); $g.Dispose()
  $ms = New-Object IO.MemoryStream; $bmp.Save($ms, [Drawing.Imaging.ImageFormat]::Png)
  "NATIVE-PNG-$tag " + [Convert]::ToBase64String($ms.ToArray())
}
Snap 'rest'
# hover over the middle: icons grow
[void][NW]::SetCursorPos([int](($r.L + $r.R) / 2), $r.B - 30); Start-Sleep 1
Snap 'hover'
$p.Refresh(); "N: CPU time after 10 s: {0:N2} s" -f $p.TotalProcessorTime.TotalSeconds
Start-Sleep 5; $p.Refresh(); $c1 = $p.TotalProcessorTime.TotalSeconds
[void][NW]::SetCursorPos(5, 5); Start-Sleep 5; $p.Refresh()
"N: CPU used while idle for 5 s: {0:N2} s" -f ($p.TotalProcessorTime.TotalSeconds - $c1)
"N: memory after hover {0:N1} MB" -f ($p.WorkingSet64 / 1MB)
Stop-Process $p -Force -ErrorAction SilentlyContinue; Stop-Process $np -Force -ErrorAction SilentlyContinue
if ($fail.Count) { "FAILED: $($fail -join '; ')"; exit 1 }
'native taskbar tests passed'
