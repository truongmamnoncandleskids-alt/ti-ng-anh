# THAM KHẢO KỸ THUẬT (bản dựng "Vì sao tôi chọn học Tâm lý học"). Bảng màu đỏ/vàng/xanh trong file này là CŨ — khi dùng lại phải đổi sang bảng màu thương hiệu trong SKILL.md.
"""Kịch bản 14 – Vì sao tôi chọn học Tâm lý học.  usage: v10build.py S [--mock t1,t2,...]"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = sys.argv[1]; D = os.path.join(S, 'v10'); B = os.path.join(D, 'build'); os.makedirs(B, exist_ok=True)
MAIN = os.path.join(D, 'main.mp4')
W, H, FPS = 1080, 1920, 30
RED, YEL, GRN = (229, 43, 50), (253, 196, 21), (0, 132, 61)
INK = (30, 15, 10)
F = lambda n, s: ImageFont.truetype(os.path.join(S, 'fonts', n), s)
BVX, BVB, BVS = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-Bold.ttf', 'BeVietnamPro-SemiBold.ttf'
EMOF = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
SFX = os.path.join(S, 'gfx', 'sfx'); ZS = os.path.join(S, 'z', 'mve', 'My Video Editing', 'assets', 'sounds', 'Sounds')
MDUR = 61.3; OD = 4.0; TOT = MDUR + OD
B0, B1 = 9.23, 50.37                       # black gap in the talking video -> B-roll
HOOK_END = 3.0
TAG = (3.15, 6.75)
QUOTE = (56.6, MDUR)
DEG = 'Thạc sỹ Tâm lý'
NAME, ROLE = 'Cô Nguyễn Kim Phượng', 'Nhà sáng lập Hệ thống Trường Mầm Non Candles Kids'

# ------------------------------------------------------------------ B-roll edit (clip, in-point, cut time)
WINS = json.load(open(os.path.join(D, 'cuts.json')))['windows']   # B-roll windows over the talking video
TD = 0.45; FADE = 0.4
XF = ['fadewhite', 'slideleft', 'zoomin', 'smoothup', 'circleopen', 'slideright', 'fadewhite', 'smoothleft', 'zoomin', 'wipeup', 'slideleft', 'fadewhite', 'smoothright']
LABELS = json.load(open(os.path.join(D, 'labels.json')))  # [[t0, t1, text, emoji, colour, slot], ...]
SUBS = json.load(open(os.path.join(D, 'subs.json')))      # [[t0, t1, text-with-\n], ...]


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


def boxline(txt, sz, fg, bg=None, stroke=None, rot=0, pw=34, ph=18):
    f = F(BVX, sz); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), txt, font=f, stroke_width=8 if stroke else 0)
    w, h = x1 - x0 + pw * 2, y1 - y0 + ph * 2
    im = Image.new('RGBA', (w + 20, h + 20)); d = ImageDraw.Draw(im)
    if bg:
        d.rounded_rectangle((10, 14, w + 10, h + 14), 18, fill=INK + (230,))
        d.rounded_rectangle((0, 0, w, h), 18, fill=bg, outline=INK, width=5)
    d.text((w / 2, h / 2), txt, font=f, fill=fg, anchor='mm', stroke_width=8 if stroke else 0, stroke_fill=stroke)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im


def stack(parts, gap=-4):
    w = max(p.width for p in parts); h = sum(p.height for p in parts) + gap * (len(parts) - 1)
    im = Image.new('RGBA', (w, h)); y = 0
    for p in parts:
        im.alpha_composite(p, ((w - p.width) // 2, y)); y += p.height + gap
    return im


def paste(im, g, x, y, a=1.0, sc=1.0, anchor='c'):
    if a <= 0 or sc <= 0.01:
        return
    if sc != 1:
        g = g.resize((max(1, int(g.width * sc)), max(1, int(g.height * sc))), Image.BILINEAR)
    if a < 1:
        g = g.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * a)))
    if anchor == 'c':
        x, y = x - g.width / 2, y - g.height / 2
    elif anchor == 'r':                       # x = right edge, y = vertical centre
        x, y = x - g.width, y - g.height / 2
    im.alpha_composite(g, (int(x), int(y)))


def plate(y0, y1, a):
    g = np.zeros((y1 - y0, 1), np.float32); n = y1 - y0; i = np.arange(n)
    g[:, 0] = a * np.minimum(1, i / 110) * np.minimum(1, (n - 1 - i) / 110)
    p = Image.new('RGBA', (W, n), (0, 0, 0, 255)); p.putalpha(Image.fromarray(np.repeat(g, W, 1).astype(np.uint8))); return p


_C = {}


def cached(k, fn):
    if k not in _C:
        _C[k] = fn()
    return _C[k]


# ------------------------------------------------------------------ graphics
def hook_img():
    return stack([boxline('ĐIỀU GÌ THỰC SỰ', 84, (255, 255, 255), stroke=INK),
                  boxline('ĐANG DIỄN RA', 96, RED, bg=YEL, rot=-2),
                  boxline('trong tâm trí', 76, (255, 255, 255), stroke=INK),
                  boxline('MỘT ĐỨA TRẺ?', 100, (255, 255, 255), bg=RED, rot=2)])


def name_tag():
    f1, f2, f3 = F(BVX, 64), F(BVB, 32), F(BVX, 38); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    w = int(max(d0.textlength(NAME, font=f1), d0.textlength(ROLE, font=f2)) + 70)
    t = Image.new('RGBA', (w + 12, 250)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((8, 8, w + 7, 243), 28, fill=INK + (200,))
    d.rounded_rectangle((0, 0, w - 1, 235), 28, fill=RED + (245,), outline=YEL, width=5)
    d.text((w / 2, 60), NAME, font=f1, fill=(255, 255, 255), anchor='mm')
    dw = d0.textlength(DEG, font=f3) + 50
    d.rounded_rectangle((w / 2 - dw / 2, 106, w / 2 + dw / 2, 160), 27, fill=YEL + (255,))
    d.text((w / 2, 133), DEG, font=f3, fill=INK, anchor='mm')
    d.text((w / 2, 195), ROLE, font=f2, fill=(255, 225, 120), anchor='mm')
    return t


def label(txt, em, col):
    bg, fg = {'y': (YEL, INK), 'g': (GRN, (255, 255, 255)), 'r': (RED, (255, 255, 255))}[col]
    b = boxline(txt, 56, fg, bg=bg, rot=2, pw=28, ph=14)
    e = emoji(em, 100)
    im = Image.new('RGBA', (b.width + 50, b.height + 36)); im.alpha_composite(b, (50, 30)); im.alpha_composite(e, (0, 0)); return im


SUB_Y = 1430


def sub_img(txt):
    f = F(BVX, 54); lines = txt.split('\n')
    im = Image.new('RGBA', (W, 90 * len(lines) + 30)); d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        d.text((W / 2, 50 + k * 78), l, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=9, stroke_fill=(20, 12, 8))
    return im


def quote_img():
    l1 = boxline('Muốn giáo dục một đứa trẻ,', 58, (255, 255, 255), stroke=INK, ph=8)
    l2 = boxline('trước hết hãy học cách', 58, (255, 255, 255), stroke=INK, ph=8)
    l3 = boxline('THẤU HIỂU TRẺ', 92, RED, bg=YEL, rot=-2)
    return stack([l1, l2, l3], gap=-8)


def tilted_bar(text, bg, fg, sz, em=None, minw=0):
    f = F(BVX, sz); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    tw = d0.textlength(text, font=f); ew = int(sz * 1.05) if em else 0
    w, h = max(minw, int(tw + ew + sz)), int(sz * 1.55)
    im = Image.new('RGBA', (w + 30, h + 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 12, w + 10, h + 12), 22, fill=(35, 25, 20, 255))
    d.rounded_rectangle((0, 0, w, h), 22, fill=bg + (255,), outline=(35, 25, 20, 255), width=5)
    x = (w - tw - ew) / 2; d.text((x, h / 2 + 2), text, font=f, fill=fg, anchor='lm')
    if em:
        e = emoji(em, int(sz * .95)); im.alpha_composite(e, (int(x + tw + sz * .18), int(h / 2 - e.height / 2)))
    return im.rotate(2.2, expand=True, resample=Image.BICUBIC)


def grab(path, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', path, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3)).convert('RGBA')


def avatar_img(R=400):
    A = Image.open(os.path.join(S, 'gfx', 'avatar', 'phuong.jpg')).convert('RGB')
    cx, cy, r = 664, 480, 268                      # face-centred crop inside the photo's frame
    A = A.crop((cx - r, cy - r, cx + r, cy + r)).resize((R, R), Image.LANCZOS)
    m = Image.new('L', (R * 2, R * 2)); ImageDraw.Draw(m).ellipse((0, 0, R * 2 - 1, R * 2 - 1), fill=255); m = m.resize((R, R), Image.LANCZOS)
    o = Image.new('RGBA', (R + 52, R + 52)); d = ImageDraw.Draw(o)
    d.ellipse((6, 10, R + 51, R + 51), fill=(0, 0, 0, 110))
    d.ellipse((0, 0, R + 44, R + 44), fill=YEL + (255,)); d.ellipse((11, 11, R + 33, R + 33), fill=(255, 255, 255, 255))
    o.paste(A, (22, 22), m); return o


def outro_bar(txt, bg, fg, sz, rot, em=None):
    f = F(BVX, sz); d0 = ImageDraw.Draw(Image.new('L', (8, 8))); tw = d0.textlength(txt, font=f)
    es = int(sz * 1.05) if em else 0; w = int(tw + 70 + (es + 15 if em else 0)); h = int(sz * 1.75)
    im = Image.new('RGBA', (w + 12, h + 12)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 9, h + 9), 20, fill=INK + (220,)); d.rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=bg + (255,), outline=INK, width=4)
    d.text((35, h / 2), txt, font=f, fill=fg, anchor='lm')
    if em:
        e = emoji(em, es); im.alpha_composite(e, (int(35 + tw + 15), int(h / 2 - e.height / 2)))
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def outro(u):
    if 'obg' not in _C:
        last = grab(MAIN, MDUR - 0.1)
        bg = last.resize((H, H), Image.LANCZOS).crop(((H - W) // 2, 0, (H - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(22))
        _C['obg'] = Image.blend(bg.convert('RGB'), Image.new('RGB', bg.size, (0, 0, 0)), 0.5).convert('RGBA')
        _C['av'] = avatar_img()
        n = Image.new('RGBA', (W, 250)); dn = ImageDraw.Draw(n)
        dw = dn.textlength(DEG, font=F(BVX, 38)) + 50
        for off, col in (((3, 4), (0, 0, 0, 160)), ((0, 0), (255, 255, 255, 255))):
            dn.text((W / 2 + off[0], 45 + off[1]), NAME, font=F(BVX, 62), fill=col, anchor='mm')
            dn.text((W / 2 + off[0], 190 + off[1]), ROLE, font=F(BVS, 30), fill=col, anchor='mm')
        dn.rounded_rectangle((W / 2 - dw / 2, 93, W / 2 + dw / 2, 147), 27, fill=YEL + (255,))
        dn.text((W / 2, 120), DEG, font=F(BVX, 38), fill=INK, anchor='mm')
        _C['name'] = n
        _C['red'] = outro_bar('THEO DÕI CÔ PHƯỢNG', RED, (255, 255, 255), 70, 2)
        _C['yel'] = outro_bar('để hiểu con hơn mỗi ngày', YEL, INK, 58, -1.5, '💗')
        bt = Image.new('RGBA', (472, 112)); db = ImageDraw.Draw(bt)
        db.rounded_rectangle((6, 8, 471, 111), 50, fill=(0, 0, 0, 120)); db.rounded_rectangle((0, 0, 463, 103), 50, fill=(255, 255, 255, 255), outline=INK, width=4)
        db.text((232, 52), '+ Theo dõi', font=F(BVX, 50), fill=RED, anchor='mm'); _C['btn'] = bt
        _C['hand'] = emoji('👆', 80)
    z = 1 + 0.05 * u / OD; bw, bh = int(W * z), int(H * z)
    im = _C['obg'].resize((bw, bh), Image.BILINEAR).crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))

    def pp(img, cy, p, pop=True, sc=1):
        if p > 0:
            k = (0.6 + 0.4 * ease(p * 1.2) + 0.06 * math.sin(math.pi * min(1, p))) if pop else 1
            paste(im, img, W / 2, cy, ease(p), k * sc)
    pp(_C['av'], 560, (u - 0.05) / 0.45)
    pp(_C['name'], 905 + 20 * (1 - ease((u - 0.35) / 0.45)), (u - 0.35) / 0.45, pop=False)
    pp(_C['red'], 1150, (u - 0.6) / 0.4); pp(_C['yel'], 1300, (u - 0.8) / 0.4)
    tap = (u - 1.6) % 0.9 if u > 1.6 else 9
    press = 1 - 0.06 * math.sin(math.pi * min(1, tap / 0.25)) if tap < 0.25 else 1
    pp(_C['btn'], 1460, (u - 1.1) / 0.4, sc=press)
    pb = ease((u - 1.3) / 0.35)
    if pb > 0:
        paste(im, _C['hand'], W / 2 + 190, 1500 - 12 * math.sin(math.pi * min(1, tap / 0.25)) + 60 * (1 - pb), pb)
    fl = max(0, 1 - u / 0.3)
    if fl > 0:
        im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * fl))))
    return im


def flash(im, u, d=0.3, peak=0.8):
    if 0 <= u < d:
        im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * peak * (1 - u / d) ** 1.5))))


def logo_mark():
    LG = Image.open(os.path.join(S, 'gfx', 'logo.png')); LG = LG.resize((250, int(LG.height * 250 / LG.width)), Image.LANCZOS)
    im = Image.new('RGBA', (290, LG.height + 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 289, LG.height + 29), 18, fill=(255, 255, 255, 235))
    im.alpha_composite(LG, (20, 15)); return im


def overlay(t):
    if t >= MDUR:
        return outro(t - MDUR)
    im = Image.new('RGBA', (W, H))
    if t >= HOOK_END:
        al = min(1, (t - HOOK_END) / 0.4, (MDUR - t) / 0.3)
        paste(im, cached('lmark', logo_mark), 30, 95, al, 1, anchor='l')
    # bottom plate for subs / tag / hook readability (only where text is)
    if t < HOOK_END:
        im.alpha_composite(cached('hplate', lambda: plate(1060, 1820, 175)), (0, 1060))
        paste(im, cached('hook', hook_img), W / 2, 1430 + 6 * math.sin(t * 3), 1, 1 + 0.025 * math.sin(t * 4))
        return im
    a, b = TAG
    if a <= t < b:
        p = ease_back((t - a) / 0.45); al = min(1, (t - a) / 0.2, (b - t) / 0.3)
        paste(im, cached('tag', name_tag), W / 2, 1185 + 40 * (1 - min(1, p)), al, 0.9 + 0.1 * p)
    for a, b, txt in SUBS:
        if a <= t < b:
            s = cached(('s', txt), lambda: sub_img(txt)); p = ease((t - a) / 0.15)
            paste(im, s, W / 2, SUB_Y + 10 * (1 - p), p)
    for a, b, txt, em, col, slot in LABELS:
        if a <= t < b:
            L = cached(('l', txt), lambda: label(txt, em, col)); p = (t - a) / 0.35
            sc = ease_back(p, 2.0); al = min(1, p * 3, (b - t) / 0.25)
            paste(im, L, W - 30 + (1 - min(1, sc)) * 0, 265 + slot * 150, al, sc, anchor='r')
    a, b = QUOTE
    if a <= t < b:
        Q = cached('quote', quote_img); p = ease_back((t - a) / 0.5, 1.4)
        paste(im, Q, W / 2, 330, min(1, (t - a) / 0.2), 0.7 + 0.3 * p)
    return im


# ------------------------------------------------------------------ 1) B-roll windows, soft crossfades
for k, win in enumerate(WINS):
    broll = os.path.join(B, f'broll{k}.mp4'); CUTS = win['cuts']
    if os.path.exists(broll) and '--rebroll' not in sys.argv:
        continue
    times = [c[2] for c in CUTS] + [win['end'] + FADE]
    ins, fc = [], []
    for i, (clip, inp, st) in enumerate(CUTS):
        L = times[i + 1] - st + (TD if i > 0 else 0)
        z = f"(1+0.035*t/{L:.3f})"
        ins += ['-ss', str(max(0, inp - (TD if i > 0 else 0))), '-t', f'{L + 0.1:.3f}', '-i', os.path.join(D, 'src', f'{clip}.mp4')]
        fc.append(f"[{i}:v]fps={FPS},setpts=PTS-STARTPTS,scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame,crop={W}:{H},setsar=1,format=yuv420p,trim=0:{L:.3f}[c{i}]")
    prev = 'c0'
    for i in range(1, len(CUTS)):
        off = times[i] - times[0] - TD
        fc.append(f'[{prev}][c{i}]xfade=transition=fade:duration={TD}:offset={off:.3f}[x{i}]'); prev = f'x{i}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', f'[{prev}]', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-r', str(FPS), broll], check=True)
    print('broll', k, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', broll]).decode().strip())


def broll_at(t):
    for k, win in enumerate(WINS):
        a = win['cuts'][0][2]
        if a <= t < win['end']:
            return os.path.join(B, f'broll{k}.mp4'), t - a
    return None, None


# ------------------------------------------------------------------ mock
if '--mock' in sys.argv:
    ts = [float(x) for x in sys.argv[sys.argv.index('--mock') + 1].split(',')]
    cells = []
    for t in ts:
        if t >= MDUR:
            f = outro(t - MDUR)
        else:
            bp, bt = broll_at(t); f = grab(bp, bt) if bp else grab(MAIN, t)
            f.alpha_composite(overlay(t))
        cells.append(f.convert('RGB').resize((432, 768), Image.LANCZOS))
    sh = Image.new('RGB', (len(cells) * 442, 768), 'white')
    for k, c in enumerate(cells):
        sh.paste(c, (k * 442, 0))
    sh.save(os.path.join(B, 'mock.jpg'), quality=88); print(os.path.join(B, 'mock.jpg')); sys.exit()

# ------------------------------------------------------------------ 2) overlay layer
ov = os.path.join(B, 'ov.mov')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', ov], stdin=subprocess.PIPE)
for i in range(int(TOT * FPS)):
    p.stdin.write(overlay(i / FPS).tobytes())
p.stdin.close(); p.wait()

# ------------------------------------------------------------------ 3) sounds
P = lambda *a: os.path.join(*a)
POP = P(ZS, 'Pops', '11-bubble-pop.wav'); SLIDE = P(ZS, 'Swishes', '21-soft-slide.wav')
SND = [(P(SFX, 'impact.wav'), 0.3, 0.0),
       (SLIDE, 0.25, HOOK_END - 0.15), (P(ZS, 'Accents', '41-soft-impact.wav'), 0.5, TAG[0]), (P(SFX, 'ding.wav'), 0.22, TAG[0] + 0.25),
       (P(ZS, 'Chimes', '31-gentle-success.wav'), 0.45, QUOTE[0]),
       (SLIDE, 0.3, MDUR - 0.15), (POP, 0.5, MDUR + 0.1), (POP, 0.4, MDUR + 0.62), (POP, 0.4, MDUR + 0.82), (POP, 0.45, MDUR + 1.12), (P(SFX, 'ding.wav'), 0.25, MDUR + 1.6), (POP, 0.25, MDUR + 2.5), (POP, 0.25, MDUR + 3.4)]
for win in WINS:
    SND.append((SLIDE, 0.2, win['cuts'][0][2] - 0.1))
MG0 = 19.65                                   # iceberg motion graphic: local 0 = video 19.65
SND += [(POP, 0.3, MG0 + 0.5), (P(ZS, 'Accents', '41-soft-impact.wav'), 0.3, MG0 + 0.55)] + [(POP, 0.22, MG0 + 0.65 + 0.12 * k) for k in range(3)]
SND += [(P(SFX, 'ding.wav'), 0.2, MG0 + 1.65), (POP, 0.3, MG0 + 1.75)] + [(POP, 0.28, MG0 + 2.05 + 0.15 * k) for k in range(3)]
for a, b, *_ in LABELS:
    SND.append((POP, 0.35, a))

ins = ['-i', MAIN, '-i', ov] + sum([['-i', os.path.join(B, f'broll{k}.mp4')] for k in range(len(WINS))], [])
zexpr = f"if(lt(t,{HOOK_END}),1+0.05*t/{HOOK_END},if(gte(t,{QUOTE[0]}),1+0.05*min(1,(t-{QUOTE[0]})/4),1))"
fc = [f"[0:v]fps={FPS},scale=w='trunc({W}*{zexpr}/2)*2':h='trunc({H}*{zexpr}/2)*2':eval=frame,crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration={OD + 0.5}[m]",
      *[f"[{2 + k}:v]format=yuva420p,fade=t=in:st=0:d={FADE}:alpha=1,fade=t=out:st={w['end'] - w['cuts'][0][2]:.3f}:d={FADE}:alpha=1,setpts=PTS+{w['cuts'][0][2]}/TB[br{k}]" for k, w in enumerate(WINS)],
      *[f"[{'m' if k == 0 else f'mb{k - 1}'}][br{k}]overlay=0:0:eof_action=pass[mb{k}]" for k in range(len(WINS))],
      f"[mb{len(WINS) - 1}][1:v]overlay=0:0:eof_action=pass,format=yuv420p,trim=0:{TOT}[v]",
      "[0:a]aresample=48000,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,apad[voice]"]
mix = ['[voice]']; n = 2 + len(WINS)
for path, vol, at in SND:
    ins += ['-i', path]; ms = max(0, int(at * 1000))
    fc.append(f'[{n}:a]aresample=48000,adelay={ms}|{ms},volume={vol}[s{n}]'); mix.append(f'[s{n}]'); n += 1
ins += ['-i', P(SFX, 'music.wav')]
fc.append(f"[{n}:a]aresample=48000,atrim=0:{TOT},volume='if(lt(t,{MDUR - 0.3}),0.11,0.11+0.2*min(1,(t-{MDUR - 0.3})/0.6))':eval=frame,afade=t=in:d=0.8,afade=t=out:st={TOT - 1.2}:d=1.2[mus]"); mix.append('[mus]'); n += 1
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0,atrim=0:{TOT}[a]')
OUT = os.path.join(D, 'Vi_sao_toi_chon_hoc_Tam_ly_hoc_v10.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                '-r', str(FPS), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
print('done', OUT)
