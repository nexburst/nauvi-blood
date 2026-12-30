# Installs what building nauvi needs on 64-bit Windows 10, 11 or Server 2022: Visual Studio Build Tools (C++ and a Windows SDK),
# LLVM 19 and Blood. Does only what is still missing. The first two need an administrator's PowerShell; Blood goes to your user.
#   powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1
param([switch]$SystemOnly)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$blood = '0.0.26'
$llvm = '19.1.7'
$llvmSum = 'f19ae5bc4823ac69ec01dc2ded503ec80a04ad2208dda1595d1f0413c148ef90'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$tmp = Join-Path ([IO.Path]::GetTempPath()) ('nauvi-setup-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
    $admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    function Need-Admin([string]$what) { if (-not $admin) { throw "$what is missing, and installing it needs an administrator: open PowerShell with 'Run as administrator' and run this again" } }

    $vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
    $vs = $null
    if (Test-Path $vswhere) { $vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath }
    if (-not $vs) {
        Need-Admin 'Visual Studio Build Tools with C++'
        Write-Host 'Installing Visual Studio Build Tools (C++ and a Windows SDK): about 7 GB, 5 to 20 minutes'
        $exe = Join-Path $tmp 'vs_BuildTools.exe'
        Invoke-WebRequest -UseBasicParsing 'https://aka.ms/vs/17/release/vs_BuildTools.exe' -OutFile $exe
        $sig = Get-AuthenticodeSignature $exe
        if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notlike '*O=Microsoft Corporation*') { throw 'the Visual Studio installer is not signed by Microsoft; nothing was installed' }
        $p = Start-Process $exe -Wait -PassThru -ArgumentList '--quiet --wait --norestart --nocache --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended'
        if ($p.ExitCode -notin 0, 3010) { throw "the Visual Studio installer ended with $($p.ExitCode)" }
    }

    # The version of the clang.exe there, or 0. The window needs 19 or newer.
    function Clang-Major([string]$exe) { if ((Test-Path $exe) -and ("$(& $exe --version)" -match 'version (\d+)\.')) { [int]$Matches[1] } else { 0 } }
    $clang = Join-Path $env:ProgramFiles 'LLVM\bin\clang.exe'
    if ((Clang-Major $clang) -lt 19) {
        Need-Admin 'LLVM 19'
        Write-Host "Installing LLVM $llvm"
        $exe = Join-Path $tmp 'llvm.exe'
        Invoke-WebRequest -UseBasicParsing "https://github.com/llvm/llvm-project/releases/download/llvmorg-$llvm/LLVM-$llvm-win64.exe" -OutFile $exe
        if ((Get-FileHash $exe -Algorithm SHA256).Hash -ne $llvmSum) { throw "LLVM-$llvm-win64.exe is not the file expected; it was not run" }
        $p = Start-Process $exe -Wait -PassThru -ArgumentList '/S'
        if ($p.ExitCode -ne 0) { throw "the LLVM installer ended with $($p.ExitCode)" }
    }

    if ($SystemOnly) { return }
    $have = Join-Path $env:LOCALAPPDATA 'Programs\Blood\bin\blood.exe'
    if (-not (Test-Path $have) -or "$(& $have --version)" -notlike "blood $blood *") {
        Write-Host "Installing Blood $blood"
        $ps1 = Join-Path $tmp 'install-blood.ps1'
        Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/anomalyco/blood/v$blood/tools/install/install.ps1" -OutFile $ps1
        & powershell -NoProfile -ExecutionPolicy Bypass -File $ps1 -Version $blood
        if ($LASTEXITCODE -ne 0) { throw "Blood's installer ended with $LASTEXITCODE" }
    }
    Write-Host 'ready: powershell -ExecutionPolicy Bypass -File scripts\blood.ps1 check'
} finally { Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue }
