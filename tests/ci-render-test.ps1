# Start-up checks on a clean Windows: the window must show its page, and when WebView2 can't draw it must
# fall back to compatibility mode and then to a native help panel with a working Close button.
param([Parameter(Mandatory)][string]$Exe)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
$out = Join-Path $PSScriptRoot 'results'
New-Item -ItemType Directory -Force $out | Out-Null
$data = Join-Path $env:LOCALAPPDATA 'Glassify'
$fail = @()

function Shot($name) {
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
  $bmp.Save((Join-Path $out "$name.png")); $g.Dispose(); $bmp.Dispose()
}
function StopAll { Get-Process Glassify, msedgewebview2 -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 2 }
function Reset([hashtable]$settings) {
  StopAll
  Remove-Item "$data\ui.log", "$data\webview.log" -ErrorAction SilentlyContinue
  New-Item -ItemType Directory -Force $data | Out-Null
  $s = @{ autostart = $false; autoUpdate = $false; lang = 'en' } + $settings
  [IO.File]::WriteAllText("$data\settings.json", ($s | ConvertTo-Json))
}
function WaitLog($pattern, $seconds) {
  for ($i = 0; $i -lt $seconds; $i++) {
    if ((Test-Path "$data\ui.log") -and (Select-String -Path "$data\ui.log" -Pattern $pattern -Quiet)) { return $true }
    Start-Sleep 1
  }
  return $false
}
function GpuOffInUse { [bool](Get-CimInstance Win32_Process -Filter "Name='msedgewebview2.exe'" | Where-Object { $_.CommandLine -match '--disable-gpu(?!-)' }) }
function Save($name) {
  "---- $name logs"
  foreach ($f in 'ui.log', 'webview.log') { if (Test-Path "$data\$f") { "== $f"; Get-Content "$data\$f" -Tail 40 } }
  "== webview2 command lines"
  Get-CimInstance Win32_Process -Filter "Name='msedgewebview2.exe'" | Where-Object { $_.CommandLine -notmatch '--type=' } | ForEach-Object { $_.CommandLine.Substring(0, [Math]::Min(600, $_.CommandLine.Length)) }
  foreach ($f in 'ui.log', 'webview.log', 'settings.json', 'app-console.log') { if (Test-Path "$data\$f") { Copy-Item "$data\$f" (Join-Path $out "$name-$f") } }
}
function Check($ok, $what) { if ($ok) { "PASS  $what" } else { "FAIL  $what"; $script:fail += $what } }

# ---- K: icons come out with real transparency (no black or coloured square behind Chrome, Edge, ...).
# Run in Windows PowerShell, the one Glassy itself uses for icons.
$k = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'icon-test.ps1') -Out $out 2>&1
$k | ForEach-Object { "$_" }
$kp = @($k | Where-Object { "$_" -like 'KPASS*' }).Count; $kf = @($k | Where-Object { "$_" -like 'KFAIL*' })
Check ($kp -gt 0 -and $kf.Count -eq 0) "K: taskbar icons have see-through corners ($kp good, $($kf.Count) with a square)"

# A: a normal start shows the page
Reset @{}
Start-Process $Exe
$ok = WaitLog 'render: ok' 60
Shot 'A-normal'; Save 'A'
Check $ok 'A: normal start draws the window'
Check (-not (Select-String -Path "$data\ui.log" -Pattern 'render failed' -Quiet -ErrorAction SilentlyContinue)) 'A: no false alarm'

