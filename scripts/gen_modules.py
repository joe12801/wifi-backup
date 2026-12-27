import os, sys, struct, gzip, lzma, io
import zstandard, lz4.block

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'mod612/modules/6.12.1-msm8916'

def read_mod(path):
    raw = open(path, 'rb').read()
    if path.endswith('.zst'):
        return zstandard.ZstdDecompressor().decompress(raw, max_output_size=64*1024*1024)
    if path.endswith('.gz'):
        return gzip.decompress(raw)
    if path.endswith('.xz'):
        return lzma.decompress(raw)
    if path.endswith('.lz4'):
        usize = struct.unpack_from('<Q', raw, 0)[0]
        return lz4.block.decompress(raw[4:], uncompressed_size=usize)
    return raw

def modinfo(data):
    if data[:4] != b'\x7fELF':
        return None
    # ELF64 LE
    e_shoff, = struct.unpack_from('<Q', data, 0x28)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from('<HHH', data, 0x3A)
    if e_shoff == 0 or e_shnum == 0:
        return None
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        sh_name, sh_type = struct.unpack_from('<II', data, off)
        sh_offset, sh_size = struct.unpack_from('<QQ', data, off + 24)
        secs.append((sh_name, sh_type, sh_offset, sh_size))
    shstr_off, shstr_size = secs[e_shstrndx][2], secs[e_shstrndx][3]
    shstr = data[shstr_off:shstr_off+shstr_size]
    out = {}
    aliases = []
    depends = ''
    for sh_name, sh_type, sh_offset, sh_size in secs:
        end = shstr.find(b'\0', sh_name)
        name = shstr[sh_name:end].decode('utf-8', 'replace')
        if name != '.modinfo':
            continue
        blob = data[sh_offset:sh_offset+sh_size]
        for item in blob.split(b'\0'):
            if not item:
                continue
            try:
                s = item.decode('utf-8')
            except UnicodeDecodeError:
                continue
            if '=' not in s:
                continue
            k, v = s.split('=', 1)
            if k == 'alias':
                aliases.append(v)
            elif k == 'depends':
                depends = v
            elif k == 'vermagic':
                out['vermagic'] = v
    out['aliases'] = aliases
    out['depends'] = [d.strip() for d in depends.split(',') if d.strip()]
    return out

mods = []   # (relpath, modname, info)
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        if f.endswith('.ko') or f.endswith('.ko.zst') or f.endswith('.ko.gz') or f.endswith('.ko.xz') or f.endswith('.ko.lz4'):
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, ROOT).replace('\\', '/')
            name = f
            for suf in ('.zst', '.gz', '.xz', '.lz4'):
                if name.endswith('.ko' + suf):
                    name = name[:-len(suf)]
                    break
            name = name[:-3]  # strip .ko
            info = modinfo(read_mod(full))
            if info is None:
                print('WARN unreadable', rel)
                info = {'aliases': [], 'depends': []}
            mods.append((rel, name, info))

# builtin modules
builtin = set()
bpath = os.path.join(ROOT, 'modules.builtin')
if os.path.exists(bpath):
    for line in open(bpath, encoding='utf-8', errors='replace'):
        line = line.strip()
        if not line:
            continue
        b = os.path.basename(line)
        if b.endswith('.ko'):
            builtin.add(b[:-3])

by_name = {}
for rel, name, info in mods:
    by_name[name] = rel

deps_lines = []
missing_dep = set()
for rel, name, info in sorted(mods, key=lambda x: x[0]):
    deps = []
    for d in info['depends']:
        if d in by_name:
            deps.append(by_name[d])
        elif d in builtin:
            pass
        else:
            missing_dep.add(d)
    deps_lines.append('%s: %s' % (rel, ' '.join(deps)) if deps else '%s:' % rel)

alias_lines = []
for rel, name, info in mods:
    for a in info['aliases']:
        alias_lines.append('alias %s %s' % (a, name))
alias_lines.sort()
# also alias entries from builtin modules' modinfo? skip

open('new_modules.dep', 'w', encoding='utf-8', newline='\n').write('\n'.join(deps_lines) + '\n')
open('new_modules.alias', 'w', encoding='utf-8', newline='\n').write('\n'.join(alias_lines) + '\n')
print('modules', len(mods), 'builtin', len(builtin), 'alias lines', len(alias_lines), 'dep lines', len(deps_lines))
print('missing deps:', sorted(missing_dep)[:20])
import collections
pref = collections.Counter(a.split(':')[0] for l in alias_lines for a in l.split(' ')[1].split(':', 1)[:1])
print('alias prefixes top:', collections.Counter(l.split(' ')[1].split(':')[0] for l in alias_lines).most_common(12))
print('sample usbfunc:', [l for l in alias_lines if 'usbfunc' in l][:8])
print('sample rndis dep:', [l for l in deps_lines if 'usb_f_rndis' in l])
print('sample wcn36xx dep:', [l for l in deps_lines if 'wcn36xx' in l])
print('sample cfg80211 dep:', [l for l in deps_lines if 'cfg80211' in l])
