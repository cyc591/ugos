#!/bin/bash
# 功能3a：启动"唤醒瞬间抓现场"驻留监听（v2 证据链增强版）
#
# 相比 v1 补的证据：
#   1. /proc/diskstats 每盘物理 IO 增量 —— 证明这块盘确实被物理读写（不是页缓存假象）
#   2. 盘 -> md/dm -> volume 映射 —— 日志里的 /dev/sdc 到底属于哪个 volume
#   3. 唤醒前滚动基线 —— 一次性短命命令 Wakeup 打印时已退出，也能从基线回溯
#   4. 日志自带时间戳 + 收到时刻并列 —— 不再拿脚本时间当事件时间
#   5. cmdline / cgroup / Docker 容器名 —— java、python3 这种进程名能定位到具体服务
#   6. 可信度分级 —— 高/中/低 + 一句话结论
#
# 【不落盘约束】所有运行产物都在 /tmp（重启自动清空），不往客户硬盘写任何文件。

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
MAP=/tmp/ug_sm_map.txt
DS1=/tmp/.ug_sm_ds1
DS2=/tmp/.ug_sm_ds2
H_NOW=/tmp/.ug_sm_h_now
H_PREV=/tmp/.ug_sm_h_prev
H_PREV2=/tmp/.ug_sm_h_prev2
H_MERGE=/tmp/.ug_sm_h_merge

# 多日志源：不同版本 Wakeup 可能在 storage_serv*.slog / storage_serv_ugvolume.slog
LOGS=$(find /var/ugreen/log /var/log/ugreen -maxdepth 3 -type f -name 'storage_serv*.slog' 2>/dev/null | sort | tr '\n' ' ')
if [ -z "$LOGS" ]; then
  echo "找不到 storage_serv*.slog，无法启动监听"
  exit 1
fi

# 已在运行则不重复启动
if [ -f "$PIDFILE" ] && kill -0 $(cat "$PIDFILE") 2>/dev/null; then
  echo "监听已在运行 (PID $(cat "$PIDFILE"))"
  echo "日志：$LOG"
  exit 0
fi

rm -f "$LOG" "$PIDFILE" "$WATCHER" "$MAP" "$DS1" "$DS2" "$H_NOW" "$H_PREV" "$H_PREV2" "$H_MERGE"

cat > "$WATCHER" <<'WATCHER'
#!/bin/bash
LOG=/tmp/ug_sm_wakeup_catch.log
MAP=/tmp/ug_sm_map.txt
BASE=/tmp/.ug_sm_base
PREV=/tmp/.ug_sm_base_prev
PREV2=/tmp/.ug_sm_base_prev2
DS1=/tmp/.ug_sm_ds1
DS2=/tmp/.ug_sm_ds2
H_NOW=/tmp/.ug_sm_h_now
H_PREV=/tmp/.ug_sm_h_prev
H_PREV2=/tmp/.ug_sm_h_prev2
H_MERGE=/tmp/.ug_sm_h_merge
LOGS="$UG_SM_LOGS"

__SVC_NAMES__

now(){ date '+%F %T'; }

# 全进程快照：pid \t read_bytes \t write_bytes \t comm \t cmdline
# cmdline 一并存进基线：短命进程退出后 /proc/PID/cmdline 读不到，只能靠这里回溯
snap_proc(){
  local p rb wb cm cl
  for p in /proc/[0-9]*; do
    rb=$(awk '/^read_bytes/{print $2}' "$p/io" 2>/dev/null)
    [ -z "$rb" ] && continue
    wb=$(awk '/^write_bytes/{print $2}' "$p/io" 2>/dev/null)
    cm=$(cat "$p/comm" 2>/dev/null)
    cl=$(tr '\0' ' ' < "$p/cmdline" 2>/dev/null | tr '\t' ' ' | cut -c1-160)
    printf '%s\t%s\t%s\t%s\t%s\n' "${p##*/}" "$rb" "$wb" "$cm" "$cl"
  done
}

# diskstats 快照：name \t read_sectors \t write_sectors（$6 / $10 为扇区累计）
snap_disk(){ awk '$3 ~ /^sd/ {print $3"\t"$6"\t"$10}' /proc/diskstats 2>/dev/null; }

