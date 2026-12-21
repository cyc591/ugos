# 工单：Dreamers-Keep 固件升级失败（转开发交接稿）

- 客户标识：Dreamers-Keep（root@Dreamers-Keep，Intel x86 eMMC 机型）
- 现象：Web UI OTA 升级失败，两次（ugpt.log 21:39/21:48 手动尝试 1.20.0.142；ctl_serv 22:05 在线拉取 1.17.0.95）
- 当前状态：**暂停深挖，转开发处理**（2026-10-25 23:13 小陈裁定：剩余清理项有删错风险，不再让客户执行）
- 处理人线：小陈 → 开发（待接手）

## 一、根因（已实锤）

`ctl_serv` 日志实锤：22:05:39 下载 1.17.0.95（1,738,734,592 字节 ≈ 1.66GB）到 `/opt/@tmp/ota/`，10 秒下到 66%（~110MB/s，网络无辜）→ `no space left on device` 写 .part 失败，重试一次同样失败，error_code 1500 "Download failed"。

**根因 = 固件包落地目录（/opt/@tmp/ota）所在文件系统（overlay，即 p7）可用空间 < 1.66GB**。同时解释了 ugpt.log 的 FileNotFoundError——包从未成功落地。升级被"禁止升级"安全闸拦截，行为正确，无变砖风险，系统仍为原版本。

## 二、eMMC 布局与层叠结构（mount 实锤）

- mmcblk0p1 boot / p4 /rootfs 2.0G / p6 /ugreen 3.9G / **p7 /overlay 4.0G**
- 双层 overlay 栈：`/ = overlay(lowerdir=/rom, upperdir=/overlay/upper, workdir=/overlay/work)`；`/rom = overlay(lowerdir=/rootfs/oem:/rootfs/fw:/rootfs/apt:/rootfs/kernel:/rootfs/base 五层 squashfs, upperdir=/tmp/rom_upper)`——ROM 层可写数据在 tmpfs（RAM）
- **p7 是 ext4 且带 quota（usrquota,grpquota,prjquota,stripe=256）**——备忘：若日后腾出空间后仍报 ENOSPC 而 df 有余量，优先查 project quota
- loop0-4 squashfs 100% 属正常，勿动
- OTA 目标盘 = overlay 本身（readlink -f /opt/@tmp 非软链接；.part 失败后已被服务自动清理，ota 目录现为空）

## 三、清理进展（客户已执行部分）

- 安全组：删 *.slog.* + 7 天前 *.log + doc/man + apt lists ≈ **+420M**（977M → 1.4G）
- live 日志 truncate -s 0（media_serv.log/worker、thumb_worker_0_1 等，服务持句柄时 rm 不释放，truncate 立即释放）≈ **+100M**
- **当前 overlay：2.4G used / 1.5G avail / 63%**，距 1.66G 镜像仍差 ~150M

## 四、已排除项

- Docker：data-root=/volume1/@docker（数据盘），不在系统盘
- 日志爆炸：/var/log 仅 50M
- log_serv 144M：live SQLite（transfer_log.db 70M + wal 69M + log_server_record.db，22:2x 仍在写）= UI 传输日志/日志中心的库，勿删
- helpcenter 533M：**系统应用私有数据，小陈 23:03 裁定不进入清理方案**（"不可见≠应用不用"）；且存在幽灵数据悬案（见下）

## 五、停手点（gcc/nodejs 取证未完成）

客户为爱折腾型（自装 cloudflared 38M / git / nodejs / gcc 工具链）。最后拟卸项：gcc ~183M + nodejs 145M + git 23M + .slog.* 复删 ~50M ≈ 1.9G 过线。取证跑到一半：

- `apt-mark showmanual|showauto` 两组输出粘连，manual/auto 归属未分清（补跑命令已备未跑）
- `/var/log/apt/history.log`、`/var/log/dpkg.log` 对 gcc/nodejs/git **零记录**——疑固件镜像预装或无安装动作，或日志已轮转（.gz 未翻）
- `apt-cache rdepends` gcc-12 → g++-12 / linux-compiler-gcc-12-x86 / linux-headers-6.12.94+ 与 6.12.90+ 全家桶；nodejs → libstd-rust-dev-wasm32 / diaspora-common / uglifyjs / libjs-vue-router 等——**rdepends 列的是源内全部包，装没装未用 dpkg -l 验证**
- **关键未验：层位置**——若 gcc/nodejs 文件只在 /rom 层（upperdir 无实体），卸载只是 dpkg 记 whiteout，**不释放 overlay 空间**；`apt-get -s remove` 报告的释放量基于 dpkg 声明大小，不反映真实层位置。验层命令（ls/du /overlay/upper/usr/bin|lib/gcc|lib/node_modules）已备未跑

停手原因：验层未做完，无法预判真实释放量；剩余杠杆（helpcenter 系统应用数据 / qemu 非 x86 架构二进制与 KVM app 相关 / log_serv live 库）均有误伤风险。

## 六、遗留悬案与备忘（交接开发）

1. **helpcenter 幽灵数据**：upperdir article 532M（帮助中心多语言文章，photo 184M/ctlmgr 73M/videomgr 67M/filemgr 61M 等，Feb/Aug 2025 内容），merged 视图同路径仅 1.2M（18 个 app 目录各 68K），mount 无 bind 记录。不符合标准 overlayfs 语义（疑 UGOS 定制行为或 app 直读 upperdir 路径）。**未删除，待开发确认机制**。
2. **prjquota 备忘**：p7 overlay 带 project quota，ENOSPC 排查除 df 外还需查 quota 限值。
3. **eMMC 机型硬约束**：系统盘仅 4GB，每次 OTA 要把 1.66GB 镜像整个落 overlay，可用空间须常年 ≥2GB。
4. **TAPD 三宗罪（未提，待小陈定）**：① OTA 下载前不预检目标盘空间（下到 66% 才失败）；② 失败后 .part 不自动清理；③ 4GB 系统盘容纳 1.66GB 镜像的设计问题。
5. 固件分支：该机 OTA 推 1.17.0.95（6.12 内核老分支），客户手动试过 1.20.0.142（6.18 nasync）——不同分支，勿跨分支强装。

## 七、给开发的建议方向

1. 直接查固件镜像构建清单/OTA 服务代码，确认 gcc/nodejs/git 是否预装进 /rom 层（若是，客户侧卸载无意义，应改从"系统预装瘦身"角度处理）；
2. 明确 helpcenter upperdir 532M vs merged 1.2M 的机制（定制 overlay 行为 or app 直读 upperdir）；
3. OTA 增加下载前目标盘空间预检 + 失败后 .part 自动清理；
4. 若开发侧确认可卸且不在 /rom，再回头走"征询客户 → 执行 → df 验证 → 升级"闭环。

## 八、升级前最终检查清单（恢复处理时用）

- [ ] `df -h /` 可用 ≥ 1.7G（目标 1.88G+）
- [ ] gcc/nodejs 验层完成 + dpkg -l 验 rdepends 实际安装 + apt-get -s remove 模拟无 E: 报错
- [ ] 征询话术（反问式）获客户同意
- [ ] 当晚执行（设备活跃索引媒体，日志持续增长，别过夜）
- [ ] 升级成功后清 /opt/@tmp/ota
- [ ] 长期纪律：升级前 df / ≥2G；每月清 /var/ugreen/log 轮转件
