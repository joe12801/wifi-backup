# wifi-backup

4G 随身 WiFi（Qualcomm MSM8916 / 骁龙 410）EDL 刷机与固件工作目录 **`edl-work`** 的完整备份。

- **备份日期**：2026-12-27
- **源目录**：`edl-work`，共 **3028 个文件 / 45.71 GB**（已去掉第三方工具克隆目录 `edl/` 与 `__pycache__`）
- **Release**：`edl-work-2026-12-27`（本页下方 / [Releases](../../releases/tag/edl-work-2026-12-27)）
- **上传方式**：>100MB 的大镜像逐个 gzip 压缩后单独上传（20 个）；其余小文件按目录打成 tar.gz（15 个）；合计上传 4.64 GB
- **逐文件清单**：[`MANIFEST.json`](MANIFEST.json)（3028 条：原路径 / 大小 / SHA-256 / 对应资产）
- **资产校验和**：[`sha256sums.txt`](sha256sums.txt)（对上传后的资产内容计算）

## 仓库内容

| 路径 | 说明 |
|---|---|
| `scripts/` | 工作目录根下的脚本（`*.py` / `*.sh` / `*.ps1` / `*.bat` / `*.cmd` / `*.c` / `*.h`） |
| `dtbs/` | 提取/反编译得到的设备树（`*.dtb`） |
| `nv/` | 各机 NV/基带校准备份（`modemst1/modemst2/fsg/fsc`：`a44_nv`、`kuyi_nv`、`qrzl_nv`、`xj_nv`、`nv_dump`） |
| `MANIFEST.json` | 完整文件清单与资产映射 |
| `sha256sums.txt` | 所有 Release 资产的 SHA-256 |

## Release 资产一览

### 大镜像（gzip，单个上传）

| 资产 | 原始路径 | 原始大小 | 上传大小 | 说明 |
|---|---|---:|---:|---|
| `jz01_orig_fw.bin.gz` | `jz01/orig_fw/orig_fw.bin` | 3.61 GB | 293.8 MB | JZ01-45 原厂 eMMC 整盘备份（EDL 全盘读取，7,569,408 扇区） |
| `backup_rootfs_full.bin.gz` | `backup/rootfs_full.bin` | 3.29 GB | 962.8 MB | rootfs 分区完整读取（ext4，Debian rootfs） |
| `rb_rootfs_full.bin.gz` | `rb_rootfs_full.bin` | 3.29 GB | 151.8 MB | rootfs 分区回读（EDL 全分区读取） |
| `rb_rootfs_full2.bin.gz` | `rb_rootfs_full2.bin` | 3.30 GB | 153.2 MB | rootfs 分区回读 #2（EDL 全分区读取） |
| `jz01_ufi_orig.raw.gz` | `jz01/ufi_orig.raw` | 1.50 GB | 120.3 MB | JZ01 原机 rootfs 提取（ext4 raw） |
| `jz01_rootfs.raw.gz` | `jz01/rootfs.raw` | 1.50 GB | 120.3 MB | JZ01 rootfs 工作镜像（ext4 raw） |
| `build612_rootfs.img.gz` | `build612/rel/rootfs.img` | 1.50 GB | 149.0 MB | UFI003 Debian 6.12.1 构建 rootfs.img（与 fix2/rootfs.img 内容相同） |
| `build_jz01_rootfs.img.gz` | `build_jz01/rel/rootfs.img` | 1.50 GB | 149.0 MB | JZ01 Debian 6.12.1 构建 rootfs.img（与 jz01/rootfs_fix.img、jz01/flash/rootfs_fix.img、build_jz01/test_unzip/rootfs.img 内容相同） |
| `d13_rootfs.raw.gz` | `d13/rootfs.raw` | 1.50 GB | 112.6 MB | Debian 13 rootfs 工作镜像（ext4 raw） |
| `dbg_rootfs.img.gz` | `dbg/rootfs.img` | 1.50 GB | 148.8 MB | 调试用 rootfs 镜像 |
| `fix612_rootfs.img.gz` | `fix612/rootfs.img` | 1.50 GB | 148.8 MB | 修复用 rootfs 镜像（6.12 系） |
| `newpkg_rootfs.raw.gz` | `newpkg/rootfs.raw` | 1.50 GB | 113.0 MB | newpkg rootfs 工作镜像 |
| `ref138_rootfs.img.gz` | `ref138/rootfs.img` | 1.50 GB | 141.5 MB | 参考 rootfs 镜像（13.8） |
| `test612_rootfs.img.gz` | `test612/rootfs.img` | 1.50 GB | 148.8 MB | 测试用 rootfs 镜像（6.12 系） |
| `build_rootfs.bin.gz` | `build/release/rootfs.bin` | 380.8 MB | 139.3 MB | OpenStick-Builder 产物：sparse rootfs.bin（UFI003） |
| `build612_rootfs.bin.gz` | `build612/rel/rootfs.bin` | 375.4 MB | 146.7 MB | OpenStick-Builder 产物：sparse rootfs.bin（UFI003，6.12.1） |
| `build_jz01_rootfs.bin.gz` | `build_jz01/rel/rootfs.bin` | 375.4 MB | 146.7 MB | OpenStick-Builder 产物：sparse rootfs.bin（JZ01，6.12.1） |
| `openstick-debian-13.8-6.12.1-jz01.zip` | `build_jz01/openstick-debian-13.8-6.12.1-jz01.zip` | 163.3 MB | 163.3 MB | OpenStick Debian 13.8 + 6.12.1 固件包（JZ01-45），已压缩格式直接上传 |
| `openstick-debian-13.8-6.12.1-ufi003.zip` | `build612/openstick-debian-13.8-6.12.1-ufi003.zip` | 162.6 MB | 162.6 MB | OpenStick Debian 13.8 + 6.12.1 固件包（UFI003），已压缩格式直接上传 |
| `openstick-debian-13.8-ufi003.zip` | `build/release/openstick-debian-13.8-ufi003.zip` | 152.4 MB | 152.4 MB | OpenStick Debian 13.8 固件包（UFI003），已压缩格式直接上传 |

