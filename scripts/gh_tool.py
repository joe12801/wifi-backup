import subprocess, json, urllib.request, sys, os, mimetypes

def get_token():
    p = subprocess.run(['git', 'credential', 'fill'], input='protocol=https\nhost=github.com\n\n',
                       capture_output=True, text=True)
    d = {}
    for line in p.stdout.splitlines():
        if '=' in line:
            k, v = line.split('=', 1); d[k] = v
    return d.get('password')

TOKEN = get_token()
OWNER = 'joe12801'; REPO = 'openstick-debian'
PROXIES = {'http': 'http://127.0.0.1:10808', 'https': 'http://127.0.0.1:10808'}
API = 'https://api.github.com'

def req(method, url, data=None, headers=None, raw=False):
    h = {'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json', 'User-Agent': 'joe'}
    if headers: h.update(headers)
    r = urllib.request.Request(url, data=data, method=method, headers=h)
    op = urllib.request.build_opener(urllib.request.ProxyHandler(PROXIES))
    resp = op.open(r, timeout=120)
    body = resp.read()
    if raw: return resp.status, body
    return json.loads(body) if body else None

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'list'
    if cmd == 'list':
        rels = req('GET', f'{API}/repos/{OWNER}/{REPO}/releases')
        for r in rels:
            print(r['tag_name'], r['id'], r.get('name'))
            for a in r['assets']:
                print('   ', a['name'], a['size'], a['id'], a.get('content_type'))
    elif cmd == 'get':
        print('token ok, len', len(TOKEN or ''))
