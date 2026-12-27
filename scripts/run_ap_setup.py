import paramiko
c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.5.1', username='user', password='1', timeout=20, look_for_keys=False, allow_agent=False)
sftp=c.open_sftp(); sftp.put('setup_ap.sh','/tmp/setup_ap.sh'); sftp.close()
def run(cmd, timeout=120):
    si,so,se=c.exec_command(cmd, timeout=timeout)
    out=so.read().decode('utf8','replace'); err=se.read().decode('utf8','replace')
    print(out[-3000:])
    if err.strip(): print('ERR:', err.strip()[-800:])
run("nmcli device set wlan0 managed no 2>&1; nmcli con delete testap 2>&1 | tail -1")
run("echo 1 | sudo -S bash /tmp/setup_ap.sh 2>&1 | tail -15")
run("sleep 5; ip -br addr show wlan0; echo ---; echo 1 | sudo -S systemctl is-active hostapd dnsmasq systemd-networkd 2>&1; echo ---; echo 1 | sudo -S journalctl -u hostapd -n 12 --no-pager 2>&1 | tail -10; echo ---; echo 1 | sudo -S cat /run/hostapd/wlan0 2>/dev/null | head -5")
c.close()