### 目录打包（tar.gz，解压即还原目录结构）

| 资产 | 包含目录 | 文件数 | 原始大小 | 上传大小 |
|---|---|---:|---:|---:|
| `bundle_backup.tar.gz` | `backup` | 15 | 140.0 MB | 48.7 MB |
| `bundle_build612.tar.gz` | `build612` | 24 | 159.8 MB | 39.7 MB |
| `bundle_build_jz01.tar.gz` | `build_jz01` | 28 | 164.3 MB | 41.6 MB |
| `bundle_d13.tar.gz` | `d13` | 6 | 64.2 MB | 10.3 MB |
| `bundle_dev3.tar.gz` | `dev3` | 127 | 220.9 MB | 100.7 MB |
| `bundle_fw_old.tar.gz` | `fw_old` | 76 | 46.0 MB | 28.6 MB |
| `bundle_jz01.tar.gz` | `jz01` | 612 | 387.7 MB | 104.3 MB |
| `bundle_newpkg.tar.gz` | `newpkg` | 1 | 64.0 MB | 10.2 MB |
| `bundle_openstick-v1.tar.gz` | `openstick-v1` | 5 | 49.2 MB | 48.8 MB |
| `bundle_root_files.tar.gz` | `(root)` | 91 | 442.5 MB | 155.2 MB |
| `bundle_test612.tar.gz` | `test612` | 12 | 65.3 MB | 13.7 MB |
| `bundle_tmp_modem.tar.gz` | `tmp_modem` | 609 | 407.4 MB | 227.2 MB |
| `bundle_ufi1003.tar.gz` | `ufi1003` | 23 | 72.4 MB | 17.4 MB |
| `bundle_ufi1003_2.tar.gz` | `ufi1003_2` | 23 | 72.4 MB | 17.4 MB |
| `bundle_misc_small.tar.gz` | `a44_nv`, `backup_android44`, `boot1k_chk`, `boot612_dir`, `build`, `dbg`, `devmods`, `fix2`, `fix612`, `kuyi_nv`, `mod612`, `nv_dump`, `qrzl_nv`, `ref_alias`, `tools`, `xj_nv` | 1349 | 140.5 MB | 67.9 MB |

