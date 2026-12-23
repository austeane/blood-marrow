# Temporary: facts about this program on Windows, for the report.
$ErrorActionPreference = 'Continue'
"--- defender"
Get-MpComputerStatus -ErrorAction SilentlyContinue | Select-Object AMServiceEnabled, RealTimeProtectionEnabled, AntivirusSignatureLastUpdated | Format-List
$mp = Get-ChildItem 'C:\ProgramData\Microsoft\Windows Defender\Platform\*\MpCmdRun.exe', 'C:\Program Files\Windows Defender\MpCmdRun.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
& $mp.FullName -SignatureUpdate | Select-Object -Last 2
& $mp.FullName -Scan -ScanType 3 -File (Resolve-Path marrow.exe).Path -DisableRemediation
"scan exit $LASTEXITCODE"
"--- mark of the web"
Copy-Item marrow.exe marked.exe
Set-Content -Path marked.exe -Stream Zone.Identifier -Value "[ZoneTransfer]`nZoneId=3"
& .\marked.exe --version; "powershell 7: exit $LASTEXITCODE"
cmd /d /c "marked.exe --version & echo cmd: exit %errorlevel%"
powershell -NoProfile -Command "& .\marked.exe --version; 'powershell 5: exit ' + `$LASTEXITCODE"
Get-AuthenticodeSignature marrow.exe | Format-List Status, StatusMessage
(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer' -ErrorAction SilentlyContinue).SmartScreenEnabled
"--- encoding as PowerShell has it by default"
$top = "$env:RUNNER_TEMP\probe"; $env:USERPROFILE = $top; Remove-Item Env:HOME -ErrorAction SilentlyContinue
$p = "$top\.claude\projects\C--code-shop"; [IO.Directory]::CreateDirectory($p) | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding $false
function Line($s, $t) { '{"type":"user","sessionId":"' + $s + '","cwd":"C:\\code\\shop","timestamp":"2026-12-20T00:00:00Z","message":{"role":"user","content":"' + $t + '"}}' + "`n" }
[IO.File]::WriteAllText("$p\a.jsonl", (Line 'aaaaaaaa' "walrus caf$([char]0xe9)"), $utf8)
$exe = (Resolve-Path marrow.exe).Path
foreach ($sh in 'pwsh', 'powershell') {
    & $sh -NoProfile -Command "'$sh console ' + [Console]::OutputEncoding.WebName; `$o = (& '$exe' walrus) -join ' '; 'right: ' + `$o.Contains('caf' + [char]0xe9)"
}
"--- bash"
& 'C:\Program Files\Git\bin\bash.exe' -c "cd /c/Windows; env | grep -E '^(HOME|PWD|USERPROFILE)='; '$($exe.Replace('\','/'))' walrus"
"--- speed"
1..200 | ForEach-Object { $d = "$top\.claude\projects\p$_"; [IO.Directory]::CreateDirectory($d) | Out-Null
    foreach ($k in 1..25) { [IO.File]::WriteAllText("$d\s$_-$k.jsonl", (Line "s$_-$k" "otter number $_ and $k"), $utf8) } }
"first read of 5000: " + (Measure-Command { & $exe index | Out-Host }).TotalSeconds
1..3 | ForEach-Object { "a search over them: " + (Measure-Command { & $exe otter number 77 | Out-Null }).TotalSeconds }
exit 0
