#!/bin/bash
# 功能3a：启动"唤醒瞬间抓现场"驻留监听
# 背景：diskidle 日志只记"盘被唤醒"，不记"谁唤醒的"。
#       本脚本 tail -F 监听 Wakeup 事件，一发生就抓当时 IO 增量最高的进程快照。
#
# 【不落盘约束】所有运行产物都在 /tmp（重启自动清空），不往客户硬盘写任何文件。
#   watcher 脚本也生成在 /tmp，不在 /root 或客户数据盘留文件。

if [ "$(id -u)" != "0" ]; then
  echo "=================================================="
  echo " 当前账号 $(whoami) 不是 root，权限不足"
  echo " 监听需要读系统日志、管理进程，请用管理员账号（工具自动提权）"
  echo "=================================================="
  exit 1
fi

LOG=/tmp/ug_sm_wakeup_catch.log
PIDFILE=/tmp/ug_sm_wakeup.pid
WATCHER=/tmp/ug_sm_watcher.sh
LD=$(dirname "$(find /var/ugreen/log /var/log/ugreen -name storage_serv.slog 2>/dev/null | head -1)" 2>/dev/null)
if [ -z "$LD" ]; then echo "找不到 storage_serv.slog，无法启动监听"; exit 1; fi

# 已在运行则不重复启动
if [ -f "$PIDFILE" ] && kill -0 $(cat $PIDFILE) 2>/dev/null; then
  echo "监听已在运行 (PID $(cat $PIDFILE))"
  echo "日志：$LOG"
  exit 0
fi

# 清理上次残留（都在 /tmp）
rm -f "$LOG" "$PIDFILE" "$WATCHER"

# watcher 写到 /tmp（重启自动清除，不落客户硬盘）；用 heredoc 保证引号不转义出错
cat > "$WATCHER" <<'WATCHER'
#!/bin/bash
LOG=/tmp/ug_sm_wakeup_catch.log
LD=$(dirname "$(find /var/ugreen/log /var/log/ugreen -name storage_serv.slog 2>/dev/null | head -1)" 2>/dev/null)
[ -z "$LD" ] && exit 1
# tail -n 0 -F：只抓启动之后的新日志，不回放历史旧记录（否则把几分钟前的唤醒当现场）
tail -n 0 -F "$LD/storage_serv.slog" 2>/dev/null | grep --line-buffered "Wakeup" | while read line; do
  echo "===== WAKEUP $(date '+%F %T') =====" >>$LOG
  echo "$line" >>$LOG
  dev=$(echo "$line" | grep -oE '/dev/sd[a-z]+' | head -1)
  mnt=$(lsblk -n -o MOUNTPOINT "$dev" 2>/dev/null | grep -v '^$' | head -1)
  echo "被唤醒盘: $dev   挂载点: ${mnt:-未找到}" >>$LOG
  # 找占用该盘的进程，做 2 秒 IO 增量采样（不是累计值）
  pids=$(fuser -m "$mnt" 2>/dev/null | tr ' ' '\n' | grep -E '^[0-9]+$' | sort -u)
  if [ -z "$pids" ]; then echo "无进程占用该挂载点" >>$LOG; continue; fi
  snap(){
    for p in $pids; do
      rb=$(grep '^read_bytes' /proc/$p/io 2>/dev/null | cut -d' ' -f2)
      echo "$p $rb $(cat /proc/$p/comm 2>/dev/null)"
    done
  }
  snap >/tmp/.ug_wg1; sleep 2; snap >/tmp/.ug_wg2
  echo "----- 占用该盘的进程 2秒IO增量(KB) -----" >>$LOG
  awk 'NR==FNR{a[$1]=$2;next}{r=$2-a[$1];if(r<0)r=0;if(r>0)printf "%d\t%s\t%d KB\n",$1,$3,r/1024}' /tmp/.ug_wg1 /tmp/.ug_wg2 | sort -k3,3nr | head -15 >>$LOG
  echo "----- 增量最大的进程打开的文件 -----" >>$LOG
  for p in $(awk 'NR==FNR{a[$1]=$2;next}{r=$2-a[$1];if(r>10240)print $1}' /tmp/.ug_wg1 /tmp/.ug_wg2 | head -8); do
    echo "[PID $p] $(tr '\0' ' ' </proc/$p/cmdline 2>/dev/null | cut -c1-100)" >>$LOG
    lsof -p $p 2>/dev/null | grep -E '/volume[0-9]|/home' | awk '{print "   "$NF}' | head -5 >>$LOG
  done
  rm -f /tmp/.ug_wg1 /tmp/.ug_wg2
done
WATCHER
chmod +x "$WATCHER"
nohup bash "$WATCHER" </dev/null >/dev/null 2>&1 &
echo $! >$PIDFILE
echo "监听已启动 (PID $(cat $PIDFILE))"
echo "日志：$LOG（位于 /tmp，设备重启自动清除，不写入客户硬盘）"
