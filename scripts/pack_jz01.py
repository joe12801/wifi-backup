import hashlib, os, shutil, subprocess, sys, time, zipfile

REL = 'build_jz01/rel'
STAGE = 'build_jz01/stage'


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while True:
            b = f.read(8 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


# 0) 确认 stage 里脚本齐备，补 fastboot.exe（前面已放）
for n in ['flash.py', 'flash-edl.sh', 'flash-edl.bat', 'README.txt', 'fastboot.exe']:
    p = f'{STAGE}/{n}'
    assert os.path.isfile(p), f'missing stage file {p}'

# 1) 包内 ZIP 用 sha256sums.txt（仅列 ZIP 内文件）
zip_files = ['README.txt', 'aboot.mbn', 'boot.img', 'fastboot.exe', 'flash-edl.bat', 'flash-edl.sh',
             'flash.py', 'gpt_both0.bin', 'hyp.mbn', 'rootfs.img', 'rpm.mbn', 'sbl1.mbn', 'tz.mbn']
sums = []
for n in zip_files:
    p = f'{STAGE}/{n}' if n in ('README.txt', 'flash-edl.bat', 'flash-edl.sh', 'flash.py', 'fastboot.exe') else f'{REL}/{n}'
    h = sha256(p)
    sums.append(f'{h} *{n}')
    print('  ', n, h, flush=True)
open(f'{STAGE}/sha256sums.txt', 'w', newline='\n').write('\n'.join(sums) + '\n')

# 2) 单独发布文件 sha256sums.txt（Release 资产）
sparse_files = ['rootfs.bin', 'boot.bin', 'aboot.mbn', 'hyp.mbn', 'rpm.mbn', 'sbl1.mbn', 'tz.mbn', 'gpt_both0.bin']
ssums = []
for n in sparse_files:
    h = sha256(f'{REL}/{n}')
    ssums.append(f'{h} *{n}')
    print('  ', n, h, flush=True)
open(f'{REL}/sha256sums.txt', 'w', newline='\n').write('\n'.join(ssums) + '\n')

# 3) 打 ZIP
zpath = 'build_jz01/openstick-debian-13.8-6.12.1-jz01.zip'
if os.path.exists(zpath):
    os.remove(zpath)
print('zipping...', flush=True)
t0 = time.time()
with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for n in zip_files + ['sha256sums.txt']:
        p = f'{STAGE}/{n}' if n in ('README.txt', 'flash-edl.bat', 'flash-edl.sh', 'flash.py', 'fastboot.exe', 'sha256sums.txt') else f'{REL}/{n}'
        z.write(p, n)
print(f'zip done {os.path.getsize(zpath)} bytes in {time.time()-t0:.1f}s', flush=True)
print('ZIP_SHA256', sha256(zpath), flush=True)
