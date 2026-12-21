# 案例：硬盘不休眠排查 SOP（HDD Standby）

- 日期：2026-10-23
- 设备：DX4600-4BD9（ug_2240F5_1727260950_pool1-volume1，4 盘 RAID5 ext4）
- 关联：DX4600-4BD9 工单（同步备份/下载业务写入致四盘无法休眠）
- 同类历史：～傑～ DX4600（旧 OpenWrt 系统，album2/category_sevr 索引写入，最终因系统停更挂起）

## 适用场景

客户反馈机械硬盘从不休眠 / standby 保持不住。先用 `hdparm -y` 手动休眠确认盘本身支持待机、能进去——进得去就是"被吵醒"，进不去才是盘/固件问题。

## 三步排查法（顺序不能反）

### 第一步：diskstats 采样 —— 抓唤醒时刻与读写性质

```bash
for d in sda sdb sdc sdd; do hdparm -y /dev/$d; done
for i in $(seq 1 60); do echo "== $(date +%H:%M:%S)"; grep -E 'sd[abcd] ' /proc/diskstats | awk '{print $3, "reads="$4, "writes="$8}'; sleep 1; done
```

判读：
- **四盘同时醒** = 系统/业务级整阵列活动（服务巡检、卷级写入）；
- **单盘醒** = 指向性读写，顺该盘上的文件查更快；
- reads 不动 writes 涨 = 写入型业务（DB WAL、日志、索引），不是 SMART 巡检/阵列检查（那类是定时读、读完即停）。

### 第二步：lsof —— 抓谁开着文件（加写模式过滤）

```bash
lsof +D /volume1 2>/dev/null | awk '$4 ~ /[0-9]+[uw]/ {print $1, $4, $9}' | sort -u
```

### 第三步：find -mmin —— 抓哪些文件刚被改（补短命进程）

```bash
find /volume1 -type f -mmin -2 -printf '%T+ %p\n' 2>/dev/null | sort | tail -30
```

容器环境补一条：

```bash
docker ps -q | while read c; do docker inspect -f '{{.Name}} {{range .Mounts}}{{.Source}}->{{.Destination}} {{end}}' $c; done
```

## 使用要点（红线）

1. **lsof/find 自身会把盘读醒且大卷全扫很慢**——只在盘已醒着时跑，别拿它们测 standby 保持；测保持只用 `hdparm -C` 轮询（CHECK POWER MODE 不会唤醒盘）。
2. **旧系统（OpenWrt/busybox find）无 `-printf`**，用 `touch /tmp/marker; sleep 120; find /volume1 -newer /tmp/marker` 平替。
3. 休眠策略类命令：`hdparm -y` 立即休眠（下次访问自动醒）、`-Y` 深度睡眠；`hdparm -S <n>` 自动 spindown 定时器（值 = n×5 秒，如 24 = 2 分钟）。写入每几十秒一波时 `-S` 基本等不到空窗，兜底意义有限。

## 本案结论

写入源 = 卷上 @appstore 常驻应用的 SQLite/DB 周期性落盘：
- `com.ugreen.syncbackup`（Syncthing 内核，进程名 syncspace，索引库 sync.db 随重扫持续写）——本案正主；
- `com.ugreen.downloadmgr`（qBittorrent daemon + aria2c 状态落盘）；
- 其余持卷 DB 的嫌疑：netdisk（cloud_ser，夸克/网盘同步）、dlna、antivirus、office、music（postgres nasdb）、photo、aiconsole。

处置顺序（停服务前必须反问征询客户）：
1. 确认客户是否在用同步备份/下载 → 不用则应用中心停用/卸载，停完 standby 测一晚；
2. 在用则建议把下载目录、同步文件夹迁到 NVMe 固态池（机械盘只存冷数据），治本；
3. 仍醒 → 按 lsof 清单逐个停服务收敛（一次一个，停一个测一晚）。

## 客户话术（停用前征询，反问收尾）

> 您好，硬盘无法休眠的原因已定位：是 NAS 上安装的多个应用（同步备份、下载等）在持续读写数据，导致硬盘刚休眠就被唤醒。想跟您确认一下：同步备份和下载功能您还在使用吗？如果暂时不用，停用后硬盘即可正常休眠（停用只是暂停功能，已存数据不受影响，随时可重新启用）；如果仍在用，我们也可以帮您把下载和同步的目录调整到固态硬盘池，让机械硬盘只存不常访问的文件，同样可以休眠。您看哪种方式合适？
