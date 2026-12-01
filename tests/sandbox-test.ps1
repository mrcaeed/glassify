# Runs INSIDE Windows Sandbox: install -> apply -> checks -> restore -> checks -> uninstall. Writes results to C:\results.
$ErrorActionPreference = 'Continue'
$R = 'C:\results'
New-Item -ItemType Directory -Force $R | Out-Null
Start-Transcript "$R\transcript.txt" -Force | Out-Null
$report = [ordered]@{}
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
function Snap($n) { Start-Sleep 2; $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $bmp = New-Object Drawing.Bitmap $b.Width, $b.Height; $g = [Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.Location, [Drawing.Point]::Empty, $b.Size); $bmp.Save("$R\$n.png") }

# what we compare before/after
function Get-Fingerprint {
    $o = [ordered]@{}
    $keys = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize', 'HKCU:\Software\Microsoft\Windows\DWM', 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Accent',
        'HKCU:\Control Panel\Desktop', 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Shell Icons', 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\DriveIcons\C\DefaultIcon',
        'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID\{20D04FE0-3AEA-1069-A2D8-08002B30309D}\DefaultIcon',
        'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID\{645FF040-5081-101B-9F08-00AA002F954E}\DefaultIcon',
        'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\FolderDescriptions\{374DE290-123F-4565-9164-39C4925E467B}',
        'HKCU:\Software\Classes\CLSID\{088e3905-0323-4b02-9826-5d99428e115f}'
    foreach ($k in $keys) {
        if (Test-Path -LiteralPath $k) { $i = Get-Item -LiteralPath $k; foreach ($v in $i.GetValueNames()) { $x = $i.GetValue($v, $null, 'DoNotExpandEnvironmentNames'); if ($x -is [byte[]]) { $x = [Convert]::ToBase64String($x) }; $o["$k|$v"] = "$x" } }
        else { $o["$k"] = '<absent>' }
    }
    $ws = New-Object -ComObject WScript.Shell
    foreach ($r in "$env:APPDATA\Microsoft\Windows\Start Menu", "$env:ProgramData\Microsoft\Windows\Start Menu") {
        Get-ChildItem -LiteralPath $r -Recurse -File -Force | Where-Object Extension -eq '.lnk' | ForEach-Object { $o["lnk|$($_.FullName)"] = $ws.CreateShortcut($_.FullName).IconLocation }
    }
    foreach ($d in (Get-ChildItem "$env:USERPROFILE\Desktop" -Directory -Force) + (Get-Item "$env:USERPROFILE\Documents", "$env:USERPROFILE\Downloads", "$env:USERPROFILE\Music")) {
        $ini = Join-Path $d.FullName 'desktop.ini'
        $o["ini|$ini"] = if (Test-Path -LiteralPath $ini) { (Get-Content -LiteralPath $ini -Raw -Force) } else { '<none>' }
        $o["attr|$($d.FullName)"] = [string]$d.Attributes
    }
    return $o
}

# fixtures: themed folders, a folder with an old custom icon, and a planted hard-link attack
$desk = "$env:USERPROFILE\Desktop"
New-Item -ItemType Directory -Force "$desk\My Music", "$desk\Movies 2026", "$desk\Custom Old", "$desk\Evil" | Out-Null
1..3 | ForEach-Object { Set-Content "$desk\My Music\song$_.mp3" 'x' }
1..3 | ForEach-Object { Set-Content "$desk\Movies 2026\clip$_.mp4" 'x' }
Set-Content "$desk\Custom Old\desktop.ini" "[.ShellClassInfo]`r`nIconResource=C:\Windows\System32\shell32.dll,128" -Encoding Unicode
(Get-Item "$desk\Custom Old\desktop.ini" -Force).Attributes = 'Hidden, System'; (Get-Item "$desk\Custom Old").Attributes = 'ReadOnly, Directory'
Set-Content 'C:\protected.txt' 'PROTECTED ORIGINAL'
cmd /c mklink /H "$desk\Evil\desktop.ini" "C:\protected.txt" | Out-Null
(Get-Item "$desk\Evil\desktop.ini" -Force).Attributes = 'Hidden, System'
$ws = New-Object -ComObject WScript.Shell
$l = $ws.CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Test Notepad.lnk"); $l.TargetPath = "$env:WINDIR\System32\notepad.exe"; $l.Save()

$before = Get-Fingerprint
$before | ConvertTo-Json | Set-Content "$R\fp-before.json" -Encoding UTF8
Snap '0-before'

