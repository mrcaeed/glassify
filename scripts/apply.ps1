# Apply the features chosen in settings.json (or -Features a,b,c). Prints "@@progress <pct> <text>" lines for the UI.
param([string]$Features, [switch]$NoRestart, [string]$ProgressFile)
. "$PSScriptRoot\core.ps1"
$all = 'theme', 'wallpaper', 'system', 'folders', 'filetypes', 'thumbs', 'shortcuts', 'auto', 'windows', 'taskbar'
$want = @{}
if ($Features) { foreach ($f in $Features.Split(',')) { $want[$f.Trim()] = $true } }
elseif ($G.Settings -and $G.Settings.features) { foreach ($f in $all) { if ($G.Settings.features.$f) { $want[$f] = $true } } }
else { foreach ($f in 'theme', 'system', 'folders', 'filetypes', 'shortcuts', 'auto') { $want[$f] = $true } }
Write-GLog "apply start (admin=$($G.IsAdmin)) theme=$($G.Theme) features=$($want.Keys -join ',')"

# one-time raw backup of the keys we touch, besides the per-value journal
$bk = Join-Path $G.State 'backup'
if (-not (Test-Path $bk)) {
    New-Item -ItemType Directory -Force $bk | Out-Null
    $keys = @{ themes = 'HKCU\Software\Microsoft\Windows\CurrentVersion\Themes'; dwm = 'HKCU\Software\Microsoft\Windows\DWM'; accent = 'HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Accent'; 'explorer-clsid' = 'HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID'; 'cp-desktop' = 'HKCU\Control Panel\Desktop' }
    foreach ($k in $keys.Keys) { & reg.exe export $keys[$k] (Join-Path $bk "$k.reg") /y 2>&1 | Out-Null }
}

Write-Progress2 5 'Building glass icons'
Initialize-ThemeIcons

if ($want.theme)     { Write-Progress2 15 'Colours and transparency'; Set-GlassTheme }
if ($want.wallpaper) { Write-Progress2 18 'Glass wallpaper'; Set-GlassWallpaper }
if ($want.system)    { Write-Progress2 22 'System icons, drives and every folder'; Set-SystemIcons }
if ($want.filetypes) { Write-Progress2 30 'File type icons'; [void](Set-FileTypeIcons) }
if ($want.thumbs)    { Write-Progress2 33 'Glass icons for photos, music and videos'; Set-GlassThumbs }
if ($want.folders) {
    Write-Progress2 38 'Your folders'
    $G.Feature = 'folders'
    Set-KnownFolderIcons
    Set-DesktopFolderIcons
    $cf = Set-CustomFolderIcons
    Write-GLog "custom-icon folders: $cf"
}
if ($want.shortcuts) {
    Write-Progress2 50 'App icons (this takes a minute the first time)'
    $n = Set-AllShortcuts
    Write-GLog "shortcuts glassed: $n"
}
# watcher: new folders, new apps, new file associations
$task = 'Glassify Watcher'
if ($want.auto) {
    Write-Progress2 90 'Automatic mode for new apps and folders'
    $act = New-ScheduledTaskAction -Execute "$env:WINDIR\System32\wscript.exe" -Argument ('"' + (Join-Path $G.Root 'run-hidden.vbs') + '"')
    $trg = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
    $pri = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel $(if ($G.IsAdmin) { 'Highest' } else { 'Limited' })
    $set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew
    Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like '*Glassify*watcher.ps1*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Register-ScheduledTask -TaskName $task -Action $act -Trigger $trg -Principal $pri -Settings $set -Force | Out-Null
    Start-ScheduledTask -TaskName $task
} elseif (-not $Features -and (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue)) {
    Unregister-ScheduledTask -TaskName $task -Confirm:$false
}

Write-Progress2 96 'Refreshing Windows'
Update-Shell -RestartExplorer:(-not $NoRestart) -Icons
Write-Progress2 100 'Done'
Write-GLog 'apply done'
