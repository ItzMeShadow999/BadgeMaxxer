$Owner  = "ItzMeShadow999"
$Repo   = "badgemaxxer"
$Tag    = $env:BADGEMAXXER_TAG
$Releases = "https://github.com/$Owner/$Repo/releases"
$Dir    = Join-Path $env:USERPROFILE "BadgeMaxxer"
$Files  = @("BadgeMaxxer.py", "lib/secret_store.py", "lib/auto_install.py", "lib/tray.py", "lib/icon.png", "Watcher/stream_watcher.py", "Watcher/watcher_voice.py", "Watcher/watcher_common.py", "Streamer/Streamer.js",
    "Streamer/streamer_login.py", "Streamer/package.json", "GameTime/GameTime.py",
    "GameTime/standins_login.py", "GameTime/StandIns.py", "GameTime/StandInsTermux.js", "Server/server.py")
$Packages = @("websockets", "davey")
$TotalSteps = 4
$script:Pending = $false

$script:BarTop = 0
function Clear-Progress {
    if ($script:Pending) {
        try {
            $width = [Math]::Max(10, $Host.UI.RawUI.WindowSize.Width - 1)
            [Console]::SetCursorPosition(0, $script:BarTop)
            Write-Host (" " * $width) -NoNewline
            [Console]::SetCursorPosition(0, $script:BarTop + 1)
            Write-Host (" " * $width) -NoNewline
            [Console]::SetCursorPosition(0, $script:BarTop)
        } catch { Write-Host "" }
        $script:Pending = $false
    }
}
function Write-Step($text) {
    Clear-Progress
    Write-Host "  .." -NoNewline -ForegroundColor DarkGray
    Write-Host "  $text" -ForegroundColor Yellow
}
function Write-Ok($text) {
    Clear-Progress
    Write-Host "  ok" -NoNewline -ForegroundColor Green
    Write-Host "  $text" -ForegroundColor Green
}
function Write-Bad($text) {
    Clear-Progress
    Write-Host "  !!" -NoNewline -ForegroundColor Red
    Write-Host "  $text" -ForegroundColor Red
}
function Write-Info($text) {
    Clear-Progress
    Write-Host "      $text" -ForegroundColor DarkGray
}
function Write-Rule {
    Write-Host "  --------------------------------------------" -ForegroundColor Yellow
}
function Write-Header {
    Write-Host ""
    Write-Rule
    Write-Host "  BadgeMaxxer installer" -ForegroundColor Yellow
    Write-Rule
}
function Write-Section($number, $title) {
    Clear-Progress
    Write-Host ""
    Write-Host "  [$number/$TotalSteps] " -NoNewline -ForegroundColor Yellow
    Write-Host $title -ForegroundColor White
}
function Write-FileOk($index, $total, $name, $hash) {
    Clear-Progress
    Write-Host "  ok" -NoNewline -ForegroundColor Green
    Write-Host ("  {0,2}/{1}  " -f $index, $total) -NoNewline -ForegroundColor DarkGray
    Write-Host ("{0,-28} " -f $name) -NoNewline
    Write-Host "sha256 $hash..." -ForegroundColor DarkGray
}

