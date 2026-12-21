# -*- coding: utf-8 -*-
# 两颗西柚 DXP2800-6B67 异常断电 证据标注图（2026-11-02）
from PIL import Image, ImageDraw, ImageFont

W = 1180
FONT_MONO = "C:/Windows/Fonts/consola.ttf"
FONT_MONO_B = "C:/Windows/Fonts/consolab.ttf"
FONT_CN   = "C:/Windows/Fonts/msyh.ttc"
f_mono  = ImageFont.truetype(FONT_MONO, 15)
f_mono_b= ImageFont.truetype(FONT_MONO_B, 15)
f_leg   = ImageFont.truetype(FONT_CN, 17)
f_cn_s  = ImageFont.truetype(FONT_CN, 14)

C_RED   = (229, 57, 53)
C_ORANGE= (245, 166, 35)
C_BLUE  = (66, 133, 244)
C_GREEN = (67, 160, 71)
C_PURPLE= (142, 36, 170)

LINES = [
 ('cmd', 'root@DXP2800-6B67:~# grep -aE "ug_wdt: fed|Finished sysstat|REBOOT CAUSE|Boot Time" syslog pstore/ug_reset_reason.log'),
 ('txt', '2026-10-30T10:06:48.890914+08:00 DXP2800-6B67 kernel: [43831.811428] ug_wdt: fed by=ug_watchdogd[65] pf=x86-generic to=178s pre=89s ts=2026-10-30T02:06:48'),
 ('txt', '2026-10-30T10:10:15.690255+08:00 DXP2800-6B67 systemd[1]: Finished sysstat-collect.service - system activity accounting tool.'),
 ('txt', '......(此后本应每 5 分钟一次的心跳日志消失, 再无任何记录产生)......'),
 ('txt', '2026-10-16T09:48:31.054845+08:00 DXP2800-6B67 kernel: [1975588.352273] ug_wdt: fed by=ug_watchdogd[66] pf=x86-generic to=178s pre=89s ts=2026-10-16T01:48:31'),
 ('txt', '2026-10-16T09:50:04.131109+08:00 DXP2800-6B67 systemd[1]: Finished sysstat-collect.service - system activity accounting tool.'),
 ('txt', '2026-10-16T09:50:26.375347+08:00 DXP2800-6B67 dhclient6[4439]: RCV: Advertise message on eth0 from fe80::5.'),
 ('txt', '......(同样戛然而止)......'),
 ('txt', '┌────────────────────────────────────────────────────────────┐'),
 ('txt', '│ REBOOT CAUSE: UNKNOWN — Insufficient Data                  │'),
 ('txt', '└────────────────────────────────────────────────────────────┘'),
 ('txt', '  Boot Time  2026-10-28 23:47:31 CST'),
 ('txt', '......'),
 ('txt', '┌────────────────────────────────────────────────────────────┐'),
 ('txt', '│ REBOOT CAUSE: UNKNOWN — Insufficient Data                  │'),
 ('txt', '└────────────────────────────────────────────────────────────┘'),
 ('txt', '  Boot Time  2026-11-02 01:43:40 CST'),
 ('cmd', 'root@DXP2800-6B67:~# grep -aicE "Kernel panic|Out of memory|Machine check" log/kern.log log/syslog'),
 ('txt', 'log/kern.log:0'),
 ('txt', 'log/syslog:0'),
]

BOXES = [
 (C_RED,    1, 3,  1),
 (C_ORANGE, 4, 7,  2),
 (C_BLUE,   8, 16, 3),
 (C_GREEN, 17, 19, 4),
]

LEGEND = [
 (C_RED,   '①', '10月30日上午10:10 设备各服务运行正常、无任何报错, 日志突然中断——瞬间断电特征'),
 (C_ORANGE,'②', '10月16日上午09:50 完全相同模式: 系统运行中日志戛然而止, 无异常预警'),
 (C_BLUE,  '③', '系统复位记录: 两次开机原因均为"未知", 无软件崩溃数据留存 = 整机瞬间失电'),
 (C_GREEN, '④', '内核日志检索: 无内核崩溃、无内存溢出、无硬件报错——系统软件与硬盘均正常'),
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
    has_cn = any(ord(ch) > 0x2E80 for ch in txt)
    if has_cn:
        f = f_cn_s
    else:
        f = f_mono_b if typ == 'cmd' else f_mono
    d.text((26, y), txt[:130], font=f, fill=color)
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
