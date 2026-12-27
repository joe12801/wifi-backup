import json, os, sys, time, hashlib, requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rel44 as R

name = sys.argv[1] if len(sys.argv) > 1 else 'orig_fw.bin.002'
exp = {}
for line in open(os.path.join(R.D, 'sha256sums.txt')):
    parts = line.split()
    if len(parts) == 2:
        exp[parts[1]] = parts[0]

rid = json.load(open(R.STATE))['id']
s = requests.Session()
s.trust_env = False
if os.environ.get('USE_PROXY'):
    s.proxies = {'http': 'http://127.0.0.1:10808', 'https': 'http://127.0.0.1:10808'}
r = s.get(R.API + '/repos/' + R.OWNER + '/' + R.REPO + '/releases/' + str(rid) + '/assets', headers=R.H, timeout=30)
url = None
for a in r.json():
    if a['name'] == name:
        url = a['browser_download_url']
        print('size', a['size'], 'state', a['state'], flush=True)

for attempt in (1, 2, 3):
    try:
        h = hashlib.sha256()
        n = 0
        t0 = time.time()
        rr = s.get(url, stream=True, timeout=(30, 60))
        print('attempt', attempt, rr.status_code, flush=True)
        for chunk in rr.iter_content(8 * 1024 * 1024):
            if chunk:
                h.update(chunk)
                n += len(chunk)
        dg = h.hexdigest()
        print(name, n, dg, 'MATCH' if dg == exp.get(name) else 'MISMATCH', '%.1f MB/s' % (n / 1048576.0 / max(time.time() - t0, 1e-6)), flush=True)
        break
    except Exception as e:
        print('attempt', attempt, 'failed:', type(e).__name__, str(e)[:100], flush=True)
        time.sleep(3)
