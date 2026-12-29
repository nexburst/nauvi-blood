# Builds what install.ps1 installs: target\dist\nauvi-blood-v0.5.0-windows-x86_64.zip and its line in target\dist\SHA256SUMS.
# macOS and Linux have scripts/package.sh. The last line it writes is the path of the package.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$root = Split-Path -Parent $PSScriptRoot
$version = [regex]::Match([IO.File]::ReadAllText("$root\desk\instance.blood"), 'VERSION: str = "(.*?)"').Groups[1].Value
$name = "nauvi-blood-v$version-windows-x86_64"
$dist = "$root\target\dist"
$dir = "$dist\$name"
if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
New-Item -ItemType Directory -Force "$dir\bin" | Out-Null

# For every 64-bit processor, not only ones like this one.
if (-not $env:BLOOD_CPU) { $env:BLOOD_CPU = 'x86-64' }
function Blood { & powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\blood.ps1" @args | Out-Host; if ($LASTEXITCODE -ne 0) { throw "blood $args failed" } }
Blood pkg fetch
Blood build win --release -o "$dir\nauvi-desktop.exe"
Blood build cli --release -o "$dir\bin\nauvi-blood.exe"

# Blood links console programs, and Windows opens a console beside one: this says the app is a windowed program (2, not 3).
$exe = "$dir\nauvi-desktop.exe"
$b = [IO.File]::ReadAllBytes($exe)
$at = [BitConverter]::ToInt32($b, 0x3c) + 4 + 20 + 68
if ($b[$at] -notin 2, 3) { throw "no subsystem at $at of $exe" }
$b[$at] = 2
[IO.File]::WriteAllBytes($exe, $b)

New-Item -ItemType Directory "$dir\fonts" | Out-Null
Copy-Item "$root\fonts\*" "$dir\fonts" -Exclude linux
Copy-Item "$root\LICENSE" $dir
$commit = & git -C $root describe --always --dirty
foreach ($d in $dir, "$dir\bin") { [IO.File]::WriteAllText("$d\commit", "$commit`n") }

$zip = "$dist\$name.zip"
if (Test-Path $zip) { Remove-Item $zip }
Compress-Archive -Path $dir -DestinationPath $zip
$sums = "$dist\SHA256SUMS"
$lines = @()
if (Test-Path $sums) { $lines = @(Get-Content $sums | Where-Object { $_ -notlike "*  $name.zip" }) }
$lines += (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower() + "  $name.zip"
[IO.File]::WriteAllText($sums, ($lines -join "`n") + "`n")
$zip
