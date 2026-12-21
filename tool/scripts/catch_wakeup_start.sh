#!/bin/bash
# 功能3a：启动"唤醒瞬间抓现场"驻留监听（v3 双触发源版）
#
# 【v3 根本修正】触发源从"只盯 diskidle 日志"改为"双触发"：
#   1. 主触发：每 0.5 秒轮询 hdparm -C，盘从 standby/sleeping -> active/idle 就抓现场
#      —— 强制休眠(hdparm -y)绕过 diskidle 服务，它不写 Wakeup 日志，盯日志必然抓不到
#   2. 补充触发：tail 日志 Wakeup 事件（自然休眠周期、非强制场景仍有效）
#   两路共用 handle_wakeup，按盘名做 5 秒冷却，避免同一次唤醒抓两遍。
#
# 证据链（沿用 v2）：
#   /proc/diskstats 物理IO + 盘->volume映射 + 唤醒前滚动基线(含cmdline) +
#   cmdline/cgroup/容器名 + 可信度分级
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
STATES=/tmp/.ug_sm_states
DS1=/tmp/.ug_sm_ds1
DS2=/tmp/.ug_sm_ds2
H_NOW=/tmp/.ug_sm_h_now
H_PREV=/tmp/.ug_sm_h_prev
H_PREV2=/tmp/.ug_sm_h_prev2
H_MERGE=/tmp/.ug_sm_h_merge

LOGS=$(find /var/ugreen/log /var/log/ugreen -maxdepth 3 -type f -name 'storage_serv*.slog' 2>/dev/null | sort | tr '\n' ' ')

if [ -f "$PIDFILE" ] && kill -0 $(cat "$PIDFILE") 2>/dev/null; then
  echo "监听已在运行 (PID $(cat "$PIDFILE"))"
  echo "日志：$LOG"
  exit 0
fi

rm -f "$LOG" "$PIDFILE" "$WATCHER" "$MAP" "$STATES" "$DS1" "$DS2" \
      "$H_NOW" "$H_PREV" "$H_PREV2" "$H_MERGE" /tmp/.ug_sm_last_sd* /tmp/.ug_sm_base*

cat > "$WATCHER" <<'WATCHER'
#!/bin/bash
LOG=/tmp/ug_sm_wakeup_catch.log
MAP=/tmp/ug_sm_map.txt
STATES=/tmp/.ug_sm_states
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

snap_disk(){ awk '$3 ~ /^sd/ {print $3"\t"$6"\t"$10}' /proc/diskstats 2>/dev/null; }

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

