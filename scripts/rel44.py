import os, sys, time, json, threading, requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from get_token2 import get_token

OWNER = 'joe12801'
REPO = 'android4.4-wifi-backup'
TOKEN = get_token()
PROXIES = {'http': 'http://127.0.0.1:10808', 'https': 'http://127.0.0.1:10808'}
if os.environ.get('DIRECT'):
    PROXIES = None
H = {'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json', 'User-Agent': 'joe'}
API = 'https://api.github.com'
D = os.path.join(HERE, 'backup_android44')
STATE = os.path.join(D, 'release.json')
TAG = 'android4.4-fullbackup'


def cmd_create():
    body = {
        'tag_name': TAG,
        'name': 'Android 4.4 原厂 eMMC 全量备份（UFI-001C-LOCAL / MSM8916）',
        'body': (
            '## 随身 WiFi 安卓 4.4 原厂 eMMC 全量备份\n\n'
            '- 设备：UFI-001C-LOCAL（MSM8916，Android 4.4.4，内核 3.10.28，带 Magisk root）\n'
            '- ADB 序列号：`7c101442`\n'
            '- eMMC 容量：3,867,148,288 字节（0xE6800000，7,553,024 扇区 ≈ 3.60 GiB）\n'
            '- 备份方式：9008 EDL `edl rf` 整盘读取（rc=0）\n\n'
            '### 文件说明\n'
            '| 文件 | 大小 | 说明 |\n|---|---|---|\n'
            '| `orig_fw.bin.001` | 1,933,574,144 B | 整盘备份前半 |\n'
            '| `orig_fw.bin.002` | 1,933,574,144 B | 整盘备份后半 |\n'
            '| `sha256sums.txt` | - | 校验和（分卷 + 合并后整盘） |\n'
            '| `gpt.txt` | - | GPT 分区表（27 个分区） |\n'
            '| `fhprg_peek.bin` | 93116 B | EDL loader（Firehose programmer） |\n\n'
            '### 合并与校验\n'
            '```\ncat orig_fw.bin.001 orig_fw.bin.002 > orig_fw.bin\n'
            '# Windows: copy /b orig_fw.bin.001+orig_fw.bin.002 orig_fw.bin\n'
            'sha256sum orig_fw.bin\n'
            '# f7988d55b73fe2ff5e974538497d7da80e025b2b700006b03600830948b1a1bc\n```\n\n'
            '### 恢复原厂（9008 EDL）\n'
            '```\npython edl.py wf orig_fw.bin --loader=fhprg_peek.bin\n```\n'
            '恢复前确认设备处于 9008 模式且已绑定 WinUSB 驱动（VID_05C6&PID_9008）。\n'
        ),
        'draft': False,
        'prerelease': False,
    }
    r = requests.post(API + '/repos/' + OWNER + '/' + REPO + '/releases', headers=H, json=body, proxies=PROXIES, timeout=90)
    print('create status', r.status_code, flush=True)
    if r.status_code >= 300:
        print(r.text[:500], flush=True)
        return
    j = r.json()
    json.dump({'id': j['id'], 'tag': TAG, 'html_url': j['html_url']}, open(STATE, 'w'))
    print('release id', j['id'], j['html_url'], flush=True)


def put_file(rel_path, local_path, msg):
    import base64
    content = open(local_path, 'rb').read()
    url = API + '/repos/' + OWNER + '/' + REPO + '/contents/' + rel_path
    g = requests.get(url, headers=H, proxies=PROXIES, timeout=60)
    body = {'message': msg, 'content': base64.b64encode(content).decode()}
    if g.status_code == 200:
        body['sha'] = g.json()['sha']
    r = requests.put(url, headers=H, json=body, proxies=PROXIES, timeout=120)
    print('PUT', rel_path, r.status_code, flush=True)
    if r.status_code >= 300:
        print(r.text[:300], flush=True)


def cmd_docs():
    put_file('README.md', os.path.join(D, 'README.md'), 'docs: add backup README')
    put_file('gpt.txt', os.path.join(D, 'gpt.txt'), 'docs: add GPT partition table')
    put_file('sha256sums.txt', os.path.join(D, 'sha256sums.txt'), 'docs: add sha256sums')


class PF:
    def __init__(self, f, total, name):
        self.f = f
        self.total = total
        self.name = name
        self.n = 0
        self.t0 = time.time()

    def read(self, sz=-1):
        b = self.f.read(sz)
        self.n += len(b)
        if self.n >= self.total:
            el = max(time.time() - self.t0, 0.001)
            print('DONE %s %.1f MB in %.0fs (%.2f MB/s)' % (self.name, self.n / 1048576.0, el, self.n / 1048576.0 / el), flush=True)
        return b

    def seek(self, *a):
        return self.f.seek(*a)

    def tell(self):
        return self.f.tell()

    def __len__(self):
        return self.total


def monitor(pf, stop_evt):
    while not stop_evt.is_set():
        time.sleep(10)
        el = max(time.time() - pf.t0, 0.001)
        print('  %s %.1f%% %.0f/%.0f MB %.2f MB/s' % (pf.name, 100.0 * pf.n / pf.total, pf.n / 1048576.0, pf.total / 1048576.0, pf.n / 1048576.0 / el), flush=True)


def upload_one(rel_id, name, path):
    size = os.path.getsize(path)
    url = 'https://uploads.github.com/repos/' + OWNER + '/' + REPO + '/releases/' + str(rel_id) + '/assets?name=' + name
    print('uploading', name, size, flush=True)
    f = open(path, 'rb')
    pf = PF(f, size, name)
    stop = threading.Event()
    th = threading.Thread(target=monitor, args=(pf, stop), daemon=True)
    th.start()
    try:
        r = requests.post(url, headers={**H, 'Content-Type': 'application/octet-stream'}, data=pf, proxies=PROXIES, timeout=(20, 600))
    finally:
        stop.set()
        f.close()
    print('upload', name, r.status_code, flush=True)
    with open(os.path.join(D, 'upload.log'), 'a') as lg:
        lg.write('%s %s %s\n' % (time.strftime('%H:%M:%S'), name, r.status_code))
        lg.write(r.text[:300] + '\n')
    return r


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'help'
    if cmd == 'create':
        cmd_create()
        os._exit(0)
    elif cmd == 'docs':
        cmd_docs()
        os._exit(0)
    elif cmd == 'upload':
        st = json.load(open(STATE))
        upload_one(st['id'], sys.argv[2], os.path.join(D, sys.argv[2]))
        os._exit(0)
    elif cmd == 'test':
        st = json.load(open(STATE))
        upload_one(st['id'], 'sha256sums.txt', os.path.join(D, 'sha256sums.txt'))
        upload_one(st['id'], 'gpt.txt', os.path.join(D, 'gpt.txt'))
        upload_one(st['id'], 'fhprg_peek.bin', os.path.join(HERE, 'edl', 'Loaders', 'cyanogen', '007050e100000000_4e3eefa63a67eb7a_fhprg_peek.bin'))
        os._exit(0)
