param(
    [string]$ZomboidRoot = (Join-Path $env:USERPROFILE 'Zomboid')
)
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\ItemMerge')).Path
$target = Join-Path $ZomboidRoot 'mods\ItemMerge'

if (Get-Process -Name ProjectZomboid64 -ErrorAction SilentlyContinue) { throw 'Close Project Zomboid and run this again.' }

# Remove an earlier copy, but only if it is this mod
if (Test-Path -LiteralPath $target) {
    $info = Join-Path $target '42.0\mod.info'
    if (!(Test-Path -LiteralPath $info) -or !(Select-String -LiteralPath $info -Pattern '^id=ItemMerge$' -Quiet)) {
        throw "Unexpected mod at $target"
    }
    Remove-Item -LiteralPath $target -Recurse -Force
}

# Copy the mod folder; friends' copies must match it file for file
Copy-Item -LiteralPath $source -Destination $target -Recurse
Write-Output "Release copy ready at $target."
