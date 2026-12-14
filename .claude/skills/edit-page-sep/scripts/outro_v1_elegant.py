"""Outtro chung kênh C Phượng (EDIT PAGE SẾP) — một mẫu dùng cho cả 3 trụ cột.

Usage:
  python3 outro.py OUT.mp4 [--bg VIDEO_OR_IMAGE] [--t SECONDS] [--dur 4] [--logo] [--preview PNG]

  --bg       video (lấy khung hình tại --t, mặc định khung cuối) hoặc ảnh làm nền mờ; bỏ trống = nền xanh lá đậm.
  --logo     thêm logo Candles Kids nhỏ (chỉ khi video nói trực tiếp về hệ thống trường).
  --preview  lưu thêm 1 ảnh PNG ở trạng thái hoàn chỉnh.
Xuất 1080x1920, 30fps, H.264, có track âm thanh câm (để ghép concat an toàn).
"""
import os, sys, math, argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', 'assets')
W, H, FPS = 1080, 1920, 30
GREEN, CHAMP, CREAM, CHAR = (6, 75, 61), (198, 164, 91), (244, 240, 230), (38, 49, 45)
FT = lambda n, s: ImageFont.truetype(os.path.join(A, 'fonts', n), s)
NAME, DEG, ROLE = 'Nguyễn Kim Phượng', 'Thạc sỹ Tâm lý', 'Nhà sáng lập Hệ thống Trường Mầm Non Candles Kids'

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--bg'); ap.add_argument('--t', type=float)
ap.add_argument('--dur', type=float, default=4.0); ap.add_argument('--logo', action='store_true'); ap.add_argument('--preview')
a = ap.parse_args()


def ease(p):
    p = min(1, max(0, p)); return 1 - (1 - p) ** 3


def background():
    if a.bg:
        if a.bg.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            im = Image.open(a.bg).convert('RGB')
        else:
            t = a.t
            if t is None:
                d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.bg]))
                t = max(0, d - 0.1)
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', a.bg, '-frames:v', '1', '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3))
        im = im.resize((W, H)).filter(ImageFilter.GaussianBlur(26))
        return Image.blend(im, Image.new('RGB', (W, H), GREEN), 0.78).convert('RGBA')
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.42) / H) ** 2)
    k = np.clip(1 - r * 1.6, 0, 1)[..., None]
    arr = np.array(GREEN) * (0.82 + 0.3 * k); return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')


def avatar(R=420):
    P = Image.open(os.path.join(A, 'avatar_phuong.jpg')).convert('RGB')
    cx, cy, r = 664, 480, 268                    # khung mặt trong ảnh gốc 1250x1250 (tránh viền khung kỷ niệm)
    P = P.crop((cx - r, cy - r, cx + r, cy + r)).resize((R, R), Image.LANCZOS)
    m = Image.new('L', (R * 2, R * 2)); ImageDraw.Draw(m).ellipse((0, 0, R * 2 - 1, R * 2 - 1), fill=255); m = m.resize((R, R), Image.LANCZOS)
    o = Image.new('RGBA', (R + 60, R + 60)); d = ImageDraw.Draw(o)
    d.ellipse((0, 0, R + 59, R + 59), outline=CHAMP + (150,), width=2)
    d.ellipse((14, 14, R + 45, R + 45), fill=CHAMP + (255,))
    o.paste(P, (30, 30), m); return o


def tline(txt, f, fill, track=0):
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    w = int(sum(d0.textlength(c, font=f) for c in txt) + track * (len(txt) - 1)) + 8
    asc, desc = f.getmetrics(); im = Image.new('RGBA', (w, asc + desc + 8)); d = ImageDraw.Draw(im); x = 4
    for c in txt:
        d.text((x, 4), c, font=f, fill=fill); x += d0.textlength(c, font=f) + track
    return im


