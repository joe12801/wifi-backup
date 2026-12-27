import os, shutil, subprocess, sys, re

ROOT = 'build/rootfs.raw'
DBG = 'tools/cyg/usr/sbin/debugfs.exe'
E2F = 'tools/cyg/usr/sbin/e2fsck.exe'
FW = 'fw_old'; FWROOT = '/usr/lib/firmware'

shutil.copyfile('newpkg/rootfs.raw', ROOT)
r = subprocess.run([E2F,'-fy',ROOT], capture_output=True, text=True)
print('e2fsck fix:', (r.stdout+r.stderr).strip().splitlines()[-1])

dirs, files = [], []
for dp, dn, fn in os.walk(FW):
    rel = os.path.relpath(dp, FW).replace('\\','/')
    if rel != '.':
        dirs.append(rel)
    for f in sorted(fn):
        files.append(((rel + '/' + f) if rel != '.' else f))
dirs.sort(); files.sort()

s1 = []
for d in dirs:
    s1.append(f'mkdir {FWROOT}/{d}')
# group files by dir
by_dir = {}
for f in files:
    dd, name = (f.rsplit('/',1) if '/' in f else ('', f))
    by_dir.setdefault(dd, []).append((f, name))
for dd, lst in sorted(by_dir.items()):
    s1.append(f'cd {FWROOT}/{dd}' if dd else f'cd {FWROOT}')
    for f, name in lst:
        s1.append(f'write {FW}/{f} {name}')
s1 += [
    'cd /usr/local/sbin', 'write build/stage/openstick-hotspot.sh openstick-hotspot.sh',
    'cd /etc/systemd/system', 'write build/stage/grow-rootfs.service grow-rootfs.service',
    'cd /etc/systemd/system/multi-user.target.wants', 'symlink grow-rootfs.service /etc/systemd/system/grow-rootfs.service',
]
open('build/inject1.cmd','w',newline='\n').write('\n'.join(s1)+'\n')
r = subprocess.run([DBG,'-w','-f','build/inject1.cmd',ROOT], capture_output=True, text=True)
out = r.stdout + r.stderr
bad = [l for l in out.splitlines() if ('error' in l.lower() or 'not found' in l.lower() or 'Ext2' in l or 'could not' in l.lower() or 'while ' in l.lower())]
print('pass1 rc', r.returncode, 'bad', len(bad)); print('\n'.join(bad[:10]))

s2 = []
for d in dirs:
    p = f'{FWROOT}/{d}'
    s2 += [f'sif {p} mode 040755', f'sif {p} uid 0', f'sif {p} gid 0']
for f in files:
    p = f'{FWROOT}/{f}'
    s2 += [f'sif {p} mode 0100644', f'sif {p} uid 0', f'sif {p} gid 0']
for p, m in [('/usr/local/sbin/openstick-hotspot.sh','0100755'), ('/etc/systemd/system/grow-rootfs.service','0100644')]:
    s2 += [f'sif {p} mode {m}', f'sif {p} uid 0', f'sif {p} gid 0']
open('build/inject2.cmd','w',newline='\n').write('\n'.join(s2)+'\n')
r = subprocess.run([DBG,'-w','-f','build/inject2.cmd',ROOT], capture_output=True, text=True)
out2 = r.stdout + r.stderr
bad2 = [l for l in out2.splitlines() if ('error' in l.lower() or 'not found' in l.lower() or 'Ext2' in l or 'could not' in l.lower() or 'while ' in l.lower())]
print('pass2 rc', r.returncode, 'bad', len(bad2)); print('\n'.join(bad2[:10]))

r = subprocess.run([E2F,'-fn',ROOT], capture_output=True, text=True)
print('e2fsck check rc', r.returncode); print((r.stdout+r.stderr).strip()[-500:])
