#!/bin/bash
# 功能3b：读取"唤醒瞬间抓现场"的结果（v2：按次汇总 + 详情）
if [ "$(id -u)" != "0" ]; then
  echo "=================================================="
  echo " 当前账号 $(whoami) 不是 root，权限不足"
  echo " 请用管理员账号连接（工具自动提权）"
  echo "=================================================="
  exit 1
fi
LOG=/tmp/ug_sm_wakeup_catch.log
PIDFILE=/tmp/ug_sm_wakeup.pid

echo "===== 监听状态 ====="
if [ -f "$PIDFILE" ] && kill -0 $(cat "$PIDFILE") 2>/dev/null; then
  echo "运行中 (PID $(cat "$PIDFILE"))"
else
  echo "未运行（点『启动监听』开始）"
fi
echo "读取时间: $(date '+%F %T')"

if [ ! -s "$LOG" ]; then
  echo
  echo "暂无记录。先点『强制休眠』再点『启动监听』，然后复现不休眠/唤醒现象。"
  exit 0
fi

echo
echo "===== 唤醒事件汇总 ====="
echo " # | 日志时间(事件) | 盘 | 卷 | 物理IO(2秒) | 最可信结论"
echo "---+-----------------+----+----+-------------+-----------"

n=0
evt=""; dev=""; vol=""; ds=""; verdict=""
print_row(){
  local dd=${dev##*/}
  printf " %s | %s | %s | %s | %s | %s\n" \
    "$n" "${evt:-无时间戳}" "${dd:-?}" "${vol:-?}" "${ds:-?}" "$(echo "$verdict" | cut -c1-42)"
}
while IFS= read -r l; do
  case "$l" in
    "===== WAKEUP"*)
      [ "$n" -gt 0 ] && print_row
      n=$((n+1)); evt=""; dev=""; vol=""; ds=""; verdict=""
      ;;
    EVT_TIME=*)   evt=${l#*=} ;;
    DEV=*)        dev=${l#*=} ;;
    VOL=*)        vol=${l#*=} ;;
    DISKSTATS=*)  ds=$(echo "${l#*=}" | sed -E 's/read_sectors \+([0-9]+), write_sectors \+([0-9]+)/R+\1 W+\2/') ;;
    VERDICT=*)    verdict=${l#*=} ;;
  esac
done < "$LOG"
[ "$n" -gt 0 ] && print_row

echo
echo "===== 详情（最近5次，含基线回溯/进程命令行/容器名/文件）====="
START=$(grep -n '^===== WAKEUP' "$LOG" 2>/dev/null | tail -5 | head -1 | cut -d: -f1)
if [ -n "$START" ]; then
  tail -n +"$START" "$LOG"
else
  tail -80 "$LOG"
fi
