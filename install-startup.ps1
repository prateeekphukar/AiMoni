# Starts the monitor in the background now and on every Windows login (no console window).
$pythonw = Join-Path (Split-Path (Get-Command python).Source) "pythonw.exe"
$script  = Join-Path $PSScriptRoot "monitor.py"
$lnk     = Join-Path ([Environment]::GetFolderPath("Startup")) "Claude Usage Monitor.lnk"

$sc = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
$sc.TargetPath = $pythonw
$sc.Arguments = "`"$script`""
$sc.WorkingDirectory = $PSScriptRoot
$sc.Save()

Start-Process $pythonw -ArgumentList "`"$script`"" -WorkingDirectory $PSScriptRoot
Start-Process "http://localhost:8765"
Write-Host "Installed: $lnk"
