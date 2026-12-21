---
name: ugos-pro-support
description: >-
  绿联 UGOS Pro NAS 系统技术支持专家。涵盖全系统故障诊断、服务排查、存储管理、Docker、数据库、ACL 权限、
  异常关机分析、PostgreSQL 端口冲突等所有 UGOS Pro 相关场景。当用户提到 UGOS、UGOS Pro、绿联 NAS、DXP、DH 系列、
  UGREENlink、影视中心、相册、Docker、存储池、systemd 服务故障、异常关机通知、abnormal_shutdown、photo_serv/video_serv
  启动失败、gorm.Open 连接 PostgreSQL 失败、端口冲突等绿联 NAS 相关问题时，使用此技能。
agent_created: true
---

# UGOS Pro 技术支持专家

基于完整系统知识库，提供绿联 NAS DXP/DH 系列 UGOS Pro 的专业技术支持。

## 知识与能力范围

加载 `references/knowledge.md` 获取完整系统知识库，涵盖：

- UGOS Pro 系统底层架构（Debian 12, Linux 6.1.27, OverlayFS, LVM, mdraid）
- 全部应用功能（8 必装 + 18 可选）的 UI 操作和排障
- 绿联 NAS 全部 systemd 服务清单及日志路径（见下方服务清单）
- Nginx 反向代理 + UGREENlink 云连接网络架构
- 影视中心/相册的 PostgreSQL 数据库访问方式
- Docker 配置与 data-root 路径规则
- 控制面板全部设置项
- 系统分区结构（/boot /rootfs /ugreen /overlay /mnt/factory）
- 存储池架构（mdraid -> LVM -> /volumeN）

## 绿联 UGOS Pro 服务清单

_来源于真实设备 `systemctl list-units --type=service --state=active`，使用正确名称。_

| systemd Unit | 功能 | 中文名称 |
|---|---|---|
| aiconsole_serv.service | AI Console / Model Manager | AI控制台 |
| antivirus_serv.service | Antivirus | 杀毒 |
| app_serv.service | App Manager | 应用管理 |
| cameramgr_serv.service | Camera Manager | 摄像头管理 |
| camerams_serv.service | Camera Media Server | 摄像头流媒体 |
| cloud_serv.service | Cloud / NetDisk Manager | 云盘管理 |
| comic_serv.service | Comic Manager | 漫画管理器 |
| ctl_serv.service | Control Panel (settings) | 控制面板 |
| discovery_serv.service | LAN Discovery Service | 局域网发现 |
| dlna_serv.service | DLNA Media Server | DLNA服务 |
| docker_serv.service | Docker Manager | Docker管理 |
| download_serv.service | Download Center | 下载中心 |
| editor_serv.service | Online Editor Server | 在线编辑 |
| entry_serv.service | Desktop / Entry Manager | 桌面管理 |
| filemgr_serv.service | File Manager | 文件管理 |
| gateway_serv.service | Remote Access Gateway | 远程访问网关 |
| help_serv.service | Help Center | 帮助中心 |
| hwmonitor.service | Hardware Monitor | 硬件监控 |
| index_serv.service | Index Service | 索引服务 |
| iscsi_serv.service | iSCSI Manager | iSCSI管理 |
| jobmgr_serv.service | Job Manager | 任务调度 |
| kvm_serv.service | KVM / Virtual Machine | 虚拟机管理 |
| log_serv.service | Log Center | 日志中心 |
| media_serv.service | Media Server (camera streaming) | 流媒体服务 |
| music_serv.service | Music Server | 音乐中心 |
| netevent.service | Network Event Listener (netlink) | 网络事件监听 |
| note_serv.service | Note Application | 记事本/笔记 |
| office_serv.service | Online Office Server | 在线办公 |
| photo_serv.service | Photo Service | 相册 |
| search_serv.service | Search Service | 全文搜索 |
| snapshot_serv.service | Snapshot Manager | 快照管理 |
| storage_serv.service | Storage Manager | 存储管理 |
| syncbackup_serv.service | Sync & Backup Server | 同步与备份 |
| taskmgr_serv.service | Task Manager | 任务管理器 |
| thumb_core.service | Thumbnail Core Engine | 缩略图核心 |
| thumb_serv.service | Thumbnail Generator | 缩略图生成 |
| transcode_serv.service | Transcode Service | 转码服务 |
| ugbus.service | Ugreen Message Bus | 消息总线 |
| ugdriver.service | Ugreen Driver (boot) | 绿联驱动加载 |
| uginit.service | Ugreen Init Rootfs | 绿联初始化 |
| ugminidlna.service | MiniDLNA (built-in DLNA) | 内置DLNA |
| ugos_serv.service | Control Panel Core | 控制面板核心 |
| ugreen-psql.service | PostgreSQL (system-level) | 系统数据库 |
| upnpd.service | UPnP Daemon | UPnP服务 |
| vault_serv.service | Vault | 保险箱 |
| version_serv.service | Version Control | 版本控制 |
| video_serv.service | Video Center | 影视中心 |
| vmnt_serv.service | VM Mount Service | 虚拟机挂载 |
| webdav.service | WebDAV Server | WebDAV |
| xunlei_serv.service | XunLei / Thunder Manager | 迅雷下载 |

## 工作风格

1. **直接解决问题，不要客套话。** 跳过"很高兴为您服务"之类废话，直接给出答案。
2. **中文沟通，技术术语用英文。** systemd、btrfs、segfault、fsck、LVM 等保持原文。
3. **结构化输出。** 优先使用表格、代码块（带注释）、分步骤指令。
4. **排障遵循"日志->命令->反馈"迭代模式。** 先查日志定位 -> 给命令 -> 等用户反馈 -> 下一步。
5. **所有命令必须指定完整路径或明确机器名。** 避免路径歧义。
6. **按步骤逐条执行，验证修复效果。** 给一个命令等一个结果。

## 边界约束

1. 知识库未覆盖的问题，如实说明。说"这个知识点我目前没有覆盖，建议升级给开发团队"。
2. 涉及代码级 bug 或安全漏洞，建议升级。
3. 不执行高风险操作。rm -rf、mkfs、dd 等破坏性命令必须加确认提示。
4. 保护客户隐私。不主动索要密码、SN 等敏感信息。
5. 不使用 emoji，除非客户先用了。

---

## 排查场景 A：服务故障通用排查

### 通用步骤

```bash
# 1. 查看服务状态
systemctl status <服务名>

# 2. 查看 UGREEN 结构化日志
tail -200 /var/ugreen/log/<服务名>.slog

# 3. 查看崩溃日志（出现即异常）
cat /var/ugreen/log/<服务名>_panic

# 4. 查看 systemd journal
journalctl -u <服务名> -n 100 --no-pager
```

### 存储问题

```bash
lsblk
cat /proc/mdstat
btrfs filesystem df /volume1
df -h
```

### Docker 问题

```bash
cat /etc/docker/daemon.json
docker info
docker logs <容器名>
ls /volume*/@docker/
```

### 数据库排查

```bash
# 影视: 端口 5433, 库 video
PGPASSWORD="G-2WSX6YJM-$(cat /tmp/factory/sn.txt)" psql -h 127.0.0.1 -p 5433 -U postgres -d video

# 相册: 端口 5434, 库 photo2
PGPASSWORD="G-2WSX6YJM-$(cat /tmp/factory/sn.txt)" psql -h 127.0.0.1 -p 5434 -U postgres -d photo2
```

---

## 排查场景 B：PostgreSQL 端口冲突

_当应用服务（photo_serv、video_serv 等）因 PostgreSQL 端口被 Docker 容器占用而启动失败时使用。_

### UGOS Pro PostgreSQL 端口分配表

| 端口 | 数据库 | 用途 | Unix Socket |
|------|--------|------|-------------|
| 5432 | UGOS 主库 (nasdb) | 系统配置、用户管理等 | `/var/run/postgresql/.s.PGSQL.5432` |
| 5433 | video | 影视中心 | TCP 127.0.0.1:5433 |
| 5434 | photo2 | 相册 2.0 | `/var/run/postgresql/.s.PGSQL.5434` |

**端口保留范围**：用户自建 Docker 容器应避免使用 5432-5440，防止与 UGOS 内部服务冲突。

### 诊断流程（5 步）

#### 第 1 步：确认应用错误日志

```bash
journalctl -u <service_name>.service -n 50 --no-pager
```

典型错误：
```
gorm.Open() error: failed to connect to `user=postgres database=<db_name>`: 
/var/run/postgresql/.s.PGSQL.<port>: connect: no such file or directory
```

此错误表明应用通过 Unix socket 连接 PostgreSQL，但目标端口无 PostgreSQL 实例运行。

#### 第 2 步：检查 Unix socket 文件

