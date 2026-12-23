$ErrorActionPreference = 'Continue'
$top = "$env:RUNNER_TEMP\probe"; $env:USERPROFILE = $top; Remove-Item Env:HOME -ErrorAction SilentlyContinue
$p = "$top\.claude\projects\C--code-shop"; [IO.Directory]::CreateDirectory($p) | Out-Null
[IO.File]::WriteAllText("$p\a.jsonl", '{"type":"user","sessionId":"a","cwd":"C:\\code\\shop","timestamp":"2026-12-20T00:00:00Z","message":{"role":"user","content":"walrus caf' + [char]0xe9 + '"}}' + "`n")
$exe = (Resolve-Path marrow.exe).Path
foreach ($sh in 'pwsh', 'powershell') {
    & $sh -NoProfile -Command "[Console]::OutputEncoding = [Text.Encoding]::GetEncoding(437); `$o = (& '$exe' walrus) -join ' '; '$sh with 437, right: ' + `$o.Contains('caf' + [char]0xe9); `$o"
}
exit 0