# install
$setup = Get-ChildItem C:\dist -Filter 'Glassify-Setup-*.exe' | Select-Object -First 1
$p = Start-Process $setup.FullName -ArgumentList '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/TASKS=desktopicon' -PassThru; $p.WaitForExit(); Start-Sleep 5
$report.install = $p.ExitCode
$app = "${env:ProgramFiles}\Glassify"
$report.installedFiles = Test-Path "$app\Glassify.exe"
Get-Process Glassify -ErrorAction SilentlyContinue | Stop-Process -Force

# apply everything that works offline (no Windhawk)
$t0 = Get-Date
$out = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$app\scripts\apply.ps1" -Features 'theme,wallpaper,system,folders,filetypes,shortcuts,auto' 2>&1
$report.applySeconds = [int]((Get-Date) - $t0).TotalSeconds
$out | Set-Content "$R\apply-out.txt"
Start-Sleep 8
$after = Get-Fingerprint
$after | ConvertTo-Json | Set-Content "$R\fp-after.json" -Encoding UTF8
$report.changedAfterApply = @($before.Keys | Where-Object { $before[$_] -ne $after[$_] }).Count
$report.shortcutGlassed = $after["lnk|$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Test Notepad.lnk"] -like '*Glassify*'
$report.musicFolder = $after["ini|$desk\My Music\desktop.ini"]
$report.movieFolder = $after["ini|$desk\Movies 2026\desktop.ini"]
$report.customOldFolder = $after["ini|$desk\Custom Old\desktop.ini"]
$report.protectedUntouched = ((Get-Content C:\protected.txt -Raw).Trim() -eq 'PROTECTED ORIGINAL')
$report.wallpaperSet = $after['HKCU:\Control Panel\Desktop|WallPaper']
$report.watcherTask = [bool](Get-ScheduledTask -TaskName 'Glassify Watcher' -ErrorAction SilentlyContinue)

# automatic mode: new app shortcut + new desktop folder
$l = $ws.CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\New App.lnk"); $l.TargetPath = "$env:WINDIR\System32\mspaint.exe"; $l.Save()
New-Item -ItemType Directory -Force "$desk\New Songs" | Out-Null; 1..3 | ForEach-Object { Set-Content "$desk\New Songs\s$_.mp3" 'x' }
Start-Sleep 45
$report.autoNewApp = $ws.CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\New App.lnk").IconLocation
$report.autoNewFolder = if (Test-Path "$desk\New Songs\desktop.ini") { Get-Content "$desk\New Songs\desktop.ini" -Raw -Force } else { '<none>' }
Start-Process explorer.exe $desk; Start-Sleep 5; Snap '1-applied-desktop-folder'
Start-Process explorer.exe 'shell:::{20D04FE0-3AEA-1069-A2D8-08002B30309D}'; Start-Sleep 5; Snap '2-applied-thispc'

# GUI opens?
$g = Start-Process "$app\Glassify.exe" -PassThru; Start-Sleep 12; Snap '3-gui'; $report.guiRunning = -not $g.HasExited; Stop-Process -Id $g.Id -Force -ErrorAction SilentlyContinue

# restore everything
$out = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$app\scripts\restore.ps1" 2>&1
$out | Set-Content "$R\restore-out.txt"
Start-Sleep 8
$restored = Get-Fingerprint
$restored | ConvertTo-Json | Set-Content "$R\fp-restored.json" -Encoding UTF8
# new items created during the test are expected to differ (they did not exist before)
$diff = @($before.Keys | Where-Object { $before[$_] -ne $restored[$_] })
$report.diffAfterRestore = $diff
$report.watcherRemoved = -not (Get-ScheduledTask -TaskName 'Glassify Watcher' -ErrorAction SilentlyContinue)
$report.newAppRestored = $ws.CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\New App.lnk").IconLocation
Snap '4-restored'

# uninstall
$un = Get-ChildItem $app -Filter 'unins*.exe' | Select-Object -First 1
$p = Start-Process $un.FullName -ArgumentList '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART' -Wait -PassThru
$report.uninstall = $p.ExitCode
Start-Sleep 3
$report.appFolderGone = -not (Test-Path "$app\Glassify.exe")

$report | ConvertTo-Json -Depth 4 | Set-Content "$R\report.json" -Encoding UTF8
Stop-Transcript | Out-Null
Set-Content "$R\DONE" (Get-Date -Format o)