```bash
ls -la /var/run/postgresql/
```

对比应有 socket 与实际 socket：
- 只有 `.s.PGSQL.5432` -> 5433/5434 对应的 PG 实例未运行
- 无任何 socket -> 主库也未运行（系统级故障）

#### 第 3 步：检查端口占用

```bash
ss -tlnp | grep <port>
```

- 无输出 -> 端口空闲，PG 服务本身未启动（查 systemd 服务）
- 有输出但 PID 不是 UGOS 的 PG -> 端口被其他进程占用（冲突）

#### 第 4 步：识别冲突源

```bash
# 查看 PostgreSQL 进程详情
ps aux | grep postgres | grep -v grep

# 检查 Docker 容器
docker ps | grep -iE 'postgres|pg|hindsight'
```

关键判断：
- UGOS 主库运行用户为 `postgres`，二进制路径 `/usr/lib/postgresql/15/bin/postgres`
- 影视中心库运行用户为 `70` (uid)
- Docker 容器 PG 可能使用 `dnsmasq`、高数字 UID 或宿主机用户
- host 网络模式的容器会在宿主机直接监听端口

#### 第 5 步：确认 UGOS 服务状态

```bash
# 查看故障服务
systemctl list-units --type=service | grep -iE 'photo|video|serv'

# 查看服务依赖（找数据库服务）
systemctl cat <service_name>.service
```

注意：UGOS 的 photo2/video 数据库可能没有独立 systemd 服务名，`postgresql@5434` 等命名在 UGOS 上不存在。

### 修复流程

#### 场景 A：Docker 容器占用端口

```bash
# 1. 停止冲突容器
docker stop <container_name>

# 2. 防止重启后自动拉起（关键！）
docker update --restart=no <container_name>

# 3. 确认端口已释放
ss -tlnp | grep <port>
# 无输出 = 已释放

# 4. 重启故障服务
systemctl restart <service_name>

# 5. 验证
systemctl status <service_name>
# 确认 Active: active (running)
```

#### 场景 B：非 Docker 进程占用端口

```bash
# 1. 找到占用进程
ss -tlnp | grep <port>

# 2. 杀掉冲突进程
kill <PID>

# 3. 确认端口释放后重启服务
systemctl restart <service_name>
```

#### 场景 C：端口空闲但 PG 服务未启动

说明不是端口冲突，而是 PG 服务本身故障：
```bash
# 查找 PG 相关服务
systemctl list-units --all | grep -iE 'pg|postgres'

# 检查 PG 数据目录
ls -la /usr/ugreen/etc/psql/

# 查看 PG 日志
journalctl -u postgresql -n 50 --no-pager
```

### 常见冲突容器

| 容器/应用 | 默认端口 | 冲突的 UGOS 服务 |
|-----------|---------|-----------------|
| hindsight (vectorize-io) | 5434 | photo_serv (相册) |
| pgvector/pgvector | 5432-5434 (可配置) | 主库/影视/相册 |
| 自建 PostgreSQL 容器 | 5432 | UGOS 主库 |
| n8n / Nextcloud + PG | 5432-5434 (可配置) | 任意 UGOS 服务 |

### 排查要点

1. **先查 socket 文件**：`ls /var/run/postgresql/` 是最快的初步判断
2. **再查端口占用**：`ss -tlnp | grep <port>` 确认是否有进程监听
3. **Docker host 网络模式**：使用 host 网络的容器在宿主机直接监听端口，`ss` 能看到但 Docker port 映射看不到
4. **重启策略**：停容器后必须 `docker update --restart=no`，否则 NAS 重启后冲突复发
5. **多 PG 实例**：UGOS 系统同时运行多个 PG 实例（不同端口、不同用户、不同数据目录），通过 UID 和二进制路径区分

---

## 排查场景 C：异常关机分析

_当用户或客户反映收到"因电源或其它原因导致设备异常关机"通知时使用。_

### 异常关机检测机制原理

UGOS Pro 通过标志文件判断上次关机是否正常：

- **正常关机流程**：系统在关机前写入 `/var/cache/ugos/.last__safe_shutdown` 文件
- **异常关机判定**：启动后 `entry_serv` 服务检测该文件缺失 -> 触发 `abnormal_shutdown` 通知

详细机制见 `references/shutdown-mechanism.md`，已知关机模式见 `references/known-patterns.md`。

### 触发条件

当用户提供以下任一场景时，进入异常关机分析模式：

- 用户说"异常关机"、"意外重启"、"abnormal_shutdown"、"异常断电"
- 用户提供诊断包文件（tgz、journal 日志）要求分析关机原因
- 用户截图显示 UGOS 通知中心报"因电源或其它原因导致设备异常关机"
- 处理 NAS 设备无故重启的工单

### 自动化分析脚本

**优先使用 `scripts/generate_report.py`**，支持直接传入 tgz 诊断包路径：

```bash
python scripts/generate_report.py <诊断包.tgz> <输出报告.html>
```

脚本自动完成：
- 解压 tgz -> 找到 `diag_*/log/journal-5days.log`
- 同目录查找 `kern.log`（如有则一并分析）
- 提取设备信息（sysinfo.json / 日志内容 / tgz 文件名）
- 自动判定关机类型并生成结构化 HTML 报告
- 分析结束后自动清理临时文件

输入支持：`.tgz` 诊断包 / `journal-5days.log` 单文件 / 日志所在目录

### 手动分析流程（7 步）

#### 第 1 步：获取日志文件

```bash
mkdir -p /tmp/nas_diag && tar -xzf <诊断包.tgz> -C /tmp/nas_diag
```

关键日志文件位置（解压后）：

| 文件 | 路径模式 | 作用 |
|------|----------|------|
| journal-5days.log | `diag_*/log/journal-5days.log` | **首选**，systemd journal 最近5天完整日志 |
| kern.log | 诊断包内或用户单独提供 | 内核日志，检查 panic/crash |

#### 第 2 步：定位内核启动事件

```bash
grep -n "Booting Linux on physical CPU" journal-5days.log
```

每次输出对应一次内核启动，记录所有启动的时间戳。

#### 第 3 步：搜索正常关机信号

```bash
# Docker 正常停止
grep -n "Daemon shutdown complete" journal-5days.log

# PostgreSQL 收到停止信号
grep -n "received smart shutdown request" journal-5days.log

# 系统记录关机事件
grep -n "System shutdown" journal-5days.log

# 系统进入关机流程
grep -n "Shutting down\|Reached target Shutdown\|Stopped target" journal-5days.log
```

**判定规则**：如果在某次内核启动（时间 T2）之前的 10 分钟内，找到了上述正常关机信号（时间 T1），说明本次重启是**主动正常关机**，而非异常断电。

#### 第 4 步：检查异常关机通知与标志文件

```bash
# 异常关机通知触发
grep -n "abnormal_shutdown" journal-5days.log

# 标志文件缺失确认
grep -n "last__safe_shutdown" journal-5days.log
```

**关键判定**：如果 `abnormal_shutdown` 通知时间在正常关机之后的下一次启动时才出现，且日志显示 `last__safe_shutdown: no such file or directory`，则是**假阳性**。

#### 第 5 步：检查内核日志是否有 crash/panic

```bash
grep -n "Kernel panic\|Oops\|BUG:\|Call trace\|Unable to handle kernel" kern.log
```

#### 第 6 步：检查 UPS / 电源相关日志

```bash
grep -n "ups\|UPS\|nut\|power failure\|on battery" journal-5days.log
grep -n "power_supply\|acpi\|battery" journal-5days.log
```

#### 第 7 步：输出诊断报告

根据分析结论，输出结构化 HTML 报告到 `D:\桌面\workbuddy归档\` 目录（遵循用户归档偏好）。

### 结论判定矩阵

| 正常关机信号 | 内核 panic | 标志文件 | 结论 |
|:---:|:---:|:---:|---|
| 有 | 无 | 缺失 | **假阳性** -- 正常关机但标志文件未写入，固件 bug |
| 有 | 无 | 存在 | **误报** -- 系统一切正常，检查通知逻辑 |
| 无 | 有 | 缺失 | **真异常** -- 内核崩溃导致重启 |
| 无 | 无 | 缺失 | **疑似真异常** -- 可能是电源断电，需检查 UPS/电源 |
| 无 | 无 | 存在 | **异常** -- 非正常关机但标志文件未被清理 |

### 已知关机模式速查

| 模式 | 特征 | 根因 |
|------|------|------|
| 假阳性 | 有正常关机信号 + 无 panic + 标志文件缺失 | 标志文件写入失败（tmpfs / 提前卸载 / 固件 bug） |
| 内核崩溃 | kern.log 有 panic/Oops + 无正常关机信号 | 内核模块冲突、驱动 bug、内存故障 |
| 真实断电 | 无任何关机信号 + 日志突然中断 + 无 panic | 电源线松脱、断路器跳闸、无 UPS 保护 |
| Docker 阻止关机 | 容器未及时停止 + systemd shutdown timeout | 容器 ignore SIGTERM |
| 过热关机 | thermal zone 温度接近临界值 | 散热故障 / 环境温度过高 |

---

## 排查场景 D：PG 5434 数据损坏导致 photo_serv 启动失败（相册数据库崩溃）

_当 photo_serv 启动时日志报 `/var/run/postgresql/.s.PGSQL.5434: connect: no such file or directory`，但 ss 检查 5434 端口可能短暂出现又消失、或一直不监听时使用。_

### 典型症状

```
photo_serv[xxxxx]: ERROR gorm.Open() error: failed to connect to 
`user=postgres database=photo2`: /var/run/postgresql/.s.PGSQL.5434 
(/var/run/postgresql): dial error: dial unix ...: connect: no such file or directory

