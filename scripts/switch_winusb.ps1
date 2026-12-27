$ErrorActionPreference = 'Stop'
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class NewDev {
  [DllImport("newdev.dll", CharSet=CharSet.Unicode, SetLastError=true)]
  public static extern bool UpdateDriverForPlugAndPlayDevicesW(IntPtr hwndParent, string HardwareId, string InfPath, uint Flags, out bool bRebootRequired);
}
"@
$reboot = $false
$ok = [NewDev]::UpdateDriverForPlugAndPlayDevicesW([IntPtr]::Zero, 'USB\VID_05C6&PID_9008', 'C:\Users\Administrator\usb_driver\QHSUSB__BULK.inf', 1, [ref]$reboot)
Write-Output "ok=$ok reboot=$reboot err=$([Runtime.InteropServices.Marshal]::GetLastWin32Error())"
Start-Sleep -Seconds 3
Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -match 'VID_05C6' } | Select-Object Status,Class,FriendlyName,InstanceId | Format-List | Out-String -Width 200
Write-Output "=== COM ports ==="
[System.IO.Ports.SerialPort]::GetPortNames()