### 未重复上传的内容

- **Android 4.4 原厂整盘备份**（`backup_android44/orig_fw.bin`、`.001`、`.002`，共 7.2GB）：已发布在 [joe12801/android4.4-wifi-backup](https://github.com/joe12801/android4.4-wifi-backup/releases/tag/android4.4-fullbackup)（UFI-001C-LOCAL / 7c101442 整盘 EDL 读取，含 README、GPT、sha256）。
- **内容重复的大镜像**（只上传一份）：
  - `fix2/rootfs.img` = `build612/rel/rootfs.img`
  - `build_jz01/test_unzip/rootfs.img` = `build_jz01/rel/rootfs.img`
  - `jz01/rootfs_fix.img` = `build_jz01/rel/rootfs.img`
  - `jz01/flash/rootfs_fix.img` = `build_jz01/rel/rootfs.img`
- **`edl/` 目录**（451MB）：第三方工具 [bkerler/edl](https://github.com/bkerler/edl) 的 git 克隆（含 Loaders），需要时 `git clone` 即可，未备份。
- **`__pycache__/`**：Python 缓存，忽略。

## 还原方法

```bash
# 1) 下载某个 gzip 大镜像后解压（保留原名）
gunzip -k jz01_orig_fw.bin.gz          # -> jz01_orig_fw.bin

# 2) 目录包解压到 edl-work 下即可还原目录结构
mkdir -p edl-work && tar -xzf bundle_jz01.tar.gz -C edl-work

# 3) 校验（sha256sums.txt 是上传资产的哈希；解压后的原始文件哈希见 MANIFEST.json 的 raw_sha256 / files[].sha256）
sha256sum -c sha256sums.txt
```

Windows 可用 7-Zip 解 `.gz` / `.tar.gz`，或 `tar -xzf bundle_xxx.tar.gz`。

## 主要数据说明

- `jz01/orig_fw/orig_fw.bin`（3.61GB）：JZ01-45 原厂 eMMC 整盘备份，`edl rf` 读取 7,569,408 扇区，可用 `edl wf` 整盘写回恢复。
- `backup/`：原机分区备份（`aboot`、`boot`、`cdt`、`devinfo`、`fsg`、`modemst1/2`、`fsc`、`kernel`、`ramdisk` 等，均在 `bundle_backup.tar.gz`），其中 `rootfs_full.bin`（3.29GB）单独上传。
- `rb_rootfs_full.bin` / `rb_rootfs_full2.bin`（各 3.29GB）：rootfs 分区两次 EDL 全分区回读（`rs_full.log` / `rs_full2.log`）。
- `build*/`、`d13/`、`dbg/`、`fix*/`、`newpkg/`、`test612/`、`ref138/`：OpenStick Debian 构建/测试过程的 rootfs 与产物；最终固件 zip 与 sparse `rootfs.bin` 也一并上传。
- 各 `*_nv/`、`nv_dump/`：不同机器的 modemst1/modemst2/fsg/fsc 备份（基带校准，刷机务必保留）。

## 相关仓库

- [joe12801/android4.4-wifi-backup](https://github.com/joe12801/android4.4-wifi-backup) — Android 4.4 原厂 eMMC 整盘备份（7.2GB）
- [joe12801/openstick-debian](https://github.com/joe12801/openstick-debian) — OpenStick Debian 固件发布与刷机脚本
- [joe12801/OpenStick-Builder](https://github.com/joe12801/OpenStick-Builder) — 固件构建工程

> 所有镜像均为个人设备备份/研究用途；版权归原厂所有，请勿商用。
