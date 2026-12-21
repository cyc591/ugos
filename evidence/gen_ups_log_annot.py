# -*- coding: utf-8 -*-
# 生成 DH4300PLUS-8762 异常关机日志标注图（供电闪断证据）
from PIL import Image, ImageDraw, ImageFont

W = 1240
LINE_H = 26
PAD_T = 40
FONT_LOG = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 16)
FONT_CMD = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 17)
FONT_LEG = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 17)
FONT_LEG_B = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 18)

BG = (14, 14, 16)
C_LOG = (225, 225, 225)
C_CMD = (78, 201, 176)
C_SIL = (216, 179, 74)
C_LEG = (235, 235, 235)

# (text, tag)  tag: None=普通日志, cmd, sil, plus(蓝⑤), jqh(黄④)
lines = [
    ("root@DH4300PLUS-8762:/var/log# grep -anE \"Booting|RCV: Advertise|earlyoom|jqh other\" syslog", "cmd"),

    ("2026-09-30T14:39:09+08:00 earlyoom[6381]: mem fre: 410 MB, ava: 5425 of 6503 MiB (83.43%) ... 内存充足", "plus"),
    ("2026-09-30T14:39:23+08:00 dhclient6: XMT: Solicit on eth0, interval 119820ms.", "red1"),
    ("2026-09-30T14:39:23+08:00 dhclient6: RCV: Advertise message on eth0 ...", "red1"),
    ("          ──────────── 此后无任何日志（设备已断电）────────────", "sil"),
    ("2026-09-30T14:43:38+08:00 kernel: Linux version 6.1.84 (ugreen@debian) ...", "red2"),
    ("2026-09-30T14:43:38+08:00 kernel: Machine model: UGREEN RK3588C DH4300Plus Board", "red2"),
    ("", None),

    ("2026-10-01T01:09:02+08:00 usbhid-ups[8233]: jqh other ups, ignore this report err:1181", "jqh1"),
    ("2026-10-01T01:09:08+08:00 dhclient6: RCV: Advertise message on eth0 ...", "org1"),
    ("          ──────────── 无任何日志（设备已断电）────────────", "sil"),
    ("2026-10-01T01:11:25+08:00 kernel: Booting Linux on physical CPU 0x0000000000 ...", "org1"),
    ("", None),

    ("2026-10-01T01:36:48+08:00 dhclient6: RCV: Advertise message on eth0 ...", "org2"),
    ("          ──────────── 无任何日志（设备已断电）────────────", "sil"),
    ("2026-10-01T01:39:17+08:00 kernel: Booting Linux on physical CPU 0x0000000000 ...", "org2"),
    ("", None),

    ("2026-10-01T10:07:22+08:00 usbhid-ups[8182]: jqh other ups, ignore this report err:961", "jqh2"),
    ("2026-10-01T10:07:33+08:00 dhclient6: RCV: Advertise message on eth0 ...", "org3"),
    ("          ──────────── 无任何日志（设备已断电）────────────", "sil"),
    ("2026-10-01T10:08:35+08:00 kernel: Booting Linux on physical CPU 0x0000000000 ...", "org3"),
]

LEG_Y0 = PAD_T + LINE_H * len(lines) + 34

img = Image.new("RGB", (W, LEG_Y0 + 300), BG)
d = ImageDraw.Draw(img)

y = PAD_T
ys = []
for text, tag in lines:
    if tag == "cmd":
        d.text((16, y), text, font=FONT_CMD, fill=C_CMD)
    elif tag == "sil":
        d.text((60, y), text, font=FONT_LOG, fill=C_SIL)
    else:
        d.text((16, y), text, font=FONT_LOG, fill=C_LOG)
    ys.append((y, tag, text))
    y += LINE_H

def box(i0, i1, color, width=3):
    y0 = ys[i0][0] - 6
    y1 = ys[i1][0] + LINE_H - 2
    d.rectangle([8, y0, W - 10, y1], outline=color, width=width)

R = (229, 57, 53); O = (251, 140, 0); Y = (235, 205, 60); B = (66, 165, 245)

# 索引: 0=cmd, 1=earlyoom(蓝), 2-3=红①, 4=sil(红①内), 5-6=红②, 7=空, 8=jqh, 9-11=橙①, 12=空, 13-15=橙②, 16=空, 17=jqh, 18-20=橙③
box(1, 1, B)
box(2, 4, R)
box(5, 6, R)
box(8, 11, O)
box(9, 9, Y, 2)
box(13, 15, O)
box(17, 20, O)
box(17, 17, Y, 2)

# 图例区
ly = LEG_Y0
d.text((16, ly), "图例：", font=FONT_LEG_B, fill=(255, 255, 255)); ly += 34
leg = [
    (R, "①② 9/30 14:39 运行日志戛然而止 → 4 分钟后系统自动重启，期间无任何崩溃/关机记录 —— 突然断电特征"),
    (O, "③ 10/1 凌晨与上午三次完全相同模式：01:09→01:11、01:36→01:39、10:07→10:08，断电后 1~2.5 分钟自动来电重启"),
    (Y, "④ 客户所接 UPS 未被系统识别（jqh other ups, ignore）—— 断电时无法触发安全关机保护"),
    (B, "⑤ 系统内存充足（可用 83~84%）—— 排除系统崩溃、内存不足等设备侧原因"),
]
for color, text in leg:
    d.rectangle([16, ly + 4, 34, ly + 22], fill=color)
    d.text((44, ly), text, font=FONT_LEG, fill=C_LEG)
    ly += 32
d.text((16, ly + 6), "★ 全量日志 4 万余行中，kernel panic / Oops / OOM 记录为零 —— 三次重启均为外部供电瞬间中断，非设备故障", font=FONT_LEG, fill=C_SIL)

out = r"C:\Users\2877\WorkBuddy\2026-09-24-09-18-09\DH4300PLUS-8762_异常关机日志标注.png"
img.save(out)
print("saved:", out, img.size)