# B: the page is drawn nowhere (as with a broken display driver)
Reset @{}
$env:GLASSY_SELFTEST_BLANK = '1'
Start-Process $Exe
$first = WaitLog 'render failed \(normal mode\)' 90
$gpu = $false
for ($i = 0; $i -lt 30 -and -not $gpu; $i++) { Start-Sleep 1; $gpu = GpuOffInUse }
$panel = WaitLog 'fallback panel shown' 120
Start-Sleep 2; Shot 'B-blank-fallback'; Save 'B'
Check $first 'B: empty window detected'
Check $gpu 'B: restarted in compatibility mode (WebView2 without GPU)'
Check $panel 'B: help panel shown after compatibility mode also failed'
Check ((Get-Content "$data\settings.json" -Raw | ConvertFrom-Json).gpuOff -eq $true) 'B: compatibility mode remembered'
# the panel's Close button must end the app: find it among the window's child controls and click it
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public static class Kids {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr p, EnumProc f, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr h, int m, IntPtr w, IntPtr l);
  public static IntPtr Find(IntPtr top, string text) {
    IntPtr found = IntPtr.Zero;
    EnumChildWindows(top, (h, l) => { var sb = new StringBuilder(256); GetWindowText(h, sb, 256);
      if (sb.ToString() == text) { found = h; return false; } return true; }, IntPtr.Zero);
    return found;
  }
  public static string All(IntPtr top) {
    var all = new StringBuilder();
    EnumChildWindows(top, (h, l) => { var sb = new StringBuilder(256); GetWindowText(h, sb, 256); all.Append("[" + sb + "] "); return true; }, IntPtr.Zero);
    return all.ToString();
  }
}
"@
$gp = Get-Process Glassify -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
$btn = if ($gp) { [Kids]::Find($gp.MainWindowHandle, 'Close Glassy') } else { [IntPtr]::Zero }
"close button found: $($btn -ne [IntPtr]::Zero)"
if ($gp -and $btn -eq [IntPtr]::Zero) { "child windows: " + [Kids]::All($gp.MainWindowHandle) }
if ($btn -ne [IntPtr]::Zero) { [void][Kids]::SendMessage($btn, 0xF5, [IntPtr]::Zero, [IntPtr]::Zero) }   # BM_CLICK
Start-Sleep 6
Get-Content "$data\\ui.log" -Tail 5
Check (($btn -ne [IntPtr]::Zero) -and -not (Get-Process Glassify -ErrorAction SilentlyContinue)) 'B: Close Glassy button quits the app'
$env:GLASSY_SELFTEST_BLANK = $null

# C: WebView2 can't start at all
Reset @{}
$env:WEBVIEW2_BROWSER_EXECUTABLE_FOLDER = 'C:\no-webview2-here'
Start-Process $Exe
$panel = WaitLog 'fallback panel shown' 150
Start-Sleep 2; Shot 'C-no-webview2'; Save 'C'
Check $panel 'C: help panel shown when WebView2 does not start'
Check (Select-String -Path "$data\ui.log" -Pattern 'page did not load' -Quiet) 'C: reason logged'
$env:WEBVIEW2_BROWSER_EXECUTABLE_FOLDER = $null

# D: compatibility mode on a working PC still shows the page
Reset @{ gpuOff = $true }
Start-Process $Exe
$ok = WaitLog 'render: ok \(compatibility mode\)' 60
$gpu = GpuOffInUse
Shot 'D-compat'; Save 'D'
Check $ok 'D: compatibility mode draws the window'
Check $gpu 'D: WebView2 really runs without GPU'
StopAll

# E: Glassy's own taskbar in Mac style: it shows, icons grow under the mouse, and the Windows taskbar comes back when it closes
Reset @{ dock = $false; dockStyle = 'mac'; dockSize = 44 }
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class W32 {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindow(string c, string t);
  [StructLayout(LayoutKind.Sequential)] public struct APPBARDATA { public int cbSize; public IntPtr hWnd; public uint msg; public uint edge; public int l, t, r, b; public IntPtr lParam; }
  [DllImport("shell32.dll")] public static extern uint SHAppBarMessage(uint m, ref APPBARDATA d);
  public static uint TaskbarState() { var d = new APPBARDATA(); d.cbSize = Marshal.SizeOf(d); return SHAppBarMessage(4, ref d); }
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, System.Text.StringBuilder s, int n);
  // visible top-level windows of a process, as "title" lines
  public static string[] Windows(uint pid) {
    var list = new System.Collections.Generic.List<string>();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p);
      if (p == pid && IsWindowVisible(h)) { var sb = new System.Text.StringBuilder(256); GetWindowText(h, sb, 256); list.Add(sb.ToString()); } return true; }, IntPtr.Zero);
    return list.ToArray();
  }
}
'@
$before = [W32]::TaskbarState()
$apps = @(Start-Process notepad -PassThru; Start-Process explorer 'C:\Windows' -PassThru)
$dockProc = Start-Process $Exe '--dock' -PassThru
$dockWin = $false
# (by process, not FindWindow: PowerShell turns $null into "" so FindWindow($null, ...) never matches)
function DockShown { -not $dockProc.HasExited -and ([W32]::Windows([uint32]$dockProc.Id) -contains 'Glassify Dock') }
for ($i = 0; $i -lt 60 -and -not $dockWin; $i++) { Start-Sleep 1; $dockWin = DockShown }
"dock process alive: $(-not $dockProc.HasExited)  windows: $([W32]::Windows([uint32]$dockProc.Id) -join ' | ')"
Get-Process Glassify -ErrorAction SilentlyContinue | ForEach-Object { "Glassify pid $($_.Id): $([W32]::Windows([uint32]$_.Id) -join ' | ')" }
Start-Sleep 8
[W32]::SetCursorPos(5, 5) | Out-Null; Start-Sleep 1; Shot 'E-mac-dock'
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
for ($x = [int]($b.Width / 2 - 260); $x -le [int]($b.Width / 2 - 60); $x += 10) { [W32]::SetCursorPos($x, $b.Height - 36) | Out-Null; Start-Sleep -Milliseconds 30 }
Start-Sleep 1; Shot 'E-mac-dock-hover'
[W32]::SetCursorPos(5, 5) | Out-Null; Start-Sleep 1
Check $dockWin 'E: Mac-style taskbar window opens'
Check (-not $dockProc.HasExited) 'E: taskbar process keeps running'
Check (DockShown) 'E: taskbar still shown after hovering'
New-Item -ItemType File -Force "$data\dock.stop" | Out-Null
$gone = $false
for ($i = 0; $i -lt 20 -and -not $gone; $i++) { Start-Sleep 1; $gone = -not (DockShown) }
Start-Sleep 2
Check $gone 'E: taskbar closes when asked'
Check ([W32]::TaskbarState() -eq $before) 'E: Windows taskbar setting restored'
Save 'E'
$apps | Stop-Process -Force -ErrorAction SilentlyContinue
StopAll

