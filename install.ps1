$Owner  = "ItzMeShadow999"
$Repo   = "badgemaxxer"
$Tag    = $env:BADGEMAXXER_TAG
$Releases = "https://github.com/$Owner/$Repo/releases"
$Dir    = Join-Path $env:USERPROFILE "BadgeMaxxer"
$Files  = @("BadgeMaxxer.py", "lib/secret_store.py", "lib/auto_install.py", "Watcher/stream_watcher.py", "Watcher/watcher_voice.py", "Watcher/watcher_common.py", "Streamer/Streamer.js", "Streamer/package.json", "HypeSquad/HypeSquad_Picker.py", "HypeSquad/icons/balance_spin.gif", "HypeSquad/icons/bravery_spin.gif", "HypeSquad/icons/brilliance_spin.gif", "HypeSquad/icons/Exit.png", "HypeSquad/icons/Leave.png", "GameTime/GameTime.py", "GameTime/StandIns.py")
$Packages = @("websockets", "davey")

function Write-Step($text) { Write-Host "  $text" -ForegroundColor Yellow }
function Write-Ok($text)   { Write-Host "  $text" -ForegroundColor Green }
function Write-Bad($text)  { Write-Host "  $text" -ForegroundColor Red }

function Find-Python {
    foreach ($candidate in @(@("py", "-3"), @("python"), @("python3"))) {
        $exe = $candidate[0]
        $pre = @($candidate | Select-Object -Skip 1)
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        try {
            & $exe @pre -c "import sys; sys.exit(sys.version_info < (3, 9))" 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0) {
                return @{ Exe = $exe; Pre = $pre }
            }
        } catch { }
    }
    return $null
}

function Resolve-Tag {
    if ($Tag) { return $Tag }
    try {
        $request = [Net.WebRequest]::Create("$Releases/latest")
        $request.Method = "HEAD"
        $request.UserAgent = "BadgeMaxxer-installer"
        $response = $request.GetResponse()
        $latest = $response.ResponseUri.AbsoluteUri
        $response.Close()
    } catch {
        throw "could not reach github.com to find the latest release ($($_.Exception.GetBaseException().Message)). Check your connection, or set BADGEMAXXER_TAG to a tag from the Releases page."
    }
    if ($latest -notmatch '/releases/tag/([^/?#]+)$') {
        throw "could not find the latest release on github.com. Set BADGEMAXXER_TAG to a tag from the Releases page."
    }
    return $Matches[1]
}

function Install-BadgeMaxxer {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $ProgressPreference = "SilentlyContinue"

    Write-Host ""
    Write-Host "  BadgeMaxxer installer" -ForegroundColor Yellow
    Write-Host ""

    $sumsTemp = Join-Path ([IO.Path]::GetTempPath()) ("BadgeMaxxer-SHA256SUMS-" + [Guid]::NewGuid().ToString("N"))
    $expected = @{}
    try {
        $Ref = Resolve-Tag
        if ($Ref -notmatch '^[A-Za-z0-9._-]+$') { throw "invalid release tag '$Ref'" }
        $Base = "https://raw.githubusercontent.com/$Owner/$Repo/$Ref"
        Write-Step "Release $Ref, fetching SHA256SUMS ..."
        try {
            Invoke-WebRequest -UseBasicParsing -Uri "$Releases/download/$Ref/SHA256SUMS" -OutFile $sumsTemp
            foreach ($line in Get-Content -Path $sumsTemp) {
                if ($line -match '^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$') { $expected[$Matches[2]] = $Matches[1].ToLower() }
            }
        } catch { $expected.Clear() }
        if ($expected.Count -eq 0) { throw "SHA256SUMS of release $Ref is missing or unreadable. Check that the tag exists on $Releases and that github.com is reachable." }
    } catch {
        Write-Bad "Could not load release checksums, nothing was installed: $($_.Exception.Message)"
        return
    } finally {
        Remove-Item -Force -ErrorAction SilentlyContinue $sumsTemp
    }

    $py = Find-Python
    if (-not $py -and (Get-Command winget -ErrorAction SilentlyContinue)) {
        Write-Step "Python 3.9 or newer not found, installing it with winget ..."
        winget install -e --id Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements
        $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
        $py = Find-Python
    }
    if (-not $py) {
        Write-Bad "Python 3.9 or newer is required. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this again."
        return
    }

    New-Item -ItemType Directory -Force -Path $Dir | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $Dir "Watcher") | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $Dir "lib") | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $Dir "Streamer") | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $Dir "GameTime") | Out-Null

    foreach ($file in $Files) {
        $target = Join-Path $Dir ($file -replace "/", "\")
        $temp = "$target.download"
        Write-Step "Fetching $file ...."
        try {
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
            Invoke-WebRequest -UseBasicParsing -Uri "$Base/$file" -OutFile $temp
            $actual = (Get-FileHash -Algorithm SHA256 -Path $temp).Hash.ToLower()
            if (-not $expected.ContainsKey($file)) { throw "no checksum listed for $file in SHA256SUMS" }
            if ($actual -ne $expected[$file]) { throw "checksum mismatch (expected $($expected[$file]), got $actual)" }
            Write-Ok "Verified $file (sha256 $($actual.Substring(0, 16))...)"
        } catch {
            foreach ($f in $Files) { Remove-Item -Force -ErrorAction SilentlyContinue ((Join-Path $Dir ($f -replace "/", "\")) + ".download") }
            Write-Bad "Could not install $file : $($_.Exception.Message)"
            return
        }
    }
    foreach ($file in $Files) {
        $target = Join-Path $Dir ($file -replace "/", "\")
        Move-Item -Force -Path "$target.download" -Destination $target
    }
    Write-Ok "Files saved to $Dir (your session.json is never touched)"

    # truststore needs Python 3.10, BadgeMaxxer runs without it
    & $py.Exe @($py.Pre) -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { $Packages = $Packages + "truststore" }
    $Missing = @()
    foreach ($pkg in $Packages) {
        & $py.Exe @($py.Pre) -c "import importlib.util, sys; sys.exit(importlib.util.find_spec('$pkg') is None)" 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { $Missing += $pkg }
    }
    # watcher_voice.py needs davey 0.2.0 (prepare_transition), older installs keep 0.1.x otherwise
    if ($Missing -notcontains "davey") {
        & $py.Exe @($py.Pre) -c "import davey, sys; sys.exit(not hasattr(davey.DaveSession, 'prepare_transition'))" 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { $Missing += "davey>=0.2.0" }
    }
    if ($Missing.Count -eq 0) {
        Write-Ok "Python packages already installed: $($Packages -join ', ')"
    } else {
        Write-Step "Installing missing Python packages: $($Missing -join ', ') ..."
        & $py.Exe @($py.Pre) -m pip install --quiet --disable-pip-version-check @Missing
        if ($LASTEXITCODE -ne 0) {
            Write-Bad "pip could not install every package, BadgeMaxxer will try again when it needs them."
        }
    }

    Write-Ok "Starting BadgeMaxxer"
    Write-Host ""
    Set-Location $Dir
    & $py.Exe @($py.Pre) (Join-Path $Dir "BadgeMaxxer.py")
}

Install-BadgeMaxxer
