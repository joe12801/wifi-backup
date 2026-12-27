import struct, sys, datetime

path = sys.argv[1] if len(sys.argv) > 1 else 'dev_system.journal'
d = open(path, 'rb').read()
header_size, arena_size = struct.unpack_from('<QQ', d, 88)
end = min(len(d), header_size + arena_size)

def decompress(flags, payload):
    if flags & 1:
        import lzma; return lzma.decompress(payload)
    if flags & 2:
        import lz4.block
        usize = struct.unpack_from('<Q', payload, 0)[0]
        return lz4.block.decompress(payload[8:], uncompressed_size=usize)
    if flags & 4:
        import zstandard
        usize = struct.unpack_from('<Q', payload, 0)[0]
        return zstandard.ZstdDecompressor().decompress(payload[8:], max_output_size=usize)
    return payload

data = {}; entries = []
pos = header_size
while pos + 16 <= end:
    otype, oflags = d[pos], d[pos+1]
    osize, = struct.unpack_from('<Q', d, pos+8)
    if osize < 16 or pos + osize > end: break
    body = d[pos+16:pos+osize]
    if otype == 1:
        try:
            data[pos] = decompress(oflags, body[56:])
        except Exception as e:
            data[pos] = ('<decompress error %s>' % e).encode()
    elif otype == 3 and len(body) >= 48:
        seqnum, rt, mono = struct.unpack_from('<QQQ', body, 0)
        items = [struct.unpack_from('<I', body, off)[0] for off in range(48, len(body)-3, 4)]
        entries.append((seqnum, rt, mono, items))
    pos += (osize + 7) & ~7

entries.sort(key=lambda x: x[0])
out = []
for seqnum, rt, mono, items in entries:
    kv = []
    for ioff in items:
        p = data.get(ioff)
        if p is None:
            kv.append(('MISSING', hex(ioff))); continue
        s = p.rstrip(b'\0').decode('utf-8', 'replace')
        if '=' in s:
            k, v = s.split('=', 1); kv.append((k, v))
        else:
            kv.append(('MESSAGE', s))
    ts = datetime.datetime.fromtimestamp(rt/1e6, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
    pri = msg = ''
    meta = []
    for k, v in kv:
        if k == 'PRIORITY': pri = v
        elif k == 'MESSAGE': msg = v
        elif k in ('SYSLOG_IDENTIFIER','_SYSTEMD_UNIT','UNIT','_COMM','_PID','ERRNO','JOB_TYPE','JOB_RESULT','CODE_FUNC','OBJECT_PID','_TRANSPORT'):
            meta.append(f'{k}={v}')
    out.append(f'[{seqnum:>4}] {ts} P{pri:<2} {msg}   | ' + ' '.join(meta))

open('journal_entries.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('entries', len(entries))
