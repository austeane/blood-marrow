# Runs the built marrow.exe as people and agents on Windows do. `blood test` covers the rest, but not the
# program itself:   pwsh .github/try.ps1 ; it also runs in Windows PowerShell 5.1.
$ErrorActionPreference = 'Stop'
$marrow = (Resolve-Path "$PSScriptRoot\..\marrow.exe").Path
$top = Join-Path ([IO.Path]::GetTempPath()) "marrow-try-$PID"
$utf8 = New-Object System.Text.UTF8Encoding $false
$failed = 0
function Check($name, $ok, $got) {
    if ($ok) { "ok: $name" } else { $script:failed++; "FAILED: $name`n$got" }
}
function Put($path, $text) {
    [IO.Directory]::CreateDirectory((Split-Path $path)) | Out-Null
    [IO.File]::WriteAllText($path, $text, $utf8)
}
function Line($session, $folder, $text) {
    @{ type = 'user'; sessionId = $session; cwd = $folder; entrypoint = 'cli'; timestamp = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ')
       message = @{ role = 'user'; content = $text } } | ConvertTo-Json -Compress -Depth 5
}
$cafe = "caf$([char]0xe9) $([char]0x732b)"
try {
    # Only what Windows itself sets: no HOME, no PWD.
    foreach ($name in 'HOME', 'PWD', 'MARROW_HOME', 'CLAUDE_CONFIG_DIR', 'CODEX_HOME') { Remove-Item "Env:$name" -ErrorAction SilentlyContinue }
    $env:USERPROFILE = "$top\S$([char]0xe9)m"
    $me = $env:USERPROFILE
    Put "$me\.claude\projects\C--Users-sam-code-shop\a.jsonl" ((Line 'aaaaaaaa-1' 'C:\Users\sam\code\shop' "the walrus sings in the $cafe") + "`r`n")
    Put "$me\.codex\sessions\2026\12\01\rollout-b.jsonl" ('{"timestamp":"2026-12-01T10:00:00Z","type":"session_meta","payload":{"id":"bbbbbbbb-1","cwd":"D:\\work\\till","originator":"codex_cli_rs","source":"cli"}}' + "`n" +
        '{"timestamp":"2026-12-01T10:00:01Z","type":"response_item","payload":{"type":"message","role":"user","content":[{"type":"input_text","text":"count the zebra coins"}]}}' + "`n")

    [Console]::OutputEncoding = $utf8
    $out = (& $marrow walrus sings) -join "`n"
    Check 'a search finds a transcript under USERPROFILE' ($LASTEXITCODE -eq 0 -and $out.Contains('(shop, Claude')) $out
    Check 'a pipe carries UTF-8' ($out.Contains($cafe)) $out
    $out = (& $marrow zebra coins) -join "`n"
    Check 'Codex sessions are found' ($out.Contains('(till, Codex')) $out
    Check 'the index is under USERPROFILE' (Test-Path "$me\.marrow\catalog") ''
    $out = (& $marrow $cafe) -join "`n"
    Check 'words outside ASCII can be asked for' ($out.Contains('walrus sings')) $out
    $out = (& $marrow list) -join "`n"
    Check 'list' ($out.Contains('(shop') -or $out.Contains('shop ')) $out
    $out = (& $marrow show aaaaaaaa 1) -join "`n"
    Check 'show' ($out.Contains('walrus sings')) $out
    $out = (& $marrow raw aaaaaaaa 1) -join "`n"
    Check 'raw' ($out.StartsWith('{') -and $out.Contains('walrus')) $out
    $files = @(& $marrow files | ForEach-Object { $_ | ConvertFrom-Json })
    Check 'files' ($files.Count -eq 2 -and (Test-Path $files[0].path) -and $files[0].folder -eq 'C:/Users/sam/code/shop') ($files | Out-String)
    $out = (& $marrow stats) -join "`n"
    Check 'stats' ($out.Contains('2 transcripts')) $out
    $out = (& $marrow index --fresh) -join "`n"
    Check 'index --fresh' ($LASTEXITCODE -eq 0 -and $out.Contains('read 2 new or changed transcripts')) $out
    $out = (cmd /d /c "`"$marrow`" walrus > `"$top\cmd.txt`" & type `"$top\cmd.txt`"") -join "`n"
    Check 'cmd' ([IO.File]::ReadAllText("$top\cmd.txt", $utf8).Contains($cafe)) $out

    # In a window of its own with the old code page of DOS, reading back what stands on the screen.
    $script = @"
`$null = chcp 437
& '$marrow' walrus sings
`$ui = `$Host.UI.RawUI
`$all = New-Object System.Management.Automation.Host.Rectangle 0, 0, (`$ui.BufferSize.Width - 1), `$ui.CursorPosition.Y
`$cells = `$ui.GetBufferContents(`$all)
`$text = -join (`$cells | ForEach-Object { `$_.Character })
[IO.File]::WriteAllText('$top\screen.txt', `$text)
"@
    [IO.File]::WriteAllText("$top\screen.ps1", $script, (New-Object System.Text.UTF8Encoding $true))
    Start-Process powershell.exe '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$top\screen.ps1`"" -WindowStyle Hidden -Wait
    $out = if (Test-Path "$top\screen.txt") { [IO.File]::ReadAllText("$top\screen.txt") } else { 'nothing came back' }
    Check 'a console shows letters outside ASCII' ($out.Contains("caf$([char]0xe9)") -and $out.Contains([string][char]0x732b)) $out

    # While an agent has its transcript open for writing.
    $open = [IO.File]::Open("$me\.claude\projects\C--Users-sam-code-shop\a.jsonl", 'Append', 'Write', 'ReadWrite')
    $bytes = $utf8.GetBytes((Line 'aaaaaaaa-1' 'C:\Users\sam\code\shop' 'giraffes hum') + "`n")
    $open.Write($bytes, 0, $bytes.Length); $open.Flush()
    $out = (& $marrow giraffes) -join "`n"
    Check 'a transcript that is open for writing is read' ($out.Contains('giraffes hum')) $out
    $open.Close()

    # While another program, such as a virus scanner, keeps an old file of the index from being removed.
    $old = (Get-ChildItem "$me\.marrow\segments")[0].FullName
    $held = [IO.File]::Open($old, 'Open', 'Read', 'Read')
    $out = (& $marrow index --fresh) -join "`n"
    Check 'an old file that is held does no harm' ($LASTEXITCODE -eq 0 -and (Test-Path $old)) $out
    $held.Close()
    & $marrow index --fresh | Out-Null
    Check 'and goes later' (-not (Test-Path $old)) $old

    # A folder in the user's own has the same rights. S-1-5-18 is the system, S-1-5-32-544 are administrators.
    $mine = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    $rules = (Get-Acl "$me\.marrow\catalog").GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])
    $others = @($rules | Where-Object { $_.IdentityReference.Value -notin 'S-1-5-18', 'S-1-5-32-544', $mine })
    Check 'no other user can read the index' ($others.Count -eq 0) ($others | Out-String)

    # Several at once, each with something new to read.
    $jobs = 1..6 | ForEach-Object {
        Put "$me\.claude\projects\C--Users-sam-code-shop\n$_.jsonl" ((Line "cccccccc-$_" 'C:\code\shop' "otter number $_") + "`n")
        Start-Process $marrow 'otter' -NoNewWindow -PassThru -RedirectStandardOutput "$top\out$_" -RedirectStandardError "$top\err$_"
    }
    $jobs | ForEach-Object { $_.WaitForExit() }
    $err = (1..6 | ForEach-Object { [IO.File]::ReadAllText("$top\err$_") }) -join ''
    Check 'six at once' (-not $err.Contains('cannot')) $err
    $out = (& $marrow otter --limit 20 --json) -join "`n" | ConvertFrom-Json
    Check 'and nothing is lost' (@($out).Count -eq 6) ($out | Out-String)

    # Paths as Windows writes them, in the settings and as arguments.
    Put "$top\backup\.claude\projects\old\d.jsonl" ((Line 'dddddddd-1' 'C:\code\shop' 'the marmot sleeps') + "`n")
    $out = (& $marrow import "$top\backup") -join "`n"
    Check 'import' ($LASTEXITCODE -eq 0 -and $out.Contains('found 1 transcripts, 1 of them new')) $out
    $env:CLAUDE_CONFIG_DIR = "$top\elsewhere\"
    Put "$top\elsewhere\projects\x\e.jsonl" ((Line 'eeeeeeee-1' 'E:\code\till' 'the lynx waits') + "`n")
    $out = (& $marrow lynx --project 'code\till') -join "`n"
    Check 'CLAUDE_CONFIG_DIR, and part of a folder as the project' ($out.Contains('(till, Claude')) $out
    $env:MARROW_HOME = "$top\index two"
    Put "$top\index two\roots" ("mine`tclaude`t~\.claude\projects`r`nother`tclaude`t$top\elsewhere\projects\`r`n")
    $out = (& $marrow lynx --account other) -join "`n"
    Check 'MARROW_HOME and a roots file with \' ($out.Contains('the lynx waits')) $out
    $out = (& $marrow walrus --account mine) -join "`n"
    Check 'and with ~\' ($out.Contains('walrus sings')) $out
} finally { Remove-Item -Recurse -Force $top -ErrorAction SilentlyContinue }
if ($failed) { throw "$failed checks failed" }
