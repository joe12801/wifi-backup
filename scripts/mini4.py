import ext4, sys, io
img, path = sys.argv[1], sys.argv[2]
f=open(img,'rb'); v=ext4.Volume(f,0,ignore_checksum=True)
ino=v.inode_at(path); b=ino.open()
data=b.read(int(sys.argv[3]))
sys.stdout.buffer.write(data)