def build():
    L = {}
    L['kick'] = tline('CẢM ƠN BẠN ĐÃ XEM', FT('BeVietnamPro-SemiBold.ttf', 30), CHAMP, track=6)
    L['av'] = avatar()
    L['name'] = tline(NAME, FT('PlayfairVN-800.ttf', 86), CREAM)
    L['deg'] = tline(DEG, FT('PlayfairVN-600i.ttf', 48), CHAMP)
    L['role'] = tline(ROLE, FT('BeVietnamPro-SemiBold.ttf', 30), CREAM + (220,))
    f = FT('BeVietnamPro-Bold.ttf', 40); d0 = ImageDraw.Draw(Image.new('L', (8, 8))); txt = 'THEO DÕI CÔ PHƯỢNG'
    bw = int(d0.textlength(txt, font=f) + 120); b = Image.new('RGBA', (bw, 104)); d = ImageDraw.Draw(b)
    d.rounded_rectangle((0, 0, bw - 1, 103), 52, fill=CHAMP + (255,)); d.text((bw / 2, 52), txt, font=f, fill=CHAR, anchor='mm'); L['btn'] = b
    L['bye'] = tline('Hẹn gặp lại ở video sau', FT('PlayfairVN-600i.ttf', 44), CREAM)
    if a.logo:
        lg = Image.open(os.path.join(A, 'logo_candleskids.png')).convert('RGBA'); lg = lg.resize((230, int(lg.height * 230 / lg.width)), Image.LANCZOS)
        p = Image.new('RGBA', (lg.width + 40, lg.height + 24)); ImageDraw.Draw(p).rounded_rectangle((0, 0, p.width - 1, p.height - 1), 16, fill=CREAM + (255,))
        p.alpha_composite(lg, (20, 12)); L['logo'] = p
    return L


def put(im, g, cy, p, rise=24):
    if p <= 0:
        return
    e = ease(p); g2 = g.copy(); g2.putalpha(g2.getchannel('A').point(lambda v: int(v * e)))
    im.alpha_composite(g2, (int(W / 2 - g.width / 2), int(cy - g.height / 2 + rise * (1 - e))))


BG = background(); L = build()


def frame(u):
    z = 1 + 0.03 * u / a.dur; bw, bh = int(W * z), int(H * z)
    im = BG.resize((bw, bh), Image.BILINEAR).crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
    d = ImageDraw.Draw(im); m = 46; pf = ease(u / 0.8)
    if pf > 0:                                   # khung chỉ champagne mảnh
        d.rounded_rectangle((m, m, W - m, H - m), 28, outline=CHAMP + (int(170 * pf),), width=2)
    put(im, L['kick'], 390, (u - 0.05) / 0.5)
    put(im, L['av'], 690, (u - 0.1) / 0.6, rise=0)
    put(im, L['name'], 995, (u - 0.35) / 0.55)
    lw = int(220 * ease((u - 0.55) / 0.5))       # đường kẻ mảnh vàng champagne
    if lw > 0:
        d.line((W / 2 - lw, 1065, W / 2 + lw, 1065), fill=CHAMP + (230,), width=3)
    put(im, L['deg'], 1120, (u - 0.6) / 0.5)
    put(im, L['role'], 1185, (u - 0.7) / 0.5)
    put(im, L['btn'], 1340, (u - 0.95) / 0.5)
    put(im, L['bye'], 1460, (u - 1.15) / 0.5)
    if 'logo' in L:
        put(im, L['logo'], 1590, (u - 1.3) / 0.5)
    fi = max(0, 1 - u / 0.35)                    # vào bằng fade từ nền
    if fi > 0:
        im = Image.blend(im, BG, fi)
    return im


p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', str(a.dur), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-shortest', a.out], stdin=subprocess.PIPE)
for i in range(int(a.dur * FPS)):
    p.stdin.write(frame(i / FPS).convert('RGBA').tobytes())
p.stdin.close(); p.wait()
if a.preview:
    frame(a.dur - 0.01).convert('RGB').save(a.preview)
print('outro ->', a.out)
