# Installs the packed program with install.ps1, into a made-up home folder:   .github/try-install.ps1 -Version 0.1.0
param([Parameter(Mandatory)][string]$Version)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path "$PSScriptRoot\..").Path
$top = Join-Path ([IO.Path]::GetTempPath()) "marrow-try-install-$PID"
$shell = (Get-Process -Id $PID).Path
$failed = 0
function Check($name, $ok, $got) {
    if ($ok) { "ok: $name" } else { $script:failed++; "FAILED: $name`n$got" }
}
# As someone would run it, in a process of its own.
function Install {
    $ErrorActionPreference = 'Continue'
    (& $shell -NoProfile -ExecutionPolicy Bypass -File "$repo\install.ps1" @args 2>&1 | ForEach-Object { "$_" }) -join "`n"
}
try {
    $files = "$top\files"
    New-Item -ItemType Directory -Force $files, "$top\home\.claude" | Out-Null
    $zip = "marrow-$Version-windows-x86_64.zip"
    Copy-Item "$repo\dist\$zip" $files
    $hash = (Get-FileHash "$files\$zip").Hash.ToLower()
    [IO.File]::WriteAllText("$files\SHA256SUMS.txt", "$hash  $zip`n")
    $env:MARROW_RELEASE = 'file:///' + $files.Replace('\', '/')
    $env:USERPROFILE = "$top\home"
    foreach ($name in 'HOME', 'MARROW_HOME', 'CLAUDE_CONFIG_DIR', 'CODEX_HOME') { Remove-Item "Env:$name" -ErrorAction SilentlyContinue }
    $exe = "$top\home\.local\bin\marrow.exe"

    $out = Install -Version $Version
    Check 'it installs the program' ($LASTEXITCODE -eq 0 -and (Test-Path $exe) -and $out.Contains("installed marrow $Version")) $out
    Check 'it adds the skill' (Test-Path "$top\home\.claude\skills\marrow\SKILL.md") $out
    Check 'it says what to add to PATH' ($out.Contains("$top\home\.local\bin is not on your PATH") -and $out.Contains("to check that it works: $exe list")) $out

    # A marrow that waits for another run while it is replaced.
    New-Item -ItemType Directory -Force "$top\home\.marrow" | Out-Null
    $lock = [IO.File]::Open("$top\home\.marrow\lock", 'OpenOrCreate', 'ReadWrite', 'ReadWrite')
    $lock.Lock(0, [long]::MaxValue)
    $busy = Start-Process $exe 'index' -NoNewWindow -PassThru
    Start-Sleep 1
    $was = $busy.HasExited
    $out = Install -Version $Version -NoSkill
    Check 'it replaces a program that is running' (-not $was -and $LASTEXITCODE -eq 0 -and (Test-Path $exe)) "had ended: $was`n$out"
    $lock.Unlock(0, [long]::MaxValue); $lock.Close(); $busy.WaitForExit()

    [IO.File]::WriteAllText("$files\SHA256SUMS.txt", ('0' * 64) + "  $zip`n")
    $out = Install -Version $Version -Bin "$top\other"
    Check 'it stops at a wrong checksum' ($LASTEXITCODE -eq 1 -and $out.Contains('checksum') -and -not (Test-Path "$top\other\marrow.exe")) $out

    Copy-Item "$env:SystemRoot\System32\whoami.exe" $exe -Force
    $before = (Get-FileHash $exe).Hash
    $out = Install -Version $Version
    Check 'it leaves another marrow alone' ($LASTEXITCODE -eq 1 -and $out.Contains('different program') -and (Get-FileHash $exe).Hash -eq $before) $out
} finally { Remove-Item -Recurse -Force $top -ErrorAction SilentlyContinue }
if ($failed) { throw "$failed checks failed" }
exit 0