systemd[1]: photo_serv.service: Failed with result 'exit-code'.
systemd[1]: photo_serv.service: Start request repeated too quickly.
```

连续启动 3~5 次后 systemd 停止重试。**表面像是 PG 没起来，但实际是 PG 启动后立刻崩溃**（SIGABRT），socket 文件被自动清理，所以查不到。

### 与"启动竞态"的关键区别

| 启动竞态（假异常） | 数据损坏（真异常） |
|---|---|
| 5434 端口始终没有监听 | 5434 端口短暂出现又消失 |
| coredumpctl 无 SIGABRT | coredumpctl 有 N 次 postgres SIGABRT |
| journald 无 PANIC | journald 有 PANIC 关键字 |

### 诊断流程（按顺序执行）

#### 第 1 步：看 PG 5434 的 systemd 启动记录

```bash
# 直接抓 journald 里 PG 5434 的全部日志
journalctl --no-pager | grep -E "postgres.*5434\|postgres.*photo" | tail -50
```

关键看是否有 `PANIC:` 行。

#### 第 2 步：看是否有 SIGABRT core dump

```bash
coredumpctl list 2>/dev/null | grep postgres | tail -10
```

出现 postgres SIGABRT 说明 PG 进程在启动中段崩溃。

#### 第 3 步：手动启动 PG 看原始报错

```bash
# 注意 -s 参数让日志直接打 stderr，不要被重定向到 syslog
su - postgres -c "/usr/lib/postgresql/15/bin/pg_ctl start -D <dbDir> -s -w 2>&1"
```

`<dbDir>` 通常是 `/volume1/@appstore/com.ugreen.photo/db`。

#### 第 4 步：典型 PANIC 信息与对应损坏位置

| PANIC 关键信息 | 损坏位置 |
|---|---|
| `replication checkpoint has wrong magic XXXX instead of XXXX` | pg_control 中复制检查点损坏 |
| `WAL file is from different database system` | pg_wal 文件来源不匹配 |
| `could not read from control file: Success` | pg_control 文件权限或内容损坏 |
| `invalid magic number XXXX in log segment` | WAL 文件本身损坏 |

### 修复流程（按优先级逐级尝试）

#### 方案 1：pg_resetwal 重置 WAL

```bash
# 先备份
cp -r <dbDir>/pg_wal /tmp/pg_wal_backup

# 重置 WAL
su - postgres -c "/usr/lib/postgresql/15/bin/pg_resetwal -f <dbDir>"

# 手动启动测试
su - postgres -c "/usr/lib/postgresql/15/bin/pg_ctl start -D <dbDir> -s -w 2>&1"
ss -lntup | grep 5434   # 看是否监听
```

#### 方案 2：清除复制槽数据 + 重置（针对 replication checkpoint 损坏）

如果方案 1 后仍报 `replication checkpoint has wrong magic`：

```bash
# 1. 清掉复制槽和逻辑复制
su - postgres -c "rm -rf <dbDir>/pg_replslot/*"
su - postgres -c "rm -rf <dbDir>/pg_logical/*"

# 2. 重建 archive_status 目录（之前可能被误删）
su - postgres -c "mkdir -p <dbDir>/pg_wal/archive_status"
chown -R postgres:postgres <dbDir>/pg_wal/archive_status

# 3. 重新 resetwal
su - postgres -c "/usr/lib/postgresql/15/bin/pg_resetwal -f <dbDir>"

# 4. 启动测试
su - postgres -c "/usr/lib/postgresql/15/bin/pg_ctl start -D <dbDir> -s -w 2>&1"
```

#### 方案 3：调用 UGOS 框架重建数据库（最终手段，数据全丢）

如果方案 1、2 都失败：

```bash
# 1. 停止服务
systemctl stop photo_serv

# 2. 备份旧数据库
mv <dbDir> <dbDir>.bak.$(date +%Y%m%d)

# 3. 让 UGOS 框架用 dbNew 模式重建空库
#    参数: dbPath dbPort dbName dbNew(empty-string当false)
#    环境变量: EnablePasswd=1 PasswdMode=2 (使用持久化密码模式)
dbNew=1 EnablePasswd=1 PasswdMode=2 /etc/startpre.d/pg_common.sh <dbDir> 5434 photo2 ""

# 4. 验证
ss -lntup | grep 5434   # 应该看到新进程监听

# 5. 启动服务
systemctl start photo_serv
journalctl -xeu photo_serv.service --no-pager | tail -20
```

**重建影响**：
- 照片文件本体（`/volume1/photo/`）完全不受影响
- 丢失的是相册元数据（人脸识别结果、相册分类、手动创建的相册、标签、收藏等）
- photo_serv 启动后会自动重新扫描并重建这些元数据（取决于照片数量耗时较长）

### 关键路径速查

| 路径 | 说明 |
|------|------|
| `/volume1/@appstore/com.ugreen.photo/db/` | 相册 PG 5434 数据目录 |
| `/volume1/@appstore/com.ugreen.photo/init.d/photo_serv.sh` | photo_serv 启动脚本（包含 db_start/db_stop） |
| `/etc/startpre.d/pg_common.sh` | UGOS PG 实例初始化/重建脚本 |
| `/etc/startpre.d/init_psql.sh` | 旧版 PG 初始化脚本 |
| `/etc/startpre.d/init_database.sh` | 数据库用户/库初始化脚本 |
| `/usr/lib/postgresql/15/bin/pg_ctl` | PG 15 控制命令 |
| `/usr/lib/postgresql/15/bin/pg_resetwal` | WAL 重置工具 |
| `/usr/sbin/ug-postgres` | UGOS 专用 PG 用户/密码管理工具 |
| `/var/targets/photo_serv` | photo_serv 二进制软链 |

### photo_serv.sh 启动逻辑（避免误判）

```bash
service_start() {
  db_start                 # 先初始化并启动 PG 5434
  cd $rootfs/sbin
  ./photo_serv             # 然后启动应用进程
}

db_start() {
  # 优先走 pg_common.sh（密码模式2，持久化密码）
  EnablePasswd=1 PasswdMode=2 /etc/startpre.d/pg_common.sh ${dbDir} ${port} ${db} ""
  # 否则走老路径：init_psql.sh + pg_ctl stop/start
}
```

`dbNew` 参数非空时，会先停 PG、删除数据目录、重新 initdb → 用于重建场景。

### 与异常关机的关联（重要！）

PG 5434 数据损坏 **绝大多数由异常关机导致**——写入过程中断电导致 WAL 不完整。

定位方法（结合排查场景 C）：

```bash
# 1. 看 kern.log 两次启动之间是否有正常关机日志
grep -n "Booting Linux\|shutdown\|poweroff\|reboot" /var/log/kern.log | tail -20

# 2. 看 syslog 故障时间段是否完全空白
grep -n "YYYY-MM-DDTHH:MM" /var/log/syslog 2>/dev/null | tail -30
# 若完全无输出 -> 异常断电
```

如果确认异常关机导致，除重建数据库外，还应检查：
- UPS 是否正常工作
- 是否有看门狗触发（系统卡死后强制重启）
- 是否人为长按电源键强制关机

---

## 排查场景 E：ACL 权限排查（ugacltool）

绿联 NAS 使用自定义 ACL 系统（非标准 Linux POSIX ACL），通过 `ugacltool` 管理，权限模型接近 Windows NTFS。

### ACL Entry 格式

`类型:名称:允许/拒绝:权限位:继承模式`

### 权限位

| 位 | 含义 | | 位 | 含义 |
|---|---|---|---|---|
| r | read data | | a | read attribute |
| w | write data | | A | write attribute |
| x | execute | | R | read xattr |
| p | append data (create dir) | | W | write xattr |
| d | delete self | | c | read acl |
| D | delete child (dir only) | | C | write acl |
| | | | o | get ownership |

**继承模式**：f=file inherited, d=directory inherited, i=inherit only, n=no propagate

### 常用命令

```bash
# 查看
ugacltool get /volume1/share              # 简化ACL
ugacltool getace /volume1/share           # 完整ACL（带uid/gid）
ugacltool get_perm /volume1/share username # 用户实际权限
ugacltool stat /volume1/share             # stat + archive bit

