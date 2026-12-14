# Keeps the Industrial Recrafted fork in the mods folder next to this script up to date with the build published in
# github.com/paavalipopov/mods (Minecraft/Releases/IndustrialRecrafted). A Prism instance runs it before every launch
# as its pre-launch command, from the instance's minecraft folder; a server runs it from its start script. It never
# stops a launch: when it can't check or download, the game starts with the jar it has. Replaced jars go to
# mods-replaced, next to mods. A jar with a higher -fork.N than the published one is kept as it is.

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Base = 'https://raw.githubusercontent.com/paavalipopov/mods/main/Minecraft/Releases/IndustrialRecrafted'
$Mods = Join-Path $PSScriptRoot 'mods'
$Replaced = Join-Path $PSScriptRoot 'mods-replaced'
$Download = $null

function Get-ForkNumber([string]$Name) {
    # N of indrec-<version>-fork.N.jar, or -1 for any other file
    if ($Name -match '^indrec-.+-fork\.(\d+)\.jar$') { return [int]$Matches[1] }
    return -1
}

function Move-Replaced($Jars) {
    # Moves the jars to mods-replaced, so that one copy of the mod is left
    foreach ($jar in $Jars) {
        [void][IO.Directory]::CreateDirectory($Replaced)
        Move-Item -LiteralPath $jar.FullName -Destination (Join-Path $Replaced $jar.Name) -Force
        Write-Host "Moved $($jar.Name) to mods-replaced."
    }
}

try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    # GitHub serves the JSON as text/plain, so it's parsed here
    $latest = (Invoke-WebRequest -Uri "$Base/latest.json" -TimeoutSec 15 -UseBasicParsing).Content | ConvertFrom-Json
    $file = [string]$latest.file
    $number = Get-ForkNumber $file
    if ($number -lt 0) { throw "latest.json names an unexpected file: $file" }

    $installed = @(Get-ChildItem -LiteralPath $Mods -File | Where-Object { (Get-ForkNumber $_.Name) -ge 0 })
    $newer = @($installed | Where-Object { (Get-ForkNumber $_.Name) -gt $number })
    if ($newer.Count -gt 0) {
        Write-Host "Keeping $($newer[0].Name): it's newer than the published $($latest.version)."
        exit 0
    }
    if (@($installed | Where-Object { $_.Name -eq $file }).Count -gt 0) {
        Move-Replaced @($installed | Where-Object { $_.Name -ne $file })
        Write-Host "Industrial Recrafted $($latest.version) is up to date."
        exit 0
    }

    Write-Host "Downloading Industrial Recrafted $($latest.version)..."
    $Download = Join-Path $Mods "$file.download"
    Invoke-WebRequest -Uri "$Base/$file" -OutFile $Download -TimeoutSec 120 -UseBasicParsing
    if ((Get-FileHash -LiteralPath $Download -Algorithm SHA256).Hash -ne [string]$latest.sha256) {
        throw 'the download is damaged: its SHA-256 differs from latest.json'
    }
    # The new jar goes in first, so the mod is never missing
    Move-Item -LiteralPath $Download -Destination (Join-Path $Mods $file)
    $Download = $null
    Move-Replaced $installed
    Write-Host "Updated Industrial Recrafted to $($latest.version)."
} catch {
    Write-Host "Couldn't update Industrial Recrafted ($($_.Exception.Message)). Starting with the installed version."
    if ($Download -and (Test-Path -LiteralPath $Download)) { Remove-Item -LiteralPath $Download -ErrorAction SilentlyContinue }
}
exit 0
