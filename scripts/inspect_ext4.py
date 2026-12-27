import ext4, sys

IMG = sys.argv[3] if len(sys.argv) > 3 else 'backup/rootfs_full.bin'

class FS:
    def __init__(self, path):
        self.f = open(path, 'rb')
        self.v = ext4.Volume(self.f, 0, ignore_checksum=True)
    def name_of(self, e):
        return e.name[:e.name_len].decode('utf8', 'replace')
    def ls(self, path=None):
        ino = self.v.root if not path else self.v.inode_at(path)
        out = {}
        for e, t in ino.opendir():
            out[self.name_of(e)] = (int(e.inode), str(t).split('.')[-1])
        return out
    def read(self, path, limit=400000):
        ino = self.v.inode_at(path)
        b = ino.open()
        return b.read(limit)

if __name__ == '__main__':
    fs = FS(IMG)
    cmd = sys.argv[1]
    if cmd == 'ls':
        p = sys.argv[2] if len(sys.argv) > 2 else None
        for k, (num, t) in sorted(fs.ls(p).items()):
            print(f'{num:>8} {t:<12} {k}')
    elif cmd == 'cat':
        d = fs.read(sys.argv[2])
        sys.stdout.write(d.decode('utf8', 'replace'))
