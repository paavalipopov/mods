param(
    [string]$ZomboidRoot = (Join-Path $env:USERPROFILE 'Zomboid')
)
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\ProjectKhrusch')).Path
$target = Join-Path $ZomboidRoot 'mods\ProjectKhrusch'

if (Get-Process -Name ProjectZomboid64 -ErrorAction SilentlyContinue) { throw 'Close Project Zomboid and run this again.' }
if (!(Test-Path -LiteralPath (Join-Path $source 'common\media\maps\ProjectKhrusch\map.info'))) {
    throw 'No built map: run python Tools\build_map.py first.'
}

# Remove an earlier copy, but only if it is this mod
if (Test-Path -LiteralPath $target) {
    $info = Join-Path $target '42.0\mod.info'
    if (!(Test-Path -LiteralPath $info) -or !(Select-String -LiteralPath $info -Pattern '^id=ProjectKhrusch$' -Quiet)) {
        throw "Unexpected mod at $target"
    }
    Remove-Item -LiteralPath $target -Recurse -Force
}

# Copy the mod folder without the build notes
Copy-Item -LiteralPath $source -Destination $target -Recurse
Remove-Item -LiteralPath (Join-Path $target '.gitignore'), (Join-Path $target 'common\media\maps\ProjectKhrusch\build_info.json') -ErrorAction SilentlyContinue
Write-Output "Release copy ready at $target."
