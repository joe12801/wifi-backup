import struct, sys, os

def parse_lfn(entries):
    # entries: list of 13-char chunks in order
    s = ''
    for e in entries:
        s += e
    s = s.split('\x00')[0]
    return s

def lfn_chars(ent):
    # 32-byte LFN entry -> 13 utf-16 chars
    part = ent[1:11] + ent[14:26] + ent[28:32]
    return part.decode('utf-16le', 'replace')

def extract(img_path, out_dir):
    d = open(img_path, 'rb').read()
    bps = struct.unpack_from('<H', d, 11)[0]
    spc = d[13]
    rsvd = struct.unpack_from('<H', d, 14)[0]
    nfats = d[16]
    root_ents = struct.unpack_from('<H', d, 17)[0]
    tot16 = struct.unpack_from('<H', d, 19)[0]
    fatsz = struct.unpack_from('<H', d, 22)[0]
    tot32 = struct.unpack_from('<I', d, 32)[0]
    root_clus = struct.unpack_from('<I', d, 44)[0]
    tot = tot16 or tot32
    fat_start = rsvd * bps
    root_start = (rsvd + nfats * fatsz) * bps
    data_start = root_start + root_ents * 32
    clust_bytes = spc * bps
    print(f'{img_path}: bps={bps} spc={spc} rsvd={rsvd} nfats={nfats} fatsz={fatsz} root_ents={root_ents} root_clus={root_clus}')

    def read_fat(c):
        off = fat_start + c * 2
        return struct.unpack_from('<H', d, off)[0]

    def chain(c):
        out = []
        seen = set()
        while 2 <= c < 0xFFF8 and c not in seen:
            seen.add(c)
            out.append(c)
            c = read_fat(c)
        return out

    def read_clus(c):
        off = data_start + (c - 2) * clust_bytes
        return d[off:off + clust_bytes]

    def read_chain(c):
        return b''.join(read_clus(x) for x in chain(c))

    os.makedirs(out_dir, exist_ok=True)
    nfiles = 0

    def walk(dir_bytes, prefix):
        nonlocal nfiles
        lfn = []
        for i in range(0, len(dir_bytes) - 31, 32):
            ent = dir_bytes[i:i + 32]
            if ent[0] == 0:
                break
            if ent[0] == 0xE5:
                lfn = []
                continue
            attr = ent[11]
            if attr == 0x0F:
                lfn.insert(0, lfn_chars(ent))
                continue
            if attr & 0x08:
                lfn = []
                continue
            name83 = ent[0:8].decode('ascii', 'replace').rstrip()
            ext = ent[8:11].decode('ascii', 'replace').rstrip()
            short = name83 + ('.' + ext if ext else '')
            if lfn:
                name = ''.join(lfn)
            else:
                name = short
            lfn = []
            if name in ('.', '..'):
                continue
            clus = struct.unpack_from('<H', ent, 26)[0]
            size = struct.unpack_from('<I', ent, 28)[0]
            full = prefix + '/' + name if prefix else name
            if attr & 0x10:
                sub = read_chain(clus)
                walk(sub, full)
            else:
                data = read_chain(clus)[:size] if clus >= 2 else b''
                safe = full.replace('/', '_')
                open(os.path.join(out_dir, safe), 'wb').write(data)
                nfiles += 1
    root = d[root_start:root_start + root_ents * 32]
    walk(root, '')
    # 若 root 还有子目录簇（FAT16 root 固定，一般不会）
    print('  extracted', nfiles, 'files ->', out_dir)

if __name__ == '__main__':
    extract(sys.argv[1], sys.argv[2])
