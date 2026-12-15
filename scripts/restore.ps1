# Put things back exactly as they were. -Only theme,system,... restores just those features (default: everything).
param([string]$Only, [switch]$NoRestart, [string]$ProgressFile)
. "$PSScriptRoot\core.ps1"
$sel = @{}
$everything = -not $Only
if ($Only) { foreach ($f in $Only.Split(',')) { $sel[$f.Trim()] = $true } }
function Want($f) { return ($everything -or $sel[$f]) }
Write-GLog "restore start: $(if ($everything) { 'all' } else { $Only })"

# the helper that glasses new apps and folders would see the restored files change and glass them again at once:
# it stops first, and (when only part of Glassy is put back) starts again at the end with the new settings
$watcher = Get-ScheduledTask -TaskName 'Glassify Watcher' -ErrorAction SilentlyContinue
Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like '*Glassify*watcher.ps1*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
if (Want 'auto') {
    Write-Progress2 5 'Stopping automatic mode'
    Unregister-ScheduledTask -TaskName 'Glassify Watcher' -Confirm:$false -ErrorAction SilentlyContinue
    Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like '*Glassify*watcher.ps1*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}
if (Want 'shortcuts') {
    Write-Progress2 25 'Original app icons'
    $ws = New-Object -ComObject WScript.Shell
    $keep = @()
    foreach ($s in Read-State 'shortcuts') {
        if (-not (Test-Path -LiteralPath $s.Path)) { continue }
        if (-not (Test-SafeTarget $s.Path)) { Write-GLog "skip (link) $($s.Path)"; continue }
        try {
            if ($s.Kind -eq '.lnk') {
                Set-LnkIcon $s.Path $(if ($s.Icon) { $s.Icon } else { ',0' })
            } else {
                $f, $i = ([string]$s.Icon).Split(',', 2)
                $attr = (Get-Item -LiteralPath $s.Path -Force).Attributes
                $t = @(Get-Content -LiteralPath $s.Path | Where-Object { $_ -notmatch '^(IconFile|IconIndex)=' })
                if ($f) {
                    $j = [Array]::FindIndex([string[]]$t, [Predicate[string]] { param($x) $x -match '^\[InternetShortcut\]' })
                    $t = @($t[0..$j]) + "IconFile=$f" + "IconIndex=$i" + $(if ($j + 1 -lt $t.Count) { $t[($j + 1)..($t.Count - 1)] } else { @() })
                }
                (Get-Item -LiteralPath $s.Path -Force).Attributes = 'Normal'
                Write-FileSafe $s.Path ([string[]]$t) ([Text.Encoding]::Default)
                (Get-Item -LiteralPath $s.Path -Force).Attributes = $attr
            }
        } catch { Write-GLog "restore shortcut error $($s.Path): $($_.Exception.Message)"; $keep += $s }
    }
    Write-State 'shortcuts' $keep
}

if (Want 'folders') {
    Write-Progress2 45 'Original folder icons'
    foreach ($f in Read-State 'folders') {
        $ini = Join-Path $f.Dir 'desktop.ini'
        if (-not (Test-SafeTarget $ini)) { Write-GLog "skip (link) $ini"; continue }
        try {
            if (Test-Path -LiteralPath $ini) { (Get-Item -LiteralPath $ini -Force).Attributes = 'Normal'; Remove-Item -LiteralPath $ini -Force }
            if ($f.Existed -and $f.Backup -and (Test-Path -LiteralPath $f.Backup)) {
                $tmpIni = $ini + '.' + [guid]::NewGuid().ToString('N') + '.tmp'; Copy-Item -LiteralPath $f.Backup -Destination $tmpIni -Force; Move-Item -LiteralPath $tmpIni -Destination $ini -Force
                (Get-Item -LiteralPath $ini -Force).Attributes = [IO.FileAttributes][int]$f.IniAttr
            }
            if (Test-Path -LiteralPath $f.Dir) { (Get-Item -LiteralPath $f.Dir -Force).Attributes = [IO.FileAttributes][int]$f.DirAttr }
            [GlassNative]::SHChangeNotify(0x00001000, 0x0005, $f.Dir, [IntPtr]::Zero)
        } catch { Write-GLog "restore folder error $($f.Dir): $($_.Exception.Message)" }
    }
    Write-State 'folders' @()
}

Write-Progress2 65 'Original settings'
$reg = Read-State 'registry'
$left = @(); $created = @(); $again = @()
for ($n = $reg.Count - 1; $n -ge 0; $n--) {
    $r = $reg[$n]
    $feat = if ($r.Feature) { $r.Feature } else { 'misc' }
    if (-not ($everything -or $sel[$feat])) { $left = @($r) + $left; continue }
    if ($r.Path -like 'HKLM:*' -and -not $G.IsAdmin) { $left = @($r) + $left; continue }
    $hive, $sub = Split-RegPath $r.Path
    try {
        $k = $hive.OpenSubKey($sub, $true)
        if ($r.Existed) {
            if (-not $k) { $k = $hive.CreateSubKey($sub) }
            $v = $r.Value
            switch ($r.Kind) { 'Binary' { $v = [Convert]::FromBase64String($v) } 'DWord' { $v = [int]$v } 'QWord' { $v = [long]$v } 'MultiString' { $v = [string[]]$v } }
            $k.SetValue($r.Name, $v, [Microsoft.Win32.RegistryValueKind]$r.Kind)
            if ($r.Path -like '*\Themes\Personalize') { $again += [pscustomobject]@{ Sub = $sub; Name = $r.Name; Value = $v; Kind = $r.Kind } }
        } elseif ($k) { $k.DeleteValue($r.Name, $false) }
        if ($k) { $k.Close() }
        if ($r.CreatedKey) { $created += [pscustomobject]@{ Hive = $hive; Key = $r.CreatedKey } }
    } catch { Write-GLog "restore reg error $($r.Id): $($_.Exception.Message)"; $left = @($r) + $left }
}
# drop keys we created, once nothing of ours is left in them
foreach ($c in ($created | Sort-Object { $_.Key.Length } -Descending)) {
    try {
        $k = $c.Hive.OpenSubKey($c.Key)
        if (-not $k) { continue }
        $empty = ($k.ValueCount -eq 0) -and (@($k.GetSubKeyNames() | Where-Object { $s = $k.OpenSubKey($_); $busy = $s -and ($s.ValueCount -gt 0 -or $s.SubKeyCount -gt 0); if ($s) { $s.Close() }; $busy }).Count -eq 0)
        $k.Close()
        if ($empty) { $c.Hive.DeleteSubKeyTree($c.Key, $false) }
    } catch {}
}
Write-State 'registry' $left
# the wallpaper value alone doesn't repaint the desktop
if (Want 'wallpaper') { $wp = (Get-ItemProperty 'HKCU:\Control Panel\Desktop' -Name WallPaper -ErrorAction SilentlyContinue).WallPaper; Set-DesktopWallpaper $wp }

Write-Progress2 90 'Refreshing Windows'
# backgrounds page: stop an animated wallpaper and give the user's own wallpaper back
if ($everything -or $sel.wallpaper) {
    try {
        $stop = Join-Path $env:LOCALAPPDATA 'Glassify\wall.stop'; New-Item -ItemType File -Path $stop -Force | Out-Null
        $bgo = Join-Path $env:LOCALAPPDATA 'Glassify\state\bg-original.json'
        if (Test-Path -LiteralPath $bgo) {
            $o = Get-Content -LiteralPath $bgo -Raw | ConvertFrom-Json
            $dk = 'HKCU:\Control Panel\Desktop'
            if ($o.WallpaperStyle -ne $null) { Set-ItemProperty $dk WallpaperStyle ([string]$o.WallpaperStyle) }
            if ($o.TileWallpaper -ne $null) { Set-ItemProperty $dk TileWallpaper ([string]$o.TileWallpaper) }
            Add-Type -Namespace GF -Name Wp -MemberDefinition '[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern bool SystemParametersInfo(int a, int b, string c, int d);'
            [void][GF.Wp]::SystemParametersInfo(0x14, 0, [string]$o.WallPaper, 3)
            Remove-Item -LiteralPath $bgo -Force
        }
    } catch { }
}# the Glassify taskbar may have hidden the Windows taskbar: bring it back, with its own auto-hide setting
try {
    Add-Type -Namespace GF -Name Tb -MemberDefinition @"
[DllImport("user32.dll")] public static extern IntPtr FindWindowEx(IntPtr p, IntPtr a, string c, string n);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
[DllImport("user32.dll")] public static extern bool SetLayeredWindowAttributes(IntPtr h, uint k, byte a, uint f);
[DllImport("user32.dll")] public static extern IntPtr GetWindowLongPtr(IntPtr h, int i);
[DllImport("user32.dll")] public static extern IntPtr SetWindowLongPtr(IntPtr h, int i, IntPtr v);
[StructLayout(LayoutKind.Sequential)] public struct ABD { public int cb; public IntPtr h; public uint msg; public uint edge; public int l, t, r, b; public IntPtr lp; }
[DllImport("shell32.dll")] public static extern IntPtr SHAppBarMessage(uint m, ref ABD d);
"@
    foreach ($c in 'Shell_TrayWnd', 'Shell_SecondaryTrayWnd') {
        $h = [IntPtr]::Zero
        while (($h = [GF.Tb]::FindWindowEx([IntPtr]::Zero, $h, $c, $null)) -ne [IntPtr]::Zero) { [void][GF.Tb]::SetLayeredWindowAttributes($h, 0, 255, 2); $x = [GF.Tb]::GetWindowLongPtr($h, -20).ToInt64(); [void][GF.Tb]::SetWindowLongPtr($h, -20, [IntPtr]($x -band (-bnot 0x80020))); [void][GF.Tb]::ShowWindow($h, 5) }
    }
    $st = Join-Path $env:LOCALAPPDATA 'Glassify\dock-taskbar.json'
    if (Test-Path -LiteralPath $st) {
        $d = New-Object GF.Tb+ABD; $d.cb = [Runtime.InteropServices.Marshal]::SizeOf($d)
        $d.h = [GF.Tb]::FindWindowEx([IntPtr]::Zero, [IntPtr]::Zero, 'Shell_TrayWnd', $null)
        $d.lp = [IntPtr][int](Get-Content -LiteralPath $st -Raw | ConvertFrom-Json).state
        [void][GF.Tb]::SHAppBarMessage(10, [ref]$d)
        Remove-Item -LiteralPath $st -Force
    }
} catch { }
# setting the wallpaper makes Windows write its theme's colour settings again: put the user's own back once more
foreach ($a in $again) {
    try { $k = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey($a.Sub); $k.SetValue($a.Name, $a.Value, [Microsoft.Win32.RegistryValueKind]$a.Kind); $k.Close() } catch { }
}
Update-Shell -RestartExplorer:(-not $NoRestart) -Icons
if ($watcher -and -not (Want 'auto')) { Start-ScheduledTask -TaskName 'Glassify Watcher' -ErrorAction SilentlyContinue }
Write-Progress2 100 'Restored'
Write-GLog 'restore done'
