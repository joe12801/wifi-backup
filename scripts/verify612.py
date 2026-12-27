import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.5.1', username='user', password='1', timeout=20, look_for_keys=False, allow_agent=False)
cmds = [
 "uname -r; cat /etc/os-release | grep PRETTY",
 "df -h / | tail -1",
 "systemctl is-active usb-gadget.service hostapd dnsmasq-hotspot systemd-networkd openstick-depmod.service",
 "systemctl --failed --no-pager",
 "ip -br addr",
 "lsmod | grep -Ei 'wcn|mac80211|q6v5|btqcom'",
 "hostapd_cli -i wlan0 status 2>&1 | head -12 || true",
 "journalctl -b --no-pager | grep -Ei 'ordering cycle|remoteproc0|wlan0' | head -12",
 "cat /proc/uptime",
]
for cmd in cmds:
    print('$ ' + cmd)
    si, so, se = c.exec_command('echo 1 | sudo -S sh -c ' + repr(cmd), timeout=60)
    out = so.read().decode('utf-8', 'replace')
    print(out.strip())
    print('-' * 50)
c.close()
