import paramiko, sys, time
host='192.168.5.1'; user='user'; pw='1'
c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(host, username=user, password=pw, timeout=20, look_for_keys=False, allow_agent=False)
sftp=c.open_sftp()
t0=time.time()
sftp.put('fw_old.tar.gz', '/tmp/fw_old.tar.gz', callback=lambda a,b: None)
sftp.close()
print('uploaded in', round(time.time()-t0,1), 's')
def run(cmd):
    si,so,se=c.exec_command(cmd, timeout=180)
    out=so.read().decode('utf8','replace'); err=se.read().decode('utf8','replace')
    print(out.strip()); 
    if err.strip(): print('ERR:', err.strip()[:400])
run("sudo -S mkdir -p /tmp/fw && cd /tmp/fw && sudo -S tar xzf /tmp/fw_old.tar.gz <<< '1'")
run("echo 1 | sudo -S cp -rn /tmp/fw/. /lib/firmware/ && ls /lib/firmware | head -50")
run("echo 1 | sudo -S sh -c 'chown -R root:root /lib/firmware; chmod -R a+rX /lib/firmware'; ls /lib/firmware/wlan/prima /lib/firmware/qcom 2>&1 | head")
c.close()
