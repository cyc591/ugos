#!/bin/sh
LOG=/tmp/heif_backfill.log
echo "$(date '+%F %T') backfill START (all pools)" >> "$LOG"
for MNT in /mnt/dm-*; do
  [ -d "$MNT/.ugreen_nas" ] || continue
  for UDIR in "$MNT"/.ugreen_nas/[0-9]*; do
    [ -d "$UDIR" ] || continue
    UN=$(basename "$UDIR")
    THUMB_ROOT="$MNT/.thumb/.ugreen_nas/$UN"
    echo "$(date '+%F %T') scanning $UDIR" >> "$LOG"
    find "$UDIR" -type f -iname "*.heic" > /tmp/hf_list.txt
    find "$UDIR" -type f -iname "*.heif" >> /tmp/hf_list.txt
    while read -r f; do
      [ -n "$f" ] || continue
      rel="${f#"$UDIR"}"
      t="$THUMB_ROOT$rel"
      td=$(dirname "$t")
      [ -d "$td" ] || mkdir -p "$td"
      if [ ! -s "$t-LARGE.png" ]; then
        if /usr/bin/heif-thumbnailer "$f" "$t-LARGE.png" -s 512 </dev/null 2>>"$LOG"; then
          echo "$(date '+%F %T') LARGE OK $f" >> "$LOG"
        else
          echo "$(date '+%F %T') LARGE FAIL $f" >> "$LOG"
        fi
      fi
      if [ ! -s "$t-SMALL.png" ]; then
        if /usr/bin/heif-thumbnailer "$f" "$t-SMALL.png" -s 240 </dev/null 2>>"$LOG"; then
          echo "$(date '+%F %T') SMALL OK $f" >> "$LOG"
        else
          echo "$(date '+%F %T') SMALL FAIL $f" >> "$LOG"
        fi
      fi
    done < /tmp/hf_list.txt
  done
done
echo "$(date '+%F %T') backfill DONE (all pools)" >> "$LOG"
