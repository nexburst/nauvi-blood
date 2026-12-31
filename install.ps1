# Installs nauvi in Blood for this user on 64-bit Windows; no administrator. macOS and Linux have install.sh.
#
#   irm https://raw.githubusercontent.com/nexburst/nauvi-blood/main/install.ps1 | iex      the newest release
#   powershell -ExecutionPolicy Bypass -File install.ps1             the same, from a copy of this file
#   ... install.ps1 -Build          built here first (scripts\setup-windows.ps1 installs what that needs)
#   ... install.ps1 -Package FILE   a package that scripts\package.ps1 made
#   ... install.ps1 -Cli            with any of these: only the command line
#   ... install.ps1 -Uninstall      takes away what this put there; your settings stay
#
# It goes to %LOCALAPPDATA%\Programs\nauvi-blood, with "nauvi (Blood)" in the Start menu, nauvi:// links, and the command nauvi-blood on
# your PATH. Nothing of an installed original nauvi is touched, except that nauvi:// links open the one installed last.
#
# Environment: NAUVI_VERSION=v0.5.0 (a release), NAUVI_INSTALL_DIR (another folder).
param([switch]$Build, [string]$Package, [switch]$Cli, [switch]$Uninstall)

function Install-Nauvi {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'
    $releases = 'https://github.com/nexburst/nauvi-blood/releases'
    $dir = $env:NAUVI_INSTALL_DIR
    if (-not $dir) { $dir = Join-Path $env:LOCALAPPDATA 'Programs\nauvi-blood' }
    if (-not [IO.Path]::IsPathRooted($dir)) { throw "NAUVI_INSTALL_DIR must be a full path, not $dir" }
    $bin = Join-Path $dir 'bin'
    $app = Join-Path $dir 'nauvi-desktop.exe'
    $menu = Join-Path ([Environment]::GetFolderPath('Programs')) 'nauvi (Blood).lnk'
    $links = 'HKCU:\Software\Classes\nauvi'
    $opens = "`"$app`" `"%1`""

    # As stored, with %VARS% as they are: [Environment] would write them back expanded.
    function Set-Path([bool]$add) {
        $key = 'HKCU:\Environment'
        $had = @((Get-Item $key).GetValue('Path', '', 'DoNotExpandEnvironmentNames') -split ';' | Where-Object { $_ })
        $now = @($had | Where-Object { $_ -ne $bin })
        if ($add) { $now += $bin }
        if (($had -join ';') -eq ($now -join ';')) { return }
        Set-ItemProperty $key -Name Path -Value ($now -join ';') -Type ExpandString
        # Setting any variable this way tells Explorer that the environment changed.
        [Environment]::SetEnvironmentVariable('NAUVI_INSTALL_REFRESH', '1', 'User')
        # $null would arrive as '', which PowerShell 7 keeps as an empty variable.
        [Environment]::SetEnvironmentVariable('NAUVI_INSTALL_REFRESH', [NullString]::Value, 'User')
    }
    function Get-Opens { if (Test-Path "$links\shell\open\command") { (Get-Item "$links\shell\open\command").GetValue('') } }
    function Remove-AppEntries {
        if (Test-Path -LiteralPath $menu) { Remove-Item -LiteralPath $menu -Force; Write-Host "removed $menu" }
        # Only when the links are still this app's, not the original's.
        if ((Get-Opens) -eq $opens) { Remove-Item $links -Recurse -Force; Write-Host 'removed the nauvi:// links' }
    }
    # Windows PowerShell's own error is the whole page that GitHub sends with a 404.
    function Get-File([string]$name) {
        try { Invoke-WebRequest "$base/$name" -OutFile "$tmp\$name" -UseBasicParsing }
        catch { throw "cannot download $base/${name}: $($_.Exception.Message) Does that release exist? See $releases" }
    }
    function Stop-IfRunning {
        $on = @(Get-Process nauvi-desktop, nauvi-blood -ErrorAction SilentlyContinue | Where-Object { $_.Path -and $_.Path.StartsWith("$dir\", 'OrdinalIgnoreCase') })
        if ($on) { throw 'nauvi (Blood) is running: quit it, then run this again' }
    }

    if ($Uninstall) {
        Stop-IfRunning
        if (Test-Path -LiteralPath $dir) { Remove-Item -LiteralPath $dir -Recurse -Force; Write-Host "removed $dir" }
        Remove-AppEntries
        Set-Path $false
        Write-Host 'Your settings were kept.'
        return
    }

    if (-not [Environment]::Is64BitOperatingSystem) { throw 'there is no build for 32-bit Windows' }
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ('nauvi-blood-' + [guid]::NewGuid())
    New-Item -ItemType Directory $tmp | Out-Null
    try {
        $file = $Package
        if ($Build) {
            $file = & "$PSScriptRoot\scripts\package.ps1" | Select-Object -Last 1
        } elseif (-not $file) {
            [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
            $base = if ($env:NAUVI_VERSION) { "$releases/download/$env:NAUVI_VERSION" } else { "$releases/latest/download" }
            Get-File SHA256SUMS
            # The sums name the package, version and all.
            $name = Get-Content "$tmp\SHA256SUMS" | ForEach-Object { if ($_ -match '  (nauvi-blood-[\w.-]+-windows-x86_64\.zip)$') { $Matches[1] } } | Select-Object -First 1
            if (-not $name) { throw 'the release has no package for Windows; install.ps1 -Build makes one here' }
            $file = "$tmp\$name"
            Get-File $name
            $want = (Get-FileHash $file -Algorithm SHA256).Hash.ToLower() + '  ' + (Split-Path -Leaf $file)
            if (@(Get-Content "$tmp\SHA256SUMS") -cnotcontains $want) { throw "$(Split-Path -Leaf $file) is not the file that SHA256SUMS names; nothing was installed" }
        }
        if (-not (Test-Path -LiteralPath $file)) { throw "no package at $file" }
        Expand-Archive -LiteralPath $file -DestinationPath "$tmp\x"
        $from = (Get-ChildItem "$tmp\x")[0].FullName
        if (-not (Test-Path "$from\bin\nauvi-blood.exe")) { throw "$file is not a package for Windows" }
        if ($Cli) { Remove-Item "$from\nauvi-desktop.exe", "$from\fonts" -Recurse -Force }

        # Copied beside the old one first, so a full disk leaves that one as it was.
        Stop-IfRunning
        New-Item -ItemType Directory -Force (Split-Path -Parent $dir) | Out-Null
        if (Test-Path "$dir.new") { Remove-Item "$dir.new" -Recurse -Force }
        Copy-Item $from "$dir.new" -Recurse
        if (Test-Path $dir) { Remove-Item $dir -Recurse -Force }
        Move-Item "$dir.new" $dir
    } finally { Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue }

    Set-Path $true
    if ($Cli) { Remove-AppEntries } else {
        $s = (New-Object -ComObject WScript.Shell).CreateShortcut($menu)
        $s.TargetPath = $app
        $s.WorkingDirectory = $dir
        $s.Description = 'Kubernetes IDE, the experimental port to Blood'
        $s.Save()
        New-Item "$links\shell\open\command" -Force | Out-Null
        Set-Item $links 'URL:nauvi'
        Set-ItemProperty $links -Name 'URL Protocol' -Value ''
        Set-Item "$links\shell\open\command" $opens
        Write-Host "Installed the app in ${dir}: `"nauvi (Blood)`" in the Start menu."
    }
    Write-Host "Installed the command nauvi-blood ($(& "$bin\nauvi-blood.exe" --version)); open a new terminal to use it."
}

Install-Nauvi
