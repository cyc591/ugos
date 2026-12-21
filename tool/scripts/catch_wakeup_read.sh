#!/bin/bash
# 功能3b：读取"唤醒瞬间抓现场"的结果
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
if [ -f "$PIDFILE" ] && kill -0 $(cat $PIDFILE) 2>/dev/null; then
  echo "运行中 (PID $(cat $PIDFILE))"
else
  echo "未运行（点『启动监听』开始）"
fi
echo
echo "===== 已抓到唤醒次数 ====="
grep -c '===== WAKEUP' "$LOG" 2>/dev/null || echo 0
echo
echo "===== 抓取记录(最近120行) ====="
tail -120 "$LOG" 2>/dev/null || echo "暂无记录"