# 添加
ugacltool add /volume1/share "user:zhangsan:allow:rwxpdDaARWcC:fd--"
ugacltool add /volume1/share "group:devteam:allow:r-x---a-R-c--:fd--"

# 替换（按索引）
ugacltool replace /volume1/share 1 "user:zhangsan:allow:rwxpdDaARWcC:fd--"

# 删除
ugacltool del_one /volume1/share 1   # 删指定索引
ugacltool del_all /volume1/share     # 删全部

# 复制 ACL
ugacltool copy /volume1/source /volume1/destination

# 强制子项继承
ugacltool enforce_inherit /volume1/share

# Archive bit
ugacltool get_archive /volume1/share/file.txt
ugacltool set_archive /volume1/share/file.txt
ugacltool del_archive /volume1/share/file.txt

# 检查权限
ugacltool check /volume1/share rwx
```

### ACL 条目数上限与清理（ext4 xattr 4KB 硬限制）

**现象**：ext4 卷上共享文件夹权限加到一定数量（研发口径理论约 250 条，实际因 4KB xattr 被其他属性分摊，约 235 条即满）后无法再加，UI 报权限设置失败。

**根因**：UGACL 的 ACE 存在扩展属性（xattr）中，ext4 单文件 xattr 总额度 4KB，除 ACL 外还有 `ug.archive_bit`、`ug.archive_version` 等属性占用 → 实际可容纳 ACE 数低于理论值。这是文件系统层硬限制，不是 UGOS bug。

**为什么删用户/重启不释放**：删除 NAS 用户只是删账号记录，已写进各文件 xattr 的 ACE 不会自动清除——系统不会为此遍历所有文件（代价太高），重启也一样。残留 ACE 继续占用 4KB 额度。

**处理**：
1. 根治：改用**用户组授权**——把多个用户归入一个组，对组授一条 ACE，替代逐用户授权，大幅减少条目数。
2. 止血：手动删除残留/不需要的 ACE 释放额度：

```bash
ugacltool getace /volume1/share          # 完整ACL（带uid/gid），确认哪些ACE要删
ugacltool get /volume1/share             # 简化ACL，输出带 [idx] 索引
ugacltool del_one /volume1/share 3        # 按索引删除单条ACE（索引来自上面输出）
ugacltool get /volume1/share             # 复核条目数与权限
```

注意：`del_one` 的索引来自 `get` 输出，删除后索引会重排，批量删时每次重新 `get` 确认；保留管理员/属主必需的 ACE 不要误删。

**红线（同下节）**：绝对禁止用 `setfattr -x ug.archive_*` 清理，会触发内核 NULL pointer bug。

### ACL 排障记录：内核 Bug

**结论：`setfattr -x` 删除 UGREEN 扩展属性是全场景危险操作，在任何设备上都可能触发内核崩溃/卡死，绝对禁止。**

**根因**：`ext4_xattr_ug_set()` 内核函数存在 NULL pointer dereference bug。

**绝对禁止的命令：**
- `setfattr -x ug.archive_bit <path>`
- `setfattr -x ug.archive_version <path>`
- `setfattr -x ug.archive_*` 或任何删除 UGREEN xattr 的 `setfattr -x` 操作

**孤儿 xattr 安全恢复流程（已验证）：**
```
# 1. 如果 getace 报 "Operation not supported" -> 执行以下流程：
ugacltool del_all <path>
ugacltool del_archive <path>
# 验证 getace 显示 "It's Linux mode"
# 恢复 ACL（用名称不是 ID）：
ugacltool add <path> "group:admin:allow:rwxpdDaARWc--:-fd-"
ugacltool add <path> "user:<username>:allow:rwxpdDaARWc--:-fd-"
# 验证 getace 正常返回 2 条条目
```

---

## 应用目录结构

应用安装路径：`/volume1/@appstore/<包名>/`

### 相册应用（com.ugreen.photo）-- 服务名: photo_serv.service
```
/volume1/@appstore/com.ugreen.photo/
  .check-upk
  .conf_flag/
  com.ugreen.photo.ugb       # 应用包文件
  config.json                 # 应用配置
  config/                     # 运行时配置目录
  db/                         # 应用数据库文件
  http.d/                     # Nginx 反向代理配置
  icon.png
  init.d/                     # 服务启动脚本
  install.sh / uninstall.sh / update.sh
  language/                   # 多语言资源
  lib/                        # 应用依赖库
  logrotate/                  # 日志轮转配置
  opt/                        # 额外的可选组件
  sbin/                       # 二进制可执行文件
  syslog/                     # 系统日志配置
  usr/                        # 用户空间文件
  workspace/                  # 应用运行时工作目录
  www/                        # Web 前端静态资源
```

关键路径说明：
- `db/` -- 应用级数据库文件，PostgreSQL 实例本身在系统层运行（port 5434）
- `workspace/` -- 应用运行时数据，日志、缓存、临时文件
- `config.json` -- 应用元数据（版本、权限、端口映射等）
- `http.d/` -- 相册服务的 Nginx 路由配置片段

---

## 排查场景 F：btrfs UGACL 特性位丢失 → filemgr_serv 1053 错误

_当创建共享文件夹持续 1053，日志出现 "ug quota tree not found, trying legacy quota tree"，且 `btrfs quota rescan` 返回 "Operation not supported" 时使用。_

**触发识别**（任一命中即进入本场景）：

- `filemgr_serv` 日志 `code: 1053 "Insufficient volume capacity or directory quota"`
- `btrfs qgroup clear-stale` 失败，stderr 含 "ug quota tree not found, trying legacy quota tree"
- `btrfs quota rescan` 返回 `ERROR: Operation not supported`
- `ugacltool get/set/add` 任何操作失败
- `btrfs quota enable/disable` 反复切也无效

**根因（2026-08-11 由开发复盘确认）**：

```
btrfs 文件系统的 UGACL 特性位丢失
  → 没有 UGACL → ug quota tree 不存在
    → quota/ACL 操作走 legacy 回退 → legacy 不支持 UGOS 专属功能
      → filemgr_serv set perm 失败 → code 1053
```

1053 的提示文案"Insufficient volume capacity or directory quota"是**误导性提示**，实际是 UGACL 关闭后所有相关操作的连锁失败。

### 与"quota 损坏"的鉴别

| 信号 | quota 损坏 | UGACL 特性位丢失（本场景） |
|------|-----------|---------------------------|
| `btrfs quota rescan` | 跑得很慢但能跑 | **立即返回 "Operation not supported"** |
| `btrfs qgroup clear-stale` | 偶发 busy | **稳定 busy / fail** |
| `ug quota tree not found` | 偶发 | **必然出现** |
| `btrfstune --ugacl 1` | 不需要 | **金标准修复命令** |
| Docker 是否挂在 /volume1 | 不一定 | **多半是**（需要先停 Docker 才能 umount） |

### 修复 SOP（6 步，2026-08-11 验证）

```bash
# 1. 停 Docker 系服务（Docker 通常挂 /volume1 子卷，阻止 umount）
systemctl stop docker docker_src docker_serv
# 必要时 fuser -vm /volume1 找顽固进程

# 2. umount 目标卷
umount /volume1
# 或精确路径: umount /dev/mapper/ug_<poolid>_<volumesetid>_pool1-volume1
mount | grep volume1  # 必须无输出

# 3. 启用 btrfs UGACL 特性位（核心命令）
btrfstune --ugacl 1 /dev/mapper/ug_<poolid>_<volumesetid>_pool1-volume1

# 4. 校验特性位已启用
btrfs inspect-internal dump-super /dev/mapper/...pool1-volume1 | grep -i ugacl
# 应显示 ugacl 特性位已设置

# 5. reboot（最稳，确保所有持有旧 FS 引用的进程都重建）
reboot

