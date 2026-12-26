# Glassify core: dot-source this file. Works in Windows PowerShell 5.1 and PowerShell 7.
# Every change is journaled (state\*.json) so restore.ps1 can put things back exactly as they were,
# per feature or all at once.
$ErrorActionPreference = 'Continue'
$G = @{}
$G.Root     = $PSScriptRoot
# An installed copy (engine exe next to the scripts) never takes paths or programs from environment
# variables: the elevated helper would otherwise run whatever a normal process put there.
$G.Installed = Test-Path (Join-Path $PSScriptRoot '..\engine\glassify-engine.exe')
$G.Data     = if ($env:GLASSIFY_DATA -and -not $G.Installed) { $env:GLASSIFY_DATA } else { Join-Path $env:LOCALAPPDATA 'Glassify' }
$G.State    = Join-Path $G.Data 'state'
$G.Tmp      = Join-Path $G.Data 'tmp'
$G.IconsRoot = Join-Path $G.Data 'icons'
$G.AppIcons = Join-Path $G.IconsRoot 'apps'
$G.Log      = Join-Path $G.Data 'glassify.log'
$G.Feature  = 'misc'
foreach ($d in $G.AppIcons, (Join-Path $G.AppIcons 'src'), $G.State, $G.Tmp, (Join-Path $G.State 'ini')) { if (-not (Test-Path $d)) { New-Item -ItemType Directory -Force $d | Out-Null } }
$G.IsAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

# settings written by the Glassify window
$G.SettingsPath = Join-Path $G.Data 'settings.json'
$G.Settings = $null
if (Test-Path $G.SettingsPath) { try { $G.Settings = Get-Content $G.SettingsPath -Raw -Encoding UTF8 | ConvertFrom-Json } catch {} }
$G.Theme = if ($G.Settings -and $G.Settings.theme) { [string]$G.Settings.theme } else { 'aurora' }
$G.Material = if ($G.Settings -and $G.Settings.material -eq 'frosted') { 'frosted' } else { 'clear' }
$G.Icons = Join-Path $G.IconsRoot ($G.Theme + '-' + $G.Material)
# folders & system icons in the app-icon styles (bubble, liquid, crystal, neon, lens, fade)
$G.SysStyle = if ($G.Settings -and $G.Settings.sysStyle) { [string]$G.Settings.sysStyle } else { 'bubble' }
$G.SysOpacity = if ($G.Settings -and $null -ne $G.Settings.sysOpacity) { [int]$G.Settings.sysOpacity } else { 100 }
$G.SysGlyph = if ($G.Settings -and $G.Settings.sysGlyphColor) { ([string]$G.Settings.sysGlyphColor).TrimStart('#').ToUpper() } else { 'FFFFFF' }
$G.FolderColor = if ($G.Settings -and $G.Settings.folderColor) { ([string]$G.Settings.folderColor).TrimStart('#').ToUpper() } else { '6E73FF' }
if ($G.SysStyle -ne 'classic') { $G.Icons = Join-Path $G.IconsRoot ('sys-' + $G.SysStyle + '-' + $G.SysOpacity + '-' + $G.SysGlyph + '-' + $G.FolderColor) }

# icon engine: bundled exe in releases, python script while developing
function Invoke-Engine {
    $exe = Join-Path $G.Root '..\engine\glassify-engine.exe'
    if ($G.Installed) { & $exe @args 2>&1 | Out-Null; return }
    $py = if ($env:GLASSIFY_PY) { $env:GLASSIFY_PY } else { 'python' }
    & $py -W ignore (Join-Path $G.Root '..\engine\glassify_engine.py') @args 2>&1 | Out-Null
}

