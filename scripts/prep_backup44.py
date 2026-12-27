import os, sys, time, hashlib, struct, uuid

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, 'backup_android44')
SRC = os.path.join(D, 'orig_fw.bin')
EXPECT = 3867148288

size = os.path.getsize(SRC)
print('size', size, 'match', size == EXPECT, flush=True)
assert size == EXPECT

f = open(SRC, 'rb')
head = f.read(1024 * 1024)
f.seek(396384 * 512)
boothead = f.read(16)
f.seek(size - 512 * 34)
tail = f.read(512 * 36)
f.close()
print('gpt1', head[512:520], flush=True)
print('boothead', boothead, flush=True)
print('gpt2off', tail.find(b'EFI PART'), flush=True)

ent_lba, num, esz = struct.unpack_from('<QII', head, 512 + 72)
alt, firstu, lastu = struct.unpack_from('<QQQ', head, 512 + 32)
ents = head[ent_lba * 512: ent_lba * 512 + num * esz]
parts = []
for i in range(num):
    e = ents[i * esz:(i + 1) * esz]
    if e[:16] == b'\0' * 16:
        continue
    fi, la = struct.unpack_from('<QQ', e, 32)
    nm = e[56:128].decode('utf-16le').rstrip('\0')
    ug = str(uuid.UUID(bytes_le=e[16:32]))
    parts.append((fi, la, nm, ug))
parts.sort()
lines = []
lines.append('# Android 4.4 UFI-001C-LOCAL full eMMC backup GPT')
lines.append('# disk: {} bytes 0x{:08x}  {} sectors'.format(size, size, size // 512))
lines.append('# first_usable={} last_usable={} alt_lba={}'.format(firstu, lastu, alt))
for fi, la, nm, ug in parts:
    nbytes = (la - fi + 1) * 512
    lines.append('{:12s} first={:9d} last={:9d} off=0x{:09x} bytes={:12d} uniq={}'.format(nm, fi, la, fi * 512, nbytes, ug))
open(os.path.join(D, 'gpt.txt'), 'w').write('\n'.join(lines) + '\n')
print('gpt.txt ok', len(parts), flush=True)

half = size // 2
hashes = []
fin = open(SRC, 'rb')
for idx in (1, 2):
    pp = SRC + '.00%d' % idx
    want = half if idx == 1 else size - half
    h = hashlib.sha256()
    fout = open(pp, 'wb')
    left = want
    while left > 0:
        b = fin.read(min(8 * 1024 * 1024, left))
        if not b:
            break
        fout.write(b)
        h.update(b)
        left -= len(b)
    fout.close()
    print('part', idx, want - left, h.hexdigest(), flush=True)
    hashes.append((os.path.basename(pp), h.hexdigest()))
fin.close()

h = hashlib.sha256()
with open(SRC, 'rb') as f:
    while True:
        b = f.read(8 * 1024 * 1024)
        if not b:
            break
        h.update(b)
print('whole', h.hexdigest(), flush=True)
hashes.append(('orig_fw.bin', h.hexdigest()))
with open(os.path.join(D, 'sha256sums.txt'), 'w') as f:
    for nm, dg in hashes:
        f.write(dg + '  ' + nm + '\n')
print('done', flush=True)