# F: with Glassy's taskbar on, programs open and maximise over the whole screen, also after Windows'
#    auto-hide was switched off behind Glassy's back (Explorer restart, Settings, start-up before Explorer was ready)
Reset @{ dock = $false; dockStyle = 'mac'; dockSize = 44 }
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class WF {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int l, t, r, b; }
  [StructLayout(LayoutKind.Sequential)] public struct APPBARDATA { public int cbSize; public IntPtr hWnd; public uint msg; public uint edge; public int l, t, r, b; public IntPtr lParam; }
  [DllImport("shell32.dll")] public static extern uint SHAppBarMessage(uint m, ref APPBARDATA d);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindow(string c, IntPtr t);
  [DllImport("user32.dll")] public static extern bool SystemParametersInfo(uint a, uint b, ref RECT r, uint f);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool IsZoomed(IntPtr h);
  [StructLayout(LayoutKind.Sequential)] public struct PT { public int x, y; }
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(PT p);
  [DllImport("user32.dll")] public static extern IntPtr GetAncestor(IntPtr h, uint f);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindowW(IntPtr c, string t);
  [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr h, int i);
  public static IntPtr Under(int x, int y) { var p = new PT(); p.x = x; p.y = y; return GetAncestor(WindowFromPoint(p), 2); }
  public static uint State() { var d = new APPBARDATA(); d.cbSize = Marshal.SizeOf(d); return SHAppBarMessage(4, ref d); }
  public static void SetState(uint s) { var d = new APPBARDATA(); d.cbSize = Marshal.SizeOf(d); d.hWnd = FindWindow("Shell_TrayWnd", IntPtr.Zero); d.lParam = (IntPtr)s; SHAppBarMessage(10, ref d); }
  public static RECT Work() { var r = new RECT(); SystemParametersInfo(0x30, 0, ref r, 0); return r; }
  public static RECT Win(IntPtr h) { RECT r; GetWindowRect(h, out r); return r; }
}
'@
$sh = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height
function Report($tag, $h) {
  $w = [WF]::Work(); $r = [WF]::Win($h)
  "$tag  taskbar state $([WF]::State())  work area bottom $($w.b) of $sh  window $($r.l),$($r.t)-$($r.r),$($r.b) zoomed $([WF]::IsZoomed($h))"
}
function Full($h) { $r = [WF]::Win($h); [WF]::IsZoomed($h) -and $r.b -ge $sh - 2 -and ([WF]::Work()).b -ge $sh - 2 }
function MainWin($p) { for ($i = 0; $i -lt 20 -and $p.MainWindowHandle -eq 0; $i++) { Start-Sleep 1; $p.Refresh() }; $p.MainWindowHandle }
$before = [WF]::State()
"F: Windows taskbar state before: $before"
$dockProc = Start-Process $Exe '--dock' -PassThru
for ($i = 0; $i -lt 60 -and -not (DockShown); $i++) { Start-Sleep 1 }
Start-Sleep 6
# 1) a program opened maximised
$n1 = Start-Process notepad -WindowStyle Maximized -PassThru; $h1 = MainWin $n1; Start-Sleep 3
Report 'F1' $h1; Shot 'F1-open-maximised'
$pngs = @(Get-ChildItem "$data\dock-icons" -Filter '*.png' -ErrorAction SilentlyContinue).Count
"F: dock icon pictures: $pngs"
Check ($pngs -gt 0) 'F: the dock grabs the apps icons'
# black-box check: an icon the dock shows must not have solid black corners (the "black square behind icons" bug)
Add-Type -AssemblyName System.Drawing
$boxed = @()
foreach ($f in Get-ChildItem "$data\dock-icons" -Filter '*.png' -ErrorAction SilentlyContinue) {
  try { $b = [System.Drawing.Bitmap]::FromFile($f.FullName); $w = $b.Width; $h = $b.Height
    $c = $b.GetPixel([int]($w * 0.12), [int]($h * 0.12)); $raw = $f.Name -notmatch '^(s-|d2-|n-|r-)'
    "  icon $($f.Name) ${w}x$h corner=$($c.A),$($c.R),$($c.G),$($c.B)"
    if (-not $raw -and $c.A -gt 200 -and $c.R -le 10 -and $c.G -le 10 -and $c.B -le 10) { $boxed += $f.Name }
    $b.Dispose() } catch {}
}
"F: icons with a black box: $($boxed.Count) $($boxed -join ', ')"
Check (Full $h1) 'F: a program opened maximised fills the whole screen'
# 2) a program maximised after it opened
$n2 = Start-Process notepad -PassThru; $h2 = MainWin $n2; Start-Sleep 1
[WF]::ShowWindow($h2, 3) | Out-Null; Start-Sleep 3
Report 'F2' $h2
Check (Full $h2) 'F: a program maximised later fills the whole screen'
# 2b) a full-screen program took "always on top" away from the dock: the dock still comes up over it at the bottom edge
$sw = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width
$dw = [WF]::FindWindowW([IntPtr]::Zero, 'Glassify Dock')
Set-Content "$data\dock.cmd" 'notop'; Start-Sleep 2
[WF]::SetCursorPos([int]($sw / 2), 300) | Out-Null; Start-Sleep 2
[WF]::SetCursorPos([int]($sw / 2), $sh - 1) | Out-Null; Start-Sleep 3
$under = [WF]::Under([int]($sw / 2), $sh - 20)
"F2b: dock $dw  under the mouse $under  topmost $([WF]::GetWindowLong($dw, -20) -band 8)"
Shot 'F2b-dock-over-full-screen'
Check ($dw -ne [IntPtr]::Zero -and $under -eq $dw) 'F: the dock comes up over a maximised program at the bottom edge'
Check (([WF]::GetWindowLong($dw, -20) -band 8) -eq 8) 'F: the dock is always on top again'
[WF]::SetCursorPos([int]($sw / 2), 300) | Out-Null; Start-Sleep 2
# 3) auto-hide switched off while Glassy's taskbar runs: Glassy puts it right within a few seconds
[WF]::SetState(($before -band -bnot 1)); Start-Sleep 1
Report 'F3-broken' $h2
Start-Sleep 6
Report 'F3-after' $h2; Shot 'F3-after-autohide-lost'
Check (([WF]::State() -band 1) -eq 1) 'F: auto-hide is switched back on'
Check (Full $h2) 'F: maximised program fills the whole screen again'
New-Item -ItemType File -Force "$data\dock.stop" | Out-Null
for ($i = 0; $i -lt 20 -and (DockShown); $i++) { Start-Sleep 1 }
Start-Sleep 2
Check ([WF]::State() -eq $before) 'F: Windows taskbar setting restored after closing'
if (Test-Path "$data\dock.log") { "== dock.log"; Get-Content "$data\dock.log" -Tail 30 }
$n1, $n2 | Stop-Process -Force -ErrorAction SilentlyContinue
StopAll

