import glob, os, re

base = r"D:\桌面\ai日志分析路径\diag_EC752JJ44240DDC6_2612091536"
for f in sorted(glob.glob(os.path.join(base, "sysstat", "sar0*"))):
    date = ""
    lines = open(f, encoding="utf-8", errors="ignore").read().splitlines()
    for ln in lines[:3]:
        m = re.search(r"\d{4}-\d{2}-\d{2}", ln)
        if m:
            date = m.group(0)
    # header line: contains kbmemfree ; data lines start with time HH:MM:SS and numeric kbmemfree
    hdr = None
    memfree_min = None; memfree_at = None
    avail_min = None
    swap_used_max = 0; swap_at = None
    commit_max = 0; commit_at = None
    for ln in lines:
        p = ln.split()
        if len(p) < 4:
            continue
        if p[1] == "kbmemfree":
            hdr = p
            continue
        if len(p) > 3 and p[1] == "kbswpfree":
            hdr = p
            continue
        if hdr and re.match(r"^\d\d:\d\d:\d\d$", p[0]):
            if hdr[1] == "kbmemfree":
                try:
                    mf = int(p[1])
                    av = int(p[2])
                    commit = float(p[7]) if len(p) > 7 else 0
                    if memfree_min is None or mf < memfree_min:
                        memfree_min = mf; memfree_at = p[0]
                    if avail_min is None or av < avail_min:
                        avail_min = av
                    if commit > commit_max:
                        commit_max = commit; commit_at = p[0]
                except:
                    pass
            elif hdr[1] == "kbswpfree":
                try:
                    sw_used = int(p[3])  # kbswpused
                    if sw_used > swap_used_max:
                        swap_used_max = sw_used; swap_at = p[0]
                except:
                    pass
    def gb(kb):
        return round(kb / 1024 / 1024, 2) if kb is not None else None
    print(f"{os.path.basename(f):8s} {date} memfree_min={gb(memfree_min)}GB@{memfree_at} "
          f"avail_min={gb(avail_min)}GB swapused_max={gb(swap_used_max)}GB@{swap_at} commit_max={commit_max}%@{commit_at}")