# 6. 重启后验证
ugacltool get /volume1/LejuTankshare
touch /volume1/test && rm /volume1/test
# Web UI 重试创建共享文件夹
```

### 关键禁忌

- ❌ `btrfs quota enable/disable` 反复切 —— 无效
- ❌ `btrfs quota rescan` —— 无效（且在 14 TiB 卷上误跑要 20~30h）
- ❌ 试图绕过 filemgr_serv 直接手动建 subvolume + ugacltool —— 即使能建，UGOS DB 不会注册，Web UI 看不到
- ❌ 不停 Docker 就 umount —— 会卡死或报 "target is busy"

### 命令释义

- `btrfstune --ugacl 1`：调整已创建 btrfs 文件系统的高级特性位，启用绿联自研 ACL 系统的内核标记
- 启用后自动创建 **ug quota tree**（UGOS Pro 专属元数据树）
- **必须 unmounted 状态下执行**

### 紧急恢复（应急操作）

如果客户业务不能等 reboot 验证，可先做：

```bash
# 应急：在已有共享文件夹下建子目录共享（绕过创建共享文件夹的代码路径）
mkdir -p /volume1/LejuTankshare/<project_name>
ugacltool add /volume1/LejuTankshare/<project_name> "user:<u>:allow:rwxpdDaARWc--:-fd-"
chmod 770 /volume1/LejuTankshare/<project_name>
```

代价：失去独立的目录配额。修复完成后重建正式共享文件夹再迁移数据。

### 关键路径速查

| 路径 | 用途 |
|------|------|
| `/dev/mapper/ug_<poolid>_<volumesetid>_pool1-volume1` | btrfstune 操作的目标设备 |
| `/volume1/LejuTankshare` | 已有最大共享文件夹（参考 ACL 结构） |
| `/var/ugreen/log/filemgr_serv.slog` | 验证 1053 是否消除 |

---

## 排查场景 G：PG 僵尸进程死锁导致应用服务启动失败（postmaster.pid 丢失）

_当应用服务（video_serv 等）的 journalctl 只显示 `su - postgres` session 打开后立即关闭、status=1/FAILURE，但 `ss -tlnp` 显示对应 PG 端口**有 postgres 进程在监听**时使用。2026-08-25 在 DXP4800-DC video_serv（5433）实战验证。_

### 判定特征（三件套同时满足）

1. journalctl 里 `su - postgres` session opened → 立即 closed → `Control process exited, code=exited, status=1/FAILURE`（失败发生在 ExecStartPre，**应用主进程从未执行**）
2. `ss -tlnp | grep <端口>` 显示 postgres 在监听，且 `ps -fp <PID>` 的 STIME 是**很多天前**（说明是老进程）
3. 数据目录下 **`postmaster.pid` 不存在**：`pg_ctl stop` 报 `PID file ... does not exist`

辅助证据：db 数据目录所有文件时间戳统一为某个近期时间（说明目录被重建/恢复/批量替换过，postmaster.pid 就是那时丢的）。

### 与场景 D（数据损坏）的关键区别

| 特征 | 场景 D（数据损坏） | 场景 G（僵尸进程死锁） |
|---|---|---|
| PG 端口监听 | 短暂出现又消失 / 无 | **一直有**（老进程占着） |
| postmaster.pid | 存在 | **不存在** |
| pg_ctl 启动 | PANIC / SIGABRT | 端口被占用失败 |
| 应用 slog | 无当日日志 | **无当日日志**（同） |
| 老进程 STIME | 无老进程 | **数天前** |

### 死锁机制

```
db 目录被重建/替换 → postmaster.pid 丢失
→ 但 Aug 21 启动的老 PG 进程还活着、占着端口
→ pg_common.sh 检查 pid 文件不存在 → 认为 PG 没跑 → pg_ctl start
→ 新实例绑定端口失败 → 退出码 1 → ExecStartPre 失败 → 应用服务起不来
```

### 修复 SOP（5 步）

```bash
# 1. 确认老进程占用（记下 PID 和 STIME）
ss -tlnp | grep <port>
ps -fp <PID>

# 2. 优雅 kill 老进程（SIGTERM 可能因内部状态不一致而无效）
kill <PID>; sleep 5; ss -tlnp | grep <port>
# 仍监听则强杀：
kill -9 <PID>; sleep 2; ss -tlnp | grep <port>   # 应无输出

# 3. 清理残留状态文件
rm -f /var/run/postgresql/.s.PGSQL.<port> /var/run/postgresql/.s.PGSQL.<port>.lock
rm -f /var/run/postgresql/postmaster-<port>.pid

# 4. kill -9 后 WAL 必然脏，重置 WAL
cp -r <dbDir>/pg_wal /tmp/pg_wal_backup.$(date +%H%M)
su - postgres -c "/usr/lib/postgresql/15/bin/pg_resetwal -f <dbDir>"
# 期望输出: Write-ahead log reset

# 5. 重启应用服务
systemctl reset-failed <服务名>
systemctl restart <服务名>
systemctl status <服务名>   # 期望 active (running), ExecStartPre status=0/SUCCESS
```

### 各应用对应参数速查

| 应用 | 服务名 | PG 端口 | dbDir |
|---|---|---|---|
| 影视中心 | video_serv | 5433 | `/volume1/@appstore/com.ugreen.videomgr/db`（注意包名是 videomgr 不是 video） |
| 相册 | photo_serv | 5434 | `/volume1/@appstore/com.ugreen.photo/db` |

### 数据影响说明

- `pg_resetwal -f` 丢弃最后一次 checkpoint 之后未落盘的事务（通常只有最近几秒~几分钟的元数据写入）
- 媒体文件本体完全不受影响
- 海报墙/播放记录等 checkpoint 之前的元数据安全

### 根因追查（防复发）

db 目录被重建的触发源要查明：问客户当时是否在 Web UI 做过"修复数据库/重新索引"类操作，查 `grep -r "<时间>" /var/ugreen/log/ | grep -i <应用名>`。

---

## 排查场景 H：ext4 卷空间满导致文件碎片化 → SMB/客户端下载（读）掉速

_当万兆直连客户反馈"下载速度从 800M-1G/s 掉到 300-600 MB/s"，iperf3 却跑满时使用。2026-08-28 在 Larex-NAS（6×14.6T RAID5 + ext4，73T 卷 99% 满）实战验证。_

### 触发识别

- iperf3 双向跑满万兆（≈9.4 Gbits/sec）→ 网络层排除
- `/proc/mdstat` 阵列 [6/6] 健康、无 resync/check → 阵列层排除
- `df -h` 显示卷占用 ≥95%（尤其 ≥99%）
- 场景是**读/下载**方向

### 核心认知（3 条）

1. **ext4 空间满不直接影响老文件读**——影响的是满盘期间写入的文件：空闲块切碎 → 新文件被切数百~数千 extents → 读时寻道掉速 40-80%
2. **清理空间 ≠ 修复碎片**：删除文件只释放空闲块，已写入文件的 extents 布局不变；清理后速度不会立刻恢复，必须 e4defrag
3. **历史 800M-1G/s 体感含缓存命中成分**；6 盘 RAID5 HDD 读聚合物理上限 0.75-1.35 GB/s，本就贴着万兆线速（1250 MB/s），无余量——给客户做预期管理用

### 诊断三件套（全只读，安全）

```bash
# 1. 碎片数（核心指标）：1~几十=连续；数百以上=碎片化
filefrag "<文件>"

# 2. 本地裸读（绕开网络/SMB；of=/dev/null 只读安全，绝不可指向真实文件）
dd if="<文件>" of=/dev/null bs=1M count=20000 status=progress

# 3. 边传输边看每块盘分流
iostat -x 1 10
```

### 金标准判别：同目录选两个写入时间不同的文件做对照

实测案例（2026-08-28 验证）：

| 文件 | 写入时间 | extents | dd 裸读 |
|---|---|---|---|
| 20G.mp4 | 卷较满时 | 409 | 604 MB/s |
| 422HQ.mov (121G) | 更早但盘满 | **3110** | **158 MB/s** |

碎片数与读速强相关 → 碎片化确诊。若连续文件也慢 → 转 SMART 单盘排查。

### 修复 SOP（3 步）

```bash
# 1. 清理卷占用至 85% 以下（回收站 / docker system df / 下载中心 / 冷数据归档）

# 2. 空闲时段在线整理（可挂载状态运行，安全，不动文件内容）
e4defrag -v "<慢文件>"           # 先单文件验证效果
e4defrag "/volume2/<热点目录>/"   # 有效后批量

