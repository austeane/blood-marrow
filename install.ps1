# Installs Marrow on Windows: marrow.exe into %USERPROFILE%\.local\bin, and, with `marrow setup`, the skill
# for each agent it finds. For Windows PowerShell 5.1 and PowerShell 7:
#   powershell -ExecutionPolicy Bypass -File install.ps1 [-Version 0.1.0] [-Bin DIR] [-NoSkill]
# It needs no administrator, and changes no settings.
param([string]$Version = '', [string]$Bin = "$env:USERPROFILE\.local\bin", [switch]$NoSkill)
$ErrorActionPreference = 'Stop'
$repo = if ($env:MARROW_REPO) { $env:MARROW_REPO } else { 'austeane/blood-marrow' }

function Stop-Install($why) { [Console]::Error.WriteLine("marrow install: $why"); exit 1 }
function Get-File($url, $to) {
    curl.exe -fsSL --proto '=https,file' --proto-redir '=https' --tlsv1.2 --retry 3 -o $to $url
    if ($LASTEXITCODE) { Stop-Install "could not download $url" }
}
# Other tools are called marrow too. Only an earlier version of this one is replaced.
function Test-Ours($program) {
    try { [bool](& $program --help 2>$null | Select-String -Quiet '^Finds past sessions') } catch { $false }
}

if (-not [Environment]::Is64BitOperatingSystem) { Stop-Install 'there is no ready-made program for 32-bit Windows' }
$Bin = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Bin)
$target = Join-Path $Bin 'marrow.exe'
if ((Test-Path -LiteralPath $target) -and -not (Test-Ours $target)) {
    Stop-Install "$target is a different program. Nothing was changed. Choose another folder with -Bin DIR"
}

if (-not $Version) {
    # The page of the latest release sends you on to its tag.
    $page = curl.exe -fsSLI --proto '=https' -o NUL -w '%{url_effective}' "https://github.com/$repo/releases/latest"
    if ($LASTEXITCODE) { Stop-Install 'could not find the latest release' }
    $Version = ($page -split '/v')[-1]
}
if ($Version -notmatch '^[0-9.]+$') { Stop-Install "that is not a version: $Version" }

$moved = $false
$tmp = Join-Path ([IO.Path]::GetTempPath()) "marrow-install-$PID"
New-Item -ItemType Directory -Force $tmp | Out-Null
try {
    $name = "marrow-$Version-windows-x86_64"
    # MARROW_RELEASE is for trying this script on files that are not released yet.
    $at = if ($env:MARROW_RELEASE) { $env:MARROW_RELEASE } else { "https://github.com/$repo/releases/download/v$Version" }
    Get-File "$at/$name.zip" "$tmp\$name.zip"
    Get-File "$at/SHA256SUMS.txt" "$tmp\sums"
    $line = Get-Content "$tmp\sums" | Where-Object { $_ -match "^[0-9a-f]{64} [ *]$([regex]::Escape($name))\.zip$" }
    if (-not $line) { Stop-Install "SHA256SUMS.txt does not name $name.zip" }
    $got = (Get-FileHash -Algorithm SHA256 "$tmp\$name.zip").Hash
    if ($got -ne ($line -split ' ')[0]) { Stop-Install 'the download does not match its checksum' }
    Expand-Archive "$tmp\$name.zip" $tmp

    New-Item -ItemType Directory -Force $Bin | Out-Null
    # Windows lets a program that is running be renamed, but not replaced.
    $old = "$target.old"
    if (Test-Path -LiteralPath $target) {
        Remove-Item -LiteralPath $old -Force -ErrorAction SilentlyContinue
        Move-Item -LiteralPath $target $old -Force
        $moved = $true
    }
    try { Copy-Item "$tmp\$name\marrow.exe" $target } catch {
        if ($moved) { Move-Item -LiteralPath $old $target -Force }
        throw
    }
    if ($moved) { Remove-Item -LiteralPath $old -Force -ErrorAction SilentlyContinue }
} finally { Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue }
$is = & $target --version
if ($LASTEXITCODE) { Stop-Install "$target does not start. Security software may be holding it back" }
"installed $is as $target"

# This says itself what it did, also when there is no agent here yet.
if (-not $NoSkill) { $ErrorActionPreference = 'Continue'; & $target setup }

$run = 'marrow'
$first = Get-Command marrow -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$other = $first -and $first.Source -ne $target -and -not (Test-Ours $first.Source)
if ($other) {
    "a different marrow comes first on your PATH, and your agents would run that one: $($first.Source)"
    $run = if ($target.Contains(' ')) { "& '$target'" } else { $target }
}
if (($env:PATH -split ';' | ForEach-Object { $_.TrimEnd('\') }) -notcontains $Bin.TrimEnd('\')) {
    "$Bin is not on your PATH, so you and your agents can't run it as marrow yet."
    'To add it, open "Edit environment variables for your account" in Windows Settings and add that folder to Path. Then open a new terminal.'
    $run = if ($target.Contains(' ')) { "& '$target'" } else { $target }
}
"to check that it works: $run list"
exit 0
