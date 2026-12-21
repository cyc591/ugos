# -*- coding: utf-8 -*-
# qiangdi0114 百度网盘下载未完成案 —— 日志证据标注图
# 基于 ugreen-log-evidence-image 模板，增强：中英混排渲染（consola+msyh）、按显示宽度截断
from PIL import Image, ImageDraw, ImageFont

W = 1500
FONT_MONO = "C:/Windows/Fonts/consola.ttf"
FONT_MONO_B = "C:/Windows/Fonts/consolab.ttf"
FONT_CN   = "C:/Windows/Fonts/msyh.ttc"
f_mono   = ImageFont.truetype(FONT_MONO, 15)
f_mono_b = ImageFont.truetype(FONT_MONO_B, 15)
f_cjk    = ImageFont.truetype(FONT_CN, 15)
f_leg    = ImageFont.truetype(FONT_CN, 17)

C_RED   = (229, 57, 53)
C_ORANGE= (245, 166, 35)
C_BLUE  = (66, 133, 244)

MAX_UNITS = 163   # ASCII=1 单位(9px)，CJK=2 单位(18px)

# ======【1/3：日志原文】======
LINES = [
 ('cmd', 'root@DXP4800-AE10:/var/ugreen/log# grep -a "蜘蛛侠" cloud_serv.slog'),
 ('txt', 'cloud_serv[3171]: WARN 2026-10-22 15:08:54.231988 cloud_serv/driver/baidu/baidufs/fs.go:614 baidu: task status fail, retry:0/5 info:{"current_size":0,"task_id":21792637043000065,"size":5618601231,"speed":0,"status":6,"name":"2026.1080p.官方中字.mp4","auto_sync":0,"local_path":"/home/qiangdi0114/看带子/蜘蛛侠 崭新之日/2026.1080p.官方中字.mp4","fsid":0,"save_path":"/home/qiangdi0114/看带子/蜘蛛侠 崭新之日","ctime":1792637043,"mtime":1792652933,"detail_info":"","fail_code":101015,"md5_percent":0}, ctxErr:<nil>'),
 ('txt', 'cloud_serv[3171]: INFO 2026-10-22 15:08:59.703908 cloud_serv/driver/baidu/baidufs/fs.go:474 baidu: delete task \'21792637043000065\' with exit error:baidu_err_101015, task:{"current_size":0,"task_id":21792637043000065,"size":5618601231,"speed":0,"status":6,"name":"2026.1080p.官方中字.mp4","fail_code":101015,"md5_percent":0}'),
 ('txt', 'cloud_serv[3171]: INFO 2026-10-24 21:45:34.141915 cloud_serv/driver/baidu/baidufs/fs.go:1089 Download begin:2026-10-24 21:45:33.818039964 +0800 CST m=+301477.202294805 save_path:/home/qiangdi0114/电影/蜘蛛侠 崭新之日 fs_ids:[495592571183923] content:{"errmsg":"succ","errno":0,"list":[{"fs_id":495592571183923,"path":"/我的资源/蜘蛛侠 崭新之日/2026.1080p.官方中字.mp4","task_id":21792849534000017}]}'),
 ('txt', 'cloud_serv[3171]: WARN 2026-10-25 14:37:32.406782 cloud_serv/driver/baidu/baidufs/fs.go:1379 baidu: API reqPost failed, retry:1/3 url:https://pan.baidu.com/rest/2.0/xpan/nas err:code = 500, status = 500 Internal Server Error'),
 ('txt', 'cloud_serv[3171]: INFO 2026-10-25 15:23:26.812027 cloud_serv/common/rclone/fs/operations/operations.go:473 action:download, file:蜘蛛侠 崭新之日/2026.1080p.官方中字.mp4, size:5618601231, id:97124887'),
]
# ======【2/3：框选与编号】======
BOXES = [
 (C_RED,    1, 2, 1),
 (C_BLUE,   3, 3, 2),
 (C_ORANGE, 4, 5, 3),
]
# ======【3/3：底部图例】======
LEGEND = [
 (C_RED,    '①', '10-22 首次下载失败（错误码 101015），下载字节数为 0，文件从未下载成功'),
 (C_BLUE,   '②', '10-24 客户再次发起下载至"电影"目录'),
 (C_ORANGE, '③', '删除前该文件仍在下载中，且当天百度网盘服务端持续 500 故障'),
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

def draw_mixed(x, y, txt, bold):
    """ASCII 用 consola(9px/单位)，CJK 用 msyh(18px/2单位)，超宽截断补省略号"""
    fa = f_mono_b if bold else f_mono
    units = 0
    truncated = False
    for ch in txt:
        if ord(ch) < 128:
            if units + 1 > MAX_UNITS:
                truncated = True; break
            d.text((x + units*9, y), ch, font=fa, fill=(120,200,120) if bold else (204,204,204))
            units += 1
        else:
            if units + 2 > MAX_UNITS:
                truncated = True; break
            d.text((x + units*9, y), ch, font=f_cjk, fill=(120,200,120) if bold else (204,204,204))
            units += 2
    if truncated:
        d.text((x + units*9, y), '…', font=f_cjk, fill=(204,204,204))

y = 48
line_y = []
for typ, txt in LINES:
    draw_mixed(26, y, txt, typ == 'cmd')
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
