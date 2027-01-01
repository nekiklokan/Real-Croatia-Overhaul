# Real Croatia Overhaul (RCO) - installer / uninstaller for Suspect Native + VISE
# Copies only into <target>\mods\textures\real-croatia, <target>\mods\stream\real-croatia (addon landmark props)
# and <target>\scripts (+ \scripts\lib).
# Never touches the game folder, saves or existing mods. Writes a manifest so Uninstall removes exactly what it put down.
param(
    [string]$Target = 'E:\suspect\native',
    [switch]$Uninstall,
    [switch]$NoPause
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$manifestName = 'real_croatia_install.json'

function Say([string]$m, [string]$c = 'Gray') { Write-Host $m -ForegroundColor $c }

function Get-GameProcs {
    $names = @('suspect-native', 'vodka', 'tequila', 'larp', 'larpcity', 'larp-city', 'cnf-larp', 'victory', 'vesper', 'minixs', 'darner')
    return @(Get-Process -Name $names -ErrorAction SilentlyContinue)
}

if (-not (Test-Path -LiteralPath $Target)) { Say "Target folder does not exist: $Target" 'Red'; if (-not $NoPause) { Read-Host 'Press Enter' }; exit 1 }
$Target = (Resolve-Path -LiteralPath $Target).ProviderPath.TrimEnd('\')

if (-not (Test-Path -LiteralPath (Join-Path $Target 'vise_core.dll'))) {
    Say "VISE not found in '$Target' (vise_core.dll missing). Give the folder that has vise_core.dll (for Suspect Native: E:\suspect\native)." 'Red'
    if (-not $NoPause) { Read-Host 'Press Enter' }
    exit 1
}
if (Get-GameProcs | Where-Object { $_.ProcessName -eq 'suspect-native' -or $true }) {
    $running = Get-GameProcs
    if ($running.Count -gt 0) {
        Say ("Close the game first (running: " + (($running | Select-Object -ExpandProperty ProcessName -Unique) -join ', ') + ").") 'Red'
        if (-not $NoPause) { Read-Host 'Press Enter' }
        exit 1
    }
}

$manifestPath = Join-Path $Target $manifestName

if ($Uninstall) {
    if (-not (Test-Path -LiteralPath $manifestPath)) { Say 'Real Croatia Overhaul is not installed here (no manifest).' 'Yellow'; if (-not $NoPause) { Read-Host 'Press Enter' }; exit 0 }
    $man = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    $removed = 0
    foreach ($rel in $man.files) {
        $p = Join-Path $Target $rel
        if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force; $removed++ }
    }
    # remove empty directories we may have made (deepest first)
    foreach ($rel in ($man.dirs | Sort-Object Length -Descending)) {
        $d = Join-Path $Target $rel
        if (Test-Path -LiteralPath $d) {
            $left = @(Get-ChildItem -LiteralPath $d -Recurse -Force -ErrorAction SilentlyContinue)
            if ($left.Count -eq 0) { Remove-Item -LiteralPath $d -Force -Recurse }
        }
    }
    Remove-Item -LiteralPath $manifestPath -Force
    Say "Removed $removed file(s). Real Croatia Overhaul uninstalled." 'Green'
    if (-not $NoPause) { Read-Host 'Press Enter' }
    exit 0
}

# ---- install ----
$texturesSrc = Join-Path $here 'mods\textures\real-croatia'
$streamSrc = Join-Path $here 'mods\stream\real-croatia'
$scriptsSrc = Join-Path $here 'scripts'
$files = New-Object System.Collections.Generic.List[string]
$dirs = New-Object System.Collections.Generic.List[string]

function Copy-One([string]$src, [string]$rel) {
    $dst = Join-Path $Target $rel
    $d = Split-Path -Parent $dst
    if (-not (Test-Path -LiteralPath $d)) { [void](New-Item -ItemType Directory -Path $d -Force) }
    Copy-Item -LiteralPath $src -Destination $dst -Force
    $script:files.Add($rel)
    $script:dirs.Add((Split-Path -Parent $rel))
}

if (-not (Test-Path -LiteralPath $texturesSrc) -and -not (Test-Path -LiteralPath $scriptsSrc) -and -not (Test-Path -LiteralPath $streamSrc)) {
    Say "Nothing to install: $texturesSrc, $streamSrc and $scriptsSrc are missing." 'Red'; if (-not $NoPause) { Read-Host 'Press Enter' }; exit 1
}

# stream addon props (landmarks): mods\stream\real-croatia\addon\*.zdr + *.ztyp
if (Test-Path -LiteralPath $streamSrc) {
    $streamRoot = 'mods\stream\real-croatia'
    Get-ChildItem -LiteralPath $streamSrc -Recurse -File | ForEach-Object {
        $rel = Join-Path $streamRoot $_.FullName.Substring($streamSrc.Length + 1)
        Copy-One $_.FullName $rel
    }
}

# textures
if (Test-Path -LiteralPath $texturesSrc) {
    $texRoot = 'mods\textures\real-croatia'
    Get-ChildItem -LiteralPath $texturesSrc -Recurse -File | ForEach-Object {
        $rel = Join-Path $texRoot $_.FullName.Substring($texturesSrc.Length + 1)
        Copy-One $_.FullName $rel
    }
}

# scripts (top-level *.luau + lib\*.luau)
if (Test-Path -LiteralPath $scriptsSrc) {
    Get-ChildItem -LiteralPath $scriptsSrc -File -Filter '*.luau' | ForEach-Object {
        Copy-One $_.FullName (Join-Path 'scripts' $_.Name)
    }
    $libSrc = Join-Path $scriptsSrc 'lib'
    if (Test-Path -LiteralPath $libSrc) {
        Get-ChildItem -LiteralPath $libSrc -File -Filter '*.luau' | ForEach-Object {
            Copy-One $_.FullName (Join-Path 'scripts\lib' $_.Name)
        }
    }
}

# also copy README/credits next to the textures for reference
foreach ($doc in @('README.md', 'CREDITS.md')) {
    $p = Join-Path $here $doc
    if (Test-Path -LiteralPath $p) { Copy-One $p (Join-Path 'mods\textures\real-croatia' $doc) }
}

$man = [ordered]@{
    name    = 'Real Croatia Overhaul'
    version = '0.1'
    date    = (Get-Date).ToString('s')
    target  = $Target
    files   = @($files)
    dirs    = @($dirs | Sort-Object -Unique)
}
($man | ConvertTo-Json -Depth 4) | Set-Content -LiteralPath $manifestPath -Encoding UTF8

Say ("Installed {0} file(s) into {1}" -f $files.Count, $Target) 'Green'
Say "Start the game. Names come from scripts\real_croatia.luau; pictures from mods\textures\real-croatia." 'Gray'
Say "Uninstall: run Install.cmd again and choose Uninstall (or: Install.ps1 -Uninstall -Target `"$Target`")." 'Gray'
if (-not $NoPause) { Read-Host 'Press Enter' }
exit 0
