"""OUTTRO CHUNG kênh C Phượng (EDIT PAGE SẾP) — bản chốt theo mẫu đã duyệt.

Bố cục (từ trên xuống, nền xanh lá đậm #064B3D):
  avatar tròn viền champagne → CÔ PHƯỢNG → Thạc sỹ Tâm lý → Nhà sáng lập Hệ thống Trường Mầm Non / Candles Kids
  → đường kẻ champagne → THEO DÕI CÔ PHƯỢNG → Học hỏi mỗi ngày – / Lan tỏa giá trị tốt đẹp → trái tim champagne.
Hiệu ứng chữ kiểu "Doanh nghiệp" (Business) của Canva: từng từ trượt lên từ sau một mặt nạ đường chân chữ,
so le theo từ, ease-out mượt, không nảy.

Usage: python3 outro.py OUT.mp4 [--dur 5] [--photo assets/avatar_phuong_outro.jpg] [--preview PNG] [--silent]
"""
import os, sys, math, argparse, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', 'assets')
W, H, FPS, SR = 1080, 1920, 30, 48000
GREEN, CHAMP, CREAM, CHAR = (6, 75, 61), (198, 164, 91), (244, 240, 230), (38, 49, 45)
TXT = (240, 228, 200)                                   # kem ấm (như mẫu)
FT = lambda n, s: ImageFont.truetype(os.path.join(A, 'fonts', n), s)
BX, BB, BS = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-Bold.ttf', 'BeVietnamPro-SemiBold.ttf'

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--dur', type=float, default=5.0)
ap.add_argument('--photo', default=os.path.join(A, 'avatar_phuong_outro.jpg'))
ap.add_argument('--face', default='657,860,520', help='cx,cy,r của vùng cắt chân dung trên ảnh gốc')
ap.add_argument('--preview'); ap.add_argument('--silent', action='store_true')
ap.add_argument('--square', action='store_true', help='xuất 1080x1080 cho video vuông 1:1 (thu nhỏ bố cục dọc, đặt giữa)')
a = ap.parse_args()


def ease(p):
    p = min(1, max(0, p)); return 1 - (1 - p) ** 4


# ---------------------------------------------------------------- nền
y, x = np.mgrid[0:H, 0:W]
r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.40) / H) ** 2)
k = np.clip(1 - r * 1.5, 0, 1)[..., None]
BG = Image.fromarray(np.clip(np.array(GREEN) * (0.78 + 0.38 * k), 0, 255).astype(np.uint8)).convert('RGBA')


# ---------------------------------------------------------------- avatar
def avatar(R=470):
    cx, cy, rr = [int(v) for v in a.face.split(',')]
    P = Image.open(a.photo).convert('RGB').crop((cx - rr, cy - rr, cx + rr, cy + rr)).resize((R, R), Image.LANCZOS)
    m = Image.new('L', (R * 3, R * 3)); ImageDraw.Draw(m).ellipse((0, 0, R * 3 - 1, R * 3 - 1), fill=255); m = m.resize((R, R), Image.LANCZOS)
    o = Image.new('RGBA', (R, R)); o.paste(P, (0, 0), m); return o


AV = avatar(); AVR = AV.width


def logo_pill(w=300):
    lg = Image.open(os.path.join(A, 'logo_candleskids.png')).convert('RGBA'); lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    pw, ph = w + 56, lg.height + 30; o = Image.new('RGBA', (pw, ph)); d = ImageDraw.Draw(o)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=CREAM + (255,), outline=CHAMP + (255,), width=3)
    o.alpha_composite(lg, (28, 15)); return o


LOGO = logo_pill()


# ---------------------------------------------------------------- chữ: kiểu "Doanh nghiệp"
class Line:
    """Một dòng chữ; mỗi từ trượt lên từ sau mặt nạ chân chữ, so le theo từ."""
    def __init__(self, txt, font, col, cy, t0, step=0.07, dur=0.55, track=0):
        self.cy, self.t0, self.step, self.dur = cy, t0, step, dur
        d0 = ImageDraw.Draw(Image.new('L', (8, 8))); sp = d0.textlength(' ', font=font)
        asc, desc = font.getmetrics(); self.h = asc + desc + 10
        self.words = []
        for w in txt.split(' '):
            ww = int(sum(d0.textlength(c, font=font) for c in w) + track * (len(w) - 1)) + 6
            im = Image.new('RGBA', (ww, self.h)); d = ImageDraw.Draw(im); xx = 3
            for c in w:
                d.text((xx, 6), c, font=font, fill=col); xx += d0.textlength(c, font=font) + track
            self.words.append(im)
        self.total = sum(w.width for w in self.words) + sp * (len(self.words) - 1); self.sp = sp

    def draw(self, im, t):
        x = W / 2 - self.total / 2; top = int(self.cy - self.h / 2)
        for i, w in enumerate(self.words):
            p = ease((t - self.t0 - i * self.step) / self.dur)
            if p > 0:
                off = int(self.h * 0.9 * (1 - p))                  # trượt lên từ dưới mặt nạ
                vis = self.h - off
                if vis > 0:
                    piece = w.crop((0, 0, w.width, vis))
                    if p < 1:
                        piece = piece.copy(); piece.putalpha(piece.getchannel('A').point(lambda v: int(v * min(1, p * 1.6))))
                    im.alpha_composite(piece, (int(x), top + off))
            x += w.width + self.sp


T0 = 0.55                                              # chữ bắt đầu sau khi avatar hiện
LINES = [
    Line('NGUYỄN KIM PHƯỢNG', FT(BX, 80), TXT, 1000, T0, step=0.1, dur=0.6, track=1),
    Line('Thạc sỹ Tâm lý', FT(BB, 60), TXT, 1118, T0 + 0.35),
    Line('Nhà sáng lập Hệ thống Trường Mầm Non', FT(BS, 40), TXT + (225,), 1200, T0 + 0.55, step=0.04),
    Line('Candles Kids', FT(BS, 40), TXT + (225,), 1256, T0 + 0.7, step=0.06),
    Line('THEO DÕI CÔ PHƯỢNG', FT(BX, 70), TXT, 1440, T0 + 1.25, step=0.08),
    Line('Học hỏi mỗi ngày –', FT(BB, 62), TXT, 1560, T0 + 1.6, step=0.06),
    Line('Lan tỏa giá trị tốt đẹp', FT(BB, 62), TXT, 1640, T0 + 1.85, step=0.06),
]
RULE_T = T0 + 1.0; HEART_T = T0 + 2.3


def heart(im, cx, cy, s, alpha):
    big = 4; S2 = int(s * 2 * big); hi = Image.new('L', (S2, S2)); d = ImageDraw.Draw(hi)
    t = np.linspace(0, 2 * math.pi, 200)
    xs = 16 * np.sin(t) ** 3; ys = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    pts = [(S2 / 2 + X * S2 / 36, S2 / 2 + Y * S2 / 36) for X, Y in zip(xs, ys)]
    d.polygon(pts, fill=int(255 * alpha)); m = hi.resize((S2 // big, S2 // big), Image.LANCZOS)
    col = Image.new('RGBA', m.size, CHAMP + (255,)); col.putalpha(m)
    im.alpha_composite(col, (int(cx - m.width / 2), int(cy - m.height / 2)))


def zoom_bg(bg, t):
    w0, h0 = bg.size; z = 1 + 0.025 * t / a.dur; bw, bh = int(w0 * z), int(h0 * z)
    return bg.resize((bw, bh), Image.BILINEAR).crop(((bw - w0) // 2, (bh - h0) // 2, (bw - w0) // 2 + w0, (bh - h0) // 2 + h0))


OW, OH = (1080, 1080) if a.square else (W, H)
if a.square:
    yy, xx = np.mgrid[0:OH, 0:OW]; rq = np.sqrt(((xx - OW / 2) / OW) ** 2 + ((yy - OH * 0.45) / OH) ** 2)
    kq = np.clip(1 - rq * 1.5, 0, 1)[..., None]
    BGQ = Image.fromarray(np.clip(np.array(GREEN) * (0.78 + 0.38 * kq), 0, 255).astype(np.uint8)).convert('RGBA')
    QS = 0.58; QY = int(OH / 2 - 967 * QS)               # nội dung dọc (y 160..1775) thu nhỏ, đặt giữa khung vuông


def frame(t):
    if not a.square:
        return frame_tall(t, zoom_bg(BG, t))
    fg = frame_tall(t, Image.new('RGBA', (W, H))).resize((int(W * QS), int(H * QS)), Image.LANCZOS)
    im = zoom_bg(BGQ, t); im.alpha_composite(fg, (int(OW / 2 - fg.width / 2), QY)); return im


def frame_tall(t, im):
    d = ImageDraw.Draw(im)
    # logo trường phía trên avatar: hiện dần + trượt xuống nhẹ
    pg = ease(t / 0.55)
    if pg > 0:
        lg = LOGO.copy(); lg.putalpha(lg.getchannel('A').point(lambda v: int(v * pg)))
        im.alpha_composite(lg, (int(W / 2 - LOGO.width / 2), int(215 - LOGO.height / 2 - 18 * (1 - pg))))
    # avatar: phóng nhẹ + hiện dần, viền champagne vẽ vòng
    pa = ease(t / 0.6)
    if pa > 0:
        sc = 0.9 + 0.1 * pa; R = int(AVR * sc); av = AV.resize((R, R), Image.LANCZOS)
        av.putalpha(av.getchannel('A').point(lambda v: int(v * pa)))
        cx, cy = W / 2, 560; im.alpha_composite(av, (int(cx - R / 2), int(cy - R / 2)))
        pr = ease((t - 0.15) / 0.7); rr = AVR / 2 + 14
        if pr > 0:
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -90, -90 + 360 * pr, fill=CHAMP + (255,), width=5)
    for L in LINES:
        L.draw(im, t)
    pl = ease((t - RULE_T) / 0.6)                       # đường kẻ champagne mở từ giữa
    if pl > 0:
        hw = 360 * pl; d.line((W / 2 - hw, 1340, W / 2 + hw, 1340), fill=CHAMP + (255,), width=3)
    ph = ease((t - HEART_T) / 0.45)
    if ph > 0:
        beat = 1 + 0.08 * max(0, math.sin((t - HEART_T - 0.45) * 2 * math.pi / 1.1)) if t > HEART_T + 0.45 else 1
        heart(im, W / 2, 1745, 30 * (0.6 + 0.4 * ph) * beat, ph)
    return im


# ---------------------------------------------------------------- âm thanh tự tạo (nhẹ, không dùng thư viện ngoài)
def sfx():
    """Nhạc nền piano + pad ấm (Đô trưởng, tự tổng hợp — không bản quyền) khớp nhịp chữ, kèm tiếng lướt/chuông rất nhẹ."""
    n = int(a.dur * SR); L = np.zeros(n); R = np.zeros(n)
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)            # MIDI -> Hz
    def add(sig, at, g, pan=0.0):
        i = int(at * SR); j = min(n, i + len(sig))
        if j > i:
            L[i:j] += g * (1 - pan) * sig[:j - i]; R[i:j] += g * (1 + pan) * sig[:j - i]
    def piano(m, d=3.0):
        tt = np.arange(int(d * SR)) / SR; f = hz(m)
        sig = sum(amp * np.sin(2 * math.pi * f * h * tt) * np.exp(-tt * (2.2 + 1.3 * h)) for h, amp in ((1, 1), (2, .45), (3, .2), (4, .1)))
        return sig * np.minimum(1, tt / 0.006)
    def pad(ms, d):
        tt = np.arange(int(d * SR)) / SR; sig = np.zeros_like(tt)
        for m in ms:
            for det in (-0.12, 0.12):
                sig += np.sin(2 * math.pi * hz(m + det) * tt) + 0.25 * np.sin(2 * math.pi * 2 * hz(m + det) * tt)
        env = np.minimum(1, tt / 0.9) * np.minimum(1, (d - tt) / 0.9)
        return sig / (2 * len(ms)) * env
    def swish(d=0.5):
        m = int(d * SR); nz = np.random.default_rng(1).standard_normal(m)
        return np.convolve(nz, np.ones(60) / 60, 'same') * np.sin(np.linspace(0, math.pi, m)) ** 2
    # pad: Cmaj9 -> Fmaj7(9) -> Cmaj9
    add(pad([48, 55, 64, 71, 74], 2.6), 0.0, 0.55, -0.15); add(pad([41, 53, 57, 64, 67], 1.6), 2.2, 0.5, 0.15)
    add(pad([48, 55, 64, 67, 72], 1.7), 3.3, 0.5, -0.1)
    add(piano(36, 4.5), 0.0, 0.35); add(piano(29, 2.5), 2.25, 0.3); add(piano(36, 2.0), 3.3, 0.3)
    # giai điệu piano khớp nhịp chữ xuất hiện
    for at, m, g, pn in [(T0, 76, .5, -.3), (T0 + .14, 79, .42, -.1), (T0 + .3, 83, .38, .1), (T0 + .48, 84, .4, .3),
                         (T0 + 1.25, 81, .42, .2), (T0 + 1.45, 79, .38, -.1), (T0 + 1.7, 77, .36, -.3), (T0 + 1.95, 76, .38, 0),
                         (HEART_T, 79, .42, -.2), (HEART_T + .12, 84, .45, .2), (HEART_T + .3, 88, .32, 0)]:
        add(piano(m), at, g, pn)
    add(swish(0.7), 0.0, 0.10); add(swish(0.45), T0 + 1.2, 0.07)
    # reverb nhẹ (IR nhiễu tắt dần, chập bằng FFT)
    rng = np.random.default_rng(7); ir_n = int(1.6 * SR); tt = np.arange(ir_n) / SR
    for ch in (L, R):
        ir = rng.standard_normal(ir_n) * np.exp(-tt * 3.0); ir[0] = 0
        m = 1 << int(np.ceil(np.log2(n + ir_n)))
        wet = np.fft.irfft(np.fft.rfft(ch, m) * np.fft.rfft(ir, m), m)[:n]
        ch += wet / np.abs(ir).sum() * 6
    fade = np.minimum(1, (a.dur - np.arange(n) / SR) / 0.9)
    L *= fade; R *= fade
    pk = max(1e-6, np.abs(L).max(), np.abs(R).max()); L /= pk / 0.6; R /= pk / 0.6
    fn = a.out + '.sfx.wav'
    with wave.open(fn, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.stack([(L * 32767).astype(np.int16), (R * 32767).astype(np.int16)], 1).tobytes())
    return fn


aud = ['-f', 'lavfi', '-i', f'anullsrc=r={SR}:cl=stereo'] if a.silent else ['-i', sfx()]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-', *aud,
                      '-t', str(a.dur), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', a.out],
                     stdin=subprocess.PIPE)
for i in range(int(a.dur * FPS)):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait()
if not a.silent:
    os.remove(a.out + '.sfx.wav')
if a.preview:
    frame(a.dur - 0.01).convert('RGB').save(a.preview)
print('outro ->', a.out)
