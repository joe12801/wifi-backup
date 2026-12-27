import paramiko, time
c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.5.1', username='user', password='1', timeout=20, look_for_keys=False, allow_agent=False)
def run(cmd, timeout=180):
    si,so,se=c.exec_command(cmd, timeout=timeout)
    out=so.read().decode('utf8','replace'); err=se.read().decode('utf8','replace')
    print(out.strip())
    if err.strip(): print('ERR:', err.strip()[:500])
    return out
run("ldconfig -p | grep -E 'libnl-3\\.so|libnl-genl|libnl-route|libssl\\.so\\.3'")
sftp=c.open_sftp(); sftp.put('hostapd.deb','/tmp/hostapd.deb'); sftp.close()
run("echo 1 | sudo -S dpkg -i /tmp/hostapd.deb 2>&1 | tail -8")
run("which hostapd; hostapd -v 2>&1 | head -1")
c.close()
