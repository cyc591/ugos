# -*- coding: utf-8 -*-
"""科清研|DXP4800 - 回收站事件日志标注图（发客户）"""
from PIL import Image, ImageDraw, ImageFont

W = 1400
M = 40                      # 边距
FONT = "C:/Windows/Fonts/msyh.ttc"
def F(size, bold=False):
    idx = 1 if bold else 0
    return ImageFont.truetype(FONT, size, index=idx)

# 配色
BG      = "#ffffff"
TXT     = "#2c3e50"
SUB     = "#7f8c8d"
RED     = "#e74c3c"
ORANGE  = "#e67e22"
GREEN   = "#27ae60"
BLUE    = "#2980b9"
BOX_BG  = "#fafafa"
CODE_BG = "#f7f7f5"
GOLD    = "#b7950b"

# ---------------- 内容 ----------------
title = "“网络素材-新”进入回收站事件 · 日志证据说明"

sec1_label = "① 删除发生的真实记录（日志中心 · 9月7日~8日，操作账号：科清研，SMB 方式）"
sec1_lines = [
    "2026-09-08 11:36  samba delete /volume1/科清研/龚春远/网络素材-新/人和猫/过渡/13433312129....mp4",
    "2026-09-07 21:30  samba delete /volume1/科清研/龚春远/网络素材-新/新家/装修/134332614271777....mp4",
    "2026-09-07 21:22  samba delete /volume1/科清研/龚春远/网络素材-新/新家/入住/134332605579171....mp4",
    "2026-09-07 21:20  samba delete /volume1/科清研/龚春远/网络素材-新/人和猫/过渡/134332607394269....mp4",
    "2026-09-07 20:57  samba delete /volume1/科清研/龚春远/网络素材-新/人和猫/过渡/134332594417033....mp4",
]
sec1_note = "→ 删除发生在 9月7~8日，此后该文件夹再无任何操作（9月12日起全部系统日志中零记录）"

sec2_label = "② 系统审计日志：整个 10 月每天都在发生删除操作（日常剪辑工作流的常态）"
sec2_lines = [
    "10月05日 18时  删除 517 次    10月06日 10时  删除 131 次    10月07日 17时  删除 787 次",
    "10月08日 20时  删除 179 次    10月09日 09时  删除  54 次",
]
sec2_note = "→ 删除是这台共享盘每天的正常操作，并非异常事件"

sec3_label = "③ 实时审计记录示例（10月9日上午，含操作来源 IP，可追溯到具体电脑）"
sec3_lines = [
    "10:18:02 smbd_audit: 科清研 | 192.168.1.122 | unlinkat | 龚春远/飞书/动作/a3438d31-...mp4",
    "10:18:02 smbd_audit: 科清研 | 192.168.1.122 | unlinkat | .__jianying_export_temp_folder__/...（剪映临时文件清理）",
    "10:18:30 smbd_audit: 科清研 | 192.168.1.122 | unlinkat | 剪辑成片/硫磺除螨沐浴露成片/26年10/10.9/...mp4",
]
sec3_note = "→ 每一条删除都有账号、来源电脑 IP、时间、路径的完整记录"

sec4_label = "④ 回收站按原目录结构保存（这就是“整个文件夹出现在回收站”的原因）"
sec4_lines = [
    "回收站/龚春远/  ├─ AI（8月18日）  ├─ 下载（10月8日）  ├─ 爆款素材（8月18日）",
    "                ├─ 证书（9月2日）  └─ 飞书（10月9日）",
]
sec4_note = "→ 每次删除单个文件，回收站都会按原路径摆好；多次删除累积后，看起来就像“整个文件夹被删”"

sec5_label = "⑤ 决定性证据：回收站中该目录自身的诞生与最后变动时间（系统 stat 原始输出）"
sec5_lines = [
    "Birth(诞生):  2026-09-07 20:18:33   ← 第一个文件删除进入回收站的时刻",
    "Modify(最后变动): 2026-09-08 11:36:21 ← 最后一个文件删除进站的时刻（与删除记录逐一吻合）",
    "文件总数: 24 个    9月8日之后: 该目录零变动、全系统零访问",
]
sec5_note = "→ 目录在回收站中的“生”与“最后变动”都停在 9月7~8日，10月8日没有任何删除动作"

conclusion = "结  论：文件夹于 9月7~8日通过共享账号删除（24 个文件，删除记录与目录时间戳完全吻合），"
conclusion2 = "此后一个月无人使用、无人访问，10月8日发现时才察觉；已全部还原，内容无任何影响，非系统故障。"

# ---------------- 布局 ----------------
f_title  = F(30, True)
f_label  = F(22, True)
f_code   = F(19)
f_note   = F(19, True)
f_concl  = F(22, True)

def block_height(lines):
    return 20 + len(lines) * 34 + 44

h = M + 60
h += 46 + block_height(sec1_lines) + 16
h += 46 + block_height(sec2_lines) + 16
h += 46 + block_height(sec3_lines) + 16
h += 46 + block_height(sec4_lines) + 24
h += 100

img = Image.new("RGB", (W, h), BG)
d = ImageDraw.Draw(img)

def draw_label(y, text, color):
    d.rectangle([M, y + 6, M + 10, y + 30], fill=color)
    d.text((M + 22, y), text, font=f_label, fill=TXT)
    return y + 44

def draw_block(y, lines, color, note):
    bh = block_height(lines)
    d.rounded_rectangle([M, y, W - M, y + bh], radius=10, fill=BOX_BG, outline=color, width=3)
    ty = y + 16
    for ln in lines:
        d.rectangle([M + 18, ty, W - M - 18, ty + 28], fill=CODE_BG)
        d.text((M + 28, ty + 2), ln, font=f_code, fill=TXT)
        ty += 34
    d.text((M + 18, ty + 6), note, font=f_note, fill=color)
    return y + bh + 16

# 标题
d.text((M, M - 10), title, font=f_title, fill=TXT)
d.line([M, M + 44, W - M, M + 44], fill="#d5dbdb", width=2)
y = M + 60

y = draw_label(y, sec1_label, RED)
y = draw_block(y, sec1_lines, RED, sec1_note)
y = draw_label(y, sec2_label, ORANGE)
y = draw_block(y, sec2_lines, ORANGE, sec2_note)
y = draw_label(y, sec3_label, GREEN)
y = draw_block(y, sec3_lines, GREEN, sec3_note)
y = draw_label(y, sec4_label, BLUE)
y = draw_block(y, sec4_lines, BLUE, sec4_note)
y = draw_label(y, sec5_label, "#8e44ad")
y = draw_block(y, sec5_lines, "#8e44ad", sec5_note)

# 结论条
d.rounded_rectangle([M, y, W - M, y + 84], radius=10, fill="#fef9e7", outline=GOLD, width=3)
d.text((M + 20, y + 10), conclusion, font=f_concl, fill="#7d6608")
d.text((M + 20, y + 46), conclusion2, font=f_concl, fill="#7d6608")

out = r"C:\Users\2877\WorkBuddy\2026-09-24-09-18-09\科清研_回收站事件日志标注.png"
img.save(out)
print("saved:", out, img.size)
