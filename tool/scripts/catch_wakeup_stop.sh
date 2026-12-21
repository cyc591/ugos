#!/bin/bash
# 功能3c：停止驻留监听
# 停止时清理 /tmp 下的所有运行产物（含 v2 新增的基线/映射文件），不在客户硬盘留任何文件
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
  PID=$(cat "$PIDFILE")
  # 主进程收到 TERM 后由 watcher 的 trap 清理两个后台子任务；这里再兜底杀一层
  kill "$PID" 2>/dev/null && echo "已停止监听 (PID $PID)" || echo "进程已不在运行"
  pkill -P "$PID" 2>/dev/null
  rm -f "$PIDFILE"
else
  echo "没有正在运行的监听（或已随重启清除）"
fi
# 全部产物都在 /tmp（重启也会自动清），这里主动清掉
rm -f "$LOG" "$WATCHER" /tmp/ug_sm_map.txt \
      /tmp/.ug_sm_ds1 /tmp/.ug_sm_ds2 \
      /tmp/.ug_sm_base /tmp/.ug_sm_base_prev /tmp/.ug_sm_base_prev2 \
      /tmp/.ug_sm_h_now /tmp/.ug_sm_h_prev /tmp/.ug_sm_h_prev2 /tmp/.ug_sm_h_merge \
      /tmp/.ug_sm_states /tmp/.ug_sm_states.new /tmp/.ug_sm_last_sd*
echo "已清理 /tmp 临时文件，客户硬盘无残留"
true