# 盘 -> volume 映射：先取盘自身挂载点，再从 /volume* 反查底层 md/dm 成员
build_map(){
  : > "$MAP"
  local d n m src devs
  for d in /sys/block/sd*; do
    [ "$(cat "$d/queue/rotational" 2>/dev/null)" = "1" ] || continue
    n=${d##*/}
    m=$(lsblk -n -o MOUNTPOINT "/dev/$n" 2>/dev/null | grep -v '^$' | sort -u | tr '\n' ',' | sed 's/,$//')
    [ -n "$m" ] && echo "$n=$m" >> "$MAP"
  done
  for m in $(lsblk -n -o MOUNTPOINT 2>/dev/null | grep -E '^/volume[0-9]+$' | sort -u); do
    src=$(findmnt -no SOURCE "$m" 2>/dev/null)
    [ -z "$src" ] && continue
    devs=$(lsblk -s -n -o NAME "$src" 2>/dev/null | grep -oE 'sd[a-z]+' | sort -u)
    for n in $devs; do echo "$n=$m" >> "$MAP"; done
  done
  sort -u "$MAP" -o "$MAP"
}

build_map
snap_proc > "$BASE"
cp "$BASE" "$PREV"
cp "$BASE" "$PREV2"
snap_disk > "$DS1"

{
  echo "===== 监听启动 $(now) ====="
  echo "监听日志: $(echo $LOGS | tr ' ' '\n' | grep -v '^$')"
  echo "日志文件数: $(echo $LOGS | tr ' ' '\n' | grep -v '^$' | wc -l)"
  echo "盘→卷映射:"
  if [ -s "$MAP" ]; then sed 's/^/  /' "$MAP"; else echo "  (未建立映射，将用原始挂载点)"; fi
  echo "基线: 每2秒刷新并保留3轮（含进程命令行，用于回溯已退出的短命进程）"
  # 诊断：显示各日志文件最近一条 Wakeup 原文，确认日志里是否真有唤醒事件、格式是否匹配
  for f in $LOGS; do
    lw=$(grep -aiE 'wakeup' "$f" 2>/dev/null | tail -1)
    if [ -n "$lw" ]; then
      echo "  历史Wakeup样本($f): $(echo "$lw" | cut -c1-160)"
    else
      echo "  历史Wakeup样本($f): 无（该文件暂无 wakeup 记录）"
    fi
  done
} >> "$LOG"

# 基线循环：独立后台，不受唤醒处理里的 sleep 阻塞
(
  while true; do
    sleep 2
    [ -f "$PREV" ] && cp "$PREV" "$PREV2"
    cp "$BASE" "$PREV"
    snap_proc > "$BASE"
  done
) &
BPID=$!

cleanup(){
  [ -n "$BPID" ] && kill "$BPID" 2>/dev/null
  [ -n "$TPID" ] && kill "$TPID" 2>/dev/null
  [ -n "$BPID" ] && pkill -P "$BPID" 2>/dev/null
  [ -n "$TPID" ] && pkill -P "$TPID" 2>/dev/null
  rm -f "$BASE" "$PREV" "$PREV2" "$DS1" "$DS2" "$H_NOW" "$H_PREV" "$H_PREV2" "$H_MERGE" "$MAP"
}
trap cleanup EXIT INT TERM

# 多文件 tail -n 0 -F：只抓启动后的新日志，不回放历史
(
  tail -n 0 -F $LOGS 2>/dev/null \
    | grep --line-buffered -iE 'wakeup' \
    | grep --line-buffered -v '==>' \
    | while IFS= read -r line; do

      # 锁定唤醒瞬间的三轮基线，避免被后台刷新覆盖
      cp "$BASE"  "$H_NOW"   2>/dev/null
      cp "$PREV"  "$H_PREV"  2>/dev/null
      cp "$PREV2" "$H_PREV2" 2>/dev/null

      EVT=$(echo "$line" | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9]{2}:[0-9]{2}:[0-9]{2}' | head -1)
      RECV=$(now)
      dev=$(echo "$line" | grep -oE '/dev/sd[a-z]+' | head -1)
      n=${dev##*/}
      vol=$(grep -E "^$n=" "$MAP" 2>/dev/null | cut -d= -f2 | tr '\n' ',' | sed 's/,$//')
      mnts=$(lsblk -n -o MOUNTPOINT "/dev/$n" 2>/dev/null | grep -v '^$' | sort -u | tr '\n' ',' | sed 's/,$//')
      [ -z "$mnts" ] && mnts="$vol"

      CNT=$(grep -c '^===== WAKEUP' "$LOG" 2>/dev/null)
      echo "" >> "$LOG"
      echo "===== WAKEUP $((CNT+1)) =====" >> "$LOG"
      echo "EVT_TIME=$EVT" >> "$LOG"
      echo "RECV_TIME=$RECV" >> "$LOG"
      echo "RAW=$line" >> "$LOG"
      echo "DEV=$dev" >> "$LOG"
      echo "VOL=${vol:-未映射}" >> "$LOG"
      echo "MNT=${mnts:-未找到}" >> "$LOG"

      # 物理 IO 硬证据：唤醒后 2 秒该盘 diskstats 扇区增量
      snap_disk > "$DS1"
      sleep 2
      snap_disk > "$DS2"
      if [ -n "$n" ]; then
        dinc=$(awk -v d="$n" 'NR==FNR{a[$1]=$2;b[$1]=$3;next} $1==d{printf "read_sectors +%d, write_sectors +%d", $2-a[d], $3-b[d]}' "$DS1" "$DS2" 2>/dev/null)
        echo "DISKSTATS=$dinc" >> "$LOG"
      else
        echo "DISKSTATS=未解析盘名" >> "$LOG"
      fi

      # fuser 命中集合（挂载点 + volume 都试）
      fps=""
      for m in $(echo "$mnts" | tr ',' ' '); do
        [ -z "$m" ] && continue
        fps="$fps $(fuser -m "$m" 2>/dev/null)"
      done
      fps=$(echo "$fps" | tr ' ' '\n' | grep -E '^[0-9]+$' | sort -u | tr '\n' ' ')
      echo "FUSER=$fps" >> "$LOG"

      # 合并三轮基线：存活进程做 H_PREV -> H_NOW 差分；已退出进程标记 X
      {
        awk -F'\t' -v fps="$fps" '
          NR==FNR{p[$1]=$2;q[$1]=$3;next}
          {r=$2-p[$1]; if(r<0)r=0; w=$3-q[$1]; if(w<0)w=0;
           f="-"; split(fps,a," "); for(i in a) if(a[i]==$1) f="F";
           printf "%s\t%d\t%d\t%s\t%s\t%s\n",$1,r,w,$4,$5,f}
        ' "$H_PREV" "$H_NOW" 2>/dev/null
        awk -F'\t' -v fps="$fps" '
          FILENAME==ARGV[1]{c[$1]=1;next}
          !($1 in c) {f="X"; split(fps,a," "); for(i in a) if(a[i]==$1) f="FX";
           printf "%s\t%d\t%d\t%s\t%s\t%s\n",$1,0,0,$4,$5,f}
        ' "$H_NOW" "$H_PREV" 2>/dev/null
        awk -F'\t' -v fps="$fps" '
          FILENAME==ARGV[1]{c[$1]=1;next}
          !($1 in c) {f="X2"; split(fps,a," "); for(i in a) if(a[i]==$1) f="FX2";
           printf "%s\t%d\t%d\t%s\t%s\t%s\n",$1,0,0,$4,$5,f}
        ' "$H_NOW" "$H_PREV2" 2>/dev/null
      } | awk -F'\t' '!seen[$1]++' > "$H_MERGE"

      echo "----- 基线回溯（读增量KB / 写增量KB；F=fuser命中 X=已退出短命进程）-----" >> "$LOG"
      sort -t$'\t' -k2,2nr "$H_MERGE" 2>/dev/null | head -20 \
        | while IFS=$'\t' read -r _pid _rb _wb _cm _cl _fl; do
            printf "  %-7s %-7s %-7s %-24s %s [%s]\n" "$_pid" "$_rb" "$_wb" "$(fmt_proc "$_cm")" "$_cl" "$_fl"
          done >> "$LOG"

      # 重点进程详情：cmdline / cgroup / Docker 容器名 / 打开的存储池文件
      echo "----- 重点进程详情 -----" >> "$LOG"
      for p in $(awk -F'\t' '$6 ~ /F/ || $6 ~ /X/ {print $1}' "$H_MERGE" 2>/dev/null | head -5); do
        pcm=$(awk -F'\t' -v x="$p" '$1==x{print $4}' "$H_MERGE" 2>/dev/null | head -1)
        echo "  [PID $p] $(fmt_proc "$pcm")" >> "$LOG"
        if [ -r "/proc/$p/cmdline" ]; then
          echo "    cmdline: $(tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | cut -c1-180)" >> "$LOG"
        else
          echo "    cmdline: (进程已退出，见上方基线命令行)" >> "$LOG"
        fi
        cg=$(grep -oE 'docker-[0-9a-f]+|/docker/[^/]+|/kubepods[^ ]*' "/proc/$p/cgroup" 2>/dev/null | head -1)
        [ -n "$cg" ] && echo "    cgroup : $cg" >> "$LOG"
        cid=$(grep -oE '[0-9a-f]{12,64}' "/proc/$p/cgroup" 2>/dev/null | head -1)
        if [ -n "$cid" ]; then
          cname=$(docker inspect --format '{{.Name}}' "$cid" 2>/dev/null)
          [ -n "$cname" ] && echo "    container: $cname" >> "$LOG"
        fi
        fo=$(lsof -p "$p" 2>/dev/null | grep -E '/volume[0-9]|/home|overlay2' | awk '{print $NF}' | sort -u | head -3 | tr '\n' ' ')
        [ -n "$fo" ] && echo "    文件: $fo" >> "$LOG"
      done

      # 综合判定：只把"fuser 命中且有真实 IO 增量"的进程当元凶候选
      top=$(awk -F'\t' '$6 ~ /F/ && ($2+0)>0 {print $1"\t"$2}' "$H_MERGE" 2>/dev/null | sort -t$'\t' -k2,2nr | head -1)
      if [ -n "$top" ]; then
        tp=$(echo "$top" | cut -f1)
        tname=$(awk -F'\t' -v p="$tp" '$1==p{print $4}' "$H_MERGE" | head -1)
        tcmd=$(awk -F'\t' -v p="$tp" '$1==p{print $5}' "$H_MERGE" | head -1)
        if echo "$dinc" | grep -qE '\+[1-9]'; then
          VLEVEL="高"
          fh=$(lsof -p "$tp" 2>/dev/null | grep -cE '/volume[0-9]|/home|overlay2')
          [ "$fh" -eq 0 ] && VLEVEL="中"
        else
          VLEVEL="中"
        fi
        VERDICT="[$VLEVEL] PID $tp $(fmt_proc "$tname") $tcmd"
      else
        # 只有 fuser 命中但无 IO 增量：多为常驻进程背景噪声，不当元凶
        fonly=$(awk -F'\t' '$6 ~ /F/ {print $1}' "$H_MERGE" 2>/dev/null | head -1)
        xp=$(awk -F'\t' '$6 ~ /X/ {print $1}' "$H_MERGE" 2>/dev/null | head -1)
        if [ -n "$xp" ]; then
          xname=$(awk -F'\t' -v p="$xp" '$1==p{print $4}' "$H_MERGE" | head -1)
          xcmd=$(awk -F'\t' -v p="$xp" '$1==p{print $5}' "$H_MERGE" | head -1)
          VERDICT="[中-短命] 已退出 PID $xp $(fmt_proc "$xname") $xcmd"
        elif [ -n "$fonly" ]; then
          fname=$(awk -F'\t' -v p="$fonly" '$1==p{print $4}' "$H_MERGE" | head -1)
          fcmd=$(awk -F'\t' -v p="$fonly" '$1==p{print $5}' "$H_MERGE" | head -1)
          VERDICT="[低] 仅常驻占用无IO增量 PID $fonly $(fmt_proc "$fname") $fcmd（多为背景噪声）"
        else
          VERDICT="[低] 未定位到明确进程，怀疑定时任务/系统探测"
        fi
      fi
      echo "VERDICT=$VERDICT" >> "$LOG"
      echo "" >> "$LOG"
    done
) &
TPID=$!

# 主进程保活：两个后台子任务都在跑，wait 防止脚本退出触发 trap 清理
wait
WATCHER
chmod +x "$WATCHER"

# 通过环境变量把日志源列表传给 watcher
export UG_SM_LOGS="$LOGS"
nohup bash "$WATCHER" </dev/null >/dev/null 2>&1 &
echo $! > "$PIDFILE"
echo "监听已启动 (PID $(cat "$PIDFILE"))"
echo "日志：$LOG（位于 /tmp，设备重启自动清除，不写入客户硬盘）"
echo "监听日志源: $(echo $LOGS | tr ' ' '\n' | grep -v '^$')"
echo "提示：点『读取结果』可看汇总表 + 详情"
