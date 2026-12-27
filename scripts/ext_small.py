import ext4, struct, sys
from ctypes import string_at

class Small:
    def __init__(self, path):
        self.f = open(path, 'rb')
        self.v = ext4.Volume(self.f, 0, ignore_checksum=True)
        self.bs = self.v.block_size
    def _ib(self, ino):
        return string_at(ino.i_block, 60)
    def blocks_of(self, ino, size):
        n = (size + self.bs - 1)//self.bs
        out = []
        ib = self._ib(ino)
        if len(ib) >= 2 and struct.unpack_from('<H', ib, 0)[0] == 0xF30A:
            def walk(node, depth):
                magic, entries, maxe, d = struct.unpack_from('<HHHH', node, 0)
                for i in range(entries):
                    if d == 0:
                        ee_block, ee_len, hi, lo = struct.unpack_from('<IHHI', node, 12+12*i)
                        ln = ee_len & 0x7FFF
                        if ee_len > 32768: ln = 0  # unwritten
                        for k in range(ln): out.append(lo + (hi<<32) + k)
                    else:
                        _, _, hi, lo = struct.unpack_from('<IIII', node, 12+12*i)[:4]
                        child = lo + (hi<<32)
                        self.f.seek(child*self.bs); walk(self.f.read(self.bs), d-1)
            walk(ib, struct.unpack_from('<H', ib, 6)[0])
        else:
            for i in range(12):
                p = struct.unpack_from('<I', ib, 4*i)[0]
                if p: out.append(p)
            # indirect
            ind = struct.unpack_from('<I', ib, 48)[0]
            if ind:
                self.f.seek(ind*self.bs); buf = self.f.read(self.bs)
                for i in range(self.bs//4):
                    p = struct.unpack_from('<I', buf, 4*i)[0]
                    if p: out.append(p)
        return out[:n]
    def read(self, ino):
        data = b''
        for b in self.blocks_of(ino, ino.i_size):
            self.f.seek(b*self.bs); data += self.f.read(self.bs)
        return data[:ino.i_size]
    def I(self, num):
        return self.v.inodes[num]
    def ls(self, ino):
        data = self.read(self.I(ino))
        o = 0; res = []
        while o + 8 <= len(data):
            inum, rec_len, name_len, ftype = struct.unpack_from('<IHBB', data, o)
            if rec_len < 8: break
            name = data[o+8:o+8+name_len].decode('utf8', 'replace')
            if inum: res.append((inum, name, ftype))
            o += rec_len
        return res
    def get(self, ino, name):
        for inum, n, t in self.ls(ino):
            if n == name: return inum
        raise KeyError(name)

if __name__ == '__main__':
    s = Small(sys.argv[1])
    ino = 2
    parts = [p for p in sys.argv[2].split('/') if p]
    for p in parts[:-1]:
        ino = s.get(ino, p)
    last = parts[-1]
    ci = s.get(ino, last)
    for inum, n, t in s.ls(ci):
        print(inum, t, n)
