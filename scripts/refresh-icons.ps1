# Rebuild Windows' icon cache so changed icons show everywhere (Explorer restarts for a few seconds).
Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-ChildItem "$env:LOCALAPPDATA\Microsoft\Windows\Explorer" -Filter 'iconcache_*.db' -Force -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
Remove-Item "$env:LOCALAPPDATA\IconCache.db" -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1
if (-not (Get-Process explorer -ErrorAction SilentlyContinue)) { Start-Process explorer.exe }
Get-Process StartMenuExperienceHost -ErrorAction SilentlyContinue | Stop-Process -Force
& "$env:WINDIR\System32\ie4uinit.exe" -show
