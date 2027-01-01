# Real Croatia Overhaul (RCO) - installer / uninstaller for Suspect Native / VODKA + VISE
# Copies only into <target>\mods\textures\real-croatia, <target>\mods\stream\real-croatia and <target>\scripts (+ \scripts\lib).
# Never touches the game folder or saves.
# On install: conflicting RFO files (same texture key, or the RFO places script) are moved aside to
#   <parent of target>\rco_disabled_rfo\ and listed in <target>\real_croatia_install.json.
# On uninstall: our files are removed and the moved RFO files are put back where they were.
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

function Get-DgtexKey([string]$path) {
    try {
        $fs = [System.IO.File]::Open($path, 'Open', 'Read', 'ReadWrite')
        try {
            $head = New-Object byte[] 24
            [void]$fs.Read($head, 0, 24)
        } finally { $fs.Close() }
        if ([System.Text.Encoding]::ASCII.GetString($head, 0, 4) -ne 'DGTX') { return $null }
        return [BitConverter]::ToUInt64($head, 16)
    } catch { return $null }
}

if (-not (Test-Path -LiteralPath $Target)) { Say "Target folder does not exist: $Target" 'Red'; if (-not $NoPause) { Read-Host 'Press Enter' }; exit 1 }
$Target = (Resolve-Path -LiteralPath $Target).ProviderPath.TrimEnd('\')

if (-not (Test-Path -LiteralPath (Join-Path $Target 'vise_core.dll'))) {
    Say "VISE not found in '$Target' (vise_core.dll missing). Give the folder that has vise_core.dll (for Suspect Native: E:\suspect\native)." 'Red'
    if (-not $NoPause) { Read-Host 'Press Enter' }
    exit 1
}
$running = Get-GameProcs
if ($running.Count -gt 0) {
    Say ("Close the game first (running: " + (($running | Select-Object -ExpandProperty ProcessName -Unique) -join ', ') + ").") 'Red'
    if (-not $NoPause) { Read-Host 'Press Enter' }
    exit 1
}

$manifestPath = Join-Path $Target $manifestName
$backupRoot = Join-Path (Split-Path -Parent $Target) 'rco_disabled_rfo'

if ($Uninstall) {
    if (-not (Test-Path -LiteralPath $manifestPath)) { Say 'Real Croatia Overhaul is not installed here (no manifest).' 'Yellow'; if (-not $NoPause) { Read-Host 'Press Enter' }; exit 0 }
    $man = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    $removed = 0
    foreach ($rel in @($man.files)) {
        $p = Join-Path $Target $rel
        if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force; $removed++ }
    }
    # remove empty directories we made (deepest first)
    foreach ($rel in (@($man.dirs) | Sort-Object Length -Descending)) {
        $d = Join-Path $Target $rel
        if (Test-Path -LiteralPath $d) {
            $left = @(Get-ChildItem -LiteralPath $d -Recurse -Force -ErrorAction SilentlyContinue)
            if ($left.Count -eq 0) { Remove-Item -LiteralPath $d -Force -Recurse }
        }
    }
    # restore files that were moved aside (RFO conflicts / RFO places script)
    $restored = 0
    if ($man.disabled) {
        foreach ($rel in @($man.disabled)) {
            $src = Join-Path $backupRoot $rel
            $dst = Join-Path $Target $rel
            if (Test-Path -LiteralPath $src) {
                $dd = Split-Path -Parent $dst
                if (-not (Test-Path -LiteralPath $dd)) { [void](New-Item -ItemType Directory -Path $dd -Force) }
                Move-Item -LiteralPath $src -Destination $dst -Force
                $restored++
            }
        }
        # clean empty backup folders (deepest first)
        if (Test-Path -LiteralPath $backupRoot) {
            Get-ChildItem -LiteralPath $backupRoot -Recurse -Directory -Force -ErrorAction SilentlyContinue | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object {
                $left = @(Get-ChildItem -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue)
                if ($left.Count -eq 0) { Remove-Item -LiteralPath $_.FullName -Force }
            }
            $left = @(Get-ChildItem -LiteralPath $backupRoot -Force -ErrorAction SilentlyContinue)
            if ($left.Count -eq 0) { Remove-Item -LiteralPath $backupRoot -Force }
        }
    }
    Remove-Item -LiteralPath $manifestPath -Force
    Say "Removed $removed file(s); restored $restored file(s). Real Croatia Overhaul uninstalled." 'Green'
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
    # record the parent folder and every nested ancestor (not the top-level mods\ or scripts\ folder itself)
    $rd = Split-Path -Parent $rel
    while ($rd -and $rd -ne '.' -and $rd.Contains('\')) {
        $script:dirs.Add($rd)
        $rd = Split-Path -Parent $rd
    }
}

if (-not (Test-Path -LiteralPath $texturesSrc) -and -not (Test-Path -LiteralPath $scriptsSrc)) {
    Say "Nothing to install: $texturesSrc and $scriptsSrc are missing." 'Red'; if (-not $NoPause) { Read-Host 'Press Enter' }; exit 1
}

# textures
if (Test-Path -LiteralPath $texturesSrc) {
    $texRoot = 'mods\textures\real-croatia'
    Get-ChildItem -LiteralPath $texturesSrc -Recurse -File | ForEach-Object {
        $rel = Join-Path $texRoot $_.FullName.Substring($texturesSrc.Length + 1)
        Copy-One $_.FullName $rel
    }
}
# stream addons (landmarks)
if (Test-Path -LiteralPath $streamSrc) {
    $strRoot = 'mods\stream\real-croatia'
    Get-ChildItem -LiteralPath $streamSrc -Recurse -File | ForEach-Object {
        $rel = Join-Path $strRoot $_.FullName.Substring($streamSrc.Length + 1)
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
foreach ($doc in @('README.md', 'CREDITS.md')) {
    $p = Join-Path $here $doc
    if (Test-Path -LiteralPath $p) { Copy-One $p (Join-Path 'mods\textures\real-croatia' $doc) }
}

# ---- disable conflicting RFO files ----
$disabled = New-Object System.Collections.Generic.List[string]
$ourKeys = New-Object 'System.Collections.Generic.HashSet[UInt64]'
$texDst = Join-Path $Target 'mods\textures\real-croatia'
if (Test-Path -LiteralPath $texDst) {
    Get-ChildItem -LiteralPath $texDst -Recurse -File -Filter '*.dgtex' | ForEach-Object {
        $k = Get-DgtexKey $_.FullName
        if ($null -ne $k) { [void]$ourKeys.Add($k) }
    }
}
$texRootDst = Join-Path $Target 'mods\textures'
if ((Test-Path -LiteralPath $texRootDst) -and $ourKeys.Count -gt 0) {
    Get-ChildItem -LiteralPath $texRootDst -Recurse -File -Filter '*.dgtex' | Where-Object {
        $_.FullName -notlike (Join-Path $texDst '*')
    } | ForEach-Object {
        $k = Get-DgtexKey $_.FullName
        if ($null -ne $k -and $ourKeys.Contains($k)) {
            $rel = $_.FullName.Substring($Target.Length + 1)
            $dst = Join-Path $backupRoot $rel
            $dd = Split-Path -Parent $dst
            if (-not (Test-Path -LiteralPath $dd)) { [void](New-Item -ItemType Directory -Path $dd -Force) }
            Move-Item -LiteralPath $_.FullName -Destination $dst -Force
            $disabled.Add($rel)
        }
    }
}
# RFO places script (would overwrite our names)
$rfoScript = Join-Path $Target 'scripts\real_south_florida.luau'
if (Test-Path -LiteralPath $rfoScript) {
    $rel = 'scripts\real_south_florida.luau'
    $dst = Join-Path $backupRoot $rel
    $dd = Split-Path -Parent $dst
    if (-not (Test-Path -LiteralPath $dd)) { [void](New-Item -ItemType Directory -Path $dd -Force) }
    Move-Item -LiteralPath $rfoScript -Destination $dst -Force
    $disabled.Add($rel)
}
# clean empty RFO texture folders left behind
if (Test-Path -LiteralPath $texRootDst) {
    Get-ChildItem -LiteralPath $texRootDst -Directory | Where-Object { $_.Name -ne 'real-croatia' } | ForEach-Object {
        $empty = -not (Get-ChildItem -LiteralPath $_.FullName -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 1)
        if ($empty) { Remove-Item -LiteralPath $_.FullName -Recurse -Force -ErrorAction SilentlyContinue }
    }
}

$man = [ordered]@{
    name    = 'Real Croatia Overhaul'
    version = '0.1'
    date    = (Get-Date).ToString('s')
    target  = $Target
    files   = @($files)
    dirs    = @($dirs | Sort-Object -Unique)
    disabled = @($disabled)
}
($man | ConvertTo-Json -Depth 4) | Set-Content -LiteralPath $manifestPath -Encoding UTF8

Say ("Installed {0} file(s) into {1}" -f $files.Count, $Target) 'Green'
if ($disabled.Count -gt 0) { Say ("Moved {0} conflicting RFO file(s) aside to {1} (restored on uninstall)." -f $disabled.Count, $backupRoot) 'Yellow' }
Say "Start the game. Names come from scripts\real_croatia.luau; pictures from mods\textures\real-croatia; landmarks (F9) from mods\stream\real-croatia." 'Gray'
Say "Uninstall: run Install.cmd again and choose Uninstall (or: Install.ps1 -Uninstall -Target `"$Target`")." 'Gray'
if (-not $NoPause) { Read-Host 'Press Enter' }
exit 0
