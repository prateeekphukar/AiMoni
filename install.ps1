# AiMoni: one-line install and update for Windows. In PowerShell:
#
#   irm https://raw.githubusercontent.com/prateeekphukar/claude-usage-monitor/main/install.ps1 | iex
#
# Downloads the latest release, checks it against the published checksum, puts it in
# %LOCALAPPDATA%\UsageMonitor and sets it up to start with Windows. Run it again to update; your sign-in and
# history are kept. Nothing needs git or administrator rights.
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"   # the progress bar makes downloads very slow in Windows PowerShell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$repo = "prateeekphukar/claude-usage-monitor"
$dir  = if ($env:USAGE_MONITOR_DIR) { $env:USAGE_MONITOR_DIR } else { Join-Path $env:LOCALAPPDATA "UsageMonitor" }
function Say($text) { Write-Host "  $text" }
function Find-Python {
    foreach ($exe in @("python", "py")) {
        $cmd = Get-Command $exe -ErrorAction SilentlyContinue
        # Skip the Microsoft Store placeholder, which only opens the Store.
        if ($cmd -and $cmd.Source -notlike "*WindowsApps*") {
            $v = & $exe --version 2>&1
            if ("$v" -match "Python 3\.(\d+)" -and [int]$Matches[1] -ge 10) { return $cmd.Source }
        }
    }
    return $null
}

Write-Host ""
Write-Host "AiMoni installer" -ForegroundColor Cyan

# 1. Python 3.10 or newer
if (-not (Find-Python)) {
    Say "Python isn't installed. Installing Python 3.12 with winget..."
    winget install --id Python.Python.3.12 -e --silent --accept-package-agreements --accept-source-agreements | Out-Null
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
    if (-not (Find-Python)) {
        Say "Couldn't install Python automatically. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this again."
        return
    }
}
Say "Python: OK"

# 2. Claude Code's login, which the monitor reads usage with
$creds = if ($env:CLAUDE_CREDENTIALS) { $env:CLAUDE_CREDENTIALS } else { Join-Path $HOME ".claude\.credentials.json" }
if (Test-Path $creds) { Say "Claude Code login: OK" }
else {
    Say "Claude Code isn't logged in on this PC yet. The monitor will install, but shows no numbers until you do:"
    Say "  irm https://claude.ai/install.ps1 | iex     then run: claude   and log in with your Pro or Max plan"
}

# 3. Download the latest release and check it
$tmp = Join-Path ([IO.Path]::GetTempPath()) ("usage-monitor-" + [guid]::NewGuid())
New-Item -ItemType Directory $tmp | Out-Null
try {
    $base = "https://github.com/$repo/releases/latest/download"
    Say "Downloading the latest version..."
    Invoke-WebRequest "$base/UsageMonitor-pc.zip" -OutFile "$tmp\pc.zip" -UseBasicParsing
    $sums = (Invoke-WebRequest "$base/SHA256SUMS.txt" -UseBasicParsing).Content
    if ($sums -is [byte[]]) { $sums = [Text.Encoding]::UTF8.GetString($sums) }
    $want = ($sums -split "`n" | Where-Object { $_ -match "UsageMonitor-pc\.zip" }) -replace "\s.*", ""
    $got = (Get-FileHash "$tmp\pc.zip" -Algorithm SHA256).Hash
    if (-not $want -or $got -ne $want.Trim().ToUpper()) { throw "The download doesn't match the published checksum. Nothing was changed; please try again." }
    Say "Checksum: OK"

    # 4. Unpack over the install folder. Sign-in, history and settings files aren't in the download, so they stay.
    Expand-Archive "$tmp\pc.zip" -DestinationPath $tmp -Force
    New-Item -ItemType Directory $dir -Force | Out-Null
    # Moving from a git copy? Bring its sign-in and history along.
    $lnk = @("AiMoni.lnk", "Usage Monitor.lnk") | ForEach-Object { Join-Path ([Environment]::GetFolderPath("Startup")) $_ } |
        Where-Object { Test-Path $_ } | Select-Object -First 1   # "Usage Monitor" is the name before AiMoni
    if ($lnk) {
        $old = Split-Path ((New-Object -ComObject WScript.Shell).CreateShortcut($lnk).Arguments.Trim('"'))
        if ($old -and (Test-Path $old) -and ((Resolve-Path $old).Path -ne (Resolve-Path $dir).Path)) {
            foreach ($f in "supabase_session.json", "history.json", "last_usage.json", "alerts.json") {
                if ((Test-Path "$old\$f") -and -not (Test-Path "$dir\$f")) { Copy-Item "$old\$f" $dir }
            }
        }
    }
    Copy-Item "$tmp\usage-monitor\*" $dir -Recurse -Force
    Say ("Installed version " + (Get-Content "$dir\VERSION") + " in $dir")
} finally {
    Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
}

# 5. Start with Windows, Start-menu app, alerts. This also restarts a running monitor on the new version.
& powershell -NoProfile -ExecutionPolicy Bypass -File "$dir\install-startup.ps1"
Write-Host ""
Say "Next: in the AiMoni window, sign in under 'Sync to your phone', then sign in with the same account on your phone."
Say "To update later, run the same command again."
