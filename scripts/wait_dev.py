import paramiko, time, sys
host='192.168.2.163'; user='user'; pw='1'
t0=time.time()
ok=False
while time.time()-t0 < 150:
    try:
        c = paramiko.SSHClient()
        c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        c.connect(host, username=user, password=pw, timeout=5, look_for_keys=False, allow_agent=False)
        si, so, se = c.exec_command('uptime', timeout=10)
        print('up after %.0fs:' % (time.time()-t0), so.read().decode().strip())
        c.close(); ok=True; break
    except Exception as e:
        time.sleep(3)
if not ok:
    print('device not reachable after 150s'); sys.exit(1)
# 等 Modem 初始化
time.sleep(20)
c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
cmd = r'''sudo dmesg | grep -i -E 'remoteproc1|q6v5|mba|mpss|wwan0' | tail -20; echo ===MMCLI; mmcli -m any 2>&1 | grep -E 'firmware revision|state|failed reason|Bands|supported:|current:|eutran|3GPP|imei|operator' | head -30; echo ===QMI; sudo qmicli -d /dev/wwan0qmi0 --dms-get-band-capabilities 2>&1 | head -10; echo ===SIM; sudo qmicli -d /dev/wwan0qmi0 --uim-get-card-status 2>&1 | head -12'''
si, so, se = c.exec_command(cmd, timeout=60)
print(so.read().decode('utf8','replace'))
print('ERR:', se.read().decode('utf8','replace'))
c.close()