$script:Utf = $true
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { $script:Utf = $false }
if ($script:Utf) {
    $script:Frames = @(0x280B, 0x2819, 0x2839, 0x2838, 0x283C, 0x2834, 0x2826, 0x2827, 0x2807, 0x280F) | ForEach-Object { [string][char]$_ }
    $script:Fill = [string][char]0x2588
    $script:Empty = [string][char]0x2591
} else {
    $script:Frames = @("|", "/", "-", "\")
    $script:Fill = "#"
    $script:Empty = "-"
}
$BarWidth = 20

function Test-Interactive {
    return ($Host.Name -eq "ConsoleHost" -and -not [Console]::IsOutputRedirected)
}
function Set-Cursor($visible) {
    try { [Console]::CursorVisible = $visible } catch { }
}
function Format-Size($bytes) {
    if ($bytes -lt 1MB) { return ([Math]::Round($bytes / 1KB)).ToString("0", [Globalization.CultureInfo]::InvariantCulture) + " KB" }
    return ($bytes / 1MB).ToString("0.0", [Globalization.CultureInfo]::InvariantCulture) + " MB"
}
function Format-Mb($bytes) {
    return ($bytes / 1MB).ToString("0.00", [Globalization.CultureInfo]::InvariantCulture)
}

$script:Frame = 0

function Write-Bar($done, $total, $name, $index, $count) {
    $width = 80
    try { $width = $Host.UI.RawUI.WindowSize.Width } catch { }
    $spin = $script:Frames[$script:Frame % $script:Frames.Count]
    $frame = $script:Frame
    $script:Frame++
    if ($index -gt $count) { $index = $count }
    if (-not $name) { $name = "files" }
    $countText = "$index/$count"
    $room = $width - 4 - 9 - 5 - $countText.Length - 1
    if ($room -lt 1) { $name = "" } elseif ($name.Length -gt $room) { $name = $name.Substring(0, $room) }
    $line1 = "Fetching $name.... $countText"

    if ($total -gt 0) {
        if ($done -gt $total) { $done = $total }
        $pct = [int][Math]::Floor($done * 100 / $total)
        $right = "  " + ("{0,3}%" -f $pct) + "  " + (Format-Size $done) + " / " + (Format-Size $total)
    } else {
        $pct = [Math]::Min(100, [int][Math]::Floor(($index - 1) * 100 / [Math]::Max(1, $count)))
        $right = "  " + ("{0,3}%" -f $pct) + "  " + (Format-Size $done)
    }
    $barW = [Math]::Max(10, $width - 4 - $right.Length - 2)
    $filled = [int][Math]::Floor($pct * $barW / 100)
    $barA = $script:Fill * $filled
    $barC = $script:Empty * ($barW - $filled)

    $pad = " " * [Math]::Max(0, $width - 1 - (4 + $line1.Length))
    try {
        if ($script:Pending) { [Console]::SetCursorPosition(0, $script:BarTop) }
        Write-Host "  $spin " -NoNewline -ForegroundColor Yellow
        Write-Host ($line1 + $pad) -NoNewline
        if ($script:Pending) { [Console]::SetCursorPosition(0, $script:BarTop + 1) } else { Write-Host "" }
        Write-Host "    " -NoNewline
        Write-Host $barA -NoNewline -ForegroundColor Yellow
        Write-Host $barC -NoNewline -ForegroundColor DarkGray
        $rowPad = " " * [Math]::Max(0, $width - 1 - (4 + $barW + $right.Length))
        Write-Host ($right + $rowPad) -NoNewline -ForegroundColor DarkGray
        $script:BarTop = [Console]::CursorTop - 1
        $script:Pending = $true
    } catch { }
}

function Get-RemoteSize($url) {
    foreach ($method in @("HEAD", "GET")) {
        try {
            $request = [Net.HttpWebRequest]::Create($url)
            $request.Method = $method
            $request.UserAgent = "BadgeMaxxer-installer"
            $request.Timeout = 15000
            $response = $request.GetResponse()
            $length = $response.ContentLength
            if ($method -eq "GET") { $request.Abort() }
            $response.Close()
            if ($length -gt 0) { return [long]$length }
        } catch { }
    }
    return 0
}

function Save-WithBar($url, $path, $doneBefore, $total, $name, $index, $count) {
    Write-Bar $doneBefore $total $name $index $count
    $request = [Net.HttpWebRequest]::Create($url)
    $request.UserAgent = "BadgeMaxxer-installer"
    $request.Timeout = 30000
    $request.ReadWriteTimeout = 30000
    $response = $request.GetResponse()
    $in = $response.GetResponseStream()
    $out = [IO.File]::Create($path)
    try {
        $buffer = New-Object byte[] 65536
        $got = 0
        $watch = [Diagnostics.Stopwatch]::StartNew()
        while (($n = $in.Read($buffer, 0, $buffer.Length)) -gt 0) {
            $out.Write($buffer, 0, $n)
            $got += $n
            if ($watch.ElapsedMilliseconds -ge 80) {
                Write-Bar ($doneBefore + $got) $total $name $index $count
                $watch.Restart()
            }
        }
    } finally {
        $out.Close()
        $in.Close()
        $response.Close()
    }
    Write-Bar ($doneBefore + $got) $total $name $index $count
}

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

    Write-Header

    Write-Section 1 "Resolving release"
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
    Write-Ok "Release $Ref, checksums loaded"

    Write-Section 2 "Checking Python"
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
    Write-Ok "Python found: $($py.Exe)"

    Write-Section 3 "Downloading and verifying files"
    New-Item -ItemType Directory -Force -Path $Dir | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $Dir "Watcher") | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $Dir "lib") | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $Dir "Streamer") | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $Dir "GameTime") | Out-Null

    $interactive = Test-Interactive
    $totalBytes = [long]0
    $doneBytes = [long]0
    if ($interactive) {
        Write-Step "Measuring download size ..."
        $unknown = $false
        foreach ($file in $Files) {
            $size = Get-RemoteSize "$Base/$file"
            if ($size -le 0) { $unknown = $true }
            $totalBytes += $size
        }
        if ($unknown) { $totalBytes = 0 }
        if ($totalBytes -gt 0) { Write-Ok "Download size: $(Format-Mb $totalBytes) MB" }
        else { Write-Info "Download size unknown, showing downloaded MB only" }
        Set-Cursor $false
    }

    $index = 0
    foreach ($file in $Files) {
        $index++
        $target = Join-Path $Dir ($file -replace "/", "\")
        $temp = "$target.download"
        try {
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
            if ($interactive) {
                Save-WithBar "$Base/$file" $temp $doneBytes $totalBytes $file $index $Files.Count
            } else {
                Invoke-WebRequest -UseBasicParsing -Uri "$Base/$file" -OutFile $temp
            }
            $doneBytes += (Get-Item -Path $temp).Length
            $actual = (Get-FileHash -Algorithm SHA256 -Path $temp).Hash.ToLower()
            if (-not $expected.ContainsKey($file)) { throw "no checksum listed for $file in SHA256SUMS" }
            if ($actual -ne $expected[$file]) { throw "checksum mismatch (expected $($expected[$file]), got $actual)" }
            Write-FileOk $index $Files.Count $file $actual.Substring(0, 16)
            if ($interactive) {
                Write-Bar $doneBytes $totalBytes "" ($index + 1) $Files.Count
                Start-Sleep -Milliseconds 80
            }
        } catch {
            Set-Cursor $true
            foreach ($f in $Files) { Remove-Item -Force -ErrorAction SilentlyContinue ((Join-Path $Dir ($f -replace "/", "\")) + ".download") }
            Write-Bad "Could not install $file : $($_.Exception.Message)"
            return
        }
    }
    Set-Cursor $true
    foreach ($file in $Files) {
        $target = Join-Path $Dir ($file -replace "/", "\")
        Move-Item -Force -Path "$target.download" -Destination $target
    }
    Write-Ok "$($Files.Count) files saved to $Dir"
    Write-Info "Your session.json is never touched"

    Write-Section 4 "Preparing Python packages"
    & $py.Exe @($py.Pre) -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { $Packages = $Packages + "truststore" }
    $Missing = @()
    foreach ($pkg in $Packages) {
        & $py.Exe @($py.Pre) -c "import importlib.util, sys; sys.exit(importlib.util.find_spec('$pkg') is None)" 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { $Missing += $pkg }
    }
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
        } else {
            Write-Ok "Python packages installed: $($Missing -join ', ')"
        }
    }

    Write-Host ""
    Write-Rule
    Write-Ok "Starting BadgeMaxxer"
    Write-Host ""
    Set-Location $Dir
    & $py.Exe @($py.Pre) (Join-Path $Dir "BadgeMaxxer.py")
}

Install-BadgeMaxxer
