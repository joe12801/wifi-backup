import paramiko, os, time, sys
host='192.168.2.163'; user='user'; pw='1'
src = sys.argv[1] if len(sys.argv) > 1 else 'nv_dump'
files = ['modemst1.bin','modemst2.bin','fsg.bin']
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
sftp = c.open_sftp()
for f in files:
    sftp.put(os.path.join(src, f), '/tmp/nv_new_' + f)
    print('uploaded', f, os.path.getsize(os.path.join(src, f)))
sftp.close()
cmd = "echo 1 | sudo -S sh -c 'systemctl stop ModemManager; sleep 1; dd if=/tmp/nv_new_modemst1.bin of=/dev/disk/by-partlabel/modemst1 bs=1M conv=fsync 2>&1; dd if=/tmp/nv_new_modemst2.bin of=/dev/disk/by-partlabel/modemst2 bs=1M conv=fsync 2>&1; dd if=/tmp/nv_new_fsg.bin of=/dev/disk/by-partlabel/fsg bs=1M conv=fsync 2>&1; sync; reboot'"
si, so, se = c.exec_command(cmd, timeout=60)
print(so.read().decode('utf8','replace'))
print(se.read().decode('utf8','replace'))
c.close()
print('reboot sent')
