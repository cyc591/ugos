# -*- coding: utf-8 -*-
"""ZJG(HB316F402100379A) 异常关机日志标注图——OpenWrt 底层老款设备"""
from PIL import Image, ImageDraw, ImageFont

W = 1400
M = 40
FONT = "C:/Windows/Fonts/msyh.ttc"
def F(size, bold=False):
    return ImageFont.truetype(FONT, size, index=1 if bold else 0)

BG="#ffffff"; TXT="#2c3e50"; RED="#e74c3c"; ORANGE="#e67e22"
GREEN="#27ae60"; BLUE="#2980b9"; BOX_BG="#fafafa"; CODE_BG="#f7f7f5"; GOLD="#b7950b"

title = "异常关机提醒 · 设备日志证据说明"
meta  = "设备日志（系统 syslog 原文摘录）· 每行 LOG_SPEED 为系统正常运行心跳"

sec1_label = "① 第一次异常断电：9月7日 09:52 运行日志戛然而止（红框）"
sec1_lines = [
    "Mon Sep  7 09:50:31 2026 root: LOG_SPEED:0            ← 正常心跳",
    "Mon Sep  7 09:51:31 2026 root: LOG_SPEED:2            ← 正常心跳",
    "Mon Sep  7 09:52:31 2026 root: LOG_SPEED:0            ← 最后一条，此后日志中断",
]
sec1_note = "→ 心跳戛然而止、无任何关机流程记录 = 外部供电突然中断；此后设备关闭 18 天未使用"

sec2_label = "② 第二次异常断电：10月2日 06:32 运行日志戛然而止（红框）"
sec2_lines = [
    "Fri Oct  2 06:30:16 2026 root: LOG_SPEED:0            ← 正常心跳",
    "Fri Oct  2 06:31:16 2026 root: LOG_SPEED:0            ← 正常心跳",
    "Fri Oct  2 06:32:16 2026 root: LOG_SPEED:0            ← 最后一条，此后日志中断",
]
sec2_note = "→ 与第一次完全相同的模式：运行中突然断电，无关机流程、无系统错误"

sec3_label = "③ 重新通电开机（对应手机收到的两条“异常关机”提醒）"
sec3_lines = [
    "9月25日 20:33  设备重新开机 → 系统检测到上次异常断电，推送提醒",
    "10月2日 07:28  设备重新开机 → 系统检测到上次异常断电，推送提醒",
]
sec3_note = "→ 提醒是开机后对上次异常断电的如实告知，设备硬件与数据均无故障"

sec4_label = "④ 另一类提醒：运行期间的“无法访问互联网”（宽带中断，与断电无关）"
sec4_lines = [
    "8月5日 23:11 / 8月6日 02:31 / 8月12日 18:52 / 8月17日 00:41 / 9月3日 02:41",
]
sec4_note = "→ 多次网络中断记录，说明所在环境的宽带线路也不稳定，建议联系运营商检查"

conclusion  = "结  论：两次“异常关机”均为外部供电突然中断（运行日志戛然而止、无任何系统故障记录），"
conclusion2 = "设备硬件与数据均无异常。建议：停用设备时先在 App 内正常关机再断电；宽带频繁中断请联系运营商检查。"

f_title=F(30,True); f_label=F(22,True); f_code=F(19); f_note=F(19,True); f_concl=F(22,True)

def bh(lines): return 20 + len(lines)*34 + 44

h = M + 60
for lines in (sec1_lines, sec2_lines, sec3_lines, sec4_lines):
    h += 46 + bh(lines) + 16
h += 100

img = Image.new("RGB",(W,h),BG); d=ImageDraw.Draw(img)

def label(y,t,c):
    d.rectangle([M,y+6,M+10,y+30],fill=c); d.text((M+22,y),t,font=f_label,fill=TXT); return y+44

def block(y,lines,c,note):
    b=bh(lines); d.rounded_rectangle([M,y,W-M,y+b],radius=10,fill=BOX_BG,outline=c,width=3)
    ty=y+16
    for ln in lines:
        d.rectangle([M+18,ty,W-M-18,ty+28],fill=CODE_BG); d.text((M+28,ty+2),ln,font=f_code,fill=TXT); ty+=34
    d.text((M+18,ty+6),note,font=f_note,fill=c); return y+b+16

d.text((M,M-10),title,font=f_title,fill=TXT)
d.line([M,M+44,W-M,M+44],fill="#d5dbdb",width=2)
y=M+60
y=label(y,sec1_label,RED);      y=block(y,sec1_lines,RED,sec1_note)
y=label(y,sec2_label,RED);      y=block(y,sec2_lines,RED,sec2_note)
y=label(y,sec3_label,GREEN);    y=block(y,sec3_lines,GREEN,sec3_note)
y=label(y,sec4_label,ORANGE);   y=block(y,sec4_lines,ORANGE,sec4_note)

d.rounded_rectangle([M,y,W-M,y+84],radius=10,fill="#fef9e7",outline=GOLD,width=3)
d.text((M+20,y+10),conclusion,font=f_concl,fill="#7d6608")
d.text((M+20,y+46),conclusion2,font=f_concl,fill="#7d6608")

out=r"C:\Users\2877\WorkBuddy\2026-09-24-09-18-09\ZJG_HB316_异常关机日志标注.png"
img.save(out); print("saved:",out,img.size)
