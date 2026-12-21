# 案例：PG 僵尸进程死锁导致 video_serv 启动失败

- 日期：2026-08-25
- 设备：DXP4800-DC
- 故障服务：video_serv.service（影视中心）
- 对应排查场景：G（SKILL.md 排查场景 G）

## 故障现象

- `systemctl start video_serv` 失败，systemd 重试 5 次后放弃（StartLimitBurst=5）
- journalctl 每次都是同一模式：`su - postgres` session opened → 立即 closed → status=1/FAILURE
- 应用 slog（/var/ugreen/log/video_serv.slog）**无当日日志**——主进程从未执行，失败全在 ExecStartPre

## 排查过程

1. `ss -tlnp | grep 5433` → PG 在监听（PID 1092337，STIME **Aug 21**，即老进程）
2. `systemctl cat video_serv.service` → `ExecStartPre=/etc/sysconfig/video_serv.sh`（软链到 init.d/video_serv.sh）
3. init.d 脚本逻辑：`EnablePasswd=1 PasswdMode=2 /etc/startpre.d/pg_common.sh ${dbDir} ${port} "video" ""`
4. db 目录 `/volume1/@appstore/com.ugreen.videomgr/db/` **所有文件时间戳统一为 Aug 25 08:26**（目录被重建/替换过）
5. `pg_ctl stop` 报 `PID file ... does not exist` → postmaster.pid 丢失，但进程活着 → 死锁确诊

## 死锁机制

db 目录被重建时 postmaster.pid 被删，但 Aug 21 启动的老 PG 进程（PID 1092337）继续占着 5433 端口。pg_common.sh 每次启动检查 pid 文件不存在 → 认为 PG 没跑 → pg_ctl start → 端口被老进程占用 → 退出码 1 → ExecStartPre 失败 → video_serv 起不来。

## 修复步骤（成功）

```bash
kill 1092337          # SIGTERM 无效（5秒后仍在监听）
kill -9 1092337       # 强杀，端口释放
cp -r .../db/pg_wal /tmp/pg_wal_backup.$(date +%H%M)
su - postgres -c "/usr/lib/postgresql/15/bin/pg_resetwal -f /volume1/@appstore/com.ugreen.videomgr/db"
                      # 输出: Write-ahead log reset
systemctl reset-failed video_serv
systemctl restart video_serv
                      # active (running), ExecStartPre status=0/SUCCESS ✓
```

## 教训

- 包名纠错：影视中心是 `com.ugreen.videomgr`（不是 com.ugreen.video），先 ls /volume1/@appstore/ 确认
- `ss` 显示端口在监听 ≠ PG 健康，必须比对进程 STIME 与 postmaster.pid 一致性
- journalctl 的 "Control process" 术语指 ExecStartPre/ExecStartPost，失败时主进程不会执行，slog 无日志
- journalctl 命令后不要直接拼 # 注释（被当成参数，--no-pager# 报 unrecognized option）

## 遗留

Aug 25 08:26 是谁重建了 db 目录待查（疑似 Web UI 修复数据库操作或应用更新）。
