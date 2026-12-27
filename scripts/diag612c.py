import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.5.1', username='user', password='1', timeout=15, look_for_keys=False, allow_agent=False)
cmds = [
 "systemctl is-active hostapd dnsmasq-hotspot systemd-networkd",
 "systemctl status hostapd --no-pager -l | head -14",
 "journalctl -u rmtfs --no-pager -n 15",
 "iw dev 2>&1 | head -30",
 "ip -br addr show wlan0",
 "systemctl status dnsmasq-hotspot --no-pager | head -8",
]
for cmd in cmds:
    print('$ ' + cmd)
    si, so, se = c.exec_command('echo 1 | sudo -S sh -c ' + repr(cmd), timeout=60)
    out = so.read().decode('utf-8', 'replace'); err = se.read().decode('utf-8', 'replace')
    print(out.strip())
    e = '\n'.join(l for l in err.splitlines() if 'password' not in l.lower())
    if e.strip(): print('[err]', e.strip())
    print('-' * 60)
c.close()
