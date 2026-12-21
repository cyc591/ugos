#!/bin/bash
# 功能4：强制硬盘休眠（用于"强制休眠后复现抓取"的排查流程）
#
# 原理：用 hdparm -y 让机械盘立即进入 standby（同 diskidle 自然休眠的状态）。
#   - 不修改永久配置，只是一次性指令
#   - 盘上有任何 IO 会自动唤醒（硬件保护，不会丢数据）
#   - 只处理机械盘（rotational=1），不碰 SSD/NVMe
#   - 所有操作只读系统状态 + 发休眠指令，不写任何文件

if [ "$(id -u)" != "0" ]; then
  echo "=================================================="
  echo " 当前账号 $(whoami) 不是 root，权限不足"
  echo " 强制休眠需要 hdparm 权限，请用管理员账号连接（工具自动提权）"
  echo "=================================================="
  exit 1
fi

echo "===== 强制休眠前状态 ====="
TARGETS=""
for d in /sys/block/sd*; do
  [ "$(cat $d/queue/rotational 2>/dev/null)" = "1" ] || continue
  n=${d##*/}
  st=$(hdparm -C /dev/$n 2>/dev/null | grep -oE 'standby|active/idle|sleeping')
  echo "  $n : ${st:-?}"
  TARGETS="$TARGETS $n"
done

if [ -z "$TARGETS" ]; then
  echo "未找到机械硬盘，无需强制休眠。"
  exit 0
fi

echo
echo "===== 执行强制休眠（hdparm -y）====="
for n in $TARGETS; do
  st=$(hdparm -C /dev/$n 2>/dev/null | grep -oE 'standby|active/idle|sleeping')
  if [ "$st" = "standby" ] || [ "$st" = "sleeping" ]; then
    echo "  $n : 已休眠，跳过"
    continue
  fi
  out=$(hdparm -y /dev/$n 2>&1)
  rc=$?
  if [ $rc -eq 0 ]; then
    echo "  $n : 已发送休眠指令 (${out:-ok})"
  else
    echo "  $n : 休眠失败 - $out"
  fi
done

sleep 2

echo
echo "===== 强制休眠后状态（2秒后复查）====="
for n in $TARGETS; do
  st=$(hdparm -C /dev/$n 2>/dev/null | grep -oE 'standby|active/idle|sleeping')
  case "$st" in
    standby|sleeping) note="已休眠 [OK]";;
    active/idle)      note="又被唤醒 <<< 有进程正在访问";;
    *)                note="未知";;
  esac
  echo "  $n : ${st:-?}  $note"
done

echo
echo "说明：强制休眠后若有进程读取，盘会被立即唤醒（正常保护，不丢数据）。"
echo "被立即唤醒的盘正是重点——接下来点『启动监听』，复现一次唤醒，再点『读取结果』抓元凶。"
