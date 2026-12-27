import olefile, struct, sys, os

def parse_qcn(path):
    ole = olefile.OleFileIO(path)
    root = '00004094/default'
    out = {'paths': {}, 'numbered': {}, 'meta': {}}
    # 元数据
    for name in ['Feature_Mask', 'Mobile_Property_Info', 'Roaming_List_00000000', 'File_Version']:
        try:
            p = f'{root}/{name}' if name != 'File_Version' else 'File_Version'
            if ole.exists(p):
                out['meta'][name] = ole.openstream(p).read()
        except Exception:
            pass
    # EFS 段
    sl = ['/'.join(s) for s in ole.listdir()]
    for sec in ['NV_Items', 'Provisioning_Item_Files', 'EFS_Backup']:
        dirs = sorted(s for s in sl if s.startswith(f'{root}/{sec}/EFS_Dir/'))
        for s in dirs:
            idx = s.rsplit('/', 1)[1]
            p = ole.openstream(s).read().rstrip(b'\x00').decode('utf8', 'replace')
            dpath = f'{root}/{sec}/EFS_Data/{idx}'
            data = ole.openstream(dpath).read() if ole.exists(dpath) else b''
            out['paths'].setdefault(p, []).append((sec, data))
    # NV numbered
    for arr in ['NV_ITEM_ARRAY', 'NV_ITEM_ARRAY_SIM_1', 'NV_ITEM_ARRAY_SIM_2']:
        s = f'{root}/NV_NUMBERED_ITEMS/{arr}'
        if not ole.exists(s):
            continue
        d = ole.openstream(s).read()
        recs = {}
        for i in range(0, len(d) - 135, 136):
            r = d[i:i + 136]
            if r[0] != 0x88:
                continue
            num, ln = struct.unpack_from('<II', r, 4)
            data = r[12:12 + ln] if ln <= 124 else r[12:136]
            recs[num] = data
        out['numbered'][arr] = recs
    ole.close()
    return out

def mpi_version(q):
    m = q['meta'].get('Mobile_Property_Info', b'')
    try:
        # 简单提取可打印串
        s = m.decode('latin1')
        return ''.join(ch if 32 <= ord(ch) < 127 else ' ' for ch in s).strip()
    except Exception:
        return ''

if __name__ == '__main__':
    base = r'D:\刷机教程使用的工具\5.附加工具\随身 wifi 基带'
    files = [os.path.join(base, f) for f in sorted(os.listdir(base))]
    files += [r'D:\UFI003_MB_V02救砖包\UFI003_MB_V02.qcn', r'D:\UFI003_MB_V02救砖包\UFI通用全网通.qcn']
    qs = {}
    for f in files:
        q = parse_qcn(f)
        qs[os.path.basename(f)] = q
        arr = q['numbered'].get('NV_ITEM_ARRAY', {})
        print(f'{os.path.basename(f):32s} paths={len(q["paths"]):4d} nv_items={len(arr):4d} | {mpi_version(q)[:70]}')
    import pickle
    pickle.dump({k: {'paths': {p: v[0][1] for p, v in q['paths'].items()}, 'numbered': q['numbered'].get('NV_ITEM_ARRAY', {})} for k, q in qs.items()}, open('qcn_dump.pkl', 'wb'))
