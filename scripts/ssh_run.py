import sys, paramiko
host = '192.168.5.1'; user = 'user'; pw = '1'
cmd = sys.argv[1] if len(sys.argv) > 1 else 'cat /etc/os-release; uname -a'
c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
si, so, se = c.exec_command(cmd, timeout=60)
out = so.read().decode('utf8', 'replace'); err = se.read().decode('utf8', 'replace')
print(out)
if err.strip(): print('STDERR:', err)
print('RC=', so.channel.recv_exit_status())
c.close()