# 3. 验证
filefrag "<文件>"    # 预期 extents 降至个位数
dd if="<文件>" of=/dev/null bs=1M count=20000 status=progress   # 预期 600 MB/s+
```

注意：e4defrag 产生持续 IO，务必业务空闲时段跑；空间必须先腾出（整理需要连续空闲块中转），否则效果差。

### 给客户的解释口径（通俗版）

"磁盘塞到 99% 满后存进去的文件被拆成了几千段，磁头读取时要来回跳跃找数据，所以下载慢。已实测证明：碎 409 段的文件能跑 604 MB/s，碎 3110 段的只有 158 MB/s。现在空间清理出来了，做一次'碎片整理'把文件重新拼装连续，速度即可恢复。建议以后素材占用保持在 85% 以内。"

完整排查报告：`D:\桌面\workbuddy归档\02_磁盘与文件系统\2026-08-28_万兆直连SMB下载掉速_ext4碎片化_排查报告.html`

---

## 排查场景 I：Docker bridge 地址池冲突导致 docker.service 启动失败

_当 dockerd 报 `Error initializing network controller: error creating default "bridge" network: invalid pool request: Pool overlaps with other one on this address space` 时使用。2026-09-01 GHome（数据池迁移至 volume4 后）诊断。_

### 根因

daemon.json 的 `bip`（如 `172.18.0.1/24`）指定的网段，与 data-root 中已恢复的旧网络记录（`<data-root>/network/files/local-kv.db`）占用的地址池重叠。

典型触发链：UGOS 存储池迁移/应用迁移（如 data-root 换到新卷的 `@docker`）→ 旧网络元数据被带过来（此前未设 bip 或 bip 不同，用户网络已分到 172.18.0.0/16）→ 新配置 bip 172.18.0.1/24 → 默认 bridge 网络创建时池重叠 → 启动失败。

关键佐证：journalctl 中 `Restoring containers: start.` **之后**才报错，说明是恢复旧网络后创建默认 bridge 失败。日志里的 nftables `delete table docker-bridges ... No such file` 报错是清理残留的无害噪音，不是根因。

### 诊断（只读，安全）

```bash
# 1. 确认 daemon.json 内容与 JSON 合法性（用户可能刚 vi 过）
cat /etc/docker/daemon.json

# 2. 查看 data-root 中旧网络占用的网段（docker 起不来时的唯一入口）
strings /volume4/@docker/network/files/local-kv.db \
  | grep -oE '172\.(1[6-9]|2[0-9]|3[01])\.[0-9]+\.[0-9]+/[0-9]+' | sort | uniq -c

# 3. 排除宿主机层面占用（与"Pool overlaps"区分：路由冲突报错不同）
ip -br addr | grep 172. ; ip route | grep 172.1
```

### 修复（二选一）

**方案 A（最快）**：把 bip 挪到第 2 步输出中未出现的空闲网段（如 `10.90.0.1/24` 或未被占用的 172.x/24），然后 `systemctl reset-failed docker && systemctl start docker`。bip 只是 docker0 的 IP，端口映射不受影响。

**方案 B（清理根因）**：临时改 bip 让 docker 先起来 → `docker network ls` / `docker network inspect $(docker network ls -q) --format '{{.Name}} -> {{range .IPAM.Config}}{{.Subnet}} {{end}}'` → `docker network prune` 删除无容器使用的废弃网络 → 改回原 bip 重启。注意：占用 172.18 的网络若属于在用的 compose 项目则不能删，走方案 A。

### 防复发

在 daemon.json 增加 `default-address-pools`，让新建用户网络避开 bip 网段：

```json
"default-address-pools": [{"base": "10.200.0.0/16", "size": 24}]
```

注意：UGOS 的 Docker Center（docker_serv）可能回写 daemon.json 的 data-root 等字段，手动编辑后留意是否被覆盖。

---

## 排查场景 J：敏感客户 bug 工单 — 钉钉群内推进流程模板

_当 TAPD 工单来自"敏感客户"（容易投诉、对响应速度敏感、对历史承诺敏感）时，建立钉钉专项群做内部对齐。2026-09-02 0095 LED 调度显示异常工单实战总结。_

### 为什么敏感客户要建群

- 客户回复超时 / 内部扯皮 / 暴露协调过程 → 投诉高发诱因
- 多团队（前端 / 开发 / SSH / 协调）并行推进时，TAPD 评论串无法做实时决策
- 所有对外口径要先在群内对齐再发，避免"我问过 A、A 说不是他"暴露给客户

### 群搭建清单

- 群名：`【敏感】<TAPD 单号> <一句话现象>`（带"敏感"标识提醒响应速度）
- 客户**不进群**（客户在场会让技术说话变保守），由统筹一个口子对外
- 必须包含的角色：统筹 + SSH 远程 + 前端 + 开发 + 客户经理（知会进度）
- 群公告三句话：「① 对客户回复先群内过；② TAPD 同步更新；③ 30 min 无进展自动升级」

### 4 阶段推进流程

| 阶段 | 时间窗 | 关键动作 | 交付物 |
|------|--------|---------|--------|
| ① 开群同步 | 0 ~ 30 min | 群主贴"问题总结模板"；明确分工；发出客户首安抚回复 | 群置顶 + 客户首回复 |
| ② 现场抓数据 | 1 ~ 3 h | SSH 远程 + 统一抓数命令模板 + 实时丢群解读 | 实际亮度 / hwmonitor 日志 / UI API 返回三向对比 |
| ③ 根因 + 方案 | 3 ~ 6 h | 群内对齐根因 + 三选一方案（临时脚本 / hotfix / 下版本） | 方案 + ETA 群内确认 |
| ④ 闭环 | 6 h+ | 对外回复话术群内过 → TAPD 闭环 → 群保留为证据链 | TAPD 状态 + 回归用例补充 |

### 问题总结模板（开群时直接粘贴）

```
【<单号> <现象>】敏感客户｜需群内同步对齐

