import json, os, sys, time, hashlib, requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rel44 as R

exp = {}
for line in open(os.path.join(R.D, 'sha256sums.txt')):
    parts = line.split()
    if len(parts) == 2:
        exp[parts[1]] = parts[0]

s = requests.Session()
s.trust_env = False

rid = json.load(open(R.STATE))['id']
r = s.get(R.API + '/repos/' + R.OWNER + '/' + R.REPO + '/releases/' + str(rid) + '/assets', headers=R.H, timeout=30)
for a in r.json():
    if a['name'] not in ('orig_fw.bin.001', 'orig_fw.bin.002'):
        continue
    url = a['browser_download_url']
    h = hashlib.sha256()
    n = 0
    t0 = time.time()
    rr = s.get(url, stream=True, timeout=60)
    print('downloading', a['name'], rr.status_code, flush=True)
    for chunk in rr.iter_content(8 * 1024 * 1024):
        if chunk:
            h.update(chunk)
            n += len(chunk)
    dg = h.hexdigest()
    ok = (dg == exp.get(a['name']))
    print(a['name'], n, dg, 'MATCH' if ok else 'MISMATCH', '%.1f MB/s' % (n / 1048576.0 / max(time.time() - t0, 1e-6)), flush=True)
print('verify done', flush=True)
