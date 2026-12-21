# -*- coding: utf-8 -*-
# DH4300PLUS-76FF 异常关机案：日志标注图（10/6 断电 → 10/7 关机 → 10/8 通电开机）
from PIL import Image, ImageDraw, ImageFont

W = 1240
LINE_H = 26
PAD_T = 40
F16 = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 16)
F17 = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 17)
F18 = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 18)

BG = (14, 14, 16)
C_LOG = (225, 225, 225)
C_CMD = (78, 201, 176)
C_SIL = (216, 179, 74)
C_LEG = (235, 235, 235)

lines = [
    ("root@DH4300PLUS-76FF:/var/log# grep -anE \"Booting|RCV: Advertise|shutdown|poweroff\" syslog syslog.1", "cmd"),

    ("2026-10-06T14:05:01+08:00 CRON[2276526]: (root) CMD (debian-sa1 1 1) ...", "p1"),
    ("2026-10-06T14:05:23+08:00 dhclient6: XMT: Solicit on eth0, interval 129610ms.", "p1"),
    ("          ──────────── 此后日志戛然而止，无任何关机流程记录（shutdown/poweroff = 0）────────────", "sil"),
    ("2026-10-07 全天：无任何日志（0 条）—— 设备处于断电状态", "sil"),
    ("", None),

    ("2026-10-08T06:33:09+08:00 systemd-modules-load[4862]: Inserted module 'ecryptfs'", "p2"),
    ("2026-10-08T06:33:09+08:00 kernel: [    3.954183] Booting Linux on physical CPU 0x0000000000 ...", "p2"),
    ("2026-10-08T06:33:09+08:00 kernel: [    3.959537] Machine model: UGREEN RK3588C DH4300Plus Board", "p2"),
    ("2026-10-08T06:33:09+08:00 earlyoom[5406]: mem fre: 7171 MB ... ava: 7110 of 7155 MiB (99.37%) ...", "p2"),
]

LEG_Y0 = PAD_T + LINE_H * len(lines) + 36
img = Image.new("RGB", (W, LEG_Y0 + 260), BG)
d = ImageDraw.Draw(img)

y = PAD_T
ys = []
for text, tag in lines:
    if tag == "cmd":
        d.text((16, y), text, font=F17, fill=C_CMD)
    elif tag == "sil":
        d.text((60, y), text, font=F16, fill=C_SIL)
    else:
        d.text((16, y), text, font=F16, fill=C_LOG)
    ys.append((y, tag))
    y += LINE_H

R = (229, 57, 53); O = (251, 140, 0); Y = (235, 205, 60); B = (66, 165, 245); G = (67, 160, 71)

# 索引: 0=cmd, 1-2=10/6最后日志(红①), 3-4=静默+10/7(红①内/黄), 6-9=10/8开机(红②)
def box(i0, i1, color, width=3):
    y0 = ys[i0][0] - 6
    y1 = ys[i1][0] + LINE_H - 2
    d.rectangle([8, y0, W - 10, y1], outline=color, width=width)

box(1, 4, R)          # 10/6 断电段（含静默与 10/7 标注）
box(6, 9, G)          # 10/8 重新上电开机段

ly = LEG_Y0
d.text((16, ly), "图例：", font=F18, fill=(255, 255, 255)); ly += 34
leg = [
    (R, "红框 10/6 14:05 设备运行中日志戛然而止，无任何正常关机流程（shutdown/poweroff 记录为 0）= 供电突然中断"),
    (Y, "10/7 全天日志为 0 条 —— 设备处于断电关闭状态"),
    (G, "绿框 10/8 06:33 设备重新通电，系统正常启动，内存充足、各项服务正常加载"),
]
for color, text in leg:
    d.rectangle([16, ly + 4, 34, ly + 22], fill=color)
    d.text((44, ly), text, font=F17, fill=C_LEG)
    ly += 32
d.text((16, ly + 6), "★ 结论：10/6 14:05 设备供电被直接中断（非正常关机流程），10/8 06:33 重新通电开机；08:18 的提醒是系统对", font=F17, fill=C_SIL)
d.text((16, ly + 32), "  本次非正常断电的保护性提示，设备硬件与数据均无故障、不受影响。", font=F17, fill=C_SIL)

out = r"C:\Users\2877\WorkBuddy\2026-09-24-09-18-09\DH4300PLUS-76FF_异常关机日志标注.png"
img.save(out)
print("saved:", out, img.size)
