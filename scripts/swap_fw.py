import paramiko, sys, time
host='192.168.2.163'; user='user'; pw='1'

def run(cmd, timeout=90):
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
    si, so, se = c.exec_command(cmd, timeout=timeout)
    out = so.read().decode('utf8','replace'); err = se.read().decode('utf8','replace')
    rc = so.channel.recv_exit_status()
    c.close()
    return out, err, rc

# 1) 停止 ModemManager，替换固件
script = r'''
set -e
sudo systemctl stop ModemManager || true
for f in /tmp/a44fw_modem.*; do
  base=$(basename "$f" | sed 's/^a44fw_//')
  sudo cp -f "$f" "/usr/lib/firmware/$base"
done
sudo cp -f /tmp/a44fw_mba.mbn /usr/lib/firmware/mba.mbn
sync
echo "=== installed ==="
md5sum /usr/lib/firmware/modem.b17 /usr/lib/firmware/modem.mdt /usr/lib/firmware/mba.mbn
echo "=== backup still present ==="
md5sum /tmp/fw_backup/modem.b17 /tmp/fw_backup/modem.mdt /tmp/fw_backup/mba.mbn
'''
out, err, rc = run(script, 120)
print(out); print('ERR:', err); print('RC=', rc)
if rc != 0:
    sys.exit(1)

# 2) 重启
print('=== rebooting ===')
try:
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
    c.exec_command('sudo reboot', timeout=10)
    c.close()
except Exception as e:
    print('reboot conn closed:', type(e).__name__, e)
