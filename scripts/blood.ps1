# Blood 0.0.26 from the project root, on Windows; scripts/blood is the same for macOS and Linux.
#   powershell -ExecutionPolicy Bypass -File scripts\blood.ps1 build cli -o target\nauvi.exe
$root = Split-Path -Parent $PSScriptRoot
$blood = $env:BLOOD
if (-not $blood) { $blood = Join-Path $env:LOCALAPPDATA 'Programs\Blood\bin\blood.exe' }
if (-not (Test-Path -LiteralPath $blood)) { [Console]::Error.WriteLine("scripts\blood.ps1: no Blood at $blood; run scripts\setup-windows.ps1, or set BLOOD"); exit 1 }
# Another version that the user made the default is not used for this project.
if (-not $env:BLOOD_TOOLCHAIN) { $env:BLOOD_TOOLCHAIN = 'local' }
$have = & $blood --version
if ("$have" -notlike 'blood 0.0.26 *') { [Console]::Error.WriteLine("scripts\blood.ps1: this project needs Blood 0.0.26 and $blood is `"$have`""); exit 1 }
Push-Location -LiteralPath $root
try { & $blood @args } finally { Pop-Location }
exit $LASTEXITCODE
