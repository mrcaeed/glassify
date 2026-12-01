# JSON list of every app shortcut Glassify can style, grouped by app, for the Apps page.
. "$PSScriptRoot\core.ps1"
$thumbs = Join-Path $G.Data 'thumbs'
if (-not (Test-Path $thumbs)) { New-Item -ItemType Directory -Force $thumbs | Out-Null }
$ws = New-Object -ComObject WScript.Shell
$groups = [ordered]@{}
foreach ($p in Get-AllShortcuts) {
    try {
        $ext = [IO.Path]::GetExtension($p).ToLower()
        if ($ext -eq '.lnk') { $s = $ws.CreateShortcut($p); $cur = $s.IconLocation; $target = $s.TargetPath }
        else { $f, $i, $u = Read-UrlIcon $p; $cur = "$f,$i"; $target = $u }
        $name = [IO.Path]::GetFileNameWithoutExtension($p)
        if ($name -match '(?i)uninstall|readme|help|license|website|documentation') { continue }
        $key = ($name + '|' + $target).ToLower()
        $ours = Test-OurIcon $cur
        $icoPath = if ($ours) { ($cur -split ',')[0] } else { $null }
        $style = $null
        if ($icoPath) { $b = [IO.Path]::GetFileNameWithoutExtension($icoPath); $letter = $b.Substring(16, 1); $style = @{ g = 'crystal'; t = 'tile'; b = 'bubble'; f = 'frost' }[$letter] }
        if (-not $groups.Contains($key)) {
            $before = $null
            if ($ours) { $before = Join-Path $G.AppIcons ('src\' + [IO.Path]::GetFileNameWithoutExtension($icoPath).Substring(0, 16) + '.png') }
            else {
                $before = Join-Path $thumbs ((Get-Hash $p) + '.png')
                if (-not (Test-Path $before)) { [void](Save-IconPng $p $before 64) }
            }
            $groups[$key] = [ordered]@{ name = $name; target = $target; paths = @(); glass = $ours; style = $style; before = $before; after = $icoPath
                override = $(if ($G.Overrides.ContainsKey($p)) { $G.Overrides[$p] } else { $null }) }
        }
        $groups[$key].paths += $p
        if ($ours -and -not $groups[$key].glass) { $groups[$key].glass = $true; $groups[$key].after = $icoPath; $groups[$key].style = $style }
    } catch {}
}
$out = @($groups.Values | Sort-Object { $_.name })
[Console]::OutputEncoding = [Text.Encoding]::UTF8
ConvertTo-Json -InputObject $out -Depth 4 -Compress
