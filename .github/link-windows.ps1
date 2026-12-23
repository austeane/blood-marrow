# Links the objects that windows-objects.sh made, with Visual Studio's linker and libraries:
#   link-windows.ps1 -Objects FOLDER -Out marrow.exe
# The C library goes into the program, so that it runs on a Windows without Visual C++ installed.
param([Parameter(Mandatory)][string]$Objects, [Parameter(Mandatory)][string]$Out)
$ErrorActionPreference = 'Stop'
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
Import-Module "$vs\Common7\Tools\Microsoft.VisualStudio.DevShell.dll"
Enter-VsDevShell -VsInstallPath $vs -Arch amd64 -HostArch amd64 -SkipAutomaticLocation | Out-Null
$list = New-TemporaryFile
Get-ChildItem $Objects -Filter *.obj | Sort-Object Name | ForEach-Object { '"' + $_.FullName + '"' } | Set-Content $list
$libs = 'kernel32', 'synchronization', 'bcrypt', 'ws2_32', 'legacy_stdio_definitions', 'libcmt', 'libucrt', 'libvcruntime' | ForEach-Object { "$_.lib" }
link.exe /NOLOGO /Brepro /SUBSYSTEM:CONSOLE /MACHINE:X64 /STACK:8388608 /NODEFAULTLIB:msvcrt /OPT:REF /OPT:ICF `
    /MANIFEST:EMBED "/MANIFESTINPUT:$PSScriptRoot\marrow.manifest" /MANIFESTUAC:NO "/OUT:$Out" "@$list" @libs
if ($LASTEXITCODE) { throw "link.exe ended with $LASTEXITCODE" }
dumpbin.exe /NOLOGO /DEPENDENTS $Out
