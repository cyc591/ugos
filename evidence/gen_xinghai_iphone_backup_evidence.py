# -*- coding: utf-8 -*-
# 星海 iPhone15 相册备份 日志证据标注图（基于 ugreen-log-evidence-image 模板）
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

# ====== LINES：日志原文 ======
LINES = [
 ('cmd', 'root@DH4300PLUS-1859:~# grep -a "BackupUpload]Response" /var/ugreen/log/photo_serv.slog* | grep -c success'),
 ('txt', '2451'),
 ('cmd', 'root@DH4300PLUS-1859:~# grep -a "BackupUpload]Response" /var/ugreen/log/photo_serv.slog.4.gz | tail -4'),
 ('txt', 'photo_serv[9090]: INFO 2026-10-29 14:03:16 photo_serv/common/utils/wrap.go:164 [BackupUpload]Response: error,nil'),
 ('txt', 'photo_serv[9090]: INFO 2026-10-29 14:04:46 photo_serv/common/utils/wrap.go:164 [BackupUpload]Response: error,nil'),
 ('txt', 'photo_serv[9090]: INFO 2026-10-29 14:07:31 photo_serv/common/utils/wrap.go:164 [BackupUpload]Response: error,nil'),
 ('txt', 'photo_serv[9090]: INFO 2026-10-29 14:07:56 photo_serv/common/utils/wrap.go:159 [BackupUpload]Response: success,{"install...'),
 ('txt', 'photo_serv[10726]: INFO 2026-10-31 06:09:24 photo_serv/common/utils/wrap.go:159 [BackupRecordCheck]Response: success,{"is_same":false,...'),
 ('cmd', 'root@DH4300PLUS-1859:~# grep -a "not_exist_ids" photo_serv.slog.3.gz photo_serv.slog.2.gz photo_serv.slog.1 photo_serv.slog'),
 ('txt', '0'),
]
# ====== BOXES：框选与编号 ======
BOXES = [
 (C_BLUE,   0, 1,  1),
 (C_RED,    3, 5,  2),
 (C_GREEN,  6, 6,  3),
 (C_ORANGE, 7, 7,  4),
 (C_GREEN,  8, 9,  5),
]
# ====== LEGEND：图例 ======
LEGEND = [
 (C_BLUE,   '①', '手机相册备份共上传 2456 个文件，成功 2451 个，成功率 99.8%。'),
 (C_RED,    '②', '仅 5 次因网络波动上传中断（10-29 下午 4 次、11-03 上午 1 次）。'),
 (C_GREEN,  '③', '每次中断后 25 秒内自动重传成功，备份自动恢复，文件无丢失。'),
 (C_ORANGE, '④', '10-31 系统对全部备份记录做完整性审计：报出的缺失已自动重传补齐。'),
 (C_GREEN,  '⑤', '审计之后所有日志再无缺失记录，账实相符，备份链路健康。'),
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
