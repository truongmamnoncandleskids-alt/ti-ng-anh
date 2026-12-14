# THAM KHẢO KỸ THUẬT (bản dựng "Vì sao tôi chọn học Tâm lý học"). Bảng màu đỏ/vàng/xanh trong file này là CŨ — khi dùng lại phải đổi sang bảng màu thương hiệu trong SKILL.md.
"""Motion graphic: Hành vi → Nhu cầu (simple cause/effect).  usage: mg_needs.py S OUT.mp4 [--mock]
local 0 = video 19.65 ; crossfade-in ends 0.45 ; VO "có thể là một nhu cầu" at 1.65 ; crossfade-out starts 3.38.
All content lives inside [0.5, 3.3] so nothing is ever blended over a child's face in the neighbouring shots."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S, OUT = sys.argv[1], sys.argv[2]
W, H, FPS, DUR = 1080, 1920, 30, 4.3
RED, YEL, GRN, INK = (229, 43, 50), (253, 196, 21), (0, 132, 61), (40, 24, 16)
CREAM = (255, 248, 234)
F = lambda n, s: ImageFont.truetype(os.path.join(S, 'fonts', n), s)
XB, BD = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-Bold.ttf'
EMOF = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
T0, T1, T_END = 0.5, 1.65, 3.3


def ease(p):
    p = min(1, max(0, p)); return 1 - (1 - p) ** 3


def ease_back(p, k=1.7):
    p = min(1, max(0, p)); return 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2


_E = {}


def emoji(ch, sz):
    if (ch, sz) not in _E:
        e = Image.new('RGBA', (160, 160)); ImageDraw.Draw(e).text((10, 10), ch, font=EMOF, embedded_color=True)
        e = e.crop(e.getbbox()); s = sz / max(e.size); _E[(ch, sz)] = e.resize((int(e.width * s), int(e.height * s)), Image.LANCZOS)
    return _E[(ch, sz)]


def chip(txt, sz, fg, bg, rot=0):
    f = F(XB, sz); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), txt, font=f); w, h = x1 - x0 + 80, y1 - y0 + 44
    im = Image.new('RGBA', (w + 20, h + 20)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 14, w + 10, h + 14), 26, fill=INK + (255,))
    d.rounded_rectangle((0, 0, w, h), 26, fill=bg, outline=INK, width=6)
    d.text((w / 2, h / 2), txt, font=f, fill=fg, anchor='mm')
    return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im


def text(txt, sz, fg, font=XB):
    f = F(font, sz); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), txt, font=f)
    im = Image.new('RGBA', (x1 - x0 + 10, y1 - y0 + 10)); ImageDraw.Draw(im).text((5 - x0, 5 - y0), txt, font=f, fill=fg); return im


def paste(im, g, cx, cy, a=1.0, sc=1.0, rot=0):
    if a <= 0 or sc <= 0.01:
        return
    if sc != 1:
        g = g.resize((max(1, int(g.width * sc)), max(1, int(g.height * sc))), Image.BILINEAR)
    if rot:
        g = g.rotate(rot, expand=True, resample=Image.BICUBIC)
    if a < 1:
        g = g.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))


def need_card(em, label, col):
    c = Image.new('RGBA', (300, 330)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((8, 14, 292, 324), 40, fill=INK + (255,))
    d.rounded_rectangle((0, 0, 284, 312), 40, fill=(255, 255, 255, 255), outline=col, width=8)
    e = emoji(em, 140); c.alpha_composite(e, ((284 - e.width) // 2, 40))
    d.text((142, 252), label, font=F(XB, 46), fill=INK, anchor='mm')
    return c


def bubble(w, h):
    b = Image.new('RGBA', (w + 20, h + 120)); d = ImageDraw.Draw(b)
    d.rounded_rectangle((10, 18, w + 10, h + 18), 60, fill=INK + (255,))
    d.rounded_rectangle((0, 0, w, h), 60, fill=(255, 255, 255, 255), outline=INK, width=6)
    for cx, cy, r in ((w / 2 - 20, h + 40, 26), (w / 2 - 50, h + 92, 15)):     # thought-bubble tail
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255), outline=INK, width=5)
    return b


CH1 = chip('HÀNH VI', 100, (255, 255, 255), RED, -2)
CH2 = chip('NHU CẦU', 100, INK, YEL, 2)
CAP1 = text('Bé la hét, ăn vạ...', 66, INK)
Q = text('Thật ra con đang cần...', 58, INK)
BUB = bubble(980, 560)
CARDS = [need_card('😴', 'Được ngủ', GRN), need_card('🍚', 'Được ăn', RED), need_card('🤗', 'Được ôm', YEL)]
SWEEP = [(k * 1.7 + 0.3, 140 + k * 70) for k in range(8)]


def frame(t):
    im = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(im)
    # soft brand dots in the background (static, always there – safe for the crossfades)
    for k in range(14):
        x = (k * 263) % W; y = 200 + (k * 397) % 1500
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=[RED, YEL, GRN][k % 3] + (60,))
    a = min(1, (t - T0) / 0.15, (T_END - t) / 0.25)            # content alpha
    if a <= 0:
        return im
    phase2 = t >= T1
    # title chip swaps HÀNH VI -> NHU CẦU
    if not phase2:
        paste(im, CH1, W / 2, 230, a, ease_back((t - T0) / 0.35, 2.0))
    else:
        paste(im, CH2, W / 2, 230, a, ease_back((t - T1) / 0.35, 2.0))
    # the child: angry/crying, shaking  ->  sad/tired
    cy = 830
    if not phase2:
        sh = 14 * math.sin(t * 40) * max(0, 1 - (t - T0) / 1.2)
        paste(im, emoji('😫', 360), W / 2 + sh, cy, a, ease_back((t - T0) / 0.35, 2.0))
        for k, (em, x, y) in enumerate((('💢', 300, 650), ('💢', 790, 670), ('🧸', 860, 1010))):
            v = t - T0 - 0.15 - 0.12 * k
            if v > 0:
                paste(im, emoji(em, 110 if em == '💢' else 130), x + (60 * v if em == '🧸' else 0), y - (80 * v - 60 * v * v if em == '🧸' else 0), a, ease_back(v / 0.3, 2.2), 25 * v if em == '🧸' else 0)
        paste(im, CAP1, W / 2, 1170, a * ease((t - T0 - 0.2) / 0.3))
    else:
        u = t - T1
        paste(im, emoji('🥺', 260), W / 2, 1180, a, ease_back(u / 0.35, 2.0))
        paste(im, BUB, W / 2, 660, a, ease_back((u - 0.1) / 0.35, 1.6))
        paste(im, Q, W / 2, 445, a * ease((u - 0.25) / 0.25))
        for k, c in enumerate(CARDS):
            v = u - 0.4 - 0.15 * k
            if v > 0:
                paste(im, c, 220 + k * 320, 690, a, ease_back(v / 0.3, 2.0), [-4, 0, 4][k])
    return im


if '--mock' in sys.argv:
    ts = [0.3, 0.9, 1.4, 2.2, 3.0, 3.5]
    sh = Image.new('RGB', (len(ts) * 370, 640), 'white')
    for k, t in enumerate(ts):
        sh.paste(frame(t).convert('RGB').resize((360, 640)), (k * 370, 0))
    sh.save(OUT + '.mock.jpg', quality=88); print(OUT + '.mock.jpg'); sys.exit()

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