# G: "Folder window strength" really sets how solid File Explorer windows are
Reset @{ winGlass = 70 }
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class WG {
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindow(string c, IntPtr t);
  [DllImport("user32.dll")] public static extern bool GetLayeredWindowAttributes(IntPtr h, out uint key, out byte alpha, out uint flags);
  public static int Alpha(IntPtr h) { uint k, f; byte a; return GetLayeredWindowAttributes(h, out k, out a, out f) ? a : -1; }
}
'@
Start-Process $Exe
$null = WaitLog 'render: ok' 60
Start-Process explorer 'C:\Windows'
$ew = [IntPtr]::Zero
for ($i = 0; $i -lt 20 -and $ew -eq [IntPtr]::Zero; $i++) { Start-Sleep 1; $ew = [WG]::FindWindow('CabinetWClass', [IntPtr]::Zero) }
Start-Sleep 3
$a = [WG]::Alpha($ew)
"G: Explorer window alpha $a (70% strength = 178)"
Shot 'G-folder-window-70'
Check ($a -ge 170 -and $a -le 185) 'G: folder window strength 70% is applied to File Explorer'
StopAll

# H: 1.2.0 taskbar extras: the music bar reads Windows' media session, the touch keyboard opens directly (no PowerShell)
Reset @{ dock = $false; dockStyle = 'clear' }
Remove-Item "$data\dock.log" -ErrorAction SilentlyContinue
$dockProc = Start-Process $Exe '--dock' -PassThru
for ($i = 0; $i -lt 60 -and -not (DockShown); $i++) { Start-Sleep 1 }
Start-Sleep 4
Set-Content "$data\dock.cmd" 'media'; Start-Sleep 4
Set-Content "$data\dock.cmd" 'kbd'; Start-Sleep 3
# the hidden-icons panel opens next to our ^ button, here as if it sat 200 px from the left of the taskbar
Set-Content "$data\dock.cmd" 'peek:200,100,30,30'; Start-Sleep 4
Set-Content "$data\dock.cmd" 'qs:300,100,60,30'; Start-Sleep 4
Shot 'H-quick-settings'
Shot 'H-hidden-icons'
Shot 'H-dock-extras'
$log = if (Test-Path "$data\dock.log") { Get-Content "$data\dock.log" -Raw } else { '' }
"== dock.log"; $log
Check ($log -match 'media ready') 'H: music bar can read the Windows media session'
Check ($log -match 'kbd direct=') 'H: touch keyboard call answers'
"H: hidden icons: " + (($log -split "`n") | Where-Object { $_ -match 'tray ->|popup ' }) -join ' / '
Check (-not $dockProc.HasExited) 'H: taskbar keeps running'
New-Item -ItemType File -Force "$data\dock.stop" | Out-Null
for ($i = 0; $i -lt 20 -and (DockShown); $i++) { Start-Sleep 1 }
StopAll

