import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.5.1', username='user', password='1', timeout=15, look_for_keys=False, allow_agent=False)
cmds = [
 "ls -l /lib/modules/6.12.1-msm8916/modules.alias /lib/modules/6.12.1-msm8916/modules.dep /lib/modules/6.12.1-msm8916/*.bin",
 "systemctl status openstick-depmod.service --no-pager -l | head -12",
 "cat /sys/bus/platform/devices/*remoteproc*/modalias 2>&1",
 "modprobe --show-depends wcn36xx 2>&1 | head",
 "modprobe qcom_wcnss_pil 2>&1; echo rc=$?",
 "modprobe wcn36xx 2>&1; echo rc=$?",
 "lsmod | grep -Ei 'wcn|q6v5|mac80211|mdt'",
 "dmesg | grep -Ei 'wcn|pronto|remoteproc|q6v5|wlan|smd' | tail -25",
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
