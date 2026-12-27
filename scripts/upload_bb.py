import paramiko, os, sys, time
host='192.168.2.163'; user='user'; pw='1'
src = sys.argv[1] if len(sys.argv) > 1 else 'tmp_modem/ufi001c_baseband_files'
tag = sys.argv[2] if len(sys.argv) > 2 else 'c1fw'
c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(host, username=user, password=pw, timeout=15, look_for_keys=False, allow_agent=False)
sftp = c.open_sftp()
t0=time.time(); n=0; total=0
for f in sorted(os.listdir(src)):
    if not (f.startswith('IMAGE_MODEM.') or f == 'IMAGE_MBA.MBN'):
        continue
    if f == 'IMAGE_MODEM.MDT':
        dst = f'/tmp/{tag}_modem.mdt'
    elif f == 'IMAGE_MBA.MBN':
        dst = f'/tmp/{tag}_mba.mbn'
    else:
        dst = f'/tmp/{tag}_modem.' + f.split('.')[-1].lower()
    sftp.put(os.path.join(src, f), dst)
    n += 1; total += os.path.getsize(os.path.join(src, f))
    print('uploaded', os.path.basename(dst), os.path.getsize(os.path.join(src, f)))
sftp.close(); c.close()
print(f'done {n} files {total/1e6:.1f} MB in {time.time()-t0:.1f}s')
