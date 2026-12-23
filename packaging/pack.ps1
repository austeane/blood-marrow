# Packs .\marrow.exe for a release:   packaging\pack.ps1 -Version 0.1.0 -Licenses FOLDER
# FOLDER holds Blood's licenses, since the program holds parts of Blood's library.
param([Parameter(Mandatory)][string]$Version, [Parameter(Mandatory)][string]$Licenses)
$ErrorActionPreference = 'Stop'
$got = .\marrow.exe --version
if ($got -ne "marrow $Version") { throw "the program says '$got', the tag says '$Version'" }
$name = "marrow-$Version-windows-x86_64"
$dir = "dist\$name"
Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $dir | Out-Null
Copy-Item marrow.exe, LICENSE, README.md $dir
Copy-Item -Recurse $Licenses "$dir\licenses"
Compress-Archive -Force $dir "dist\$name.zip"
Remove-Item -Recurse -Force $dir
