# Makes Blood for Windows out of the objects of its compiler, laid out as Blood's own archive for Windows
# would be:   blood-windows.ps1 -Objects FOLDER -Source BLOOD_CHECKOUT -Out FOLDER
param([Parameter(Mandatory)][string]$Objects, [Parameter(Mandatory)][string]$Source, [Parameter(Mandatory)][string]$Out)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force "$Out\bin", "$Out\share\blood" | Out-Null
$Out = (Resolve-Path $Out).Path
& "$PSScriptRoot\link-windows.ps1" -Objects $Objects -Out "$Out\bin\blood.exe"
Push-Location $Source
try { & "$Out\bin\blood.exe" build --std-store "$Out\share\blood\std-store" } finally { Pop-Location }
if ($LASTEXITCODE) { throw "blood build --std-store ended with $LASTEXITCODE" }
& "$Out\bin\blood.exe" --version
