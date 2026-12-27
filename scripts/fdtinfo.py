import struct, sys

def info(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'\xd0\x0d\xfe\xed'
    totalsize, off_struct, off_strings, off_rsv, version = struct.unpack_from('>5I', d, 4)
    size_strings = struct.unpack_from('>I', d, 32)[0]
    size_struct = struct.unpack_from('>I', d, 36)[0]
    p = off_struct
    depth = 0
    stack = []
    print('==', path, 'size', totalsize)
    while p < off_struct + size_struct:
        tok = struct.unpack_from('>I', d, p)[0]; p += 4
        if tok == 1:
            end = d.index(b'\x00', p)
            name = d[p:end].decode('utf8', 'replace')
            stack.append(name or '/')
            p = (end + 4) & ~3
            depth += 1
        elif tok == 2:
            stack.pop(); depth -= 1
        elif tok == 3:
            plen, nameoff = struct.unpack_from('>II', d, p); p += 8
            val = d[p:p+plen]
            p = (p + plen + 3) & ~3
            send = d.index(b'\x00', off_strings + nameoff)
            pname = d[off_strings+nameoff:send].decode()
            if pname in ('model', 'compatible') and depth <= 2:
                strs = [x.decode('utf8', 'replace') for x in val.split(b'\x00') if x]
                print('  ' + '/'.join(stack[-2:]) if depth > 1 else '  /', '->', pname, '=', strs)
        elif tok == 4:
            continue
        elif tok == 9:
            break
        else:
            print('unknown tok', tok, 'at', p); break

for p in sys.argv[1:]:
    info(p)
