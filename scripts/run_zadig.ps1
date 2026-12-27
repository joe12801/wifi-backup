$ErrorActionPreference = 'Stop'
$dir = "C:\Users\Administrator\WorkBuddy\2026-12-21-13-44-57\edl-work\edl\Drivers\Windows"
$exe = Join-Path $dir 'zadig-2.8.exe'

# 1) zadig.ini：全量列表 + 安装成功后自动关闭 + 关闭证书告警
$ini = @"
[general]
advanced_mode=true
exit_on_success=true
log_level=0
[device]
list_all=true
trim_whitespaces=true
[security]
disable_cert_install_warning=true
"@
[IO.File]::WriteAllText((Join-Path $dir 'zadig.ini'), $ini, [Text.Encoding]::ASCII)

Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;

public class ZUIA {
    public delegate bool EnumProc(IntPtr h, IntPtr l);
    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc cb, IntPtr l);
    [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr p, EnumProc cb, IntPtr l);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder sb, int max);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder sb, int max);
    [DllImport("user32.dll")] static extern int GetDlgCtrlID(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetDlgItem(IntPtr h, int id);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, uint msg, IntPtr w, StringBuilder l);
    [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
    [DllImport("user32.dll")] public static extern bool IsWindowEnabled(IntPtr h);

    public static string Title(IntPtr h) { var sb = new StringBuilder(512); GetWindowText(h, sb, 512); return sb.ToString(); }
    public static string Cls(IntPtr h) { var sb = new StringBuilder(256); GetClassName(h, sb, 256); return sb.ToString(); }
    public static List<IntPtr> WindowsOfPid(uint pid) {
        var list = new List<IntPtr>();
        EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); if (p == pid) list.Add(h); return true; }, IntPtr.Zero);
        return list;
    }
    public static string Text(IntPtr h) { var sb = new StringBuilder(65536); SendMessage(h, 0x000D, (IntPtr)65536, sb); return sb.ToString(); }
    public static List<string> ComboItems(IntPtr combo) {
        var list = new List<string>();
        int n = (int)SendMessage(combo, 0x0146, IntPtr.Zero, IntPtr.Zero);
        for (int i = 0; i < n; i++) { var sb = new StringBuilder(1024); SendMessage(combo, 0x0148, (IntPtr)i, sb); list.Add(sb.ToString()); }
        return list;
    }
    public static void SelectCombo(IntPtr dlg, IntPtr combo, int idx) {
        SendMessage(combo, 0x014E, (IntPtr)idx, IntPtr.Zero);
        SendMessage(dlg, 0x0111, (IntPtr)((1 << 16) | 1001), combo);
    }
    public static void ClickButton(IntPtr btn) {
        PostMessage(btn, 0x00F5, IntPtr.Zero, IntPtr.Zero);
    }
    public static string ChildTexts(IntPtr parent) {
        var sb = new StringBuilder();
        EnumChildWindows(parent, (h, l) => {
            var t = Title(h); var c = Cls(h);
            if (t.Length > 0) sb.AppendFormat("[{0}|id={1}] {2}; ", c, GetDlgCtrlID(h), t.Replace("\n", " | ").Replace("\r", ""));
            return true;
        }, IntPtr.Zero);
        return sb.ToString();
    }
}
"@

Get-Process zadig* -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue

$p = Start-Process -FilePath $exe -WorkingDirectory $dir -PassThru
Write-Output "started pid=$($p.Id)"

$dlg = [IntPtr]::Zero
for ($i = 0; $i -lt 40 -and $dlg -eq [IntPtr]::Zero; $i++) {
    Start-Sleep -Milliseconds 500
    foreach ($w in [ZUIA]::WindowsOfPid([uint32]$p.Id)) {
        if ([ZUIA]::Title($w) -match 'Zadig') { $dlg = $w; break }
    }
}
if ($dlg -eq [IntPtr]::Zero) { Write-Output "FAIL: main dialog not found"; exit 1 }
Write-Output "main window: '$([ZUIA]::Title($dlg))'"

Start-Sleep -Seconds 2
$combo = [ZUIA]::GetDlgItem($dlg, 1001)
$items = [ZUIA]::ComboItems($combo)
Write-Output "device count: $($items.Count)"
for ($i = 0; $i -lt $items.Count; $i++) { Write-Output ("  [{0}] {1}" -f $i, $items[$i]) }

$idx = -1
for ($i = 0; $i -lt $items.Count; $i++) { if ($items[$i] -match 'QHSUSB|9008|QDLoader') { $idx = $i; break } }
if ($idx -lt 0) { Write-Output 'FAIL: 9008 device not in list'; exit 1 }
Write-Output "selecting index $idx : $($items[$idx])"
[ZUIA]::SelectCombo($dlg, $combo, $idx)
Start-Sleep -Seconds 1

$drv    = [ZUIA]::Text([ZUIA]::GetDlgItem($dlg, 1008))
$target = [ZUIA]::Text([ZUIA]::GetDlgItem($dlg, 1011))
$vid    = [ZUIA]::Text([ZUIA]::GetDlgItem($dlg, 1002))
$pidv   = [ZUIA]::Text([ZUIA]::GetDlgItem($dlg, 1003))
$btn    = [ZUIA]::GetDlgItem($dlg, 1009)
$btnTxt = [ZUIA]::Text($btn)
Write-Output "VID=$vid PID=$pidv current-driver='$drv' target='$target' button='$btnTxt' enabled=$([ZUIA]::IsWindowEnabled($btn))"
if ($vid -notmatch '05C6' -or $pidv -notmatch '9008') { Write-Output "FAIL: not 05C6:9008"; exit 1 }
if (-not [ZUIA]::IsWindowEnabled($btn)) { Write-Output 'FAIL: install button disabled'; exit 1 }

[ZUIA]::ClickButton($btn)
Write-Output 'clicked Replace Driver, waiting...'

$deadline = (Get-Date).AddSeconds(120)
$seen = @{}
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Milliseconds 300
    if ($p.HasExited) { Write-Output 'zadig exited'; break }
    foreach ($w in [ZUIA]::WindowsOfPid([uint32]$p.Id)) {
        if ($w -eq $dlg -or $seen.ContainsKey($w)) { continue }
        $t = [ZUIA]::Title($w)
        $c = [ZUIA]::Cls($w)
        if ($c -eq '#32770' -and $t -ne '') {
            $seen[$w] = $true
            Write-Output "DIALOG [$t]: $([ZUIA]::ChildTexts($w))"
            $ok = [ZUIA]::GetDlgItem($w, 1)
            if ($ok -ne [IntPtr]::Zero) { [ZUIA]::PostMessage($ok, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero); Write-Output '  -> clicked IDOK' }
        }
    }
}

$log = ''
try { if (-not $p.HasExited) { $log = [ZUIA]::Text([ZUIA]::GetDlgItem($dlg, 1004)) } } catch {}
if ($log.Length -gt 3000) { $log = $log.Substring($log.Length - 3000) }
Write-Output "=== ZADIG LOG TAIL ==="
Write-Output $log
if (-not $p.HasExited) { try { $p.Kill() } catch {}; Write-Output 'killed zadig' }
