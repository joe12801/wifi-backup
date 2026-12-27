import base64, os, sys, time
import requests
import gh_tool as G

API = G.API; OWNER = G.OWNER; REPO = G.REPO
TOKEN = G.TOKEN
PROXIES = G.PROXIES
H = {'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json', 'User-Agent': 'joe'}
TAG = 'v6.12.1-jz01-openstick'
ZIP = 'build_jz01/openstick-debian-13.8-6.12.1-jz01.zip'
REL = 'build_jz01/rel'

# 1) 更新 README.md（GitHub API）
readme_paths = [
    'C:/Users/Administrator/WorkBuddy/2026-12-21-13-44-57/gh/openstick-debian/README.md',
]
p = readme_paths[0]
content = open(p, 'rb').read()
cur = requests.get(f'{API}/repos/{OWNER}/{REPO}/contents/README.md', headers=H, proxies=PROXIES, timeout=60).json()
body = {
    'message': 'docs: 新增 JZ01-45-V33 专用版 v6.12.1-jz01-openstick（GPT/自动备份/实机验证）',
    'content': base64.b64encode(content).decode(),
    'sha': cur['sha'],
    'branch': 'main',
}
r = requests.put(f'{API}/repos/{OWNER}/{REPO}/contents/README.md', headers=H, json=body, proxies=PROXIES, timeout=120)
print('README update:', r.status_code, r.json().get('commit', {}).get('sha', r.text[:200]), flush=True)
if r.status_code not in (200, 201):
    sys.exit(1)

# 同步 scripts/jz01 三个文件（逐个 PUT）
import glob
for path in glob.glob('C:/Users/Administrator/WorkBuddy/2026-12-21-13-44-57/gh/openstick-debian/scripts/jz01/*'):
    name = os.path.basename(path)
    rp = f'scripts/jz01/{name}'
    c = open(path, 'rb').read()
    g = requests.get(f'{API}/repos/{OWNER}/{REPO}/contents/{rp}', headers=H, proxies=PROXIES, timeout=60)
    d = {'message': f'docs: add jz01 {name}', 'content': base64.b64encode(c).decode(), 'branch': 'main'}
    if g.status_code == 200:
        d['sha'] = g.json()['sha']
    rr = requests.put(f'{API}/repos/{OWNER}/{REPO}/contents/{rp}', headers=H, json=d, proxies=PROXIES, timeout=120)
    print('PUT', rp, rr.status_code, flush=True)
    if rr.status_code not in (200, 201):
        print(rr.text[:300], flush=True)
        sys.exit(1)

# 2) 如已存在同名 Release 先删除
g = requests.get(f'{API}/repos/{OWNER}/{REPO}/releases/tags/{TAG}', headers=H, proxies=PROXIES, timeout=60)
if g.status_code == 200:
    rid_old = g.json()['id']
    d = requests.delete(f'{API}/repos/{OWNER}/{REPO}/releases/{rid_old}', headers=H, proxies=PROXIES, timeout=60)
    print('deleted old release', rid_old, d.status_code, flush=True)

