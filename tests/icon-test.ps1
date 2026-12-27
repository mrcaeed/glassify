# Reads real program icons the way Glassy's taskbar does and checks the corners are see-through.
param([string]$Out = $env:TEMP)
Add-Type -ReferencedAssemblies System.Drawing -Path (Join-Path $PSScriptRoot '..\scripts\IconGrab.cs')
Add-Type -AssemblyName System.Drawing
$apps = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
          "$env:ProgramFiles\Mozilla Firefox\firefox.exe", "$env:SystemRoot\notepad.exe",
          "$env:SystemRoot\explorer.exe", "$env:SystemRoot\System32\mspaint.exe", "$env:SystemRoot\regedit.exe") | Where-Object { Test-Path $_ }
foreach ($a in $apps) {
  foreach ($how in 'file', 'shell') {
    $name = [IO.Path]::GetFileName($a)
    $png = Join-Path $Out ("K-" + [IO.Path]::GetFileNameWithoutExtension($a) + "-$how.png")
    try { $ok = if ($how -eq 'file') { [IconGrab]::SaveFromFile($a, 0, $png) } else { [IconGrab]::Save($a, $png, 256) } } catch { $ok = $false; "K: $how $name error $_" }
    if (-not $ok) { "K: $how $name gave no picture (Glassy then tries the other way)"; continue }
    $b = [System.Drawing.Bitmap]::FromFile($png); $c = $b.GetPixel(1, 1); $w = $b.Width; $solid = 0; $n = 0
    for ($y = 0; $y -lt $b.Height; $y += 8) { for ($x = 0; $x -lt $w; $x += 8) { $n++; if ($b.GetPixel($x, $y).A -gt 128) { $solid++ } } }
    # a picture of the icon, so a failure can be seen in the log
    $art = for ($y = 0; $y -lt $b.Height; $y += 16) { -join (0..15 | ForEach-Object { $p = $b.GetPixel([math]::Min($w - 1, $_ * 16), $y); if ($p.A -gt 128) { '#' } elseif ($p.A -gt 0) { '+' } else { '.' } }) }
    $b.Dispose()
    $pct = [int](100 * $solid / [math]::Max(1, $n))
    $line = "$how $name ${w}px corner alpha=$($c.A) rgb=$($c.R),$($c.G),$($c.B) solid=$pct%"
    if ($c.A -eq 0 -and $pct -ge 10 -and $pct -le 92) { "KPASS $line" } else { "KFAIL $line"; $art | ForEach-Object { "   $_" } }
  }
}