# 初始化各机械盘当前状态（第一次轮询不会有假唤醒）
init_states(){
  : > "$STATES"
  local d n st
  for d in /sys/block/sd*; do
    [ "$(cat "$d/queue/rotational" 2>/dev/null)" = "1" ] || continue
    n=${d##*/}
    st=$(hdparm -C "/dev/$n" 2>/dev/null | grep -oE 'standby|active/idle|sleeping' | head -1)
    [ -n "$st" ] && echo "$n=$st" >> "$STATES"
  done
}

# ============ 唤醒现场处理（两个触发源共用） ============
handle_wakeup(){
  local line="$1" dev="$2" src="$3"
  local n=${dev##*/}
  [ -z "$n" ] && return 0

  # 5 秒冷却：同一块盘被日志和轮询同时触发时只抓一次
  local nowts last
  nowts=$(date +%s)
  last=$(cat "/tmp/.ug_sm_last_$n" 2>/dev/null)
  if [ -n "$last" ] && [ $((nowts-last)) -lt 5 ]; then return 0; fi
  echo "$nowts" > "/tmp/.ug_sm_last_$n"

  # 锁定唤醒瞬间的三轮基线，避免被后台刷新覆盖
  cp "$BASE"  "$H_NOW"   2>/dev/null
  cp "$PREV"  "$H_PREV"  2>/dev/null
  cp "$PREV2" "$H_PREV2" 2>/dev/null

  local EVT RECV RAW
  if [ -n "$line" ]; then
    EVT=$(echo "$line" | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9]{2}:[0-9]{2}:[0-9]{2}' | head -1)
    RAW="$line"
  else
    EVT=$(now)
    RAW="轮询检测: $n standby/sleeping -> active/idle"
  fi
  RECV=$(now)
  local vol mnts
  vol=$(grep -E "^$n=" "$MAP" 2>/dev/null | cut -d= -f2 | tr '\n' ',' | sed 's/,$//')
  mnts=$(lsblk -n -o MOUNTPOINT "/dev/$n" 2>/dev/null | grep -v '^$' | sort -u | tr '\n' ',' | sed 's/,$//')
  [ -z "$mnts" ] && mnts="$vol"

  local CNT
  CNT=$(grep -c '^===== WAKEUP' "$LOG" 2>/dev/null)
  echo "" >> "$LOG"
  echo "===== WAKEUP $((CNT+1)) =====" >> "$LOG"
  echo "SRC=$src" >> "$LOG"
  echo "EVT_TIME=$EVT" >> "$LOG"
  echo "RECV_TIME=$RECV" >> "$LOG"
  echo "RAW=$RAW" >> "$LOG"
  echo "DEV=/dev/$n" >> "$LOG"
  echo "VOL=${vol:-未映射}" >> "$LOG"
  echo "MNT=${mnts:-未找到}" >> "$LOG"

  # 物理 IO 硬证据：唤醒后 2 秒该盘 diskstats 扇区增量
  snap_disk > "$DS1"
  sleep 2
  snap_disk > "$DS2"
  local dinc
  dinc=$(awk -v d="$n" 'NR==FNR{a[$1]=$2;b[$1]=$3;next} $1==d{printf "read_sectors +%d, write_sectors +%d", $2-a[d], $3-b[d]}' "$DS1" "$DS2" 2>/dev/null)
  echo "DISKSTATS=$dinc" >> "$LOG"

  # fuser 命中集合
  local fps=""
  local m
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

  # 过滤工具自身进程：SSH会话、sftp、watcher自身、执行dd的父shell——它们是排查工具造成的流量，不是元凶
  # 保留原始到 H_MERGE.all 仅供追溯，判定用过滤后的 H_MERGE
  cp "$H_MERGE" "${H_MERGE}.all"
  awk -F'\t' '
    $4 !~ /^(sshd|sftp-server)$/ &&
    $5 !~ /ug_sm_watcher/ &&
    $5 !~ /sftp-server/ &&
    $5 !~ /^bash -c .*ug_sm/ {
      # 父shell累积子进程IO：命令行是裸 bash/-bash 且读增量异常大的，标记降权(保留但加 P 标志)
      if (($4 ~ /^bash$/ || $4 ~ /^-bash$/) && ($2+0) > 102400) {
        printf "%s\t%d\t%d\t%s\t%s\t%sP\n",$1,$2,$3,$4,$5,$6
      } else {
        print $0
      }
    }
  ' "${H_MERGE}.all" > "$H_MERGE"

  echo "----- 基线回溯（读增量KB / 写增量KB；F=fuser命中 X=已退出 P=父shell累积IO）-----" >> "$LOG"
  sort -t$'\t' -k2,2nr "$H_MERGE" 2>/dev/null | head -20 \
    | while IFS=$'\t' read -r _pid _rb _wb _cm _cl _fl; do
        printf "  %-7s %-7s %-7s %-24s %s [%s]\n" "$_pid" "$_rb" "$_wb" "$(fmt_proc "$_cm")" "$_cl" "$_fl"
      done >> "$LOG"

  echo "----- 重点进程详情 -----" >> "$LOG"
  local p pcm cg cid cname fo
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

  local top tp tname tcmd VLEVEL fh VERDICT fonly xp xname xcmd fname fcmd
  # 最高可信：命令行直接含被唤醒块设备 /dev/sdX（如 dd if=/dev/sdb ...），fuser -m 挂载点抓不到这类进程
  direct=$(awk -F'\t' -v d="/dev/$n" 'index($5,d)>0 && ($2+0)>0 {print $1"\t"$2}' "$H_MERGE" 2>/dev/null | sort -t$'\t' -k2,2nr | head -1)
  if [ -n "$direct" ]; then
    tp=$(echo "$direct" | cut -f1)
    tname=$(awk -F'\t' -v p="$tp" '$1==p{print $4}' "$H_MERGE" | head -1)
    tcmd=$(awk -F'\t' -v p="$tp" '$1==p{print $5}' "$H_MERGE" | head -1)
    VERDICT="[高-直接读盘] PID $tp $(fmt_proc "$tname") $tcmd"
  else
  top=$(awk -F'\t' '$6 ~ /F/ && $6 !~ /P/ && ($2+0)>0 {print $1"\t"$2}' "$H_MERGE" 2>/dev/null | sort -t$'\t' -k2,2nr | head -1)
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
  fi
  echo "VERDICT=$VERDICT" >> "$LOG"
  echo "" >> "$LOG"
}

build_map
init_states
snap_proc > "$BASE"
cp "$BASE" "$PREV"
cp "$BASE" "$PREV2"
snap_disk > "$DS1"

{
  echo "===== 监听启动 $(now) ====="
  echo "触发源: ①轮询 hdparm -C 状态跳变(主) ②磁盘日志 Wakeup(补充)"
  echo "盘→卷映射:"
  if [ -s "$MAP" ]; then sed 's/^/  /' "$MAP"; else echo "  (未建立映射，将用原始挂载点)"; fi
  echo "初始盘状态:"
  sed 's/^/  /' "$STATES"
  echo "基线: 每2秒刷新并保留3轮（含进程命令行，用于回溯已退出的短命进程）"
  echo "提示: 强制休眠后必须制造真实磁盘IO(绕缓存)才会唤醒，新建文件夹/读缓存不算"
} >> "$LOG"

# 基线循环：每 2 秒刷新
(
  while true; do
    sleep 2
    [ -f "$PREV" ] && cp "$PREV" "$PREV2"
    cp "$BASE" "$PREV"
    snap_proc > "$BASE"
  done
) &
BPID=$!

# 状态轮询循环：每 0.5 秒检测 standby -> active/idle 跳变（主触发源）
(
  while true; do
    sleep 0.5
    local_d="" local_n="" local_st="" local_prev=""
    : > "${STATES}.new"
    for local_d in /sys/block/sd*; do
      [ "$(cat "$local_d/queue/rotational" 2>/dev/null)" = "1" ] || continue
      local_n=${local_d##*/}
      local_st=$(hdparm -C "/dev/$local_n" 2>/dev/null | grep -oE 'standby|active/idle|sleeping' | head -1)
      [ -z "$local_st" ] && continue
      local_prev=$(grep -E "^$local_n=" "$STATES" 2>/dev/null | cut -d= -f2)
      echo "$local_n=$local_st" >> "${STATES}.new"
      if { [ "$local_prev" = "standby" ] || [ "$local_prev" = "sleeping" ]; } && [ "$local_st" = "active/idle" ]; then
        handle_wakeup "" "/dev/$local_n" "轮询状态跳变"
      fi
    done
    mv "${STATES}.new" "$STATES" 2>/dev/null
  done
) &
SPID=$!

# 日志监听循环：补充触发（自然休眠周期场景）
(
  [ -z "$LOGS" ] && exit 0
  tail -n 0 -F $LOGS 2>/dev/null \
    | grep --line-buffered -iE 'wakeup' \
    | grep --line-buffered -v '==>' \
    | while IFS= read -r line; do
        dev=$(echo "$line" | grep -oE '/dev/sd[a-z]+' | head -1)
        [ -n "$dev" ] && handle_wakeup "$line" "$dev" "日志Wakeup"
      done
) &
TPID=$!

cleanup(){
  [ -n "$BPID" ] && kill "$BPID" 2>/dev/null
  [ -n "$SPID" ] && kill "$SPID" 2>/dev/null
  [ -n "$TPID" ] && kill "$TPID" 2>/dev/null
  [ -n "$BPID" ] && pkill -P "$BPID" 2>/dev/null
  [ -n "$SPID" ] && pkill -P "$SPID" 2>/dev/null
  [ -n "$TPID" ] && pkill -P "$TPID" 2>/dev/null
  rm -f "$BASE" "$PREV" "$PREV2" "$DS1" "$DS2" "$H_NOW" "$H_PREV" "$H_PREV2" "$H_MERGE" "$MAP" "$STATES" "${STATES}.new" /tmp/.ug_sm_last_sd*
}
trap cleanup EXIT INT TERM

wait
WATCHER
chmod +x "$WATCHER"

export UG_SM_LOGS="$LOGS"
nohup bash "$WATCHER" </dev/null >/dev/null 2>&1 &
echo $! > "$PIDFILE"
echo "监听已启动 (PID $(cat "$PIDFILE"))"
echo "日志：$LOG（位于 /tmp，设备重启自动清除，不写入客户硬盘）"
echo "触发源: ①每0.5秒轮询盘状态跳变(主) ②磁盘日志Wakeup(补充)"
echo "提示: 强制休眠后需制造真实磁盘IO(如 dd iflag=direct)才会唤醒；先点『读取结果』看初始状态"