# 3) 创建 Release
release_body = '''## OpenStick Debian 13.8 + 内核 6.12.1（JZ01-45-V33 专用）

适用设备：**JZ01-45-V33 / JZ01-45-V32**（DTB `msm8916-jz01-45-v33.dtb`）。
**不要用于 UFI003**（UFI003 请用 `v6.12.1-openstick`）。

### 本版内容
- 基于 `joe12801/OpenStick-Builder` 的 `jz01-45-v32` 分支编译（extlinux fdt = `msm8916-jz01-45-v33.dtb`，内核 `6.12.1-msm8916`，Debian 13.8）。
- 与 UFI003 v6.12.1 r2 相同的根文件系统修复：`e2fsck` 修复 ext4、注入 76 个 WiFi/Modem 固件、`grow-rootfs` 自动扩容、`hostapd` 热点（SSID `Openstick` / 密码 `openstick` / `192.168.4.1`）、`depmod` 模块索引修复 + `openstick-depmod` 服务、`boot` 重建为 1K 块 ext2。
- JZ01 专用 GPT 分区表 `gpt_both0.bin`（`fsc/fsg/modem/modemst1/modemst2/persist/sec/hyp/rpm/sbl1/tz/aboot/boot/rootfs`，rootfs 为最后一个分区，刷 GPT 时 lk2nd 会全盘擦除并扩到盘尾）。
- lk2nd 测试签名引导（`aboot.mbn`）+ qhypstub 测试签名（`hyp.mbn`）+ `rpm.mbn / sbl1.mbn / tz.mbn`。
- 一键脚本 `flash.py`（Windows 双击 `flash-edl.bat`，包内自带 `fastboot.exe`；Linux/macOS 用 `flash-edl.sh`）：
  9008 模式自动 `printgpt` → 备份原机 `sec/fsc/fsg/modemst1/modemst2/persist/modem` 到 `backup/` → 写 lk2nd 并清空 boot → reset 进 fastboot → `fastboot flash partition gpt_both0.bin` → 刷 `aboot/hyp/rpm/sbl1/tz/boot/rootfs` → 恢复原机 OEM 分区 → 重启。
  加 `--full-backup` 可额外整盘备份 `orig_fw.bin`（3.87GB），之后可用 `edl wf` 恢复原厂。

### ⚠ 注意
- JZ01 刷 GPT 会全盘擦除 eMMC，**请务必用脚本刷写**（脚本会先备份并自动恢复原机关键分区）；不要跳过脚本直接执行 `fastboot flash partition`。
- 已存在的 `backup/` 文件不会被覆盖。

### 文件说明
| 文件 | 说明 |
|---|---|
| **`openstick-debian-13.8-6.12.1-jz01.zip`**（约 163MB） | 完整包：`rootfs.img`、`boot.img`、`gpt_both0.bin`、`aboot.mbn`、`hyp.mbn`、`rpm.mbn`、`sbl1.mbn`、`tz.mbn`、`fastboot.exe`、`flash.py`、`flash-edl.bat`、`flash-edl.sh`、`README.txt`、`sha256sums.txt` |
| `rootfs.bin` | 根文件系统（Android sparse，约 375MB） |
| `boot.bin` | 启动分区（Android sparse） |
| `gpt_both0.bin` | JZ01 专用 GPT 分区表 |
| `aboot.mbn` / `hyp.mbn` / `rpm.mbn` / `sbl1.mbn` / `tz.mbn` | 引导链固件 |
| `sha256sums.txt` | 校验和 |

ZIP SHA-256：`74ee7b650071f063c738c0e4139608aa00824a41a6290e45c1fcd9f3d823bb1b`
rootfs.bin SHA-256：`cb2bb78d0a103fba2f7ae4bb1484c56303b198bb01a9b2324b2cf46bddb29e73`
boot.bin SHA-256：`e0864f84334d2c6774d348e556749f826897218e68e356f8531fcae6736b6f9b`

### 实机验证（2026-12-21，JZ01-45-V33）
- Debian 13 (trixie)，`6.12.1-msm8916`，根分区自动扩展到 3.4G（2.8G 可用）。
- USB RNDIS `usb0 = 192.168.5.1`，`ssh user@192.168.5.1`（密码 `1`）正常。
- `wlan0 = 192.168.4.1` hostapd AP 正常，SSID `Openstick` / 密码 `openstick`。
- `hostapd` / `dnsmasq-hotspot` / `openstick-depmod` / `grow-rootfs` 均 active，`systemctl --failed` 为 0。
'''
rel = requests.post(f'{API}/repos/{OWNER}/{REPO}/releases', headers=H, proxies=PROXIES, timeout=60, json={
    'tag_name': TAG,
    'name': 'v6.12.1 JZ01-45-V33 专用完整镜像（专用 GPT + 测试签名 lk2nd + 自动备份 OEM 分区，实机验证）',
    'body': release_body,
    'draft': False,
    'prerelease': False,
})
print('create release:', rel.status_code, rel.json().get('id'), '' if rel.status_code < 300 else rel.text[:300], flush=True)
if rel.status_code >= 300:
    sys.exit(1)
rid = rel.json()['id']

# 4) 上传资产
assets = [
    (os.path.basename(ZIP), ZIP),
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
        rr = requests.post(url, headers=hh, data=f, proxies=PROXIES, timeout=3600)
    ok = rr.status_code in (200, 201)
    print(f'upload {name}: {rr.status_code} {size} {time.time()-t0:.1f}s', '' if ok else rr.text[:300], flush=True)
    if not ok:
        sys.exit(1)
print('ALL DONE release id', rid, flush=True)
