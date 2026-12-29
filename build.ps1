# Build Glassify: dist\Glassify\ (Glassify.exe + scripts + engine\glassify-engine.exe), then the installer.
param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
Remove-Item dist, build\pyi -Recurse -Force -ErrorAction SilentlyContinue

# engine (console exe, used by the scripts, runs icon rendering in parallel)
& $Python -m PyInstaller --noconfirm --onedir --console --name glassify-engine --paths engine `
    --hidden-import glass_icons --hidden-import glass_styles --hidden-import svgicon `
    --add-data "$PSScriptRoot\vendor\simple-icons;simple-icons" --add-data "$PSScriptRoot\vendor\glyphs;glyphs" `
    --workpath build\pyi --distpath build\pyi\dist --specpath build\pyi engine\glassify_engine.py
if ($LASTEXITCODE) { throw 'engine build failed' }

# window app (asks for admin: it changes system settings)
& $Python -m PyInstaller --noconfirm --onedir --windowed --name Glassify --icon "$PSScriptRoot\build\glassify.ico" `
    --paths engine --hidden-import glass_icons --hidden-import glass_styles --hidden-import svgicon --hidden-import dock --hidden-import widgets --hidden-import glasswin --hidden-import wall --hidden-import catalog --hidden-import renderguard --hidden-import pystray._win32 --hidden-import media `
    --collect-all winrt --collect-submodules pycaw --collect-submodules comtypes --hidden-import winrt.windows.media.control --hidden-import winrt.windows.storage.streams --hidden-import winrt.windows.foundation --hidden-import winrt.windows.foundation.collections --hidden-import winrt.windows.devices.radios --hidden-import winrt.windows.devices.enumeration `
    --add-data "$PSScriptRoot\vendor\simple-icons;simple-icons" --add-data "$PSScriptRoot\vendor\glyphs;glyphs" `
    --add-data "$PSScriptRoot\ui;ui" --add-data "$PSScriptRoot\engine\glass_icons.py;engine" `
    --workpath build\pyi --distpath dist --specpath build\pyi app.py
if ($LASTEXITCODE) { throw 'app build failed' }

Copy-Item scripts dist\Glassify\scripts -Recurse
New-Item -ItemType Directory -Force dist\Glassify\engine | Out-Null
Copy-Item build\pyi\dist\glassify-engine\* dist\Glassify\engine -Recurse
Copy-Item LICENSE, README.md dist\Glassify -ErrorAction SilentlyContinue
Get-ChildItem dist\Glassify\scripts\*.ps1 | ForEach-Object { $t = [IO.File]::ReadAllText($_.FullName); [IO.File]::WriteAllText($_.FullName, $t, (New-Object Text.UTF8Encoding $true)) }
"built: $((Get-ChildItem dist\Glassify -Recurse | Measure-Object Length -Sum).Sum / 1MB) MB"

$iscc = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($iscc) { New-Item -ItemType Directory -Force build\out | Out-Null; & $iscc /O"build\out" installer.iss; if ($LASTEXITCODE) { throw 'installer failed' } } else { 'Inno Setup not found: skipped installer' }
