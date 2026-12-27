# Glassy closed from the tray: the apps pinned to the Windows taskbar get their own icons back (-Mode off), and their
# glass icons return the next time Glassy starts (-Mode on). The journal is not touched, so Restore still works.
param([ValidateSet('on', 'off')][string]$Mode = 'off')
. "$PSScriptRoot\core.ps1"
$pinned = Join-Path $env:APPDATA 'Microsoft\Internet Explorer\Quick Launch\User Pinned\TaskBar'
$flag = Join-Path $G.Data 'taskbar-glass.off'
$ws = New-Object -ComObject WScript.Shell
if ($Mode -eq 'off') {
    $keep = @()
    foreach ($s in Read-State 'shortcuts') {
        if ($s.Kind -ne '.lnk' -or -not $s.Path -or -not $s.Path.StartsWith($pinned, [StringComparison]::OrdinalIgnoreCase)) { continue }
        if (-not (Test-Path -LiteralPath $s.Path)) { continue }
        try {
            $glass = $ws.CreateShortcut($s.Path).IconLocation
            Set-LnkIcon $s.Path $(if ($s.Icon) { $s.Icon } else { ',0' })
            $keep += [pscustomobject]@{ Path = $s.Path; Glass = $glass }
        } catch { Write-GLog "taskbar icon off $($s.Path): $($_.Exception.Message)" }
    }
    Write-State 'taskbar-glass' $keep
    New-Item -ItemType File -Force $flag | Out-Null
    # a watcher started by an older Glassy does not know the flag: start it again with the new script
    if (Get-ScheduledTask -TaskName 'Glassify Watcher' -ErrorAction SilentlyContinue) {
        Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like '*Glassify*watcher.ps1*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
        Start-ScheduledTask -TaskName 'Glassify Watcher' -ErrorAction SilentlyContinue
    }
    Write-GLog "taskbar icons back to Windows: $($keep.Count)"
} else {
    Remove-Item -LiteralPath $flag -Force -ErrorAction SilentlyContinue
    $n = 0
    foreach ($s in Read-State 'taskbar-glass') {
        if ($s.Glass -and (Test-Path -LiteralPath $s.Path)) { try { Set-LnkIcon $s.Path $s.Glass; $n++ } catch { } }
    }
    Write-State 'taskbar-glass' @()
    Write-GLog "taskbar icons glass again: $n"
}
Update-Shell
