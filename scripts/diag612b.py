import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.5.1', username='user', password='1', timeout=15, look_for_keys=False, allow_agent=False)
cmds = [
 "dmesg | tail -30",
 "ip -br link; ls /sys/class/net",
 "journalctl -b --no-pager | grep -Ei 'modalias|kmod|module|udev' | head -40",
 "lsmod",
]
for cmd in cmds:
    print('$ ' + cmd)
    si, so, se = c.exec_command('echo 1 | sudo -S sh -c ' + repr(cmd), timeout=60)
    out = so.read().decode('utf-8', 'replace'); err = se.read().decode('utf-8', 'replace')
    print(out.strip())
    e = '\n'.join(l for l in err.splitlines() if 'password' not in l.lower() and 'insufficient permissions' not in l.lower())
    if e.strip(): print('[err]', e.strip())
    print('-' * 60)
c.close()
