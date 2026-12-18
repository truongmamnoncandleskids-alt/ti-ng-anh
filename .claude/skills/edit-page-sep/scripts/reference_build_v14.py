# MẪU THAM KHẢO v14 (Got Talent đổi mới): hook A Trước/Sau, motion graphic 6 ý + motion ghép 2x2 tiết mục (không sub), từ khóa = thông điệp riêng, sub cố định mép dưới y=1580, soát khung an toàn bằng số đo.
"""Dựng v14 'Got Talent thành công là để tiếp tục đổi mới' — EDIT PAGE SẾP.
Hook A (Trước/Sau: nửa trên video mùa trước, nửa dưới xanh chữ vàng) → cô Phượng + tag tên → cảnh 2 B-roll (folder cảnh 2&3) →
cảnh 3 MOTION GRAPHIC 6 thay đổi (không sub) → cảnh 4 profile bé (cắt vùng trên, né sub cháy) → cảnh 5 (folder cảnh 5) → cô kết → outro.
Sub vàng ánh kim viền xanh + từ khóa khung đỏ phía trên (biến thể v13). Chỉ TĂNG SÁNG (eq gamma), không bộ lọc màu.
"""
import os, re, sys, json, math, wave, subprocess, argparse, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.argv, _argv = ['x', '/dev/null'], sys.argv
spec = importlib.util.spec_from_file_location('m', '/tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/tools/v13build.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
sys.argv = _argv
b = m.b

S = '/tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/v14'
W, H, FPS, SR = 1080, 1920, 30, 48000
GREEN, CHAMP, CREAM, CHAR, RED = m.GREEN, m.CHAMP, m.CREAM, m.CHAR, m.RED
FT, BX, BB, PF, PI = m.FT, m.BX, m.BB, m.PF, m.PI
ease, ease_io, back = b.ease, b.ease_io, b.back
SRC = lambda n: f'{S}/dl/src/{n}.mp4'
GAM = {'c4_khoi': 1.25}
def gam(n): return GAM.get(n, 1.18)
THOAI_GAM = 1.08

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--mock', nargs='*', type=float)
A = ap.parse_args() if __name__ == '__main__' else None

DUR = 131.3
HOOK_END = 3.0
TAG = (3.05, 8.05)
GAP = (15.25, 117.267)

# ------------------------------------------------------------ phụ đề (không có sub trong đoạn motion graphic cảnh 3)
words = [x for s in json.load(open(S + '/words.json')) for x in s['words']]
I0 = 22
CH = [
    ('Cô Phượng tin rằng',), ('{thành công} của',), ('Candles Kids / {Got Talent 2025}', 4), ('là {động lực}',), ('để chúng tôi',), ('làm {tốt hơn nữa}.',),
    ('Với mỗi mùa',), ('Candles Kids {Got Talent},', 3), ('sau chương trình / {kết thúc},',), ('chúng tôi luôn',), ('{nhìn lại}, {đánh giá}',),
    ('điều {đã làm được}',), ('và cả những điều',), ('cần {cải thiện}.',), ('Bởi tôi tin rằng',), ('một {hoạt động giáo dục}',),
    ('muốn có / {giá trị lâu dài}',), ('thì bản thân nó / cũng cần',), ('{không ngừng phát triển}.',),
    ('SKIP', 163),                                   # cảnh 3: motion graphic, bỏ sub
    ('Nhưng điều chúng tôi / muốn {thay đổi}',), ('không chỉ nằm ở',), ('{quy mô} hay / {hình thức tổ chức}.',),
    ('Chúng tôi mong muốn',), ('ngày càng có / {nhiều trẻ}',), ('được {tham gia} hơn,',), ('nhiều khả năng / được {khám phá} hơn',),
    ('và nhiều em bé / có {cơ hội}',), ('được {tự tin} / thể hiện bản thân hơn.',),
    ('Với chúng tôi,',), ('{giá trị} của một cuộc thi',), ('không chỉ nằm ở việc',), ('tìm ra / {người chiến thắng},',),
    ('mà còn ở {số lượng}',), ('những đứa trẻ',), ('được trao {cơ hội}',), ('{trưởng thành} / từ trải nghiệm ấy.',),
    ('Cô Phượng nghĩ rằng,', 4), ('mỗi mùa / {Candles Kids Got Talent}', 6), ('không chỉ là / một {sự kiện}',), ('được tổ chức / {hàng năm},',),
    ('đó còn là / {hành trình}',), ('Candles Kids liên tục / {hoàn thiện}', 6), ('{môi trường giáo dục},',),
    ('để mỗi đứa trẻ',), ('đều được {nhìn thấy},',), ('được {khích lệ}',), ('và có cơ hội',), ('{phát huy tiềm năng} / của mình.',),
    ('Chúng tôi không chỉ muốn',), ('tạo ra một cuộc thi',), ('ngày càng / {chuyên nghiệp} hơn,',), ('mà chúng tôi / còn mong muốn',),
    ('tạo ra một {sân chơi}',), ('mang thật nhiều / {giá trị} hơn cho trẻ.',),
    ('Hẹn gặp cả nhà',), ('vào mùa / {Got Talent 2026}', 4), ('sắp tới nhé!',),
]
CH = [(re.sub(r'\}([.,?!:]+)', r'\1}', c[0]),) + tuple(c[1:]) for c in CH]
plain = m.plain
SUBS = []; i = I0
for c in CH:
    if c[0] == 'SKIP': i += c[1]; continue
    txt = c[0]; n = c[1] if len(c) > 1 else len(plain(txt).split())
    ws = words[i:i + n]; i += n
    if os.environ.get('CHK'):
        nz = lambda z: re.sub(r'[^\w ]', '', z.lower())
        a1 = nz(plain(txt)).split(); b1 = nz(' '.join(x['w'] for x in ws)).split()
        if a1 != b1: print('MISMATCH', a1, b1)
    SUBS.append([ws[0]['s'] - 0.05, ws[-1]['e'], txt])
assert i == len(words), (i, len(words))
for k in range(len(SUBS) - 1):
    if SUBS[k + 1][0] - SUBS[k][1] < 0.7: SUBS[k][1] = SUBS[k + 1][0]
    else: SUBS[k][1] += 0.25
SUBS[-1][1] = DUR - 0.05
assert SUBS[0][0] > TAG[1] - 0.05
SAFE = (90, 220, 990, 1600)                   # khung an toàn: mọi chữ nằm trong x 90–990, y 220–1600
def _bb(im):
    a = np.array(im.getchannel('A')) > 40; ys, xs = np.where(a); return xs.min(), ys.min(), xs.max(), ys.max()
def fit_w(im, maxw=860):
    x0, y0, x1, y1 = _bb(im)
    if x1 - x0 <= maxw: return im
    r = maxw / (x1 - x0); return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
def center_w(im):                              # đặt lại vào canvas rộng W để căn giữa
    if im.width == W: return im
    c = Image.new('RGBA', (W, im.height)); c.alpha_composite(im, ((W - im.width) // 2, 0)); return c
SUBIMG = [center_w(fit_w(m.sub_gold(t))) for _, _, t in SUBS]
SUBBB = [_bb(si) for si in SUBIMG]
SUB_BOTTOM = 1580

# Từ khóa = THÔNG ĐIỆP giáo dục / khích lệ riêng (không chép chữ từ sub → không trùng)
KWMAN = [
    (8.10, 14.60, 'MỖI MÙA - MỘT BƯỚC TIẾN'),
    (15.30, 23.80, 'HỌC TỪ MỖI TRẢI NGHIỆM'),
    (23.80, 31.50, 'ĐỔI MỚI VÌ TRẺ'),
    (81.60, 88.90, 'CON ĐƯỢC LÀ CHÍNH MÌNH'),
    (88.90, 94.60, 'MỖI CON MỘT NĂNG KHIẾU'),
    (94.60, 101.10, 'VƯỢT QUA CHÍNH MÌNH'),
    (101.20, 104.30, 'NUÔI DƯỠNG ƯỚC MƠ'),
    (108.60, 117.20, 'MỖI CON LÀ MỘT NGÔI SAO'),
    (117.40, 125.20, 'LỚN LÊN CÙNG YÊU THƯƠNG'),
    (125.20, DUR - 0.05, 'CÙNG CON TỎA SÁNG'),
]
KW = [[a0, a1, k, None] for a0, a1, k in KWMAN]
_STOP = {'của', 'là', 'một', 'mỗi', 'được', 'con', 'vì', 'và'}
for a0, a1, k in KWMAN:                      # soát trùng chữ với sub chạy cùng lúc
    kw_w = set(re.sub(r'[^\w ]', '', k.lower()).split()) - _STOP
    for s0, s1, txt in SUBS:
        if s0 < a1 and s1 > a0:
            ov = kw_w & set(re.sub(r'[^\w ]', '', plain(txt).lower()).split())
            if ov: print('KW~SUB', k, '|', plain(txt), ov)
b.KW = KW; b.KWIMG = [fit_w(m.kw_red(k), 840) for _, _, k, _ in KW]; b.KW_Y = 236

# ------------------------------------------------------------ nguồn video
def fdur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
class Clip:
    def __init__(self, n, tin, dur, vf, size, zoom=(1.0, 1.06), hold=False):
        self.n, self.tin, self.dur, self.vf, self.size, self.zoom = n, tin, dur, vf, size, zoom
        avail = fdur(SRC(n)) - tin - 0.05 if n != 'c4_khoi' else 60
        self.k = max(1.0, dur / avail)
        if hold: self.k = min(self.k, 2.5)
        assert self.k <= 2.6, (n, self.k)
        self.p = None; self.last = None; self.fi = 0
    def open(self):
        vf = [f'eq=gamma={gam(self.n)}', f'setpts={self.k}*PTS', f'fps={FPS}'] + self.vf + [f'scale={self.size[0]}:{self.size[1]}:flags=bicubic']
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.tin), '-i', SRC(self.n), '-an', '-vf', ','.join(vf),
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    def get(self, lt):
        if self.p is None: self.open()
        want = int(lt * FPS); nb = self.size[0] * self.size[1] * 3
        while self.fi <= want:
            bb = self.p.stdout.read(nb)
            if len(bb) < nb: break
            self.last = np.frombuffer(bb, np.uint8).reshape(self.size[1], self.size[0], 3); self.fi += 1
        fr = self.last
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * min(1, max(0, lt) / max(self.dur, 0.1))
        if abs(z - 1) > 1e-3:
            h, w = fr.shape[:2]; M = np.float32([[z, 0, -(w * z - w) / 2], [0, z, -(h * z - h) / 2]])
            fr = cv2.warpAffine(fr, M, (w, h), flags=cv2.INTER_LINEAR)
        return fr
    def close(self):
        if self.p: self.p.stdout.close(); self.p.kill(); self.p = None

def full_clip(n, tin, dur, cx):
    if n == 'c4_khoi':                         # video profile có sub cháy ở đáy → chỉ lấy vùng trên 540x960
        x0 = int(min(max(0, 1920 * cx - 270), 1380)); return Clip(n, tin, dur, [f'crop=540:960:{x0}:0'], (W, H))
    x0 = int(min(max(0, 1920 * cx - 304), 1312)); return Clip(n, tin, dur, [f'crop=608:1080:{x0}:0'], (W, H))

class Trip:
    PH, PY = 330, (400, 745, 1090)
    def __init__(self, items, title, dur):
        self.dur = dur; self.cy = [c for _, _, c in items]
        self.cl = [Clip(n, tin, dur, [], (W, 608), zoom=(1.0, 1.05), hold=True) for n, tin, _ in items]
        im = Image.fromarray(m.TBG).convert('RGBA'); d = ImageDraw.Draw(im); fs = 72; f = FT(PF, fs)
        while d.textlength(title, font=f) > 900: fs -= 2; f = FT(PF, fs)
        o = b.gold_text(title, f); im.alpha_composite(o, (int((W - o.width) / 2), 224 + (72 - fs) // 2))
        d.line((W / 2 - 110, 382, W / 2 + 110, 382), fill=CHAMP + (255,), width=3); b.diamond(d, W / 2, 382, 6, CHAMP + (255,))
        self.bg = np.array(im.convert('RGB'))
    def get(self, lt):
        fr = self.bg.copy()
        for j, (c, y0) in enumerate(zip(self.cl, self.PY)):
            a = c.get(lt); c0 = int(min(max(0, 608 * self.cy[j] - self.PH / 2), 608 - self.PH)); pan = a[c0:c0 + self.PH]
            p = ease((lt - 0.05 - j * 0.16) / 0.5)
            if p <= 0: continue
            dx = int((1 - p) * W * (1 if j % 2 else -1))
            if abs(dx) >= W: continue
            if dx >= 0: fr[y0:y0 + self.PH, dx:] = pan[:, :W - dx]
            else: fr[y0:y0 + self.PH, :W + dx] = pan[:, -dx:]
        for yb in (self.PY[0] + self.PH + 7, self.PY[1] + self.PH + 7): fr[yb - 1:yb + 2, W // 4:3 * W // 4] = CHAMP
        return fr
    def close(self):
        for c in self.cl: c.close()

# ------------------------------------------------------------ cảnh 3: motion graphic 6 thay đổi
ITEMS = [('TIẾT MỤC NGẮN HƠN', 'clock', None), ('CHƯƠNG TRÌNH PHONG PHÚ HƠN', 'star', None), ('NHIỀU TIẾT MỤC HƠN', 'heart', 'NHIỀU CƠ HỘI HƠN'),
         ('ĐA DẠNG TÀI NĂNG', 'book', None), ('CÙNG NHAU TỎA SÁNG', 'star', None), ('CÙNG ĐƯỢC GHI NHẬN', 'shield', None)]
MBG = m._rad(0.66, 0.46, 0.42)
X0, Y0, CWd, CHh = 90, 456, 900, 690
VW, VH = 860, 484
def place(im, o, y, cap=920):
    if o.width - 40 > cap: o = o.resize((int(o.width * cap / (o.width - 40)), int(o.height * cap / (o.width - 40))), Image.LANCZOS)
    im.alpha_composite(o, (int((W - o.width) / 2), y)); return o
def mg_static(k):
    im = Image.fromarray(MBG).convert('RGBA'); d = ImageDraw.Draw(im)
    place(im, b.gold_text('NHỮNG THAY ĐỔI', FT(PF, 84)), 214)
    place(im, b.gold_text('Ở MÙA GOT TALENT TIẾP THEO', FT(PF, 46), track=3), 324)
    d.line((W / 2 - 110, 428, W / 2 + 110, 428), fill=CHAMP + (255,), width=3); b.diamond(d, W / 2, 428, 6, CHAMP + (255,))
    for j, (txt, _, _) in enumerate(ITEMS):
        cx0 = 90 + (j % 2) * 460; cy0 = 1182 + (j // 2) * 84; w_ = 440; cur, done = j == k, j < k
        d.rounded_rectangle((cx0, cy0, cx0 + w_, cy0 + 68), 34, fill=(CHAMP + (255,)) if cur else (GREEN + (230,)), outline=CHAMP + (255,), width=2)
        ff = FT(BB, 26); tt = f'{j + 1}. ' + txt.capitalize()
        while d.textlength(tt, font=ff) > w_ - 70: ff = FT(BB, ff.size - 1)
        d.text((cx0 + 26, cy0 + 34 - ff.size * 0.62), tt, font=ff, fill=GREEN if cur else (CREAM if done else (170, 190, 180)))
        if done: d.line([(cx0 + w_ - 44, cy0 + 36), (cx0 + w_ - 34, cy0 + 46), (cx0 + w_ - 18, cy0 + 24)], fill=CHAMP, width=5)
    return im
def mg_card(k):
    cw, ch = CWd + 40, CHh + 60
    im = Image.new('RGBA', (cw, ch)); sh = Image.new('L', (cw, ch)); ImageDraw.Draw(sh).rounded_rectangle((20, 36, 20 + CWd, 36 + CHh), 28, fill=160)
    s2 = Image.new('RGBA', (cw, ch), (0, 15, 10, 255)); s2.putalpha(sh.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(s2)
    d = ImageDraw.Draw(im); d.rounded_rectangle((20, 20, 20 + CWd, 20 + CHh), 28, fill=CREAM + (255,))
    nf = FT(PF, 64); d.text((20 + CWd - 40 - d.textlength(f'0{k + 1}', font=nf), 20 + 520), f'0{k + 1}', font=nf, fill=CHAMP)
    t1, ic, t2 = ITEMS[k]; f = FT(PF, 60)
    while d.textlength(t1, font=f) > 780: f = FT(PF, f.size - 2)
    d.text((20 + 40, 20 + 568), t1, font=f, fill=GREEN)
    if t2: d.text((20 + 40, 20 + 568 + f.size + 6), '— ' + t2, font=FT(BB, 34), fill=(150, 112, 52))
    return im
VMASK = Image.new('L', (VW, VH)); ImageDraw.Draw(VMASK).rounded_rectangle((0, 0, VW - 1, VH - 1), 20, fill=255)
class MG:
    def __init__(self, k, n, tin, dur):
        self.k = k; self.bg = mg_static(k); self.card = mg_card(k); self.dur = dur
        self.c = Clip(n, tin, dur, [], (VW, VH), zoom=(1.0, 1.05), hold=True)
        D = 110; self.ic = b.icon(ITEMS[k][1], D, bg=GREEN, fg=CHAMP); self.D = D
    def get(self, lt):
        u = lt - XF; im = self.bg.copy()
        card = self.card.copy(); v = Image.fromarray(self.c.get(lt)).convert('RGBA'); v.putalpha(VMASK); card.alpha_composite(v, (40, 40))
        p = ease((u + 0.05) / 0.5); dy = int(60 * (1 - p))
        im.alpha_composite(card, (X0 - 20, Y0 - 20 + dy))
        q = back((u - 0.15) / 0.4)
        if q > 0:
            D = max(2, int(self.D * q)); ring = Image.new('RGBA', (D + 16, D + 16)); ImageDraw.Draw(ring).ellipse((0, 0, D + 15, D + 15), fill=CREAM + (255,))
            cx, cy = X0 + 40 + self.D // 2, Y0 + 20 + VH + dy
            im.alpha_composite(ring, (cx - D // 2 - 8, cy - D // 2 - 8)); im.alpha_composite(self.ic.resize((D, D), Image.LANCZOS), (cx - D // 2, cy - D // 2))
        return np.array(im.convert('RGB'))
    def close(self): self.c.close()


# ------------------------------------------------------------ motion ghép tiết mục (lưới 2x2 khung video bật lần lượt, không sub)
class Collage:
    TW, TH, FR = 390, 510, 12
    POS = [(305, 470, -2.0), (775, 470, 2.0), (305, 1030, 1.5), (775, 1030, -1.5)]
    def __init__(self, items, title, line, dur):
        self.dur = dur
        self.cl = []
        for n, tin, cx in items:
            cw = int(1080 * self.TW / self.TH); x0 = int(min(max(0, 1920 * cx - cw / 2), 1920 - cw))
            self.cl.append(Clip(n, tin, dur, [f'crop={cw}:1080:{x0}:0'], (self.TW, self.TH), zoom=(1.0, 1.05), hold=True))
        im = Image.fromarray(MBG).convert('RGBA'); d = ImageDraw.Draw(im)
        place(im, b.gold_text(title, FT(PF, 66)), 226)
        place(im, b.gold_text(line, FT(PI, 44)), 330)
        d.line((W / 2 - 110, 430, W / 2 + 110, 430), fill=CHAMP + (255,), width=3); b.diamond(d, W / 2, 430, 6, CHAMP + (255,))
        self.bg = im
        fw, fh = self.TW + 2 * self.FR, self.TH + 2 * self.FR
        self.frame = Image.new('RGBA', (fw + 40, fh + 40)); sh = Image.new('L', self.frame.size)
        ImageDraw.Draw(sh).rounded_rectangle((20, 30, 20 + fw, 30 + fh), 18, fill=150)
        s2 = Image.new('RGBA', self.frame.size, (0, 15, 10, 255)); s2.putalpha(sh.filter(ImageFilter.GaussianBlur(14))); self.frame.alpha_composite(s2)
        ImageDraw.Draw(self.frame).rounded_rectangle((20, 20, 20 + fw, 20 + fh), 18, fill=CREAM + (255,))
        self.mask = Image.new('L', (self.TW, self.TH)); ImageDraw.Draw(self.mask).rounded_rectangle((0, 0, self.TW - 1, self.TH - 1), 10, fill=255)
    def get(self, lt):
        u = lt - XF; im = self.bg.copy()
        for j, (c, (cx, y0, rot)) in enumerate(zip(self.cl, self.POS)):
            fr_ = c.get(lt); q = back((u + 0.1 - j * 0.22) / 0.45)
            if q <= 0: continue
            t_ = self.frame.copy(); v = Image.fromarray(fr_).convert('RGBA'); v.putalpha(self.mask); t_.alpha_composite(v, (20 + self.FR, 20 + self.FR))
            sc = 0.6 + 0.4 * q; t_ = t_.rotate(rot * (2 - q), resample=Image.BICUBIC, expand=True)
            t_ = t_.resize((max(1, int(t_.width * sc)), max(1, int(t_.height * sc))), Image.BILINEAR)
            if q < 1: t_.putalpha(t_.getchannel('A').point(lambda a: int(a * min(1, q * 1.5))))
            cy = y0 + (self.TH + 2 * self.FR) / 2
            im.alpha_composite(t_, (int(cx - t_.width / 2), int(cy - t_.height / 2)))
        return np.array(im.convert('RGB'))
    def close(self):
        for c in self.cl: c.close()

# ------------------------------------------------------------ kế hoạch cảnh
C4 = 'c4_khoi'
PLAN = [  # (bắt đầu, nguồn, in-point) — nguồn: tên clip | ('T', items, tiêu đề) | ('MG', k, clip)
    # cảnh 2 — nhìn lại mùa trước (folder cảnh 2&3)
    (15.10, 'c23_0331', 0.5), (19.64, 'c23_0300', 1.0), (22.40, 'c23_0265', 0.5), (24.72, 'c23_0290', 0.5), (28.04, 'c23_0200', 0.5), (30.00, 'c23_0225', 2.0),
    # cảnh 3 — motion graphic (folder cảnh 2&3)
    (31.66, ('MG', 0, 'c23_0297'), 0.3), (34.74, ('MG', 1, 'c23_0255'), 0.5), (42.16, ('MG', 2, 'c23_0214'), 0.0),
    (50.10, ('MG', 3, 'c23_0446'), 0.0), (62.72, ('MG', 4, 'c23_0242'), 1.0), (66.84, ('MG', 5, 'c23_0462'), 0.3),
    # cảnh 4 — profile bé năm ngoái
    (76.60, ('T', [(C4, 104.0, 0.40), ('c5_0318', 0.8, 0.40), ('c5_0371', 4.0, 0.42)], 'HỒ SƠ THÍ SINH 2025'), 0),
    (81.56, 'c5_0384', 1.0),
    (85.32, ('C', [('c23_0297', 3.5, 0.33), ('c5_0371', 0.5, 0.50), ('c5_0358', 0.3, 0.30), ('c5_0298', 1.0, 0.48)],
             'SÂN KHẤU CỦA CÁC CON', 'Mỗi con - một màu sắc riêng'), 0),
    (92.28, 'c5_0318', 2.0), (96.42, C4, 450.0),
    # cảnh 5 — folder cảnh 5
    (101.20, 'c5_0415', 0.5), (104.32, ('T', [('c5_0304', 0.5, 0.45), ('c5_0347', 0.5, 0.42), ('c5_0389', 0.2, 0.45)], 'HÀNH TRÌNH CANDLES KIDS'), 0),
    (108.60, 'c5_0345', 0.5), (111.56, 'c5_0298', 0.3), (114.34, 'c5_0330', 2.0),
]
SHOT_END = 117.40
XF = 0.35
CX = {'c23_0331': 0.5, 'c23_0300': 0.50, 'c23_0265': 0.62, 'c23_0290': 0.30, 'c23_0200': 0.55, 'c23_0225': 0.5,
      'c5_0415': 0.5, 'c5_0345': 0.42, 'c5_0298': 0.48, 'c5_0330': 0.70, 'c5_0358': 0.30, 'c5_0371': 0.47, ('c23_0297', 3.5): 0.33, 'c5_0384': 0.50, 'c5_0318': 0.78,
      (C4, 226.0): 0.60, (C4, 331.0): 0.58, (C4, 376.0): 0.55, (C4, 401.0): 0.62, (C4, 450.0): 0.64}
SUBY = {'c5_0318': 1560, 'c5_0384': 1560, 'c5_0371': 1560, 'c23_0331': 1560, 'c23_0300': 1560, 'c5_0345': 1560, 'c5_0415': 1560}                                     # chỉnh sau khi soát mặt từng câu
def cx_of(s, tin): return CX.get((s, tin), CX.get(s, 0.5))
SHOTS = []
for j, (t, s, tin) in enumerate(PLAN):
    a1 = PLAN[j + 1][0] if j + 1 < len(PLAN) else SHOT_END
    sy = 1530 if isinstance(s, tuple) else SUBY.get((s, tin), SUBY.get(s, 1540 if s == C4 else 1250))
    SHOTS.append([t, a1, s, tin, sy])
def make(sh):
    t0, t1, s, tin, _ = sh; dur = t1 - t0 + 2 * XF
    if isinstance(s, tuple) and s[0] == 'T': return Trip(s[1], s[2], dur)
    if isinstance(s, tuple) and s[0] == 'MG': return MG(s[1], s[2], tin, dur)
    if isinstance(s, tuple) and s[0] == 'C': return Collage(s[1], s[2], s[3], dur)
    return full_clip(s, tin, dur, cx_of(s, tin))
KW_SKIP = set()
def kw_off(t): return any(sh[0] - 0.05 <= t < sh[1] and (isinstance(sh[2], tuple) or sh[2] in KW_SKIP) for sh in SHOTS)
SUBHIDE = {k for k, (a0, a1, _) in enumerate(SUBS) if any(sh[0] <= (a0 + a1) / 2 < sh[1] and isinstance(sh[2], tuple) and sh[2][0] == 'C' for sh in SHOTS)}  # motion: bỏ sub

# ------------------------------------------------------------ hook A: TRƯỚC / SAU
HSRC = ('c23_0462', 3.5, 0.55)
def hook_overlay():
    im = Image.new('RGBA', (W, H))
    g = np.clip((np.arange(960) - 700) / 260, 0, 1)[:, None] * 0.9
    im.alpha_composite(Image.fromarray(np.dstack([np.full((960, W), c, np.uint8) for c in GREEN] + [np.broadcast_to(g * 255, (960, W)).astype(np.uint8)]), 'RGBA'))
    d = ImageDraw.Draw(im); d.rectangle((0, 960, W, H), fill=GREEN + (255,))
    yy, xx = np.mgrid[960:H, 0:W]; r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - 1300) / H) ** 2)
    shade = (np.clip(1 - r * 2.2, 0, 1) * 40).astype(np.uint8)
    panel = np.clip(np.array(GREEN)[None, None, :] + shade[..., None] * np.array([0.3, 1.0, 0.8]), 0, 255).astype(np.uint8)
    im.paste(Image.fromarray(panel).convert('RGBA'), (0, 960))
    tag = h_solid('MÙA TRƯỚC · 2025', FT(BX, 34), GREEN, 4); d.rounded_rectangle((90, 236, 90 + tag.width + 30, 236 + tag.height + 6), 30, fill=CREAM)
    im.alpha_composite(tag, (105, 239))
    d.line((0, 962, W, 962), fill=CHAMP, width=4); b.diamond(d, W / 2, 962, 14, CHAMP)
    place(im, b.gold_text('Candles Kids Got Talent', FT(PI, 76)), 1010)
    place(im, b.gold_text('NĂM NAY', FT(PF, 170)), 1098)
    place(im, b.gold_text('CÓ GÌ KHÁC?', FT(PF, 128)), 1306)
    d.line((W / 2 - 160, 1496, W / 2 - 12, 1496), fill=CHAMP, width=3); d.line((W / 2 + 12, 1496, W / 2 + 160, 1496), fill=CHAMP, width=3); b.diamond(d, W / 2, 1496, 6, CHAMP)
    return im
def h_solid(t, f, col, track=0):
    d0 = ImageDraw.Draw(Image.new('L', (8, 8))); asc, desc = f.getmetrics()
    tw = int(sum(d0.textlength(c, font=f) for c in t) + track * (len(t) - 1)) + 20; im = Image.new('RGBA', (tw, asc + desc + 20)); d = ImageDraw.Draw(im); x = 10
    for c in t: d.text((x, 10), c, font=f, fill=col); x += d0.textlength(c, font=f) + track
    return im
HOOKOV = hook_overlay()
_t2 = h_solid('NĂM NAY · 2026', FT(BX, 34), GREEN, 4)
PILL = Image.new('RGBA', (_t2.width + 30, _t2.height + 6)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, PILL.width - 1, PILL.height - 1), 30, fill=CHAMP + (255,)); PILL.alpha_composite(_t2, (15, 3))
def hook_frame(t, clip):
    top = clip.get(t)[260:1220]
    base = np.empty((H, W, 3), np.uint8); base[:] = GREEN; base[:960] = top
    im = Image.fromarray(base).convert('RGBA'); im.alpha_composite(HOOKOV)
    p = back((t - 0.5) / 0.4)
    if p > 0:
        sc = max(0.05, p); pl = PILL.resize((max(1, int(PILL.width * sc)), max(1, int(PILL.height * sc))), Image.BILINEAR)
        im.alpha_composite(pl, (int((W - pl.width) / 2), int(1516 + PILL.height / 2 - pl.height / 2)))
    return np.array(im.convert('RGB'))

# ------------------------------------------------------------ tag tên (mẫu chốt, 1/3 dưới)
b.TTOP = 1190
for l, dy in zip(b.TAGL, (52, 118, 172)): l.cy = b.TTOP + dy
b.TAG = TAG
BOTTOM = m.BOTTOM

def sub_at(t):
    for k, (a0, a1, _) in enumerate(SUBS):
        if a0 <= t < a1: return k, ease((t - a0) / 0.14)
    return None, 0
def shot_y(t):
    for sh in SHOTS:
        if sh[0] <= t < sh[1]: return sh[4]
    return 1360 if t > 100 else 1290          # cảnh cô Phượng: dưới cằm

def render(out, t0, t1, frames=None):
    N0 = int(round(t0 * FPS)); N1 = N0 + 1 if frames else int(round((t1 or DUR) * FPS))
    fsz = W * H * 3; nread = 0
    ar = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', S + '/dl/thoai.mp4', '-vf', f'eq=gamma={THOAI_GAM},fps={FPS}',
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    if frames is None:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    live = {}; hclip = None; base = None
    for fi in range(N0, N1):
        t = fi / FPS
        target = int(round((t - t0) * FPS))
        while nread <= target:
            bb = ar.stdout.read(fsz); nread += 1
            if len(bb) == fsz: base = np.frombuffer(bb, np.uint8).reshape(H, W, 3)
        fr = base
        if t < HOOK_END:
            if hclip is None: hclip = full_clip(HSRC[0], HSRC[1], HOOK_END + 0.3, HSRC[2]); hclip.zoom = (1.0, 1.04)
            fr = hook_frame(t, hclip)
            if t > HOOK_END - 0.2:
                a = ease_io((t - (HOOK_END - 0.2)) / 0.2); fr = (fr * (1 - a) + base * a).astype(np.uint8)
        elif hclip:
            hclip.close(); hclip = False
        act = [(j, sh) for j, sh in enumerate(SHOTS) if sh[0] - XF <= t < sh[1] + (XF if j == len(SHOTS) - 1 else 0.0)]
        if act:
            layers = []
            for j, sh in act:
                if j not in live: live[j] = make(sh)
                layers.append((j, live[j].get(max(0, t - sh[0] + XF))))
            img = layers[0][1]
            if len(layers) > 1:
                j2, im2 = layers[1]; a = ease_io((t - (SHOTS[j2][0] - XF)) / XF); img = (img * (1 - a) + im2 * a).astype(np.uint8)
            else:
                j1 = layers[0][0]
                if t < SHOTS[j1][0]:
                    a = ease_io((t - (SHOTS[j1][0] - XF)) / XF); img = (base * (1 - a) + img * a).astype(np.uint8)
                elif t >= SHOTS[j1][1]:
                    a = ease_io((t - SHOTS[j1][1]) / XF); img = (img * (1 - a) + base * a).astype(np.uint8)
            fr = img
        for j in [x for x in live if t > SHOTS[x][1] + XF + 0.05]: live.pop(j).close()
        im = Image.fromarray(np.ascontiguousarray(fr)).convert('RGBA')
        if t >= HOOK_END:
            if not any(sh[0] <= t < sh[1] and isinstance(sh[2], tuple) for sh in SHOTS): im.alpha_composite(BOTTOM)
            if not (TAG[0] <= t < TAG[1]) and not kw_off(t): b.kw_layer(t, im)
            if TAG[0] <= t < TAG[1]: b.tag_layer(t, im)
            else:
                k, p = sub_at(t)
                if k is not None and k not in SUBHIDE:
                    si = SUBIMG[k]; cy = shot_y((SUBS[k][0] + SUBS[k][1]) / 2)
                    _, by0, _, by1 = SUBBB[k]
                    y = SUB_BOTTOM - by1                 # sub CỐ ĐỊNH: mép dưới chữ luôn ở y=1580
                    y += int(14 * (1 - p))
                    s2 = si if p >= 1 else si.copy()
                    if p < 1: s2.putalpha(si.getchannel('A').point(lambda v: int(v * p)))
                    im.alpha_composite(s2, (0, y))
        fr = np.array(im.convert('RGB'))
        if frames is not None: Image.fromarray(fr).save(f'{out}_{t:06.2f}.jpg', quality=88)
        else: enc.stdin.write(fr.tobytes())
        if fi % 300 == 0: print(f'{t:.1f}/{DUR}', flush=True)
    for c in live.values(): c.close()
    if hclip: hclip.close()
    ar.kill()
    if frames is None: enc.stdin.close(); enc.wait()

# ------------------------------------------------------------ âm thanh
def audio(out):
    w = wave.open(S + '/voice.wav'); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    v = v[:int(DUR * SR)].copy(); rng = np.random.default_rng(3)
    def swish(d=0.45, g=0.10):
        n = int(d * SR); z = rng.standard_normal(n)
        spec = np.fft.rfft(z); fq = np.fft.rfftfreq(n, 1 / SR); spec *= np.exp(-((fq - 2500) / 2200) ** 2); z = np.fft.irfft(spec, n)
        z = z * np.sin(np.linspace(0, np.pi, n)) ** 2; z /= np.abs(z).max(); return np.stack([z, z], 1) * g
    def chime(g=0.09):
        n = int(1.6 * SR); tt = np.arange(n) / SR; z = np.zeros(n)
        for fq, amp in [(1046.5, 1), (1568, 0.5), (2093, 0.3), (2637, 0.15)]: z += amp * np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 3.2)
        z *= np.minimum(1, tt / 0.005); z /= np.abs(z).max(); return np.stack([z, z * 0.95], 1) * g
    def thump(g=0.12):
        n = int(0.35 * SR); tt = np.arange(n) / SR; z = np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 14)
        return np.stack([z, z], 1) * g
    def bell(g=0.035, f0=1318.5):
        n = int(1.2 * SR); tt = np.arange(n) / SR
        z = sum(amp * np.sin(2 * np.pi * f0 * k * tt) * np.exp(-tt * (4 + 2 * k)) for k, amp in [(1, 1), (2, 0.35), (3, 0.12)])
        z *= np.minimum(1, tt / 0.004); z /= np.abs(z).max(); return np.stack([z * 0.9, z], 1) * g
    def tick(g=0.05):
        n = int(0.06 * SR); tt = np.arange(n) / SR; z = np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 90)
        return np.stack([z, z], 1) * g
    def pop(g=0.06):
        n = int(0.12 * SR); tt = np.arange(n) / SR; z = np.sin(2 * np.pi * (500 + 900 * tt / 0.12) * tt) * np.exp(-tt * 35)
        return np.stack([z, z], 1) * g
    def add(sig, t):
        s = int(t * SR)
        if s < 0: sig = sig[-s:]; s = 0
        e = min(len(v), s + len(sig)); v[s:e] += sig[:e - s]
    add(thump(0.16), 0.0); add(swish(0.4, 0.07), 0.0); add(pop(0.05), 0.55)
    add(swish(0.4, 0.06), HOOK_END - 0.25); add(chime(0.07), TAG[0] + 0.1)
    for j, (a0, a1, s, *_) in enumerate(SHOTS):
        add(swish(0.45, 0.04 if j == 0 else 0.03), a0 - 0.3)
        if isinstance(s, tuple) and s[0] == 'T':
            for q in range(3): add(tick(0.03), a0 + 0.05 + q * 0.16 + 0.3)
        if isinstance(s, tuple) and s[0] == 'C':
            for q in range(4): add(pop(0.045), a0 + 0.05 + q * 0.22)
        if isinstance(s, tuple) and s[0] == 'MG': add(pop(0.05), a0 + 0.2); add(bell(0.025, 1318.5 * (1 + 0.06 * s[1])), a0 + 0.25)
    add(swish(0.45, 0.04), SHOT_END - 0.1)
    KEYS = ('Got Talent 2025', 'không ngừng phát triển', 'tự tin', 'người chiến thắng', 'hành trình', 'Got Talent 2026')
    for a0, a1, txt in SUBS:
        if any(k in txt for k in KEYS): add(bell(0.03), a0 + 0.02)
    v = np.clip(v, -1, 1)
    o = wave.open(out, 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((v * 32767).astype(np.int16).tobytes()); o.close()

if __name__ == '__main__':
    print('DUR', DUR, 'subs', len(SUBS), 'shots', len(SHOTS), 'bỏ sub trùng KW:', [plain(SUBS[k][2]) for k in sorted(SUBHIDE)])
    if A.mock is not None:
        for t in A.mock: render(A.out, t, t + 0.5 / FPS, frames=[t])
    else:
        render(A.out + '.v.mp4', 0, None); audio(A.out + '.a.wav')
        print('done', A.out)
