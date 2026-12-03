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
# the panel's Close button must end the app: press it through UI Automation
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$root = [System.Windows.Automation.AutomationElement]::RootElement
$byName = New-Object System.Windows.Automation.PropertyCondition ([System.Windows.Automation.AutomationElement]::NameProperty), 'Close Glassy'
$isBtn = New-Object System.Windows.Automation.PropertyCondition ([System.Windows.Automation.AutomationElement]::ControlTypeProperty), ([System.Windows.Automation.ControlType]::Button)
$cond = New-Object System.Windows.Automation.AndCondition $byName, $isBtn
$gp = Get-Process Glassify -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
"Glassy window: $($gp.Id) $($gp.MainWindowHandle) '$($gp.MainWindowTitle)'"
$btn = $null
if ($gp) {
  $win = [System.Windows.Automation.AutomationElement]::FromHandle($gp.MainWindowHandle)
  $btn = $win.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond)
  if (-not $btn) { $win.FindAll([System.Windows.Automation.TreeScope]::Descendants, $isBtn) | ForEach-Object { "button: " + $_.Current.Name } }
}
"close button found: $([bool]$btn)"
if ($btn) { try { $btn.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke() } catch { "invoke: $_"; $btn.SetFocus(); [System.Windows.Forms.SendKeys]::SendWait(' ') } }
Start-Sleep 6
Get-Content "$data\\ui.log" -Tail 5
Check ($btn -and -not (Get-Process Glassify -ErrorAction SilentlyContinue)) 'B: Close Glassy button quits the app'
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
}
'@
$before = [W32]::TaskbarState()
$apps = @(Start-Process notepad -PassThru; Start-Process explorer 'C:\Windows' -PassThru)
Start-Process $Exe '--dock'
$dockWin = $false
for ($i = 0; $i -lt 60 -and -not $dockWin; $i++) { Start-Sleep 1; $dockWin = [W32]::FindWindow($null, 'Glassify Dock') -ne [IntPtr]::Zero }
Start-Sleep 8
[W32]::SetCursorPos(5, 5) | Out-Null; Start-Sleep 1; Shot 'E-mac-dock'
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
for ($x = [int]($b.Width / 2 - 260); $x -le [int]($b.Width / 2 - 60); $x += 10) { [W32]::SetCursorPos($x, $b.Height - 36) | Out-Null; Start-Sleep -Milliseconds 30 }
Start-Sleep 1; Shot 'E-mac-dock-hover'
[W32]::SetCursorPos(5, 5) | Out-Null; Start-Sleep 1
Check $dockWin 'E: Mac-style taskbar window opens'
Check (Get-Process Glassify -ErrorAction SilentlyContinue) 'E: taskbar process keeps running'
New-Item -ItemType File -Force "$data\dock.stop" | Out-Null
$gone = $false
for ($i = 0; $i -lt 20 -and -not $gone; $i++) { Start-Sleep 1; $gone = [W32]::FindWindow($null, 'Glassify Dock') -eq [IntPtr]::Zero }
Start-Sleep 2
Check $gone 'E: taskbar closes when asked'
Check ([W32]::TaskbarState() -eq $before) 'E: Windows taskbar setting restored'
Save 'E'
$apps | Stop-Process -Force -ErrorAction SilentlyContinue
StopAll

if ($fail.Count) { "FAILED: $($fail -join '; ')"; exit 1 }
'all start-up tests passed'
