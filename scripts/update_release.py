import base64, json, os, sys, time
import requests
import gh_tool as G

API = G.API; OWNER = G.OWNER; REPO = G.REPO
TOKEN = G.TOKEN
PROXIES = G.PROXIES
H = {'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json', 'User-Agent': 'joe'}

# 1. update README.md via API
p = 'C:/Users/Administrator/WorkBuddy/2026-12-21-13-44-57/gh/openstick-debian/README.md'
content = open(p, 'rb').read()
cur = requests.get(f'{API}/repos/{OWNER}/{REPO}/contents/README.md', headers=H, proxies=PROXIES, timeout=60).json()
body = {
    'message': 'docs: v6.12.1 r2 修复模块索引与 1K boot，更新校验和与实测说明',
    'content': base64.b64encode(content).decode(),
    'sha': cur['sha'],
    'branch': 'main',
}
r = requests.put(f'{API}/repos/{OWNER}/{REPO}/contents/README.md', headers=H, json=body, proxies=PROXIES, timeout=120)
print('README update:', r.status_code, r.json().get('commit', {}).get('sha', r.text[:200]), flush=True)

# 2. delete old release
old = requests.get(f'{API}/repos/{OWNER}/{REPO}/releases/tags/v6.12.1-openstick', headers=H, proxies=PROXIES, timeout=60).json()
old_body = old.get('body') or ''
old_id = old['id']
print('old release', old_id, len(old_body), flush=True)
d = requests.delete(f'{API}/repos/{OWNER}/{REPO}/releases/{old_id}', headers=H, proxies=PROXIES, timeout=60)
print('delete:', d.status_code, flush=True)

# 3. create new release
add = '''

---

### r2 修复（2026-12-21，已实机验证）

刷入后实测发现：系统其实能正常启动（根分区自动扩容完成），但 **USB 网卡不出现、WiFi 热点起不来**。
根因：上游镜像 `/lib/modules/6.12.1-msm8916/modules.alias` 是空文件、`modules.dep` 没有依赖，kmod 无法按 modalias 自动加载模块（`usb_f_rndis`、`wcn36xx`、`qcom_wcnss_pil` 等都没加载）。
本次 r2 已修复：

- 用设备端 `depmod -a 6.12.1-msm8916` 原生重新生成全部模块索引（`.bin` + 文本）内嵌进镜像，另加 `openstick-depmod.service` 兜底、`/etc/modules-load.d/openstick-wifi.conf` 预加载 `qcom_wcnss_pil` / `wcn36xx`
- `boot.img` 由 4K 块重建为 1K 块 ext2（与 6.6 版一致，文件内容逐一校验）
- 重新打包 ZIP（170,486,736 B，SHA-256 `28164dbb0409cb2c81569b89ac9c4d8cf968658c24b0957e6a19f0a09d842c1a`）与 sparse `rootfs.bin`（393,655,052 B）

实机冷启动验证（UFI003）：USB RNDIS 网卡自动出现（192.168.5.1）、`wlan0` 自动出现并广播 `Openstick` 热点（192.168.4.1）、根分区自动扩到 3.3G、`systemctl --failed` 为 0。
'''
body = old_body + add
rel = requests.post(f'{API}/repos/{OWNER}/{REPO}/releases', headers=H, proxies=PROXIES, timeout=60, json={
    'tag_name': 'v6.12.1-openstick',
    'name': 'v6.12.1 完整镜像（r2：修复模块索引，USB 网卡 + 热点已实机验证）',
    'body': body,
    'draft': False,
    'prerelease': False,
})
print('create release:', rel.status_code, rel.json().get('id'), rel.text[:200] if rel.status_code >= 300 else '', flush=True)
rid = rel.json()['id']

# 4. upload assets
REL = 'build612/rel'; STAGE = 'build612/stage'
assets = [
    ('openstick-debian-13.8-6.12.1-ufi003.zip', 'build612/openstick-debian-13.8-6.12.1-ufi003.zip'),
    ('rootfs.bin', f'{REL}/rootfs.bin'),
    ('boot.bin', f'{REL}/boot.bin'),
    ('aboot.mbn', f'{REL}/aboot.mbn'),
    ('hyp.mbn', f'{REL}/hyp.mbn'),
    ('rpm.mbn', f'{REL}/rpm.mbn'),
    ('sbl1.mbn', f'{REL}/sbl1.mbn'),
    ('tz.mbn', f'{REL}/tz.mbn'),
    ('gpt_both0.bin', f'{REL}/gpt_both0.bin'),
    ('sha256sums.txt', f'{REL}/sha256sums.txt'),
]
for name, path in assets:
    size = os.path.getsize(path)
    url = f'https://uploads.github.com/repos/{OWNER}/{REPO}/releases/{rid}/assets?name={name}'
    t0 = time.time()
    with open(path, 'rb') as f:
        hh = dict(H)
        hh['Content-Type'] = 'application/octet-stream'
        hh['Content-Length'] = str(size)
        rr = requests.post(url, headers=hh, data=f, proxies=PROXIES, timeout=1800)
    ok = rr.status_code in (200, 201)
    print(f'upload {name}: {rr.status_code} {size} {time.time()-t0:.1f}s', '' if ok else rr.text[:300], flush=True)
    if not ok:
        sys.exit(1)
print('ALL DONE', flush=True)