if (-not ('IconGrab' -as [type])) { Add-Type -ReferencedAssemblies System.Drawing -Path (Join-Path $PSScriptRoot 'IconGrab.cs') }
if (-not ('GlassNative' -as [type])) {
    Add-Type -Name GlassNative -Namespace '' -MemberDefinition @'
[DllImport("shell32.dll")] public static extern void SHChangeNotify(int e, uint f, IntPtr a, IntPtr b);
[DllImport("shell32.dll", CharSet=CharSet.Unicode)] public static extern void SHChangeNotify(int e, uint f, string a, IntPtr b);
[DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessageTimeout(IntPtr h, uint m, UIntPtr w, string l, uint f, uint t, out UIntPtr r);
'@
}

# Safe-write guard: Glassify often runs elevated while writing into folders a normal user controls.
# Links (hard links, symlinks, junctions) are refused, so a planted desktop.ini or .lnk can't redirect
# an elevated write onto a system file.
if (-not ('GlassSafe' -as [type])) { Add-Type -Path (Join-Path $PSScriptRoot 'GlassSafe.cs') }
function Test-SafeTarget($path) {
    try {
        $di = Get-Item -LiteralPath (Split-Path -Parent $path) -Force -ErrorAction Stop
        if ($di.Attributes -band [IO.FileAttributes]::ReparsePoint) { return $false }
        if (Test-Path -LiteralPath $path) {
            $fi = Get-Item -LiteralPath $path -Force -ErrorAction Stop
            if ($fi.Attributes -band [IO.FileAttributes]::ReparsePoint) { return $false }
            if ([GlassSafe]::Links($path) -ne 1) { return $false }
        }
        return $true
    } catch { return $false }
}

# Replace a file by writing a temp file next to it and renaming it over the old one. A rename swaps the
# directory entry, so a planted hard link or symlink can never redirect the write to another file.
function Write-FileSafe($path, [string[]]$lines, $encoding) {
    $tmp = $path + '.' + [guid]::NewGuid().ToString('N') + '.tmp'
    [IO.File]::WriteAllLines($tmp, $lines, $encoding)
    Move-Item -LiteralPath $tmp -Destination $path -Force
}
function Save-IconPng($source, $png, $size) {
    $tmp = $png + '.' + [guid]::NewGuid().ToString('N') + '.tmp.png'
    if (-not [IconGrab]::Save($source, $tmp, $size)) {
        # the shell gave a picture without transparency (it would show a square): use the program's own icon
        $t = $source
        if ($source -like '*.lnk') { try { $t = (New-Object -ComObject WScript.Shell).CreateShortcut($source).TargetPath } catch { $t = '' } }
        if (-not $t -or -not (Test-Path -LiteralPath $t) -or -not [IconGrab]::SaveFromFile($t, 0, $tmp)) { return $false }
    }
    Move-Item -LiteralPath $tmp -Destination $png -Force
    return $true
}
# a scratch file with a fresh random name (never reused, so it can't be pre-planted)
function New-TempPath($ext) { Join-Path $G.Tmp ([guid]::NewGuid().ToString('N') + $ext) }
# appending (log, progress) can't use a rename, so the target is checked once per run
$G.AppendOk = @{}
function Add-LineSafe($path, $line) {
    if (-not $G.AppendOk.ContainsKey($path)) { $G.AppendOk[$path] = (Test-SafeTarget $path) }
    if ($G.AppendOk[$path]) { try { Add-Content -LiteralPath $path -Value $line -Encoding UTF8 } catch {} }
}
function Write-GLog($msg) { Add-LineSafe $G.Log ("{0:yyyy-MM-dd HH:mm:ss} {1}" -f (Get-Date), $msg) }
function Write-Progress2($pct, $msg) {
    Write-Output ("@@progress {0} {1}" -f $pct, $msg)
    if ($script:ProgressFile) { Add-LineSafe $script:ProgressFile ("{0} {1}" -f $pct, $msg) }
    Write-GLog $msg
}
function Icon($name) { Join-Path $G.Icons ($name + '.ico') }
# (icons from the earlier GlassTheme prototype count as ours too, so they are never glassed twice)
function Test-OurIcon($loc) { return ($loc -and ($loc -like "$($G.IconsRoot)*" -or $loc -like '*\GlassTheme\icons\*')) }

function Initialize-ThemeIcons {
    if (Test-Path (Icon 'folder')) { return }
    if ($G.SysStyle -ne 'classic') { Invoke-Engine gen2 $G.Icons $G.SysStyle $G.SysOpacity $G.SysGlyph $G.FolderColor }
    else { Invoke-Engine gen $G.Icons $G.Theme "--material=$($G.Material)" }
}

# ------------------------------------------------------------ JSON journal
function Read-State($name) {
    $p = Join-Path $G.State ($name + '.json')
    if (Test-Path -LiteralPath $p) { $x = Get-Content -LiteralPath $p -Raw -Encoding UTF8 | ConvertFrom-Json; if ($x) { return @($x) } }
    return @()
}
function Write-State($name, $items) {
    $p = Join-Path $G.State ($name + '.json')
    Write-FileSafe $p @(ConvertTo-Json -InputObject @($items) -Depth 5) (New-Object Text.UTF8Encoding $false)
}

# ------------------------------------------------------------ tracked registry
function Split-RegPath($path) {
    $hive = if ($path -like 'HKLM:*') { [Microsoft.Win32.Registry]::LocalMachine } else { [Microsoft.Win32.Registry]::CurrentUser }
    return @($hive, ($path -replace '^HK(LM|CU):\\', ''))
}
function ConvertTo-Dword([string]$hex) { [BitConverter]::ToInt32([BitConverter]::GetBytes([Convert]::ToUInt32(($hex -replace '^0x', ''), 16)), 0) }

function Set-GReg($path, $name, $value, $kind = 'String') {
    $hive, $sub = Split-RegPath $path
    $reg = Read-State 'registry'
    $id = "$path|$name"
    if (-not ($reg | Where-Object { $_.Id -eq $id })) {
        $k = $hive.OpenSubKey($sub)
        $entry = [ordered]@{ Id = $id; Feature = $G.Feature; Path = $path; Name = $name; Existed = $false; Kind = $null; Value = $null; CreatedKey = $null }
        if ($k) {
            if ($k.GetValueNames() -contains $name) {
                $entry.Existed = $true
                $entry.Kind = $k.GetValueKind($name).ToString()
                $v = $k.GetValue($name, $null, 'DoNotExpandEnvironmentNames')
                if ($v -is [byte[]]) { $v = [Convert]::ToBase64String($v) }
                $entry.Value = $v
            }
            $k.Close()
        } else {
            $parts = $sub.Split('\'); $acc = ''
            for ($i = 0; $i -lt $parts.Count; $i++) {
                $acc = if ($acc) { "$acc\$($parts[$i])" } else { $parts[$i] }
                $t = $hive.OpenSubKey($acc); if (-not $t) { $entry.CreatedKey = $acc; break } else { $t.Close() }
            }
        }
        $reg = @($reg) + [pscustomobject]$entry
        Write-State 'registry' $reg
    }
    $k = $hive.CreateSubKey($sub)
    $k.SetValue($name, $value, [Microsoft.Win32.RegistryValueKind]$kind)
    $k.Close()
}

# ------------------------------------------------------------ colours / transparency
function Get-AccentPalette([string]$hex) {
    $h = $hex.TrimStart('#'); $r = [Convert]::ToInt32($h.Substring(0, 2), 16); $g2 = [Convert]::ToInt32($h.Substring(2, 2), 16); $b = [Convert]::ToInt32($h.Substring(4, 2), 16)
    $shade = { param($f) if ($f -ge 0) { @([int]($r + (255 - $r) * $f), [int]($g2 + (255 - $g2) * $f), [int]($b + (255 - $b) * $f)) } else { $k = 1 + $f; @([int]($r * $k), [int]($g2 * $k), [int]($b * $k)) } }
    $bytes = New-Object System.Collections.Generic.List[byte]
    foreach ($f in 0.7, 0.45, 0.2, 0, -0.2, -0.4, -0.6) { $c = & $shade $f; $bytes.AddRange([byte[]]@($c[0], $c[1], $c[2], 0)) }
    $bytes.AddRange([byte[]]@(0x88, 0x88, 0x88, 0))
    return @{ Palette = $bytes.ToArray(); R = $r; G = $g2; B = $b; Dark = (& $shade -0.4) }
}
function Set-GlassTheme {
    $G.Feature = 'theme'
    $accentHex = if ($G.Settings -and $G.Settings.accent) { [string]$G.Settings.accent } else { '#6E73FF' }
    $p = Get-AccentPalette $accentHex
    $pers = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize'
    $dwm = 'HKCU:\Software\Microsoft\Windows\DWM'
    $acc = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Accent'
    Set-GReg $pers 'EnableTransparency' 1 DWord
    Set-GReg $pers 'ColorPrevalence' 1 DWord
    Set-GReg 'HKCU:\Control Panel\Desktop' 'AutoColorization' 0 DWord
    $abgr = ConvertTo-Dword ('FF{0:X2}{1:X2}{2:X2}' -f $p.B, $p.G, $p.R)
    $dark = ConvertTo-Dword ('FF{0:X2}{1:X2}{2:X2}' -f $p.Dark[2], $p.Dark[1], $p.Dark[0])
    $argb = ConvertTo-Dword ('C4{0:X2}{1:X2}{2:X2}' -f $p.R, $p.G, $p.B)
    Set-GReg $acc 'AccentPalette' $p.Palette Binary
    Set-GReg $acc 'AccentColorMenu' $abgr DWord
    Set-GReg $acc 'StartColorMenu' $dark DWord
    Set-GReg $dwm 'AccentColor' $abgr DWord
    Set-GReg $dwm 'ColorizationColor' $argb DWord
    Set-GReg $dwm 'ColorizationAfterglow' $argb DWord
    Set-GReg $dwm 'ColorPrevalence' 0 DWord
    if ($G.IsAdmin) { Set-GReg 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced' 'UseOLEDTaskbarTransparency' 1 DWord }
}

# ------------------------------------------------------------ glass wallpaper in the theme colours
if (-not ('GlassSpi' -as [type])) {
    Add-Type -Name GlassSpi -Namespace '' -MemberDefinition '[DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern bool SystemParametersInfo(uint a, uint b, string c, uint d);'
}
function Set-DesktopWallpaper($path) { [void][GlassSpi]::SystemParametersInfo(20, 0, $path, 3) }   # SPI_SETDESKWALLPAPER, update ini + broadcast
function Set-GlassWallpaper {
    $G.Feature = 'wallpaper'
    Add-Type -AssemblyName System.Windows.Forms
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $out = Join-Path $G.Data ("wallpaper-" + $G.Theme + ".jpg")
    Invoke-Engine wallpaper $out $G.Theme ([Math]::Max(1920, $b.Width)) ([Math]::Max(1080, $b.Height))
    if (-not (Test-Path $out)) { Write-GLog 'wallpaper render failed'; return }
    Set-GReg 'HKCU:\Control Panel\Desktop' 'WallPaper' $out String
    Set-DesktopWallpaper $out
}

# ------------------------------------------------------------ system icons (This PC, bin, drives, every folder)
function Set-SystemIcons {
    $G.Feature = 'system'
    $base = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID'
    $map = @{ '{20D04FE0-3AEA-1069-A2D8-08002B30309D}' = 'this-pc'; '{F02C1A0D-BE21-4350-88B0-7367FC96EF3C}' = 'network'; '{59031a47-3f72-44a7-89c5-5595fe6b30ee}' = 'user'; '{5399E694-6CE5-4D6C-8FCE-1D8870FDCBA0}' = 'control-panel' }
    foreach ($c in $map.Keys) { Set-GReg "$base\$c\DefaultIcon" '' ((Icon $map[$c]) + ',0') }
    $uf = @{ '{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}' = 'desktop'; '{088e3905-0323-4b02-9826-5d99428e115f}' = 'downloads'; '{d3162b92-9365-467a-956b-92703aca08af}' = 'documents'; '{3dfdf296-dbec-4fb4-81d1-6a3438bcf4de}' = 'music'; '{24ad3ad4-a569-4530-98e1-ab02f9417aa8}' = 'pictures'; '{f86fa3ab-70d2-4fc7-9c99-fcbf05467f3a}' = 'videos' }
    foreach ($c in $uf.Keys) { Set-GReg "HKCU:\Software\Classes\CLSID\$c\DefaultIcon" '' ((Icon $uf[$c]) + ',0') }
    $rb = "$base\{645FF040-5081-101B-9F08-00AA002F954E}\DefaultIcon"
    Set-GReg $rb 'empty' ((Icon 'recycle-empty') + ',0')
    Set-GReg $rb 'full' ((Icon 'recycle-full') + ',0')
    Set-GReg $rb '' ((Icon 'recycle-empty') + ',0')
    if ($G.IsAdmin) {
        $si = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Shell Icons'
        Set-GReg $si '3' ((Icon 'folder') + ',0')
        Set-GReg $si '4' ((Icon 'folder-open') + ',0')
        foreach ($n in '7', '8', '9') { Set-GReg $si $n ((Icon 'drive') + ',0') }
        Set-GReg 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\DriveIcons\C\DefaultIcon' '' ((Icon 'drive-system') + ',0')
        $fd = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\FolderDescriptions'
        $kf = @{ '{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}' = 'desktop'; '{374DE290-123F-4565-9164-39C4925E467B}' = 'downloads'; '{FDD39AD0-238F-46AF-ADB4-6C85480369C7}' = 'documents'; '{4BD8D571-6D19-48D3-BE97-422220080E43}' = 'music'; '{33E28130-4E1E-4676-835A-98395C3BC3BB}' = 'pictures'; '{18989B1D-99B5-455B-841C-AB7C74E4DDFC}' = 'videos' }
        foreach ($kg in $kf.Keys) { if (Test-Path -LiteralPath "$fd\$kg") { try { Set-GReg "$fd\$kg" 'Icon' ((Icon $kf[$kg]) + ',0') ExpandString } catch { Write-GLog "folderdesc $kg : $($_.Exception.Message)" } } }
    }
}

# ------------------------------------------------------------ file types
$G.FileTypes = [ordered]@{
    'file-audio'   = 'mp3 wav flac m4a aac ogg wma opus'
    'file-video'   = 'mp4 mkv avi mov wmv webm m4v flv ts 3gp'
    'file-image'   = 'jpg jpeg png gif webp bmp heic tif tiff'
    'file-text'    = 'txt log md ini cfg csv srt'
    'file-doc'     = 'pdf doc docx rtf xls xlsx ppt pptx odt'
    'file-archive' = 'zip rar 7z tar gz iso cab'
    'file-code'    = 'py js ts json html htm css xml ps1 bat cmd sh dart go java c cpp cs php yaml yml'
}
function Get-ProgId($ext) {
    $uc = (Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.$ext\UserChoice" -Name ProgId -ErrorAction SilentlyContinue).ProgId
    if ($uc) { return $uc }
    $k = [Microsoft.Win32.Registry]::ClassesRoot.OpenSubKey(".$ext")
    if ($k) { $v = $k.GetValue(''); $k.Close(); if ($v) { return $v } }
    return $null
}
function Set-FileTypeIcons {
    $G.Feature = 'filetypes'
    $changed = $false
    foreach ($icon in $G.FileTypes.Keys) {
        foreach ($ext in $G.FileTypes[$icon].Split(' ')) {
            $progId = Get-ProgId $ext
            if (-not $progId) { continue }
            $want = (Icon $icon) + ',0'
            $cur = (Get-ItemProperty "HKCU:\Software\Classes\$progId\DefaultIcon" -ErrorAction SilentlyContinue).'(default)'
            if ($cur -ne $want) { Set-GReg "HKCU:\Software\Classes\$progId\DefaultIcon" '' $want ExpandString; $changed = $true }
        }
    }
    return $changed
}

# ------------------------------------------------------------ folders via desktop.ini
function Get-FolderKind($dir) {
    $n = (Split-Path $dir -Leaf).ToLower()
    if ($n -match 'game|بازی') { return 'games' }
    if ($n -match '^done$|finish|انجام') { return 'done' }
    if ($n -match 'favorite|علاقه') { return 'favorites' }
    if ($n -match 'soft|app|program|نرم') { return 'apps' }
    if ($n -match 'screenshot|photo|pic|image|عکس') { return 'pictures' }
    if ($n -match 'code|project|src|dev|پروژه') { return 'code' }
    if ($n -match 'music|song|آهنگ|موزیک') { return 'music' }
    if ($n -match 'movie|film|فیلم') { return 'film' }
    if ($n -match 'download|دانلود') { return 'downloads' }
    if ($n -match 'doc|سند') { return 'documents' }
    $f = @(Get-ChildItem -LiteralPath $dir -File -Recurse -Depth 2 -Force -ErrorAction SilentlyContinue | Select-Object -First 400)
    if ($f.Count -eq 0) { return $null }
    $cat = @{ film = 'mp4 mkv avi mov wmv webm m4v flv prproj'; music = 'mp3 wav flac m4a aac ogg wma'; pictures = 'jpg jpeg png gif webp bmp heic psd'; apps = 'lnk url exe msi'; code = 'py js ts dart html css go java cs php sh ps1'; documents = 'pdf doc docx txt xlsx pptx md' }
    $score = @{}; $total = 0
    foreach ($x in $f) {
        $e = $x.Extension.TrimStart('.').ToLower()
        foreach ($c in $cat.Keys) { if ((' ' + $cat[$c] + ' ').Contains(" $e ")) { $w = $(if ($c -eq 'film') { 5 } else { 1 }); $score[$c] = $w + [int]$score[$c]; $total += $w } }
    }
    $best = $score.GetEnumerator() | Sort-Object Value -Descending | Select-Object -First 1
    if ($best -and $best.Value -ge 2 -and $best.Value -ge $total * 0.4) { return $best.Key }
    return $null
}

function Set-FolderIcon($dir, $iconName) {
    $ini = Join-Path $dir 'desktop.ini'
    if (-not (Test-SafeTarget $ini)) { Write-GLog "skip (link) $ini"; return $false }
    $want = 'IconResource=' + (Icon $iconName) + ',0'
    $state = Read-State 'folders'
    $rec = $state | Where-Object { $_.Dir -eq $dir }
    $exists = Test-Path -LiteralPath $ini -PathType Leaf
    if ($exists) {
        $text = Get-Content -LiteralPath $ini -Raw -Force -ErrorAction SilentlyContinue
        if ($text -and $text.Contains($want)) { return $false }
    }
    if (-not $rec) {
        $bk = $null
        if ($exists) { $bk = Join-Path $G.State ('ini\' + [guid]::NewGuid().ToString('N') + '.ini'); Copy-Item -LiteralPath $ini -Destination $bk -Force }
        $state = @($state) + [pscustomobject]@{ Dir = $dir; Kind = $iconName; Existed = $exists; Backup = $bk; IniAttr = $(if ($exists) { [int](Get-Item -LiteralPath $ini -Force).Attributes } else { 0 }); DirAttr = [int](Get-Item -LiteralPath $dir -Force).Attributes }
        Write-State 'folders' $state
    }
    $lines = @()
    if ($exists) { $lines = @(Get-Content -LiteralPath $ini -Force | Where-Object { $_ -notmatch '^\s*(IconResource|IconFile|IconIndex)\s*=' }) }
    $i = [Array]::FindIndex([string[]]$lines, [Predicate[string]] { param($l) $l -match '^\s*\[\.ShellClassInfo\]' })
    if ($i -lt 0) { $lines = @('[.ShellClassInfo]', $want) + $lines }
    else { $lines = @($lines[0..$i]) + $want + $(if ($i + 1 -lt $lines.Count) { $lines[($i + 1)..($lines.Count - 1)] } else { @() }) }
    if ($exists) { (Get-Item -LiteralPath $ini -Force).Attributes = 'Normal' }
    Write-FileSafe $ini ([string[]]$lines) ([Text.Encoding]::Unicode)
    (Get-Item -LiteralPath $ini -Force).Attributes = 'Hidden, System, Archive'
    $di = Get-Item -LiteralPath $dir -Force
    $di.Attributes = $di.Attributes -bor [IO.FileAttributes]::ReadOnly
    # tell Explorer and the desktop: the folder itself, its contents, and its parent view
    [GlassNative]::SHChangeNotify(0x00002000, 0x0005, $dir, [IntPtr]::Zero)
    [GlassNative]::SHChangeNotify(0x00001000, 0x0005, $dir, [IntPtr]::Zero)
    [GlassNative]::SHChangeNotify(0x00001000, 0x0005, (Split-Path -Parent $dir), [IntPtr]::Zero)
    return $true
}

function Get-KnownFolder($guid) {
    if (-not ('GlassKF' -as [type])) { Add-Type -Name GlassKF -Namespace '' -MemberDefinition '[DllImport("shell32.dll", CharSet=CharSet.Unicode)] public static extern int SHGetKnownFolderPath(ref Guid id, uint f, IntPtr t, out string p);' }
    $kfid = [Guid]$guid; $p = $null; [void][GlassKF]::SHGetKnownFolderPath([ref]$kfid, 0, [IntPtr]::Zero, [ref]$p); return $p
}
function Set-KnownFolderIcons {
    $kf = [ordered]@{ 'FDD39AD0-238F-46AF-ADB4-6C85480369C7' = 'documents'; '374DE290-123F-4565-9164-39C4925E467B' = 'downloads'; '33E28130-4E1E-4676-835A-98395C3BC3BB' = 'pictures'; '4BD8D571-6D19-48D3-BE97-422220080E43' = 'music'; '18989B1D-99B5-455B-841C-AB7C74E4DDFC' = 'videos' }   # (Desktop gets its icon from the registry: a desktop.ini there would show up on the desktop)
    foreach ($k in $kf.Keys) { $p = Get-KnownFolder $k; if ($p -and (Test-Path -LiteralPath $p)) { try { [void](Set-FolderIcon $p $kf[$k]) } catch {} } }
}
function Set-DesktopFolderIcons {
    $desk = Get-KnownFolder 'B4BFCC3A-DB2C-424C-B029-7FE99A87C641'
    $known = @{}; foreach ($r in Read-State 'folders') { $known[$r.Dir] = $r.Kind }
    $global = [bool](Read-State 'registry' | Where-Object { $_.Id -like '*Shell Icons|3' })
    $changed = 0
    foreach ($d in Get-ChildItem -LiteralPath $desk -Directory -Force -ErrorAction SilentlyContinue) {
        $kind = if ($known.ContainsKey($d.FullName) -and $known[$d.FullName]) { $known[$d.FullName] } else { Get-FolderKind $d.FullName }
        if (-not $kind) {
            $hasIcon = $false
            try { $hasIcon = [bool]((Get-Content -LiteralPath (Join-Path $d.FullName 'desktop.ini') -Force -ErrorAction Stop) -match '^\s*(IconResource|IconFile)\s*=') } catch {}
            if ($hasIcon -or -not $global) { $kind = 'folder' } else { continue }
        }
        try { if (Set-FolderIcon $d.FullName $kind) { $changed++; Write-GLog "folder $($d.FullName) -> $kind" } } catch { Write-GLog "folder error $($d.FullName): $($_.Exception.Message)" }
    }
    # the desktop keeps its own icon cache; a global refresh makes new folder icons show right away
    if ($changed) { [GlassNative]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero) }
}
function Set-CustomFolderIcons {
    $roots = @($env:USERPROFILE) + (Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | Where-Object { $_.DeviceID -ne $env:SystemDrive } | ForEach-Object { $_.DeviceID + '\' })
    $skip = '\\(AppData|Windows|Program Files|Program Files \(x86\)|ProgramData|\$Recycle\.Bin|System Volume Information|node_modules|\.git)(\\|$)'
    $known = @{}; foreach ($r in Read-State 'folders') { $known[$r.Dir] = $r.Kind }
    $n = 0
    foreach ($r in $roots) {
        foreach ($ini in Get-ChildItem -LiteralPath $r -Recurse -Depth 6 -Force -Filter 'desktop.ini' -File -ErrorAction SilentlyContinue) {
            if ($ini.FullName -match $skip) { continue }
            $dir = $ini.DirectoryName
            if ($dir.Length -le 3) { continue }
            $text = $null
            try { $text = Get-Content -LiteralPath $ini.FullName -Force -Raw -ErrorAction Stop } catch { continue }
            $m = [regex]::Match($text, '(?im)^\s*(IconResource|IconFile)\s*=\s*(.+)$')
            if (-not $m.Success) { continue }
            $kind = if ($known.ContainsKey($dir) -and $known[$dir]) { $known[$dir] } elseif (Test-OurIcon $m.Groups[2].Value) { continue } else { Get-FolderKind $dir }
            if (-not $kind) { $kind = 'folder' }
            try { if (Set-FolderIcon $dir $kind) { $n++ } } catch { Write-GLog "custom folder error $dir : $($_.Exception.Message)" }
        }
    }
    return $n
}

# ------------------------------------------------------------ app shortcuts
$G.ShortcutRoots = @(
    (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu'),
    (Join-Path $env:ProgramData 'Microsoft\Windows\Start Menu'),
    (Join-Path $env:APPDATA 'Microsoft\Internet Explorer\Quick Launch'),
    [Environment]::GetFolderPath('Desktop'),
    (Join-Path $env:PUBLIC 'Desktop')
)
function Get-Hash($s) { $md5 = [Security.Cryptography.MD5]::Create(); -join ($md5.ComputeHash([Text.Encoding]::UTF8.GetBytes($s)) | Select-Object -First 8 | ForEach-Object { $_.ToString('x2') }) }

function Read-UrlIcon($path) {
    $t = Get-Content -LiteralPath $path -ErrorAction SilentlyContinue
    $f = ($t | Where-Object { $_ -match '^IconFile=' } | Select-Object -First 1) -replace '^IconFile=', ''
    $i = ($t | Where-Object { $_ -match '^IconIndex=' } | Select-Object -First 1) -replace '^IconIndex=', ''
    return @($f, $i, (($t | Where-Object { $_ -match '^URL=' } | Select-Object -First 1) -replace '^URL=', ''))
}

# per-app style: settings.appStyle (default) and settings.appOverrides { "<shortcut path>": "crystal|tile|bubble|frost|off" }
$G.AppStyle = if ($G.Settings -and $G.Settings.appStyle) { [string]$G.Settings.appStyle } else { 'bubble' }
$G.IconOpacity = if ($G.Settings -and $null -ne $G.Settings.iconOpacity) { [int]$G.Settings.iconOpacity } else { 100 }
$G.GlyphColor = if ($G.Settings -and $G.Settings.glyphColor) { ([string]$G.Settings.glyphColor).TrimStart('#').ToUpper() } else { 'FFFFFF' }
$G.Overrides = @{}
if ($G.Settings -and $G.Settings.appOverrides) { foreach ($p in $G.Settings.appOverrides.PSObject.Properties) { $G.Overrides[$p.Name] = [string]$p.Value } }
$G.Styles = 'fade', 'bubble', 'liquid', 'crystal', 'neon', 'lens'

function Get-Journal($path) { return (Read-State 'shortcuts' | Where-Object { $_.Path -eq $path } | Select-Object -First 1) }

# render the shortcut's ORIGINAL icon to PNG through a fresh temp shortcut (the shell would hand back our cached glass icon otherwise)
function Save-OriginalIcon($path, $kind, $orig, $png) {
    $tmp = Join-Path $G.Tmp ('o' + [guid]::NewGuid().ToString('N') + $kind)
    try {
        if ($kind -eq '.lnk') {
            $ws = New-Object -ComObject WScript.Shell
            $s = $ws.CreateShortcut($path)
            if (-not $s.TargetPath -and -not ($orig -and $orig -ne ',0')) { return (Save-IconPng $path $png 256) }
            $l = $ws.CreateShortcut($tmp)
            $l.TargetPath = $(if ($s.TargetPath) { $s.TargetPath } else { ($orig -split ',')[0] })
            if ($orig -and $orig -ne ',0') { $l.IconLocation = $orig }
            $l.Save()
        } else {
            $f, $i = ([string]$orig).Split(',', 2)
            $url = (Get-Content -LiteralPath $path | Where-Object { $_ -match '^URL=' } | Select-Object -First 1)
            $t = @('[InternetShortcut]', $url); if ($f) { $t += "IconFile=$f"; $t += "IconIndex=$i" }
            [IO.File]::WriteAllLines($tmp, [string[]]$t, [Text.Encoding]::Default)
        }
        return (Save-IconPng $tmp $png 256)
    } finally { Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue }
}

# What should this shortcut look like? Returns $null when nothing has to change.
function Get-ShortcutJob($path) {
    $ext = [IO.Path]::GetExtension($path).ToLower()
    if ($ext -eq '.lnk') {
        $s = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
        $cur = $s.IconLocation; $target = $s.TargetPath
    } elseif ($ext -eq '.url') {
        $f, $i, $u = Read-UrlIcon $path
        $cur = "$f,$i"; $target = $u
    } else { return $null }
    $ours = Test-OurIcon $cur
    $orig = $cur
    if ($ours) { $j = Get-Journal $path; if (-not $j) { return $null }; $orig = [string]$j.Icon }
    $style = if ($G.Overrides.ContainsKey($path)) { $G.Overrides[$path] } else { $G.AppStyle }
    if ($style -eq 'off') {
        if ($ours) { return [pscustomobject]@{ Path = $path; Kind = $ext; Orig = $orig; Revert = $true } }
        return $null
    }
    if ($G.Styles -notcontains $style) { $style = 'bubble' }
    $hash = Get-Hash "$target|$orig|$(if (-not $target) { $path })"
    # the file name carries every setting that changes the picture, so a change makes a new icon
    $name = $hash + '-' + $style + '-' + $G.IconOpacity + $(if ($style -eq 'bubble') { '-' + $G.GlyphColor })
    $ico = Join-Path $G.AppIcons ($name + '.ico')
    if ($ours -and (($cur -split ',')[0] -eq $ico)) { return $null }
    $png = Join-Path $G.AppIcons ('src\' + $hash + '.png')
    if (-not (Test-Path -LiteralPath $ico) -and -not (Test-Path -LiteralPath $png)) {
        $okGrab = if ($ours) { Save-OriginalIcon $path $ext $orig $png } else { Save-IconPng $path $png 256 }
        if (-not $okGrab) { Write-GLog "noicon $path"; return $null }
    }
    return [pscustomobject]@{ Path = $path; Kind = $ext; Orig = $orig; Ico = $ico; Png = $png; Style = $style; Revert = $false
        Name = [IO.Path]::GetFileNameWithoutExtension($path); Exe = $target }
}

function Set-UrlIcon($path, $file, $index) {
    $attr = (Get-Item -LiteralPath $path -Force).Attributes
    $t = @(Get-Content -LiteralPath $path | Where-Object { $_ -notmatch '^(IconFile|IconIndex)=' })
    if ($file) {
        $j = [Array]::FindIndex([string[]]$t, [Predicate[string]] { param($l) $l -match '^\[InternetShortcut\]' })
        $t = @($t[0..$j]) + "IconFile=$file" + "IconIndex=$index" + $(if ($j + 1 -lt $t.Count) { $t[($j + 1)..($t.Count - 1)] } else { @() })
    }
    (Get-Item -LiteralPath $path -Force).Attributes = 'Normal'
    Write-FileSafe $path ([string[]]$t) ([Text.Encoding]::Default)
    (Get-Item -LiteralPath $path -Force).Attributes = $attr
}

# change a .lnk icon on a copy, then rename the copy over the original (link-safe, atomic)
function Set-LnkIcon($path, $iconLocation) {
    # plain ASCII temp name in the same folder (WScript can choke on some non-Latin names), always cleaned up
    $tmp = Join-Path (Split-Path -Parent $path) ('~glassify-' + [guid]::NewGuid().ToString('N') + '.lnk')
    try {
        Copy-Item -LiteralPath $path -Destination $tmp -Force
        (Get-Item -LiteralPath $tmp -Force).Attributes = 'Normal'
        $s = (New-Object -ComObject WScript.Shell).CreateShortcut($tmp); $s.IconLocation = $iconLocation; $s.Save()
        $attr = (Get-Item -LiteralPath $path -Force).Attributes
        Move-Item -LiteralPath $tmp -Destination $path -Force
        try { (Get-Item -LiteralPath $path -Force).Attributes = $attr } catch {}
    } finally {
        if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue }
    }
}

function Set-ShortcutIcon($job) {
    if (-not (Test-SafeTarget $job.Path)) { Write-GLog "skip (link) $($job.Path)"; return $false }
    try {
        $st = @(Read-State 'shortcuts')
        if ($job.Revert) {
            if ($job.Kind -eq '.lnk') { Set-LnkIcon $job.Path $(if ($job.Orig) { $job.Orig } else { ',0' }) }
            else { $f, $i = ([string]$job.Orig).Split(',', 2); Set-UrlIcon $job.Path $f $i }
            Write-State 'shortcuts' @($st | Where-Object { $_.Path -ne $job.Path })
        } else {
            if (-not ($st | Where-Object { $_.Path -eq $job.Path })) { Write-State 'shortcuts' (@($st) + [pscustomobject]@{ Path = $job.Path; Kind = $job.Kind; Icon = $job.Orig }) }
            if ($job.Kind -eq '.lnk') { Set-LnkIcon $job.Path "$($job.Ico),0" }
            else { Set-UrlIcon $job.Path $job.Ico 0 }
        }
        [GlassNative]::SHChangeNotify(0x00002000, 0x0005, $job.Path, [IntPtr]::Zero)
        return $true
    } catch { Write-GLog "error $($job.Path) : $($_.Exception.Message)"; return $false }
}

# glassify a list of shortcut paths: grab originals, render missing icons in one parallel engine run, then apply
function Set-ShortcutsGlass([string[]]$paths) {
    $jobs = @()
    foreach ($p in $paths) { try { $j = Get-ShortcutJob $p; if ($j) { $jobs += $j } } catch { Write-GLog "inspect error $p : $($_.Exception.Message)" } }
    $todo = @($jobs | Where-Object { -not $_.Revert -and -not (Test-Path -LiteralPath $_.Ico) } | Sort-Object Ico -Unique)
    if ($todo.Count) {
        $list = New-TempPath '.txt'
        [IO.File]::WriteAllLines($list, [string[]]($todo | ForEach-Object { "$($_.Png)|$($_.Ico)|$($_.Style)|$($G.Theme)|$($G.Material)|$($G.IconOpacity)|$($G.GlyphColor)|$($_.Name -replace '\|',' ')|$($_.Exe -replace '\|',' ')" }), (New-Object Text.UTF8Encoding $false))
        Invoke-Engine apps $list
    }
    $n = 0
    foreach ($j in $jobs) { if (($j.Revert -or (Test-Path -LiteralPath $j.Ico)) -and (Set-ShortcutIcon $j)) { $n++ } }
    return $n
}
function Set-ShortcutGlass($path) { return ((Set-ShortcutsGlass @($path)) -gt 0) }

function Get-AllShortcuts {
    foreach ($r in $G.ShortcutRoots) {
        if (-not (Test-Path -LiteralPath $r)) { continue }
        $depth = if ($r -like '*Desktop') { 2 } else { 6 }
        # (-Include is ignored together with -LiteralPath, so filter by extension here)
        Get-ChildItem -LiteralPath $r -Recurse -Depth $depth -File -Force -ErrorAction SilentlyContinue |
            Where-Object { ($_.Extension -eq '.lnk' -or $_.Extension -eq '.url') -and $_.FullName -notlike '*\Quick Launch\User Pinned\ImplicitAppShortcuts\*' } | ForEach-Object { $_.FullName }
    }
}
function Set-AllShortcuts { return (Set-ShortcutsGlass @(Get-AllShortcuts)) }

# ------------------------------------------------------------ refresh
function Update-Shell([switch]$RestartExplorer, [switch]$Icons) {
    $r = [UIntPtr]::Zero
    if ($Icons -and -not $RestartExplorer) {
        # Explorer keeps drawn icons in memory: without a restart, empty its icon cache and make it build the icons
        # again (a one-step change of the icon size forces that), so restored icons really show their own picture
        Start-Process -FilePath "$env:WINDIR\System32\ie4uinit.exe" -ArgumentList '-ClearIconCache' -WindowStyle Hidden -Wait -ErrorAction SilentlyContinue
        $wm = 'HKCU:\Control Panel\Desktop\WindowMetrics'
        $size = (Get-ItemProperty $wm -Name 'Shell Icon Size' -ErrorAction SilentlyContinue).'Shell Icon Size'
        try {
            Set-ItemProperty $wm 'Shell Icon Size' ([string]$(if ($size) { [int]$size + 1 } else { 33 }))
            [void][GlassNative]::SendMessageTimeout([IntPtr]0xffff, 0x1A, [UIntPtr]0x2A, 'WindowMetrics', 2, 3000, [ref]$r)
        } finally {
            if ($size) { Set-ItemProperty $wm 'Shell Icon Size' $size } else { Remove-ItemProperty $wm 'Shell Icon Size' -ErrorAction SilentlyContinue }
            [void][GlassNative]::SendMessageTimeout([IntPtr]0xffff, 0x1A, [UIntPtr]0x2A, 'WindowMetrics', 2, 3000, [ref]$r)
        }
    }
    foreach ($m in 'ImmersiveColorSet', 'WindowsThemeElement', 'Environment') { [void][GlassNative]::SendMessageTimeout([IntPtr]0xffff, 0x1A, [UIntPtr]::Zero, $m, 2, 3000, [ref]$r) }
    [GlassNative]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero)
    Start-Process -FilePath "$env:WINDIR\System32\ie4uinit.exe" -ArgumentList '-show' -WindowStyle Hidden -Wait -ErrorAction SilentlyContinue
    if ($RestartExplorer) {
        Get-Process explorer -ErrorAction SilentlyContinue | Stop-Process -Force
        Start-Sleep -Seconds 2
        Get-ChildItem "$env:LOCALAPPDATA\Microsoft\Windows\Explorer" -Filter 'iconcache_*.db' -Force -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
        if (-not (Get-Process explorer -ErrorAction SilentlyContinue)) { Start-Process explorer.exe }
    }
}

# Photos, music and videos: show the glass file-type icons instead of raw thumbnails / album covers (journaled, restorable)
function Set-GlassThumbs {
    $G.Feature = 'thumbs'
    Set-GReg 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced' 'IconsOnly' 1 DWord
}
