# Installs AiMoni on Windows:
#  - starts the monitor in the background now and at every login (no console window)
#  - adds a "AiMoni" app to the Start menu and desktop, which opens the dashboard in its own window
#  - registers the app with Windows, so its alerts show as "AiMoni" with its icon
# Run with -Uninstall to stop the monitor and remove all of these.
param([switch]$Uninstall)

$pythonw = Join-Path (Split-Path (Get-Command python).Source) "pythonw.exe"
$script  = Join-Path $PSScriptRoot "monitor.py"
$icon    = Join-Path $PSScriptRoot "icons\app.ico"
$appId   = "prateeekphukar.UsageMonitor"   # must match APP_ID in monitor.py
$startup = Join-Path ([Environment]::GetFolderPath("Startup")) "AiMoni.lnk"
$menu    = Join-Path ([Environment]::GetFolderPath("Programs")) "AiMoni.lnk"
$desktop = Join-Path ([Environment]::GetFolderPath("Desktop")) "AiMoni.lnk"
# Shortcuts from versions before the rename
$old = @((Join-Path ([Environment]::GetFolderPath("Startup")) "Claude Usage Monitor.lnk"),
         (Join-Path ([Environment]::GetFolderPath("Programs")) "Claude Usage.lnk"),
         (Join-Path ([Environment]::GetFolderPath("Desktop")) "Claude Usage.lnk"),
         (Join-Path ([Environment]::GetFolderPath("Startup")) "Usage Monitor.lnk"),
         (Join-Path ([Environment]::GetFolderPath("Programs")) "Usage Monitor.lnk"),
         (Join-Path ([Environment]::GetFolderPath("Desktop")) "Usage Monitor.lnk"))

# Stop any running monitor, this copy or another one (say, a git folder), so this one can start on port 8765.
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
    Where-Object { $_.CommandLine -like "*monitor.py*" -and $_.CommandLine -notlike "* open" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Remove-Item $old -ErrorAction SilentlyContinue

if ($Uninstall) {
    Remove-Item $startup, $menu, $desktop -ErrorAction SilentlyContinue
    Write-Host "Uninstalled. The monitor is stopped and its shortcuts are removed."
    return
}

# Windows names a notification after the Start-menu shortcut that carries the sender's app ID.
# WScript.Shell can't set that ID, so this sets it through the shell's property store.
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class AppId {
    [StructLayout(LayoutKind.Sequential, Pack = 4)] struct PropertyKey { public Guid Fmt; public uint Pid; }
    [StructLayout(LayoutKind.Sequential)] struct PropVariant { public ushort Vt; ushort a, b, c; public IntPtr P; IntPtr d; }
    [ComImport, Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IPropertyStore {
        void GetCount(out uint n); void GetAt(uint i, out PropertyKey k); void GetValue(ref PropertyKey k, out PropVariant v);
        void SetValue(ref PropertyKey k, ref PropVariant v); void Commit();
    }
    [DllImport("shell32.dll", CharSet = CharSet.Unicode, PreserveSig = false)]
    static extern void SHGetPropertyStoreFromParsingName(string path, IntPtr bc, int flags, ref Guid iid, out IPropertyStore store);
    public static void Set(string shortcut, string id) {
        Guid iid = typeof(IPropertyStore).GUID;
        IPropertyStore store;
        SHGetPropertyStoreFromParsingName(shortcut, IntPtr.Zero, 2 /* read-write */, ref iid, out store);
        PropertyKey key = new PropertyKey { Fmt = new Guid("9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3"), Pid = 5 };  // System.AppUserModel.ID
        PropVariant v = new PropVariant { Vt = 31 /* string */, P = Marshal.StringToCoTaskMemUni(id) };
        try { store.SetValue(ref key, ref v); store.Commit(); }
        finally { Marshal.FreeCoTaskMem(v.P); Marshal.ReleaseComObject(store); }
    }
}
"@

function New-Shortcut($path, $arguments, $description) {
    $sc = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
    $sc.TargetPath = $pythonw
    $sc.Arguments = $arguments
    $sc.WorkingDirectory = $PSScriptRoot
    $sc.IconLocation = $icon
    $sc.Description = $description
    $sc.Save()
}
New-Shortcut $startup "`"$script`"" "Keeps your Claude and ChatGPT usage up to date in the background"
New-Shortcut $menu    "`"$script`" open" "Your Claude and ChatGPT 5-hour and weekly limits"
New-Shortcut $desktop "`"$script`" open" "Your Claude and ChatGPT 5-hour and weekly limits"
[AppId]::Set($menu, $appId)

Start-Process $pythonw -ArgumentList "`"$script`"" -WorkingDirectory $PSScriptRoot
Start-Sleep -Seconds 2
Start-Process $pythonw -ArgumentList "`"$script`" open" -WorkingDirectory $PSScriptRoot
Write-Host "Installed. Open 'AiMoni' from the Start menu or desktop any time."
