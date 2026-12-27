import os, shutil, subprocess, sys

ROOT = 'jz01/rootfs_fix.img'
DBG = 'tools/cyg/usr/sbin/debugfs.exe'
E2F = 'tools/cyg/usr/sbin/e2fsck.exe'
FW = 'fw_old'; FWROOT = '/usr/lib/firmware'
ST = 'build612/stage'

if not os.path.exists(ROOT):
    shutil.copyfile('jz01/rootfs.raw', ROOT)
    print('copied base ->', ROOT)

# normalize stage text files to LF (only the ones we use)
for f in ['openstick-hotspot.sh','grow-rootfs.service','dnsmasq-hotspot.service','hostapd.conf','99-unmanage-wlan0.conf','10-wlan0.network','hotspot.conf','99-hotspot.conf']:
    p = os.path.join(ST, f)
    d = open(p, 'rb').read().replace(b'\r\n', b'\n')
    open(p, 'wb').write(d)

r = subprocess.run([E2F, '-fy', ROOT], capture_output=True, text=True)
print('e2fsck fix:', (r.stdout + r.stderr).strip().splitlines()[-1])

dirs, files = [], []
for dp, dn, fn in os.walk(FW):
    rel = os.path.relpath(dp, FW).replace('\\', '/')
    if rel != '.':
        dirs.append(rel)
    for f in sorted(fn):
        files.append(((rel + '/' + f) if rel != '.' else f))
dirs.sort(); files.sort()

s1 = []
for d in dirs:
    s1.append(f'mkdir {FWROOT}/{d}')
s1.append('mkdir /etc/dnsmasq.d')

by_dir = {}
for f in files:
    dd, name = (f.rsplit('/', 1) if '/' in f else ('', f))
    by_dir.setdefault(dd, []).append((f, name))
for dd, lst in sorted(by_dir.items()):
    s1.append(f'cd {FWROOT}/{dd}' if dd else f'cd {FWROOT}')
    for f, name in lst:
        s1.append(f'write {FW}/{f} {name}')

stage_targets = [
    (ST + '/openstick-hotspot.sh', '/usr/local/sbin', 'openstick-hotspot.sh'),
    (ST + '/grow-rootfs.service', '/etc/systemd/system', 'grow-rootfs.service'),
    (ST + '/dnsmasq-hotspot.service', '/etc/systemd/system', 'dnsmasq-hotspot.service'),
    (ST + '/hostapd.conf', '/etc/hostapd', 'hostapd.conf'),
    (ST + '/99-unmanage-wlan0.conf', '/etc/NetworkManager/conf.d', '99-unmanage-wlan0.conf'),
    (ST + '/10-wlan0.network', '/etc/systemd/network', '10-wlan0.network'),
    (ST + '/hotspot.conf', '/etc/dnsmasq.d', 'hotspot.conf'),
    (ST + '/99-hotspot.conf', '/etc/sysctl.d', '99-hotspot.conf'),
]
for src, d, name in stage_targets:
    s1.append(f'cd {d}')
    s1.append(f'write {src} {name}')

s1 += [
    'cd /etc/systemd/system/multi-user.target.wants',
    'symlink grow-rootfs.service /etc/systemd/system/grow-rootfs.service',
    'symlink dnsmasq-hotspot.service /etc/systemd/system/dnsmasq-hotspot.service',
    'symlink systemd-networkd.service /usr/lib/systemd/system/systemd-networkd.service',
]
open('jz01/inject1.cmd', 'w', newline='\n').write('\n'.join(s1) + '\n')
r = subprocess.run([DBG, '-w', '-f', 'jz01/inject1.cmd', ROOT], capture_output=True, text=True)
out = r.stdout + r.stderr
bad = [l for l in out.splitlines() if ('error' in l.lower() or 'not found' in l.lower() or 'Ext2' in l or 'could not' in l.lower() or 'while ' in l.lower() or 'exists' in l.lower())]
print('pass1 rc', r.returncode, 'bad', len(bad)); print('\n'.join(bad[:15]))

s2 = []
for d in dirs:
    p = f'{FWROOT}/{d}'
    s2 += [f'sif {p} mode 040755', f'sif {p} uid 0', f'sif {p} gid 0']
s2 += ['sif /etc/dnsmasq.d mode 040755', 'sif /etc/dnsmasq.d uid 0', 'sif /etc/dnsmasq.d gid 0']
for f in files:
    p = f'{FWROOT}/{f}'
    s2 += [f'sif {p} mode 0100644', f'sif {p} uid 0', f'sif {p} gid 0']
modes = {
    '/usr/local/sbin/openstick-hotspot.sh': '0100755',
    '/etc/systemd/system/grow-rootfs.service': '0100644',
    '/etc/systemd/system/dnsmasq-hotspot.service': '0100644',
    '/etc/hostapd/hostapd.conf': '0100644',
    '/etc/NetworkManager/conf.d/99-unmanage-wlan0.conf': '0100644',
    '/etc/systemd/network/10-wlan0.network': '0100644',
    '/etc/dnsmasq.d/hotspot.conf': '0100644',
    '/etc/sysctl.d/99-hotspot.conf': '0100644',
}
for p, m in modes.items():
    s2 += [f'sif {p} mode {m}', f'sif {p} uid 0', f'sif {p} gid 0']
open('jz01/inject2.cmd', 'w', newline='\n').write('\n'.join(s2) + '\n')
r = subprocess.run([DBG, '-w', '-f', 'jz01/inject2.cmd', ROOT], capture_output=True, text=True)
out2 = r.stdout + r.stderr
bad2 = [l for l in out2.splitlines() if ('error' in l.lower() or 'not found' in l.lower() or 'Ext2' in l or 'could not' in l.lower() or 'while ' in l.lower())]
print('pass2 rc', r.returncode, 'bad', len(bad2)); print('\n'.join(bad2[:15]))

r = subprocess.run([E2F, '-fn', ROOT], capture_output=True, text=True)
print('e2fsck check rc', r.returncode); print((r.stdout + r.stderr).strip()[-300:])
