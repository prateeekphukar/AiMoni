# Installs Claude Usage on Windows:
#  - starts the monitor in the background now and at every login (no console window)
#  - adds a "Claude Usage" app to the Start menu and desktop, which opens the dashboard in its own window
# Run with -Uninstall to stop the monitor and remove all of these.
param([switch]$Uninstall)

$pythonw = Join-Path (Split-Path (Get-Command python).Source) "pythonw.exe"
$script  = Join-Path $PSScriptRoot "monitor.py"
$icon    = Join-Path $PSScriptRoot "icons\app.ico"
$startup = Join-Path ([Environment]::GetFolderPath("Startup")) "Claude Usage Monitor.lnk"
$menu    = Join-Path ([Environment]::GetFolderPath("Programs")) "Claude Usage.lnk"
$desktop = Join-Path ([Environment]::GetFolderPath("Desktop")) "Claude Usage.lnk"

# Stop a running copy, so it restarts on the current code below.
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
    Where-Object { $_.CommandLine -like "*$script*" -and $_.CommandLine -notlike "* open" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }

if ($Uninstall) {
    Remove-Item $startup, $menu, $desktop -ErrorAction SilentlyContinue
    Write-Host "Uninstalled. The monitor is stopped and its shortcuts are removed."
    return
}

function New-Shortcut($path, $arguments, $description) {
    $sc = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
    $sc.TargetPath = $pythonw
    $sc.Arguments = $arguments
    $sc.WorkingDirectory = $PSScriptRoot
    $sc.IconLocation = $icon
    $sc.Description = $description
    $sc.Save()
}
New-Shortcut $startup "`"$script`"" "Keeps your Claude usage up to date in the background"
New-Shortcut $menu    "`"$script`" open" "Your Claude 5-hour and weekly usage"
New-Shortcut $desktop "`"$script`" open" "Your Claude 5-hour and weekly usage"

Start-Process $pythonw -ArgumentList "`"$script`"" -WorkingDirectory $PSScriptRoot
Start-Sleep -Seconds 2
Start-Process $pythonw -ArgumentList "`"$script`" open" -WorkingDirectory $PSScriptRoot
Write-Host "Installed. Open 'Claude Usage' from the Start menu or desktop any time."
