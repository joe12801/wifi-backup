import struct, sys, os, time
BS = 4096
src, dst = sys.argv[1], sys.argv[2]
size = os.path.getsize(src); assert size % BS == 0
total_blks = size // BS
MAXRAW = 16384  # 64MB per raw chunk
t0=time.time()
with open(src,'rb') as f, open(dst,'wb') as o:
    o.write(b'\x00'*28)
    chunks = 0
    def run(kind, n, data=None):
        global chunks
        if kind == 0xCAC1:
            o.write(struct.pack('<HHII', 0xCAC1, 0, n, 12 + n*BS)); o.write(data)
        else:
            o.write(struct.pack('<HHII', 0xCAC3, 0, n, 12))
        chunks += 1
    raw_buf = bytearray(); raw_cnt = 0
    zero_cnt = 0
    def flush_raw():
        global raw_buf, raw_cnt
        i = 0
        while i < raw_cnt:
            n = min(MAXRAW, raw_cnt - i)
            run(0xCAC1, n, raw_buf[i*BS:(i+n)*BS]); i += n
        raw_buf = bytearray(); raw_cnt = 0
    def flush_zero():
        global zero_cnt
        if zero_cnt: run(0xCAC3, zero_cnt); zero_cnt = 0
    while True:
        b = f.read(BS*4096)
        if not b: break
        for i in range(0, len(b), BS):
            blk = b[i:i+BS]
            if blk == b'\x00'*BS:
                if raw_cnt: flush_raw()
                zero_cnt += 1
            else:
                if zero_cnt: flush_zero()
                raw_buf += blk; raw_cnt += 1
                if raw_cnt >= MAXRAW*4: flush_raw()
    flush_raw(); flush_zero()
    o.seek(0)
    o.write(struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, 28, 12, BS, total_blks, chunks, 0))
print(f'{dst}: {os.path.getsize(dst)} bytes, chunks={chunks}, {time.time()-t0:.1f}s')