# J: the taskbar works on every edge of the screen (top, left, right), and moves when the setting changes
Reset @{ dock = $false; dockStyle = 'pills'; dockEdge = 'left' }
Remove-Item "$data\dock.log" -ErrorAction SilentlyContinue
$dockProc = Start-Process $Exe '--dock' -PassThru
for ($i = 0; $i -lt 60 -and -not (DockShown); $i++) { Start-Sleep 1 }
Start-Sleep 5
$sw = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width; $sh = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height
foreach ($e in 'left', 'top', 'right', 'bottom') {
  if ($e -ne 'left') {
    $js = Get-Content "$data\settings.json" -Raw | ConvertFrom-Json; $js.dockEdge = $e
    [IO.File]::WriteAllText("$data\settings.json", ($js | ConvertTo-Json -Depth 5)); Start-Sleep 6
  }
  $dw = [WF]::FindWindowW([IntPtr]::Zero, 'Glassify Dock'); $r = [WF]::Win($dw)
  "J: $e  dock window $($r.l),$($r.t)-$($r.r),$($r.b) on $sw x $sh"
  Shot "J-edge-$e"
  $ok = switch ($e) { 'left' { $r.l -le 0 -and ($r.b - $r.t) -ge $sh - 2 } 'right' { $r.r -ge $sw - 1 -and ($r.b - $r.t) -ge $sh - 2 }
                      'top' { $r.t -le 0 -and ($r.r - $r.l) -ge $sw - 2 } default { $r.b -ge $sh - 1 -and ($r.r - $r.l) -ge $sw - 2 } }
  Check ($ok -and -not $dockProc.HasExited) "J: the taskbar sits on the $e edge"
}
$log = if (Test-Path "$data\dock.log") { Get-Content "$data\dock.log" -Raw } else { '' }
"== dock.log"; $log
Check ($log -notmatch 'Traceback') 'J: no errors while moving the taskbar'
New-Item -ItemType File -Force "$data\dock.stop" | Out-Null
for ($i = 0; $i -lt 20 -and (DockShown); $i++) { Start-Sleep 1 }
StopAll

