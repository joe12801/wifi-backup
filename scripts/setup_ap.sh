#!/bin/bash
set -x
# 1. NM 不再管理 wlan0
mkdir -p /etc/NetworkManager/conf.d
cat > /etc/NetworkManager/conf.d/99-unmanage-wlan0.conf <<'CFG'
[keyfile]
unmanaged-devices=interface-name:wlan0
CFG

# 2. hostapd 配置
mkdir -p /etc/hostapd
cat > /etc/hostapd/hostapd.conf <<'CFG'
interface=wlan0
driver=nl80211
ctrl_interface=/run/hostapd
ssid=Openstick
country_code=CN
hw_mode=g
channel=6
ieee80211n=1
wmm_enabled=1
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_passphrase=openstick
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP
CFG

# 3. wlan0 静态 IP 192.168.4.1/24（systemd-networkd）
mkdir -p /etc/systemd/network
cat > /etc/systemd/network/10-wlan0.network <<'CFG'
[Match]
Name=wlan0

[Network]
Address=192.168.4.1/24
ConfigureWithoutCarrier=yes
LinkLocalAddressing=no
IPv6AcceptRA=no
CFG

# 4. dnsmasq DHCP for wlan0
mkdir -p /etc/dnsmasq.d
cat > /etc/dnsmasq.d/hotspot.conf <<'CFG'
interface=wlan0
bind-dynamic
dhcp-range=192.168.4.10,192.168.4.200,255.255.255.0,24h
dhcp-option=option:router,192.168.4.1
dhcp-option=option:dns-server,192.168.4.1
CFG

# 5. ip forward
echo 'net.ipv4.ip_forward=1' > /etc/sysctl.d/99-hotspot.conf
sysctl -q -w net.ipv4.ip_forward=1

# 6. 解除 hostapd mask 并启动
rm -f /etc/systemd/system/hostapd.service
systemctl daemon-reload
systemctl enable systemd-networkd >/dev/null 2>&1
systemctl enable hostapd >/dev/null 2>&1
systemctl restart systemd-networkd
systemctl restart hostapd
systemctl restart dnsmasq
