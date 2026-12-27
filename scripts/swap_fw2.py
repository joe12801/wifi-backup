import paramiko, sys, time
host='192.168.2.163'; user='user'; pw='1'
tag = sys.argv[1]  # 例如 c1fw
def run(cmd, timeout=90):
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
    si, so, se = c.exec_command(cmd, timeout=timeout)
    out = so.read().decode('utf8','replace'); err = se.read().decode('utf8','replace')
    rc = so.channel.recv_exit_status(); c.close()
    return out, err, rc
script = f'''
set -e
sudo systemctl stop ModemManager || true
ls /tmp/{tag}_modem.* /tmp/{tag}_mba.mbn >/dev/null
for f in /tmp/{tag}_modem.*; do
  base=$(basename "$f" | sed "s/^{tag}_//")
  sudo cp -f "$f" "/usr/lib/firmware/$base"
done
sudo cp -f /tmp/{tag}_mba.mbn /usr/lib/firmware/mba.mbn
sync
md5sum /usr/lib/firmware/modem.b17 /usr/lib/firmware/modem.mdt /usr/lib/firmware/mba.mbn
'''
out, err, rc = run(script, 120)
print(out); print('ERR:', err); print('RC=', rc)
if rc != 0: sys.exit(1)
print('=== rebooting ===')
try:
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
    c.exec_command('sudo reboot', timeout=10); c.close()
except Exception as e:
    print('reboot:', type(e).__name__)
