# Reads real program icons the way Glassy's taskbar does and checks the corners are see-through.
param([string]$Out = $env:TEMP)
Add-Type -ReferencedAssemblies System.Drawing -Path (Join-Path $PSScriptRoot '..\scripts\IconGrab.cs')
Add-Type -AssemblyName System.Drawing
$apps = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
          "$env:ProgramFiles\Mozilla Firefox\firefox.exe", "$env:SystemRoot\notepad.exe", "$env:SystemRoot\System32\calc.exe",
          "$env:SystemRoot\explorer.exe", "$env:SystemRoot\System32\mspaint.exe", "$env:SystemRoot\regedit.exe") | Where-Object { Test-Path $_ }
foreach ($a in $apps) {
  foreach ($how in 'file', 'shell') {
    $name = [IO.Path]::GetFileName($a)
    $png = Join-Path $Out ("K-" + [IO.Path]::GetFileNameWithoutExtension($a) + "-$how.png")
    try { $ok = if ($how -eq 'file') { [IconGrab]::SaveFromFile($a, 0, $png) } else { [IconGrab]::Save($a, $png, 256) } } catch { $ok = $false; "K: $how $name error $_" }
    if (-not $ok) { "K: $how $name gave no picture (Glassy then tries the other way)"; continue }
    $b = [System.Drawing.Bitmap]::FromFile($png); $c = $b.GetPixel(1, 1); $m = $b.GetPixel([int]($b.Width / 2), [int]($b.Height / 2)); $w = $b.Width; $b.Dispose()
    $line = "$how $name ${w}px corner alpha=$($c.A) rgb=$($c.R),$($c.G),$($c.B) middle alpha=$($m.A)"
    if ($c.A -eq 0 -and $m.A -gt 0) { "KPASS $line" } else { "KFAIL $line" }
  }
}