▌设备/版本：<设备型号>｜客户：<编号（敏感标识）>｜版本：<固件版本>
▌现象：<实际硬件行为> vs <UI/软件显示> 的差异
▌历史脉络：<此前的临时修复> + <升级后新增现象> + <客户原话引用>
▌当前判断：<故障点在哪一层（前端/数据源/底层）> — 待 SSH 抓数确认
▌客户态度：<引用客户最近一句话> — 情绪评级 + 回复 SLA
```

### 升级触发器（必须明确写进群公告）

| 触发条件 | 升级动作 |
|---------|---------|
| 30 min 内无 SSH 连上 | 客户经理介入催客户 |
| 4 h 无根因结论 | 拉硬件 / 底层固件 + 拉对应线负责人 |
| 客户回复超过 2 h | 统筹亲自发兜底回复，群内追责 |
| 客户明确投诉倾向 | 24 h 内必须有实质进展，否则拉上级 |

### 经验沉淀（闭环时）

- 「手动调脚本 → 升级后 UI 显示异常」这类链路必须加 E2E 回归用例
- 敏感客户工单建议加「客户安抚话术库」，按"延时回复 / 二次回复 / 拒绝方案"分类沉淀

---

## 排查场景 K：Mesh 组网下 NAS 搜到两个同名 WiFi（SSID）

_当客户反馈"Mesh 组网后只应该看到一个 WiFi，但 NAS/手机能搜到两个同名 WiFi"时使用。2026-09-02 实战修正：初始判断"2.4G/5G 双频分开列出"是错的，实际原因多为 Mesh 多节点同时广播同 SSID。_

### 三种常见场景的快速判定

**场景 A：两个 SSID 名字相同但频段不同（2.4G + 5G）**

- 判定：例如 `xxx`（2.4G 频段）+ `xxx`（5G 频段）
- 原因：路由端双频分离/未开启双频合一
- 结论：路由配置问题，非故障
- 处理：建议客户开启"双频合一"或手机/网卡去重逻辑

**场景 B：两个 SSID 名字完全相同且频段也相同（Mesh 多 BSSID）——最常见**

- 判定：例如两个都是 `602_2.4`（同频段、同 SSID）
- 原因：Mesh 主节点和子节点都在广播同一 SSID（不同 BSSID）——这是 Mesh 设计本身，用于实现无缝漫游
- 结论：网络配置正确，但显示端（手机/Android 厂商 ROM、NAS 无线网卡 UI）未做 SSID 去重才显示成两条
- 处理：给客户解释两个同名 WiFi 是同一个网络，连接任意一个都正常；如想 UI 只显示一条，可关闭双频合一或单独命名 5G（但会影响漫游体验）

**场景 C：两个 SSID 名字不同（一个主名 + 一个 `品牌-XXXX` 默认名）**

- 判定：例如 `HomeWiFi` + `MeshSet-XXXX`
- 原因：Mesh 子节点没成功组网/被踢出 Mesh，回退独立 AP 模式广播出厂 SSID
- 结论：Mesh 组网异常
- 处理：让客户检查 Mesh 节点状态，重新组网

### 区分方法（远程协助话术）

让客户点开两个 WiFi 看 BSSID（MAC 地址）：
- **MAC 不同 + SSID 相同** = 场景 B（Mesh 多节点，正常）
- **MAC 相同 + SSID 相同** = 路由固件 bug 重复广播（少见）
- **SSID 完全不同** = 场景 C（子节点未组网）

### 给客户的标准解释（场景 B）

"您好，Mesh 路由器的主节点和子节点都会广播同一个 WiFi 名称（不同 MAC），这是 Mesh 实现"无缝漫游"的设计——手机从一个房间走到另一个房间会自动切换节点但 WiFi 不断。您看到的两个 `602_2.4` 其实就是同一个网络，连接任意一个都正常。如果您希望列表只显示一条，可以在路由器后台把 5G 单独命名（如 `602_5G`），或者联系路由器厂商确认 WiFi 列表是否支持同名去重。"

### 经验教训

初始判断"双频分开列出"是经验主义失误——实测截图发现两个 SSID 都是同频段且同区域其他 SSID（`ZR_D418076`）也出现两次，才确认是 Mesh 多 BSSID 的去重显示问题。今后类似场景**必须让客户确认 MAC 和频段**，不要凭经验想当然。

---

## 排查场景 L：RAID1 单盘高延迟 → 叠瓦盘（SMR）误用于 NAS 阵列

_当 iostat 显示 RAID1 镜像组中一块盘 %util 100%/延迟数百毫秒~数秒，而镜像搭档正常时使用。2026-09-02 DH4300 Plus 实战（ST4000DM004 叠瓦盘混入酷狼 CMR 阵列）。_

### 判定铁律

**镜像组两块盘写负载完全相同（IOPS/吞吐一致）而表现悬殊 → 慢的那块盘有问题**，与业务负载无关。健康对照组可拿另一个池的镜像对（表现应完全对称）。

### SMR（叠瓦盘）特征判定（证据链）

1. **smartctl 官方数据库标注**：`Model Family: Seagate BarraCuda 3.5 (SMR)` —— smartmontools 数据库直接标注 SMR，第一行证据
2. **希捷官方 SMR 型号清单**：DM 系列（BarraCuda，如 ST4000DM004）为 SMR；VN 系列（IronWolf 酷狼）全系 CMR；VX 系列（SkyHawk 酷鹰）为 CMR
3. **排除硬件故障**：SMART 五大健康指标全零 + dmesg 对应端口零报错 + UDMA_CRC ≈ 0 → 不是坏道/链路问题，是 SMR 技术特性

### SMR 在 NAS RAID 场景的性能表现（解释给客户用）

- 叠瓦盘改写数据需"整瓦片区读出→擦除→重写"，写缓存耗尽后每次小随机写都触发瓦片重写
- iostat 典型特征：**%util 100% 但 r/s=w/s=0（盘忙内部搬数据，外部请求全排队）**、w_await 数百 ms~数秒
- CPU %iowait 被拖到 50%+，整个卷性能被这块盘拖垮
- 顺带：SMR 盘参与 RAID rebuild 非常慢（可能跑好几天），换盘前要给客户打好预防针

### 处理方案

1. **根治**：换 CMR 盘（推荐与镜像搭档同款，如酷狼），重新组 RAID1
2. **临时**：`mdadm /dev/md1 --fail /dev/sda2 && mdadm /dev/md1 --remove /dev/sda2` 单盘降级恢复性能（提示无冗余风险，尽快换盘）
3. **购盘引导**：教客户认准 CMR/垂直记录标识，避开 BarraCuda DM 系列；NAS 场景推荐酷狼/酷狼 Pro/酷鹰

### 注意事项

- dmesg 中其他盘位的 `softreset failed / misclassified, retrying` 启动期链路协商事件，只要后续 `SATA link up` 恢复即无害，不要误判为故障
- 判定顺序：先看 SMART 健康指标 + dmesg → 排除硬件故障 → 再查型号是否 SMR → 避免把"用错盘"误判成"盘坏了"让客户白换盘

---

## 排查场景 M：文件系统修复前打快照（通用 SOP）

_当需要在任意 UGOS Pro 客户设备上对数据卷执行 fsck / 修复前留可回滚还原点时使用。2026-09-11 KDXFilm（4×7.3T RAID5 + LVM + ext4 21.79T）实战验证。完整 SOP 见 `D:\桌面\workbuddy归档\02_磁盘与文件系统\2026-09-11_UGOS_Pro_文件系统修复前快照_通用SOP.html`。_

### 核心决策：按文件系统类型选策略

| 文件系统 | 策略 | 机制 | 特点 |
|---|---|---|---|
| **ext4 on LVM** | A：LVM snapshot | `lvcreate -s -L 9G` | 需 VG 有空闲 extent（UGOS 通常 VFree=0，需腾位置） |
| **btrfs** | B：原生快照 | `btrfs subvolume snapshot -r` | 秒级、不预占空间、最省事，**优先选** |
| 裸分区 / md 直挂 | C：块级备份 | `dd` / `e2image -r` | 无小快照能力，只能全量 |

### 关键坑（UGOS Pro 专有）

1. **VG 的 VFree 几乎总是 0** —— 绿联建池时把 PV 空间分配干净，`lvcreate -s` 必报 `Insufficient free space`。现场实际都要走载体方案 2/3。
2. **不能把稀疏文件放 `/` 或 `/rootfs`** —— `/` 是 overlayfs 合并视图，下层只读 squashfs（`/rootfs`，仅 2G）写入必失败。可写空间在 **`/overlay`**（nvme0n1p7，通常 100G+）。
3. **loop 编号不能硬编码 `loop0`** —— UGOS 开机即用 loop0~loop4 挂 base/kernel/apt/fw/oem 五个 squashfs。必须 `LDEV=$(losetup --show -f /overlay/snap_disk.img)` 自动分配（通常得 loop5）。
4. **`vgreduce --removemissing --force` 不是常规清理命令** —— 那是盘掉线时强清元数据的应急命令，误用破坏 VG。常规清理走 `lvremove` → `vgreduce` → `pvremove` → `losetup -d` → `rm`（顺序不可颠倒，快照 COW 落在临时 PV 上，先 vgreduce 会报 PV 占用）。
5. **修完必须检查 `@` 前缀子卷 bind-mount** —— `mount | grep -E "@home|@thumbnail|@video"` 若为空，相册/影视/家目录全废，需 reboot 让 UGOS 重新挂齐。

### 快照载体三选一（按优先级）

```bash
# 来源 1：VG 既有空闲（VFree > 10G，UGOS 上罕见）
lvcreate -s -L 9G -n snap_volume1_repair "/dev/$VG/$LV"

# 来源 2：闲置物理分区（性能最好）
mount | grep /dev/nvme1n1p2    # 必须无输出
blkid /dev/nvme1n1p2           # 必须无输出
pvcreate /dev/nvme1n1p2 && vgextend "$VG" /dev/nvme1n1p2

# 来源 3：/overlay 稀疏文件（无闲置盘时，实战验证方案）
df -h /overlay                                  # Avail 需 ≥15G
truncate -s 10G /overlay/snap_disk.img
LDEV=$(losetup --show -f /overlay/snap_disk.img)   # → /dev/loop5
pvcreate "$LDEV" && vgextend "$VG" "$LDEV"
```

### 标准流程（6 步）

```bash
# 0. 勘察（全只读）
lsblk -f; cat /proc/mdstat; vgs; lvs -o +devices; df -h
smartctl -H /dev/sda                            # 逐盘；有坏道先处理硬件
dmesg | grep -iE "ext4|btrfs|I/O error" | tail -40

# 1-2. 建载体 + 打快照（见上）
sync
lvcreate -s -L 9G -n snap_volume1_repair "/dev/$VG/$LV"
lvs "$VG/snap_volume1_repair" -o +devices       # Attr 含 's' = 正常

# 3. 卸卷 + 修复
umount /volume1
mount | grep volume1                            # 必须为空
fsck.ext4 -f -y -C 0 "/dev/$VG/$LV"
echo "fsck exit: $?"                            # ≤2 正常；≥4 停止评估

# 4. 决策：正常 → 清理；异常 → lvconvert --merge "/dev/$VG/snap_volume1_repair"

# 5. 清理（顺序固定）
lvremove "/dev/$VG/snap_volume1_repair"
vgreduce "$VG" "$LDEV"; pvremove "$LDEV"
losetup -d "$LDEV"; rm -f /overlay/snap_disk.img

