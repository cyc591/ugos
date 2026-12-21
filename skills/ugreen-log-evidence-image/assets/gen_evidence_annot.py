# -*- coding: utf-8 -*-
# ============================================================
# 日志证据标注图 通用模板（黑底终端原文 + 彩框编号 + 底部图例）
# 复用方法：只改下面 LINES / BOXES / LEGEND 三段，其余不动，直接运行
#   LINES  : 真实日志原文行列表，('cmd', ...) = 命令行（绿色），('txt', ...) = 普通日志行
#   BOXES  : (颜色, 起行下标, 止行下标(含), 编号数字) —— 下标从 0 计
#   LEGEND : (颜色, 编号串, 一句话结论) —— 颜色与 BOXES 对应
# 颜色可选：C_RED / C_ORANGE / C_BLUE / C_GREEN / C_PURPLE
# ============================================================
from PIL import Image, ImageDraw, ImageFont

W = 1180
FONT_MONO = "C:/Windows/Fonts/consola.ttf"
FONT_MONO_B = "C:/Windows/Fonts/consolab.ttf"
FONT_CN   = "C:/Windows/Fonts/msyh.ttc"
f_mono  = ImageFont.truetype(FONT_MONO, 15)
f_mono_b= ImageFont.truetype(FONT_MONO_B, 15)
f_leg   = ImageFont.truetype(FONT_CN, 17)

C_RED   = (229, 57, 53)
C_ORANGE= (245, 166, 35)
C_BLUE  = (66, 133, 244)
C_GREEN = (67, 160, 71)
C_PURPLE= (142, 36, 170)

# ======【改这里 1/3：日志原文】======
LINES = [
 ('cmd', 'root@NAS-XXXX:~# grep -a "关键字" /var/log/kern.log'),
 ('txt', '2026-01-01T00:00:00.000000+08:00 NAS-XXXX kernel: [    0.000000] 日志原文行……'),
]
# ======【改这里 2/3：框选与编号】======
BOXES = [
 (C_RED,    1, 1,  1),
]
# ======【改这里 3/3：底部图例】======
LEGEND = [
 (C_RED, '①', '一句话结论。'),
]

LH = 24
PAD = 14
term_h = PAD*2 + LH*len(LINES)
leg_h = 30 + len(LEGEND)*34 + 16
H = 20 + term_h + leg_h

img = Image.new("RGB", (W, H), (10, 10, 10))
d = ImageDraw.Draw(img)
d.rounded_rectangle([8, 10, W-8, 20+term_h], radius=8, fill=(16,16,16), outline=(70,70,70), width=1)
for i, c in enumerate([(255,95,86), (255,189,46), (39,201,63)]):
    d.ellipse([24+i*24, 22, 38+i*24, 36], fill=c)

y = 48
line_y = []
for typ, txt in LINES:
    color = (120, 200, 120) if typ == 'cmd' else (204, 204, 204)
    f = f_mono_b if typ == 'cmd' else f_mono
    d.text((26, y), txt[:150], font=f, fill=color)
    line_y.append(y)
    y += LH

for color, s, e, num in BOXES:
    y0, y1 = line_y[s]-4, line_y[e]+LH-2
    d.rounded_rectangle([18, y0, W-18, y1], radius=6, outline=color, width=2)
    cx, cy = 30, y0+4
    d.ellipse([cx, cy, cx+22, cy+22], fill=color)
    d.text((cx+6, cy+1), str(num), font=f_leg, fill=(10,10,10))

y = 20 + term_h + 16
for color, num, txt in LEGEND:
    d.rounded_rectangle([22, y+2, 60, y+26], radius=5, outline=color, width=2)
    d.text((30, y+3), num, font=f_leg, fill=color)
    d.text((70, y), txt, font=f_leg, fill=(220,220,220))
    y += 34

import sys
out = sys.argv[1] if len(sys.argv) > 1 else "evidence_annot.png"
img.save(out)
print("saved:", out, img.size)
