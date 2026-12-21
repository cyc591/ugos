#!/bin/bash
# 功能2：找出"不休眠的盘"以及"占用它的应用"
# 思路：先 hdparm 判哪块没睡 -> 找挂载点 -> 10秒进程IO采样 -> lsof 关联该盘文件

# ---- 必须是 root ----
if [ "$(id -u)" != "0" ]; then
  echo "=================================================="
  echo " 当前账号 $(whoami) 不是 root，权限不足"
  echo " 读取硬盘状态和进程占用需要 root 权限"
  echo " 请确认管理员账号有 sudo 权限（工具会自动提权）"
  echo "=================================================="
  exit 1
fi

HOG=""
UNKNOWN=""
echo "===== 各盘当前状态 ====="
for d in /sys/block/sd*; do
  [ "$(cat $d/queue/rotational 2>/dev/null)" = "1" ] || continue
  n=${d##*/}
  st=$(hdparm -C /dev/$n 2>/dev/null | grep -oE 'standby|active/idle|sleeping')
  echo "  $n : ${st:-?}"
  [ "$st" = "active/idle" ] && HOG="$HOG $n"
  [ -z "$st" ] && UNKNOWN="$UNKNOWN $n"
done
echo

# 关键修复：读不到状态不能当成"已休眠"
if [ -n "$UNKNOWN" ]; then
  echo "!!! 以下盘状态读取失败:$UNKNOWN"
  echo "!!! 可能未安装 hdparm，请确认后重试，结果仅供参考。"
  echo
fi

echo "不休眠的盘:$HOG"
[ -z "$HOG" ] && {
  if [ -n "$UNKNOWN" ]; then
    echo "部分盘状态读取失败，无法判断，请检查 hdparm 是否安装。"
  else
    echo "全部已休眠，无需排查。"
  fi
  exit 0
}

# 找这些盘对应的挂载点
MNT=""
for n in $HOG; do MNT="$MNT $(lsblk -n -o MOUNTPOINT /dev/$n 2>/dev/null | grep -v '^$')"; done
echo "对应挂载点:$MNT"
echo

# 10秒进程 IO 增量采样
snap(){ for p in /proc/[0-9]*; do [ -r "$p/io" ] || continue; printf "%s %s %s %s\n" "${p##*/}" "$(awk '/^read_bytes/{print$2}' $p/io)" "$(awk '/^write_bytes/{print$2}' $p/io)" "$(cat $p/comm 2>/dev/null)"; done; }
# 异常退出也清理 /tmp 临时文件
trap 'rm -f /tmp/.ug_sm_g1 /tmp/.ug_sm_g2' EXIT INT TERM
snap >/tmp/.ug_sm_g1; sleep 10; snap >/tmp/.ug_sm_g2
FP=$(for m in $MNT; do fuser -m $m 2>/dev/null; done | tr ' ' '\n' | grep -E '^[0-9]+$' | sort -u)

echo "===== 10秒内占用这些盘的进程(按读取量排序,KB) ====="
awk 'NR==FNR{a[$1]=$2;b[$1]=$3;next}{r=$2-a[$1];w=$3-b[$1];if(r<0)r=0;if(w<0)w=0;if(r+w>0)printf "%s\t%d\t%d\t%s\n",$1,r/1024,w/1024,$4}' /tmp/.ug_sm_g1 /tmp/.ug_sm_g2 | grep -F -f <(echo "$FP") | sort -k2,2nr | head -20 | while IFS=$'\t' read -r pid r w cm; do
  printf "  %-8s %-8s %-8s %s\n" "$pid" "$r" "$w" "$(fmt_proc "$cm")"
done

echo
echo "===== TOP进程打开的存储池文件(具体证据) ====="
for pid in $(awk 'NR==FNR{a[$1]=$2;b[$1]=$3;next}{r=$2-a[$1];if(r<0)r=0;if(r>10240)print $1}' /tmp/.ug_sm_g1 /tmp/.ug_sm_g2 | sort -u | head -8); do
  echo "--- [PID $pid] $(fmt_proc "$(cat /proc/$pid/comm 2>/dev/null)")  $(tr '\0' ' ' </proc/$pid/cmdline 2>/dev/null | cut -c1-90)"
  lsof -p $pid 2>/dev/null | grep -E '/volume[0-9]|/home' | awk '{print "    "$NF}' | head -5
done

echo
echo "===== 挂载点常驻进程全列表(参考) ====="
for m in $MNT; do
  echo "--- $m ---"
  fuser -m "$m" 2>/dev/null | tr ' ' '\n' | grep -E '^[0-9]+$' | sort -u | while read pid; do
    printf "  %-8s %s\n" "$pid" "$(fmt_proc "$(cat /proc/$pid/comm 2>/dev/null)")"
  done | head -25
done
rm -f /tmp/.ug_sm_g1 /tmp/.ug_sm_g2
