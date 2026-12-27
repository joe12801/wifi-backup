import shutil, hashlib, os, zipfile, subprocess, time, sys

REL = 'build612/rel'
STAGE = 'build612/stage'
REPO = 'C:/Users/Administrator/WorkBuddy/2026-12-21-13-44-57/gh/openstick-debian/scripts'

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while True:
            b = f.read(8 << 20)
            if not b: break
            h.update(b)
    return h.hexdigest()

print('copy images...', flush=True)
shutil.copyfile('fix2/rootfs.img', f'{REL}/rootfs.img')
shutil.copyfile('boot1k.img', f'{REL}/boot.img')
for n in ['flash.py', 'flash-edl.sh', 'flash-edl.bat']:
    shutil.copyfile(f'{REPO}/{n}', f'{STAGE}/{n}')

print('sparsify rootfs...', flush=True)
subprocess.run([sys.executable, 'sparsify.py', f'{REL}/rootfs.img', f'{REL}/rootfs.bin'], check=True)
print('sparsify boot...', flush=True)
subprocess.run([sys.executable, 'sparsify.py', f'{REL}/boot.img', f'{REL}/boot.bin'], check=True)

print('hashing...', flush=True)
zip_files = ['README.txt', 'aboot.mbn', 'boot.img', 'flash-edl.bat', 'flash-edl.sh', 'flash.py',
             'hyp.mbn', 'rootfs.img', 'rpm.mbn', 'sbl1.mbn', 'tz.mbn']
sums = []
for n in zip_files:
    p = f'{STAGE}/{n}' if n in ('README.txt', 'flash-edl.bat', 'flash-edl.sh', 'flash.py') else f'{REL}/{n}'
    h = sha256(p)
    sums.append(f'{h} *{n}')
    print('  ', n, h, flush=True)
open(f'{STAGE}/sha256sums.txt', 'w', newline='\n').write('\n'.join(sums) + '\n')

sparse_files = ['rootfs.bin', 'aboot.mbn', 'boot.bin', 'hyp.mbn', 'rpm.mbn', 'sbl1.mbn', 'tz.mbn', 'gpt_both0.bin']
ssums = []
for n in sparse_files:
    h = sha256(f'{REL}/{n}')
    ssums.append(f'{h} *{n}')
    print('  ', n, h, flush=True)
open(f'{REL}/sha256sums.txt', 'w', newline='\n').write('\n'.join(ssums) + '\n')

print('zipping...', flush=True)
zpath = 'build612/openstick-debian-13.8-6.12.1-ufi003.zip'
if os.path.exists(zpath): os.remove(zpath)
t0 = time.time()
with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for n in zip_files + ['sha256sums.txt']:
        p = f'{STAGE}/{n}' if n in ('README.txt', 'flash-edl.bat', 'flash-edl.sh', 'flash.py', 'sha256sums.txt') else f'{REL}/{n}'
        z.write(p, n)
print(f'zip done {os.path.getsize(zpath)} bytes in {time.time()-t0:.1f}s', flush=True)
print('ZIP_SHA256', sha256(zpath), flush=True)
