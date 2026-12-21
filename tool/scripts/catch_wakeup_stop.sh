#!/bin/bash
# 功能3c：停止驻留监听
# 停止时清理 /tmp 下的所有运行产物，不在客户硬盘留任何文件
if [ "$(id -u)" != "0" ]; then
  echo "=================================================="
  echo " 当前账号 $(whoami) 不是 root，权限不足"
  echo " 请用管理员账号连接（工具自动提权）"
  echo "=================================================="
  exit 1
fi
LOG=/tmp/ug_sm_wakeup_catch.log
PIDFILE=/tmp/ug_sm_wakeup.pid
WATCHER=/tmp/ug_sm_watcher.sh
if [ -f "$PIDFILE" ]; then
  PID=$(cat $PIDFILE)
  # 先杀 watcher 的子进程（tail/grep/while），再杀主进程，避免管道残留
  pkill -P $PID 2>/dev/null
  kill $PID 2>/dev/null && echo "已停止监听 (PID $PID)" || echo "进程已不在运行"
  rm -f $PIDFILE
else
  echo "没有正在运行的监听（或已随重启清除）"
fi
# 清理 /tmp 日志和 watcher 脚本（都在临时目录，重启也会自动清）
rm -f "$LOG" "$WATCHER" /tmp/.ug_wg1 /tmp/.ug_wg2
echo "已清理 /tmp 临时文件，客户硬盘无残留"
true
