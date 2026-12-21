#!/bin/bash
# 功能1：硬盘休眠状态一览
# 判据：用 hdparm -C（sysfs device/state 在部分机型不准，全报 running）

# ---- 必须是 root：hdparm 和系统日志都要 root 才能读 ----
if [ "$(id -u)" != "0" ]; then
  echo "=================================================="
  echo " 当前账号 $(whoami) 不是 root，权限不足"
  echo " 读取硬盘状态(hdparm)和系统日志需要 root 权限"
  echo " 请确认管理员账号有 sudo 权限（工具会自动提权）"
  echo "=================================================="
  exit 1
fi

LD=$(dirname "$(find /var/ugreen/log /var/log/ugreen -name storage_serv.slog 2>/dev/null | head -1)" 2>/dev/null)
[ "$LD" = "." ] && LD=""
EV=/tmp/.ug_sm_slev; : >$EV
# 异常退出也清理 /tmp 临时文件
trap 'rm -f "$EV"' EXIT INT TERM
[ -n "$LD" ] && for f in $(ls -t $LD/storage_serv.slog* 2>/dev/null); do
  case "$f" in *.gz) zgrep -ahE 'Wakeup|Standby' "$f" 2>/dev/null;; *) grep -ahE 'Wakeup|Standby' "$f" 2>/dev/null;; esac
done >>$EV

echo "===== 硬盘休眠状态一览 $(date '+%F %T') ====="
echo "设备  当前状态        最近休眠         最近唤醒         判定"
for d in /sys/block/sd*; do
  [ "$(cat $d/queue/rotational 2>/dev/null)" = "1" ] || continue
  n=${d##*/}
  st=$(hdparm -C /dev/$n 2>/dev/null | grep -oE 'standby|active/idle|sleeping')
  ls_=$(grep -E "dev/$n " $EV | grep Standby | tail -1 | awk '{print $3,$4}' | cut -c6-19)
  lw_=$(grep -E "dev/$n " $EV | grep Wakeup  | tail -1 | awk '{print $3,$4}' | cut -c6-19)
  cnt=$(grep -cE "dev/$n .*Standby" $EV)
  case "$st" in
    standby|sleeping) note="已休眠 [OK]";;
    active/idle)
      if [ "$cnt" -gt 0 ]; then note="醒着(会休眠,被唤醒)"; else note="从不休眠 <<< 重点"; fi;;
    *) note="未知(可能无hdparm)";;
  esac
  printf "%-6s %-15s %-16s %-16s %s\n" "$n" "${st:-?}" "${ls_:-无记录}" "${lw_:-无记录}" "$note"
done

echo
echo "===== diskidle 唤醒事件(最近20条,按时间) ====="
[ -n "$LD" ] && for f in $(ls -t $LD/storage_serv.slog* 2>/dev/null); do grep -ahE 'Wakeup|Standby' "$f" 2>/dev/null; done | sort -k3,4 | tail -20
echo
echo "===== 各盘历史唤醒次数(累计) ====="
[ -n "$LD" ] && for f in $(ls -t $LD/storage_serv.slog* 2>/dev/null); do grep -ahE 'Wakeup' "$f" 2>/dev/null; done | grep -oE 'devName /dev/sd[a-z]+' | sort | uniq -c
rm -f $EV