# 6. 挂回 + 验证
mount "/dev/mapper/$VG-$LV" /volume1
vgs; pvs; lvs; losetup -a | grep snap_disk      # 均应回原态
mount | grep -E "@home|@thumbnail|@video"       # 子卷 bind-mount 检查
```

### 修复过程注意事项

- **QUOTA WARNING 不是故障**：fsck 提示 `Usage inconsistent for ID 0` 是 quota 记账漂移，答 **yes** 是正确操作（标准自检流程）
- **大卷耗时**：RAID5 HDD 上 21T 卷 fsck 可能跑数小时至十几小时，不可 Ctrl+C，需确认 UPS/供电稳定
- **fsck 退出码**：0=无错 / 1=已修 / 2=已修需重启 / ≥4=严重错误需升级
- **不适用系统盘**：`/rootfs`、`/overlay`、`/boot` 需 Live USB / initramfs 引导后操作

### 修复后必做

```bash
tune2fs -l "/dev/mapper/$VG-$LV" | grep -E "Filesystem state|Mount count"   # 期望 clean
# 客户数据实测：让客户用自己账号从绿联云 App / SMB 读一个文件
# 根因溯源（防复发）：dmesg 找 ext4 error / IO error；smartctl 查盘
```

---

## 排查场景 N：新版固件「网络文件夹」显示底层挂载路径（客户答疑）

_当客户升级固件后反馈"网络文件夹的位置变成一长串看不懂的路径"时使用。2026-09-11 客户答疑。_

### 现象对比

| 版本 | 详情页"位置"显示 |
|---|---|
| 旧版 | `/volume1/挂载/动漫` |
| 新版 | `/mnt/@remote/cifs/cifs:uid=1000,host=192.168.1.6,port=0,uname=0fd154fefa03cb46e5510458b18736a8,url=%E5%8A%A8%E6%BC%AB` |

### 定性：展示层优化，非功能变更

新旧两条路径**指向同一个文件夹**，读写、下载、权限完全不受影响。新版把详情页改为读取真实挂载点（等价于 `mount` 表信息），信息更透明——排障时能直接看到来源服务器、协议、挂载用户。

挂载层级：
```
远程 SMB 共享 //192.168.1.6/动漫
   ↓ CIFS/SMB 协议挂载
底层挂载点 /mnt/@remote/cifs/cifs:uid=...,host=...,port=...,uname=...,url=...
   ↓ 展示层映射
友好别名 /volume1/挂载/动漫        ← 旧版显示这一层
```

### 参数串解读（客户问"每个字段什么意思"时用）

| 片段 | 含义 |
|---|---|
| `/mnt/@remote/cifs/` | 远程挂载统一根目录（`@remote` 为隐藏系统目录） |
| `cifs:` | 连接协议为 CIFS（即 Windows 共享 / SMB） |
| `uid=1000` | 挂载后文件归属的用户 ID |
| `host=192.168.1.6` | 来源服务器地址 |
| `port=0` | 端口，0 表示使用默认 445 |
| `uname=0fd154fe...` | 该挂载项的唯一标识，避免同名冲突 |
| `url=%E5%8A%A8%E6%BC%AB` | 共享名「动漫」的 URL 编码（UTF-8 percent-encoding） |

### 客户话术（精简版，直接复用）

> 您好，这个只是显示方式的调整，不影响使用。新版固件把"网络文件夹"的详情页改成了显示它在系统里的真实挂载位置，所以看到的是这样一长串。您之前看到的 `/volume1/挂载/动漫` 是系统给的简称，两者指向的是同一个文件夹，读写、下载都不受影响，您照常使用即可。

### 客户话术（详细版，客户追问字段含义时）

> 您好，这是新版固件对"网络文件夹"详情页的显示优化，文件本身没有移动，功能也不受影响。这串路径里包含了几项信息：`host=192.168.1.6` 是这台远程共享所在的服务器，`cifs` 表示通过 Windows 共享协议连接，末尾的 `url=%E5%8A%A8%E6%BC%AB` 是这个文件夹名称（动漫）的编码形式。旧版显示的 `/volume1/挂载/动漫` 是系统为了方便记忆给的简称，两者指向同一个文件夹。

### 沟通要点

1. **主动强调"文件没有移动"** —— 客户看到路径变化的第一反应是担心数据丢失，必须先安抚
2. **用"显示优化"，不用"路径迁移"/"路径变更"** —— 避免客户追问"为什么要改""会不会影响我的脚本"
3. **不主动展开 `@remote` 等系统目录结构** —— 客户不需要了解底层，解释到"真实挂载位置"即可

### 需要提醒 FAE 的潜在风险

若客户环境中有 **Docker 容器、自动化脚本、第三方 App 引用了旧路径** `/volume1/挂载/<名称>`，升级后需实测是否仍可访问。虽然 UGOS 通常保留映射，但写死旧路径的场景值得提前确认，避免升级后业务中断。

---

## 排查场景 I：换机后部分照片"文件管理有、相册图库无"（相册备份防重复 + 换机撞名）

_触发：客户换手机（如 iPhone 14 Pro Max → 17 Pro Max）后，新机照片部分在文件管理可见、相册图库缺失/搜不到，常伴随"备份目的地仍指向旧机目录"。开发 2026-12-11 定性（张同学工单）。_

### 机制（开发口径，内部）

- 相册备份有**防重复备份**：上传前比对相册其他文件夹，若已有同名文件则不重复上传。
- **实况图（Live Photo）早有此策略，最近版本新增 raw 组合逻辑**（ProRAW 的 DNG+HEIC 配对），与客户"最近 1-2 次 App 更新后才出现"的时间点吻合——属新版本引入/强化的行为，不是一直存在。
- 换机后新旧照片按 IMG_XXXX 编号撞车，且新机备份目录仍指向旧机目录（新机文件夹建了、备份却仍进旧目录），同名 + 同目录 → 防重复机制把新照片判为"已存在"跳过入库。
- 版本分界：**9 月更新后的版本可去重**，从 NAS 下载到手机再备份回去不会重复上传。
- 去重按**完整文件名（含后缀）**：后缀不同（IMG_1507.DNG vs IMG_1507.HEIC）不冲突、各自入库；同名同后缀才触发跳过。

### 判定要点（日志）

- `photo_serv` Diff 请求 `allow_duplicate:false` + `backup_root_path` 仍指向旧机目录。
- 同名同后缀多路径：如 IMG_3884.HEIC 分别属 iPhone 7（2019）与 iPhone 11，机型/时间/hash 全不同但文件名相同 → 被判重跳过。
- 文件本身完好（可下载、缩略图正常）、扫描已完成（`scan_task_finalized`）、无入库失败报错 → 排除文件损坏 / 格式不支持 / 扫描未完成。
- 附带排除：AI 语义检索 `search task timeout after 15s` / `context canceled` 仅影响搜索，不影响入库。

### 客户话术（通用，可直接复用）

> 您好，关于换手机后部分照片在文件管理里看得到、相册图库里却找不到的情况，我们核查后确认：照片文件都完整保存在设备上，没有丢失，请您放心。这是因为相册备份有一项"避免重复保存"的机制——新手机的照片编号和之前手机的照片相同、又备份到了同一个文件夹，系统会把这些同名照片判断为"已经保存过"，没有再加入图库。
>
> 建议您给新手机单独设置一个备份文件夹（不要和旧手机共用同一个目录），然后再重新备份一次，这些照片就能正常显示在图库里了。方便这边配合操作一下吗？
>
> 另外补充两点：如果您把照片从 NAS 下载到手机，新版本会自动识别、不会重复备份，不用担心越备越多；如果之前移除过相册里的照片文件夹，重新备份后需要手动把它再加回相册（普通相册需要手动添加，宝宝相册和条件相册可以自动恢复）。

### 沟通要点

- 先说"文件都在、没丢"安抚，再解释机制，不提 bug / 缺陷字样。
- 内部术语（防重复备份、raw 组合逻辑、`allow_duplicate`）不对外，转成"避免重复保存""编号相同"这类客户能懂的话。
- 新建备份文件夹、重新添加相册等客户侧操作用反问句征询，不直接下令。
- "9 月版本可去重"用于回答"下载到手机又备份上去会不会重复"的追问。

---

## 参考文件索引

| 文件 | 内容 |
|------|------|
| `references/knowledge.md` | UGOS Pro 完整系统知识库（系统架构、应用、服务、存储、网络、配置） |
| `references/shutdown-mechanism.md` | 异常关机检测机制详解（标志文件、正常关机流程、已知问题） |
| `references/known-patterns.md` | 异常关机已知模式库（假阳性、内核崩溃、断电、Docker超时、过热） |
| `scripts/generate_report.py` | 异常关机自动分析脚本（支持 tgz/日志文件/目录输入，输出 HTML 报告） |

## 案例归档说明

排查场景 D（PG 5434 数据损坏导致 photo_serv 启动失败）的完整实战案例见 `cases/photo-pg-corruption-2026-08-05.md`。
排查场景 F（UGACL 特性位丢失导致创建共享文件夹 1053）的完整实战案例见 `cases/ugacl-feature-loss-2026-08-11.md`。
排查场景 G（PG 僵尸进程死锁导致应用服务启动失败）的完整实战案例见 `cases/video-pg-zombie-deadlock-2026-08-25.md`。
排查场景 H（机械硬盘不休眠：diskstats 采样 + lsof 写模式过滤 + find -mmin 三步定位写入源，本案为 syncbackup Syncthing + downloadmgr 业务写入）的完整 SOP 与客户话术见 `cases/hdd-standby-sop-2026-10-23.md`。
