# Background watcher: glassifies new app shortcuts, new Desktop folders and new file-type associations.
. "$PSScriptRoot\core.ps1"
$mutex = New-Object Threading.Mutex($false, 'Local\GlassifyWatcher')
if (-not $mutex.WaitOne(0)) { exit }
Write-GLog "watcher start (admin=$($G.IsAdmin))"
$f = if ($G.Settings) { $G.Settings.features } else { $null }
$doApps = (-not $f) -or $f.shortcuts
$doFolders = (-not $f) -or $f.folders
$doTypes = (-not $f) -or $f.filetypes

$i = 0
if ($doApps) {
    foreach ($r in $G.ShortcutRoots) {
        if (-not (Test-Path -LiteralPath $r)) { continue }
        $w = New-Object IO.FileSystemWatcher $r
        $w.IncludeSubdirectories = $true
        $w.NotifyFilter = [IO.NotifyFilters]'FileName, LastWrite'
        foreach ($ev in 'Created', 'Renamed', 'Changed') { Register-ObjectEvent -InputObject $w -EventName $ev -SourceIdentifier "glass$i$ev" | Out-Null }
        $w.EnableRaisingEvents = $true
        $i++
    }
}
if ($doFolders) {
    $desk = New-Object IO.FileSystemWatcher ([Environment]::GetFolderPath('Desktop'))
    $desk.NotifyFilter = [IO.NotifyFilters]'DirectoryName'
    foreach ($ev in 'Created', 'Renamed') { Register-ObjectEvent -InputObject $desk -EventName $ev -SourceIdentifier "glassdesk$ev" | Out-Null }
    $desk.EnableRaisingEvents = $true
}

# Glassy was closed from the tray: the taskbar's pinned apps keep their own Windows icons until it starts again
$tbPinned = Join-Path $env:APPDATA 'Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar'
function SkipPinned($p) { (Test-Path (Join-Path $G.Data 'taskbar-glass.off')) -and $p.StartsWith($tbPinned, [StringComparison]::OrdinalIgnoreCase) }
$pending = @{}
$folderDue = $null
$nextScan = (Get-Date).AddMinutes(15)
while ($true) {
    $e = Wait-Event -Timeout 5
    while ($e) {
        $p = $e.SourceEventArgs.FullPath
        if ($e.SourceIdentifier -like 'glassdesk*') { $folderDue = (Get-Date).AddSeconds(20) }
        elseif ($p -match '\.(lnk|url)$') { $pending[$p] = (Get-Date).AddSeconds(4) }
        Remove-Event -EventIdentifier $e.EventIdentifier
        $e = Get-Event | Select-Object -First 1
    }
    # paused from the tray menu: keep listening, change nothing
    if (Test-Path (Join-Path $G.Data 'paused.flag')) { $pending.Clear(); $folderDue = $null; continue }
    $now = Get-Date
    $ready = @($pending.Keys | Where-Object { $pending[$_] -le $now })
    if ($ready.Count) {
        foreach ($p in $ready) { $pending.Remove($p) }
        [void](Set-ShortcutsGlass @($ready | Where-Object { (Test-Path -LiteralPath $_) -and -not (SkipPinned $_) }))
    }
    if ($folderDue -and $folderDue -le $now) { $folderDue = $null; $G.Feature = 'folders'; Set-DesktopFolderIcons }
    if ($nextScan -le $now) {
        $nextScan = $now.AddMinutes(15)
        try {
            if ($doApps) { [void](Set-ShortcutsGlass @(Get-AllShortcuts | Where-Object { -not (SkipPinned $_) })) }
            if ($doFolders) { $G.Feature = 'folders'; Set-DesktopFolderIcons }
            if ($doTypes -and (Set-FileTypeIcons)) { [GlassNative]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero) }
        } catch { Write-GLog "scan error: $($_.Exception.Message)" }
    }
}