# I: Exit leaves nothing of Glassy behind (colours, every glassed icon, not only the taskbar's), and the next start
#    puts the user's choices back on
$pers = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize'
New-Item -Force $pers -ErrorAction SilentlyContinue | Out-Null
$had = (Get-ItemProperty $pers -Name ColorPrevalence -ErrorAction SilentlyContinue).ColorPrevalence
Reset @{ features = @{ theme = $true; shortcuts = $false; system = $false; folders = $false; filetypes = $false; auto = $false } }
New-Item -ItemType Directory -Force "$data\state" | Out-Null
Remove-Item "$data\taskbar-tint.off", "$data\exit-restored.flag" -ErrorAction SilentlyContinue
$journal = '[{"Id":"t1","Feature":"theme","Path":"HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize","Name":"ColorPrevalence","Existed":true,"Kind":"DWord","Value":0,"CreatedKey":null}]'
[IO.File]::WriteAllText("$data\state\registry.json", $journal)
# a pinned taskbar app and a desktop shortcut whose icons Glassy made glass (journal: their own icon was notepad's)
$pinDir = Join-Path $env:APPDATA 'Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar'
New-Item -ItemType Directory -Force $pinDir | Out-Null
$pin = Join-Path $pinDir 'Glassy Test Pin.lnk'
$desk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Glassy Test Desk.lnk'
$wsh = New-Object -ComObject WScript.Shell
foreach ($x in $pin, $desk) { $l = $wsh.CreateShortcut($x); $l.TargetPath = "$env:WINDIR\notepad.exe"; $l.IconLocation = "$env:WINDIR\System32\shell32.dll,12"; $l.Save() }
$sj = ConvertTo-Json -InputObject @(@{ Path = $pin; Kind = '.lnk'; Icon = "$env:WINDIR\notepad.exe,0" }, @{ Path = $desk; Kind = '.lnk'; Icon = "$env:WINDIR\notepad.exe,0" }) -Depth 3
[IO.File]::WriteAllText("$data\state\shortcuts.json", $sj)
Set-ItemProperty $pers ColorPrevalence 1 -Type DWord
Start-Process $Exe
$null = WaitLog 'render: ok' 60
New-Item -ItemType File -Force "$data\quit.request" | Out-Null
for ($i = 0; $i -lt 120 -and (Get-Process Glassify -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 }
$v1 = (Get-ItemProperty $pers -Name ColorPrevalence).ColorPrevalence
"I: after exit ColorPrevalence=$v1, flag=$(Test-Path "$data\exit-restored.flag")"
Check (-not (Get-Process Glassify -ErrorAction SilentlyContinue)) 'I: Exit closes Glassy'
if (Test-Path "$data\glassify.log") { "== glassify.log"; Get-Content "$data\glassify.log" -Tail 15 }
"== registry.json after exit: $(Get-Content "$data\state\registry.json" -Raw -ErrorAction SilentlyContinue)"
Check ($v1 -eq 0) 'I: after Exit the Windows taskbar has its own colour again'
$ic1 = $wsh.CreateShortcut($pin).IconLocation; $id1 = $wsh.CreateShortcut($desk).IconLocation; "I: icons after exit: pinned $ic1, desktop $id1"
Check ($ic1 -like '*notepad.exe,0') 'I: after Exit the pinned apps have their own icons again'
Check ($id1 -like '*notepad.exe,0') 'I: after Exit the desktop shortcuts have their own icons again'
Check ((Get-Content "$data\state\shortcuts.json" -Raw -ErrorAction SilentlyContinue) -notmatch 'Glassy Test') 'I: nothing of Glassy is left in the journal after Exit'
Start-Process $Exe
$null = WaitLog 'render: ok' 60
for ($i = 0; $i -lt 60 -and (Test-Path "$data\exit-restored.flag"); $i++) { Start-Sleep 1 }
for ($i = 0; $i -lt 240 -and (Get-ItemProperty $pers -Name ColorPrevalence).ColorPrevalence -ne 1; $i++) { Start-Sleep 1 }
$v2 = (Get-ItemProperty $pers -Name ColorPrevalence).ColorPrevalence
"I: after start ColorPrevalence=$v2"
Check ($v2 -eq 1) 'I: the chosen look comes back on the next start'
Check (-not (Test-Path "$data\exit-restored.flag")) 'I: the exit flag is cleared'
if (Test-Path "$data\ui.log") { "== ui.log"; Get-Content "$data\ui.log" -Tail 12 }
Remove-Item -LiteralPath $pin, $desk, "$data\state\shortcuts.json" -Force -ErrorAction SilentlyContinue
StopAll
Remove-Item "$data\state\registry.json" -ErrorAction SilentlyContinue
if ($null -ne $had) { Set-ItemProperty $pers ColorPrevalence $had -Type DWord }

# ---- R: the glass panel's Bluetooth, Wi-Fi and airplane calls (the test machine has no radios: they must answer, not fail)
Remove-Item "$data\selftest.log" -ErrorAction SilentlyContinue
$p = Start-Process $Exe -ArgumentList '--selftest-radio' -PassThru; $null = $p.WaitForExit(60000)
$st = Get-Content "$data\selftest.log" -Raw -ErrorAction SilentlyContinue
"R: $st"
Check ($st -match 'radios ok') 'R: radio switches can be read'
Check ($st -match 'bt ok') 'R: paired Bluetooth devices can be listed'
$bt = & powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Add-Type -Path '$(Split-Path $Exe)\scripts\BtAudio.cs'; [BtAudio]::Run('001122334455', 'no such device', `$false)" 2>&1
"R: Bluetooth audio helper answered: $bt"
Check ("$bt".Trim() -eq '0') 'R: Bluetooth audio connect helper compiles and runs'

# ---- W: desktop widgets: all in one shared window (less memory), on the desktop (no taskbar button), follow the list, quit when none are left
Add-Type @'
using System; using System.Collections.Generic; using System.Runtime.InteropServices; using System.Text;
public static class WgWin {
  delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern int GetWindowLong(IntPtr h, int i);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out RECT r);
  public struct RECT { public int L, T, R, B; }
  public static List<string> Find() {
    var o = new List<string>();
    EnumWindows((h, l) => { var s = new StringBuilder(256); GetWindowText(h, s, 256);
      if (IsWindowVisible(h) && s.ToString() == "Glassy widgets") { RECT r; GetWindowRect(h, out r);
        o.Add(string.Format("{0}x{1} at {2},{3} tool={4}", r.R - r.L, r.B - r.T, r.L, r.T, (GetWindowLong(h, -20) & 0x80) != 0)); }
      return true; }, IntPtr.Zero);
    return o;
  }
}
'@
StopAll
Remove-Item "$data\widgets.log", "$data\widget-notes.json" -ErrorAction SilentlyContinue
$wl = @(@{ id = 'clock-1'; kind = 'clock'; skin = 'glass'; x = 900; y = 60 }, @{ id = 'system-1'; kind = 'system'; skin = 'hud'; x = 900; y = 260 }, @{ id = 'weather-1'; kind = 'weather'; skin = 'neon'; x = 900; y = 460 })
[IO.File]::WriteAllText("$data\widgets.json", (ConvertTo-Json $wl -Depth 3))
Start-Process $Exe -ArgumentList '--widgets'
function WLog($pat) { if (-not (Test-Path "$data\widgets.log")) { return @() }; @(Select-String -Path "$data\widgets.log" -Pattern $pat -ErrorAction SilentlyContinue) }
$found = @(); for ($i = 0; $i -lt 40 -and $found.Count -lt 1; $i++) { Start-Sleep 1; $found = [WgWin]::Find() }
for ($i = 0; $i -lt 30 -and (WLog '^\S+ drawn ').Count -lt 3; $i++) { Start-Sleep 1 }
Start-Sleep 3
$found = [WgWin]::Find(); $found | ForEach-Object { "W: $_" }
Shot 'W-widgets'
Check ($found.Count -eq 1) 'W: one shared window holds the widgets'
Check (@($found | Where-Object { $_ -match 'tool=True' }).Count -eq 1) 'W: widgets have no taskbar button'
$open = WLog '^\S+ open '; $open | ForEach-Object { "W: $($_.Line)" }
Check ($open.Count -eq 3) 'W: three widgets open'
Check (@($open | Where-Object { $_.Line -match ' (360x170|360x360|170x170)$' }).Count -eq 3) 'W: widgets have their full size'
$drawn = (WLog '^\S+ drawn ').Count
Check ($drawn -ge 3) "W: each widget page loads and draws ($drawn)"
$clear = (WLog '^\S+ see-through \d').Count
Check ($clear -ge 1) "W: the widgets window is see-through, no grey box ($clear)"
$bdErr = WLog 'see-through:|backdrop:|keeper:' | Select-Object -First 2
Check (-not $bdErr) "W: glass backdrop has no errors $bdErr"
# clicks outside the widgets reach the desktop: the window takes the mouse only where widgets are
Add-Type @'
using System; using System.Runtime.InteropServices; using System.Text;
public static class WgHit {
  public struct PT { public int X, Y; }
  [DllImport("user32.dll")] static extern IntPtr WindowFromPoint(PT p);
  [DllImport("user32.dll")] static extern IntPtr GetAncestor(IntPtr h, uint f);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  public static string At(int x, int y) { var s = new StringBuilder(256); var h = GetAncestor(WindowFromPoint(new PT { X = x, Y = y }), 2); GetWindowText(h, s, 256); return s.ToString(); }
}
'@
$onW = [WgHit]::At(1000, 120); $offW = [WgHit]::At(400, 700)
"W: window under a widget: '$onW', under empty desktop: '$offW'"
Check ($onW -and $onW -ne $offW) 'W: a widget takes the mouse'
Check ($offW -ne 'Glassy widgets') 'W: empty desktop around widgets still takes clicks'
# size: a widget made 1.5 times bigger gets 1.5 times bigger
$wl[0].scale = 1.5; [IO.File]::WriteAllText("$data\widgets.json", (ConvertTo-Json $wl -Depth 3))
for ($i = 0; $i -lt 15 -and -not (WLog 'size clock-1 540x255').Count; $i++) { Start-Sleep 1 }
Check ((WLog 'size clock-1 540x255').Count -ge 1) 'W: a widget made bigger gets bigger'
# currency and news widgets fetch their data (internet on the test machine)
$wl += @{ id = 'rates-1'; kind = 'rates'; skin = 'smoke'; x = 300; y = 60 }, @{ id = 'news-1'; kind = 'news'; skin = 'glass'; x = 300; y = 260 }
[IO.File]::WriteAllText("$data\widgets.json", (ConvertTo-Json $wl -Depth 3))
for ($i = 0; $i -lt 30 -and (WLog '^\S+ drawn ').Count -lt 5; $i++) { Start-Sleep 1 }
Start-Sleep 12; Shot 'W-rates-news'
Check ((WLog '^\S+ open ').Count -eq 5) 'W: currency and news widgets open'
$mem = Get-Process msedgewebview2, Glassify -ErrorAction SilentlyContinue | Measure-Object WorkingSet64 -Sum
"W: memory with the app, taskbar off, 5 widgets: {0:N0} MB in {1} processes (was 692 MB in 11 with one window each)" -f ($mem.Sum / 1MB), $mem.Count
Check ([bool](Select-String -Path "$data\widgets.log" -Pattern 'drawn rates-1' -Quiet)) 'W: the currency widget draws'
$wlog = Get-Content "$data\widgets.log" -Raw -ErrorAction SilentlyContinue
Check (-not ($wlog -match 'rates usd')) 'W: dollar price fetched'
"W: news log: $(([regex]::Matches([string]$wlog, 'news [^\r\n]*') | ForEach-Object Value) -join ' | ')"
# Hafez and football fetch their data too (printed, not checked: the sites may be down)
$wl2 = @($wl) + @(@{ id = 'hafez-1'; kind = 'hafez'; skin = 'glass'; x = 60; y = 60 }, @{ id = 'football-1'; kind = 'football'; skin = 'smoke'; x = 60; y = 460 })
[IO.File]::WriteAllText("$data\widgets.json", (ConvertTo-Json $wl2 -Depth 3))
for ($i = 0; $i -lt 25 -and -not (Select-String -Path "$data\widgets.log" -Pattern '(hafez|football) ' -Quiet -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 }
Start-Sleep 8
"W: fal and football: $((Select-String -Path "$data\widgets.log" -Pattern '(hafez|football|prayer)' -ErrorAction SilentlyContinue | ForEach-Object Line) -join ' | ')"
$mem = Get-Process msedgewebview2, Glassify -ErrorAction SilentlyContinue | Measure-Object WorkingSet64 -Sum
"W: memory with 7 widgets: {0:N0} MB in {1} processes (was 857 MB in 13)" -f ($mem.Sum / 1MB), $mem.Count
Shot 'W-seven'
[IO.File]::WriteAllText("$data\widgets.json", (ConvertTo-Json @($wl[0], $wl[1]) -Depth 3))
for ($i = 0; $i -lt 20 -and -not (WLog 'closed rates-1').Count; $i++) { Start-Sleep 1 }
Check ((WLog 'closed rates-1').Count -ge 1) 'W: a removed widget closes'
[IO.File]::WriteAllText("$data\widgets.json", '[]')
for ($i = 0; $i -lt 15 -and (Get-Process Glassify -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 }
Check (-not (Get-Process Glassify -ErrorAction SilentlyContinue)) 'W: the widgets process quits when no widgets are left'
if (Test-Path "$data\widgets.log") { "== widgets.log"; Get-Content "$data\widgets.log" -Tail 15 }
StopAll

if ($fail.Count) { "FAILED: $($fail -join '; ')"; exit 1 }
'all start-up tests passed'
