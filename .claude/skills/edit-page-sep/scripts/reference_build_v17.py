"""v17c — "Mỗi đứa trẻ một tài năng, mỗi đứa trẻ một cách tỏa sáng" dựng ĐÚNG kịch bản Kb3 (5 cảnh) — EDIT PAGE SẾP.
C1 cô nói trực tiếp (thoại có hình) + hook mẫu 1 + tag tên · C2 tiết mục biểu diễn (folder cảnh 2) · C3 hoạt động thường ngày,
đan xen biểu diễn (cảnh 3) · C4 sân chơi Got Talent, thầy cô & phụ huynh cổ vũ + motion ghép 2×2 tiết mục (cảnh 4)
· C5 các bé nhận thưởng (cảnh 5) · kết: cô nói trực tiếp. Không nhạc nền, hiệu ứng âm thanh. Chỉ tăng sáng (eq), không bộ lọc.
"""
import os, re, sys, json, wave, subprocess, argparse, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw
T = '/tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/tools/'
sys.argv, _argv = ['x', '/dev/null'], sys.argv
sp = importlib.util.spec_from_file_location('v', T + 'v14build.py'); v = importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
sys.argv = _argv
m, b = v.m, v.b
S = '/tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/v17c'
SB = S[:-1] + 'b'
W, H, FPS, SR = 1080, 1920, 30, 48000
GREEN, CHAMP, CREAM = v.GREEN, v.CHAMP, v.CREAM
FT, BX, PF = v.FT, v.BX, v.PF
ease, ease_io, back = b.ease, b.ease_io, b.back
def _src(n):
    if n == 'T': return f'{S}/cutv.mp4'
    if n.startswith('c5/'): return f'{SB}/dl/{n[3:]}.mp4'
    return f'{S}/dl/{n}.mp4'
v.SRC = _src
v.gam = lambda n: '1.22:brightness=0.02' if n == 'T' else '1.42:brightness=0.03'   # tăng sáng (chỉ eq, không bộ lọc)
ROT = {'c3/C3626', 'c3/C3630', 'c3/C4960', 'c3/C4971'}   # quay dọc nhưng lưu nằm ngang
LAND = ('c4/', 'c5/')
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--mock', nargs='*', type=float)
A = ap.parse_args() if __name__ == '__main__' else None

DUR = 128.25
HOOK_END = 4.30         # hook trên cảnh cô nói trực tiếp
TAG = (4.35, 9.35)
b.TAG = TAG
words = json.load(open(S + '/words.json'))
I0 = 40
CH = [
    ('muốn duy trì cuộc thi',), ('Candles Kids Got Talent / hằng năm.', 5),
    ('Khi nhìn vào', ), ('một sân khấu Got Talent,',), ('chúng ta có thể thấy',), ('những em bé',), ('ca hát, nhảy múa,',), ('biểu diễn nghệ thuật.',),
    ('Nhưng với cô Phượng,',), ('tài năng của trẻ',), ('không chỉ nằm ở',), ('những gì chúng ta / nhìn thấy trên sân khấu.',),
    ('Có con có năng khiếu / về nghệ thuật,',), ('có con có khả năng / ngôn ngữ,',), ('có con có / tư duy sáng tạo,',),
    ('có con lại nổi bật',), ('với khả năng / quan sát và khám phá.',),
    ('Mỗi đứa trẻ đều có',), ('một thế mạnh riêng.',),
    ('Và cô Phượng nghĩ rằng,',), ('điều quan trọng / trong giáo dục',), ('không phải là tìm ra',), ('đứa trẻ nào giỏi nhất',),
    ('mà là nhận ra',), ('mỗi đứa trẻ / có những khả năng gì.',),
    ('Nếu chúng ta chỉ',), ('đánh giá tài năng',), ('qua một tiết mục / biểu diễn,',), ('hay một giải thưởng,',), ('hay khả năng / đứng trước đám đông,',),
    ('có thể chúng ta / sẽ bỏ lỡ',), ('rất nhiều tiềm năng / khác của trẻ.',),
    ('Bởi có những tài năng',), ('được thể hiện / trên sân khấu,',), ('nhưng cũng có / những tài năng',), ('cần được khám phá',),
    ('trong chính những / hoạt động thường ngày.',),
    ('Vì vậy, với',), ('Candles Kids Got Talent,',), ('không đơn thuần là',), ('một cuộc thi',), ('để tìm ra những tiết mục / xuất sắc nhất.',),
    ('Chúng tôi muốn đây là',), ('một sân chơi / nơi trẻ được',), ('khám phá khả năng,',), ('được thể hiện / điều mình yêu thích',),
    ('và được khích lệ',), ('thế mạnh riêng / của mình.',),
    ('Chúng tôi tôn trọng',), ('sự khác biệt.',), ('Chúng tôi không áp đặt',), ('tất cả các con / phải giống nhau',),
    ('và cũng không muốn',), ('tài năng của một đứa trẻ',), ('chỉ được nhìn nhận',), ('qua thứ hạng / của một cuộc thi.',),
    ('Bởi mỗi đứa trẻ',), ('đều xứng đáng / được ghi nhận',), ('theo cách riêng / của mình.',),
    ('Chúng tôi không mong muốn',), ('tất cả các con',), ('đều trở thành',), ('những nghệ sĩ tài năng.',),
    ('Chúng tôi chỉ mong rằng',), ('thông qua những / sân chơi như Got Talent,',), ('các con có thêm',), ('một cơ hội / để khám phá bản thân,',),
    ('nhận ra / giá trị của mình',), ('và tự tin thể hiện',), ('những điều mình / có thể làm tốt.',),
    ('Cô Phượng tin rằng',), ('giáo dục không phải là',), ('để tạo ra những đứa trẻ / giống nhau,',), ('mà giúp cho các con',),
    ('tự tin và phát triển',), ('thế mạnh của mình',), ('để cùng tỏa sáng.',),
    ('Tỏa sáng ở đây',), ('không phải là',), ('để con hơn người khác,',), ('mà là giúp con',), ('tốt hơn chính mình / ngày hôm qua.', 7),
    ('Đây cũng chính là',), ('điều mà Candles Kids / mong muốn nuôi dưỡng', 7), ('cho các bạn nhỏ',), ('qua mỗi mùa / Got Talent.',),
]
plain = m.plain
SUBS = []; i = I0
for c in CH:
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
SUBHIDE = {k for k, (a0, a1, _) in enumerate(SUBS) if a0 < TAG[1]}   # không chạy sub khi tag tên đang hiện
fit_w, center_w, _bb = v.fit_w, v.center_w, v._bb
SUBIMG = [center_w(fit_w(m.sub_gold(t))) for _, _, t in SUBS]
SUBBB = [_bb(si) for si in SUBIMG]
SUB_BOTTOM = 1580

KWMAN = [
    (9.40, 18.38, 'MỖI CON MỘT HÀNH TRÌNH'),
    (18.38, 33.96, 'TRÂN TRỌNG TỪNG KHÁC BIỆT'),
    (33.96, 48.50, 'LẮNG NGHE ĐỂ THẤU HIỂU'),
    (48.50, 58.85, 'QUAN SÁT TỪNG BƯỚC NHỎ'),
    (58.85, 72.70, 'NIỀM VUI LÀ ĐIỂM KHỞI ĐẦU'),
    (72.70, 86.70, 'MỖI CON LÀ DUY NHẤT'),
    (86.70, 101.64, 'VỮNG BƯỚC TƯƠNG LAI'),
    (101.64, 112.42, 'GIEO HẠT YÊU THƯƠNG'),
    (112.42, DUR - 0.05, 'CÙNG CON LỚN LÊN'),
]
KW = [[a0, a1, k, None] for a0, a1, k in KWMAN]
_STOP = {'của', 'là', 'một', 'mỗi', 'được', 'con', 'vì', 'và'}
for a0, a1, k in KWMAN:
    kw_w = set(re.sub(r'[^\w ]', '', k.lower()).split()) - _STOP
    for s0, s1, txt in SUBS:
        if s0 < a1 and s1 > a0:
            ov = kw_w & set(re.sub(r'[^\w ]', '', plain(txt).lower()).split())
            if ov: print('KW~SUB', k, '|', plain(txt), ov)
b.KW = KW; b.KWIMG = [fit_w(m.kw_red(k), 840) for _, _, k, _ in KW]; b.KW_Y = 236

def clip(n, tin, dur, cx=0.5, zoom=(1.0, 1.06)):
    if n.startswith(LAND):
        x0 = int(min(max(0, 1920 * cx - 304), 1312)); vf = [f'crop=608:1080:{x0}:0']
    elif n in ROT: vf = ['transpose=2']
    else: vf = []
    return v.Clip(n, tin, dur, vf, (W, H), zoom=zoom)

class Grid:
    """motion ghép 2×2 nhiều tiết mục — tiêu đề vàng ánh kim trên nền xanh, ô viền champagne bật lần lượt (không sub)"""
    CW, CH_, X, Y = 440, 560, (90, 550), (452, 1032)
    def __init__(self, items, titles, dur):
        self.dur = dur; self.items = items; self.titles = titles
        self.cl = [v.Clip(n, tin, dur, ['transpose=2'] if n in ROT else (['crop=608:1080:%d:0' % int(min(max(0, 1920 * cx - 304), 1312))] if n.startswith(LAND) else []),
                          (W, H), zoom=(1.0, 1.04), hold=True) for n, tin, cx, cy, zf in items]
        self.bg = [self._bg(tt) for tt in titles]
    def _bg(self, tt):
        im = Image.fromarray(m.TBG).convert('RGBA'); d = ImageDraw.Draw(im); y = 226
        for k, line in enumerate(tt.split(' / ')):
            fs = 64 if k == 0 else 44; f = FT(PF, fs)
            while d.textlength(line, font=f) > 900: fs -= 2; f = FT(PF, fs)
            o = b.gold_text(line, f); im.alpha_composite(o, (int((W - o.width) / 2), y)); y += fs + 22
        d.line((W / 2 - 110, 420, W / 2 + 110, 420), fill=CHAMP + (255,), width=3); b.diamond(d, W / 2, 420, 6, CHAMP + (255,))
        return np.array(im.convert('RGB'))
    def get(self, lt):
        ti = 0 if lt < self.titles_at else 1
        fr = self.bg[min(ti, len(self.bg) - 1)].copy()
        for j, (c, it) in enumerate(zip(self.cl, self.items)):
            a = c.get(lt); _, _, cx, cy, zf = it
            cw = W / zf; ch = cw * self.CH_ / self.CW
            x0 = int(min(max(0, W * cx - cw / 2), W - cw)); y0 = int(min(max(0, H * cy - ch / 2), H - ch))
            cell = cv2.resize(a[y0:y0 + int(ch), x0:x0 + int(cw)], (self.CW, self.CH_), interpolation=cv2.INTER_AREA)
            p = ease((lt - 0.08 - j * 0.14) / 0.42)
            if p <= 0: continue
            x, y = self.X[j % 2], self.Y[j // 2]
            sc = 0.7 + 0.3 * back(min(1, p))
            cw, ch = max(2, int(self.CW * sc)), max(2, int(self.CH_ * sc))
            cc = cv2.resize(cell, (cw, ch)); cx0, cy0 = x + (self.CW - cw) // 2, y + (self.CH_ - ch) // 2
            fr[cy0 - 4:cy0 + ch + 4, cx0 - 4:cx0 + cw + 4] = CHAMP
            fr[cy0:cy0 + ch, cx0:cx0 + cw] = cc
        return fr
    def close(self):
        for c in self.cl: c.close()

class EndMotion:
    """motion đoạn kết: cô vẫn nói trong khung viền champagne (giữ khớp khẩu hình) + 2 thẻ thông điệp bật theo lời"""
    FX, FY, FW, FH = 160, 396, 760, 850
    def __init__(self, dur, t0):
        self.dur = dur; self.c2t = 115.78 - t0 + XF
        self.cl = clip('T', t0 - XF, dur, zoom=(1.0, 1.0)); self.cl.k = 1.0
        im = Image.fromarray(m.TBG).convert('RGBA'); d = ImageDraw.Draw(im)
        o = b.gold_text('TỎA SÁNG LÀ GÌ?', FT(PF, 66)); bb = _bb(o); im.alpha_composite(o, (int((W - o.width) / 2), 236 - bb[1]))
        ly = 236 + (bb[3] - bb[1]) + 22; d.line((W / 2 - 110, ly, W / 2 + 110, ly), fill=CHAMP + (255,), width=3); b.diamond(d, W / 2, ly, 6, CHAMP + (255,))
        self.bg = im
        c1 = Image.new('RGBA', (820, 104)); d = ImageDraw.Draw(c1); d.rounded_rectangle((0, 0, 819, 103), 20, fill=CREAM + (250,))
        t = 'KHÔNG PHẢI ĐỂ HƠN NGƯỜI KHÁC'; f = FT(BX, 46)
        while d.textlength(t, font=f) > 740: f = FT(BX, f.size - 2)
        tb = d.textbbox((0, 0), t, font=f); d.text(((820 - tb[2] - tb[0]) // 2, (104 - tb[3] - tb[1]) // 2), t, font=f, fill=GREEN)
        self.c1 = c1; self.c1w = tb[2] - tb[0]
        c2 = Image.new('RGBA', (860, 176)); d = ImageDraw.Draw(c2)
        d.rounded_rectangle((0, 0, 859, 175), 22, fill=(4, 60, 48, 245), outline=CHAMP, width=3)
        for k, (t, fs, y) in enumerate((('MÀ ĐỂ TỐT HƠN CHÍNH MÌNH', 54, 22), ('CỦA NGÀY HÔM QUA', 40, 104))):
            o = fit_w(b.gold_text(t, FT(PF, fs)), 780); bb = _bb(o); c2.alpha_composite(o, ((860 - (bb[2] - bb[0])) // 2 - bb[0], y - bb[1]))
        self.c2 = c2
    def get(self, lt):
        im = self.bg.copy(); fr = self.cl.get(lt)
        sw = 810; sh_ = int(sw * self.FH / self.FW); x0 = int(1080 * 0.57 - sw / 2); y0 = int(1920 * 0.30)
        win = cv2.resize(fr[y0:y0 + sh_, x0:x0 + sw], (self.FW, self.FH), interpolation=cv2.INTER_AREA)
        p = ease(lt / 0.5); sc = 0.86 + 0.14 * back(min(1, p))
        w_, h_ = int(self.FW * sc), int(self.FH * sc); wi = Image.fromarray(cv2.resize(win, (w_, h_))).convert('RGBA')
        x, y = self.FX + (self.FW - w_) // 2, self.FY + (self.FH - h_) // 2
        ImageDraw.Draw(im).rounded_rectangle((x - 6, y - 6, x + w_ + 5, y + h_ + 5), 14, fill=CHAMP + (255,))
        im.alpha_composite(wi, (x, y))
        p1 = ease((lt - 0.7) / 0.35)
        if p1 > 0:
            c = self.c1.copy(); al = 1.0 if lt < self.c2t else 1 - 0.5 * ease((lt - self.c2t) / 0.4)
            c.putalpha(c.getchannel('A').point(lambda q: int(q * al * p1)))
            im.alpha_composite(c, (130, 1280 + int(30 * (1 - p1))))
            if lt > self.c2t:   # gạch nhẹ ý "hơn người khác"
                q = ease((lt - self.c2t) / 0.4); xs = 540 - self.c1w // 2 - 10
                ImageDraw.Draw(im).line((xs, 1332, xs + int((self.c1w + 20) * q), 1332), fill=CHAMP + (255,), width=5)
        p2 = (lt - self.c2t) / 0.4
        if p2 > 0:
            sc = 0.6 + 0.4 * back(min(1, p2)); c = self.c2.resize((int(860 * sc), int(176 * sc)), Image.BILINEAR)
            if p2 < 1: c.putalpha(c.getchannel('A').point(lambda q: int(q * min(1, p2 * 2))))
            im.alpha_composite(c, ((W - c.width) // 2, 1410 + (176 - c.height) // 2))
        return np.array(im.convert('RGB'))
    def close(self): self.cl.close()

# (bắt đầu, source, in-point, cx) — mỗi đoạn source chỉ dùng 1 lần; 'T' = thoại có hình (giữ khớp khẩu hình)
PLAN = [
    (0.00, 'T', 0.0, 0.5),                     # C1 cô nói trực tiếp + hook + tag
    (12.36, 'c2/0051', 0.5, 0.5),              # C2 "Khi nhìn vào một sân khấu Got Talent"
    (14.40, 'c2/0028', 0.0, 0.5),              #    ca hát, nhảy múa
    (16.90, 'c2/0033', 0.0, 0.5),              #    biểu diễn nghệ thuật
    (18.38, 'c2/0021', 0.5, 0.5),              #    không chỉ nằm ở những gì nhìn thấy trên sân khấu
    (21.00, 'c2/0018', 0.0, 0.5),
    (23.28, 'c2/0060', 0.0, 0.5),              #    năng khiếu nghệ thuật
    (25.24, 'c2/0025', 0.0, 0.5),              #    khả năng ngôn ngữ (thuyết trình)
    (26.78, 'c2/0057', 0.0, 0.5),              #    tư duy sáng tạo
    (28.42, 'c2/0058', 0.0, 0.5),              #    quan sát và khám phá
    (31.34, 'c2/0047', 0.0, 0.5),              #    mỗi đứa trẻ một thế mạnh riêng
    (33.96, 'c3/0717', 10.0, 0.5),              # C3 hoạt động thường ngày
    (36.82, 'c3/0263', 7.0, 0.5),
    (39.24, 'c3/C1161', 0.0, 0.5),
    (42.32, 'c3/C3626', 0.0, 0.5),             #    "qua một tiết mục biểu diễn" — đan xen biểu diễn
    (45.74, 'c3/C3630', 0.0, 0.5),             #    "đứng trước đám đông"
    (48.50, 'c3/0685', 2.0, 0.5),              #    bỏ lỡ nhiều tiềm năng khác
    (51.96, 'c2/0018', 8.0, 0.5),              #    "thể hiện trên sân khấu"
    (54.48, 'c3/C4971', 0.0, 0.5),             #    "khám phá trong hoạt động thường ngày"
    (56.60, 'c3/C3621', 0.5, 0.5),
    (58.85, 'c4/0276', 0.5, 0.5),              # C4 Candles Kids Got Talent — không đơn thuần là cuộc thi
    (61.40, 'c4/0308', 0.3, 0.45),
    (64.48, 'c4/0345', 0.5, 0.40),             #    sân chơi nơi trẻ được khám phá
    (68.58, 'c4/0279', 0.3, 0.5),              #    được khích lệ — thầy cô cổ vũ
    (70.60, 'c4/0304', 0.3, 0.5),              #    phụ huynh cổ vũ
    (72.70, ('G', [('c2/0028', 3.0, 0.47, 0.66, 1.6), ('c2/0025', 20.0, 0.50, 0.50, 1.4), ('c2/0018', 3.3, 0.50, 0.60, 1.25), ('c2/0047', 3.6, 0.45, 0.55, 1.5)],
             ['TÔN TRỌNG SỰ KHÁC BIỆT', 'KHÔNG ÁP ĐẶT / CÁC CON PHẢI GIỐNG NHAU'], 74.86), 0, 0),
    (77.98, 'c4/0354', 0.5, 0.5),              #    không chỉ nhìn qua thứ hạng
    (80.40, 'c4/0348', 1.0, 0.5),
    (82.52, 'c4/0388', 0.5, 0.5),              #    mỗi đứa trẻ đều xứng đáng được ghi nhận
    (86.70, 'c5/0453', 0.0, 0.60),             # C5 các bé nhận thưởng
    (89.00, 'c5/0456', 2.0, 0.55),
    (91.22, 'c5/0462', 0.0, 0.45),
    (94.26, 'c5/0191a', 15.0, 0.52),
    (98.56, 'c5/0193a', 21.0, 0.28),
    (102.40, 'T', 102.40 - 0.45, 0.5),         # kết: cô nói trực tiếp
    (112.42, ('M',), 0, 0),                    #    motion "Tỏa sáng là gì?" — cô vẫn nói trong khung
    (119.98, 'T', 119.98 - 0.45, 0.5),
]
XF = 0.45
# v3: chuyển cảnh mới lạ (không nhạc nền, chỉ hiệu ứng âm thanh) — luân phiên whip / zoom xuyên / đẩy dọc / mở tròn viền champagne
TRS = ['whip', 'zoom', 'push', 'iris']
def tr_of(j): return TRS[(j - 1) % len(TRS)]
_YY, _XX = np.mgrid[0:H, 0:W]; _RR = np.sqrt((_XX - W / 2) ** 2 + (_YY - H * 0.45) ** 2); _RMAX = _RR.max()
def _zoom(fr, z):
    M = np.float32([[z, 0, -(W * z - W) / 2], [0, z, -(H * z - H) / 2]]); return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def transition(kind, a, b2, p):
    e = ease_io(p)
    if kind == 'whip':
        dx = int(e * W); out = np.empty_like(a); out[:, :W - dx] = a[:, dx:]; out[:, W - dx:] = b2[:, :dx]
        k = int(90 * np.sin(np.pi * p)) | 1
        return cv2.blur(out, (k, 1)) if k > 1 else out
    if kind == 'zoom':
        if p < 0.5: f = _zoom(a, 1 + 0.6 * ease(p * 2) ** 2)
        else: f = _zoom(b2, 1 + 0.6 * (1 - ease((p - 0.5) * 2)) ** 2)
        k = int(40 * np.sin(np.pi * p)) | 1
        return cv2.GaussianBlur(f, (k, k), 0) if k > 1 else f
    if kind == 'push':
        dy = int(e * H); out = np.empty_like(a); out[:H - dy] = a[dy:]; out[H - dy:] = b2[:dy]
        k = int(70 * np.sin(np.pi * p)) | 1
        return cv2.blur(out, (1, k)) if k > 1 else out
    r = e * _RMAX; m = (_RR < r)[..., None]; out = np.where(m, b2, a)
    ring = (np.abs(_RR - r) < 7) & (r > 2) & (r < _RMAX - 5); out[ring] = CHAMP
    return out
SHOTS = []
for j, (t, n, tin, cx) in enumerate(PLAN):
    a1 = PLAN[j + 1][0] if j + 1 < len(PLAN) else DUR
    SHOTS.append([t, a1, n, tin, cx])
def make(sh):
    t0, t1, n, tin, cx = sh
    if isinstance(n, tuple) and n[0] == 'M': return EndMotion(t1 - t0 + 2 * XF, t0)
    if isinstance(n, tuple):
        g = Grid(n[1], n[2], t1 - t0 + 2 * XF); g.titles_at = n[3] - t0 + XF; return g
    if n == 'T':
        c = clip(n, tin, t1 - t0 + 2 * XF, zoom=(1.0, 1.0)); c.k = 1.0; return c   # giữ đúng tốc độ → khớp khẩu hình
    return clip(n, tin, t1 - t0 + 2 * XF, cx)

# ------------------------------------------------------------ hook mẫu 1: thẻ xanh + thẻ kem xoay nhẹ
def cards():
    gold = lambda t, f, s: b.gold_text(t, FT(f, s))
    c1 = Image.new('RGBA', (820, 150)); d = ImageDraw.Draw(c1)
    d.rounded_rectangle((0, 0, 819, 149), 22, fill=GREEN + (240,), outline=CHAMP, width=3)
    t = fit_w(gold('MỖI ĐỨA TRẺ MỘT TÀI NĂNG', PF, 62), 740); bb = _bb(t)
    c1.alpha_composite(t, ((820 - (bb[2] - bb[0])) // 2 - bb[0], (150 - (bb[3] - bb[1])) // 2 - bb[1]))
    c2 = Image.new('RGBA', (820, 120)); d = ImageDraw.Draw(c2); d.rounded_rectangle((0, 0, 819, 119), 20, fill=CREAM + (250,))
    s = 'MỖI ĐỨA TRẺ MỘT CÁCH TỎA SÁNG'; f = FT(BX, 46)
    while d.textlength(s, font=f) > 740: f = FT(BX, f.size - 2)
    tb = d.textbbox((0, 0), s, font=f); d.text(((820 - (tb[2] - tb[0])) // 2 - tb[0], (120 - (tb[3] - tb[1])) // 2 - tb[1]), s, font=f, fill=GREEN)
    return c1, c2.rotate(-2.5, expand=True, resample=Image.BICUBIC)
C1, C2 = cards()
def hook_layer(t, im):
    out = 1 - ease_io((t - (HOOK_END - 0.25)) / 0.25)
    for c, y, t0 in ((C1, 232, 0.0), (C2, 372, 0.18)):
        p = min(1, max(0, (t - t0) / 0.35)); sc = 0.88 + 0.12 * back(p) if t0 == 0 else 0.6 + 0.4 * back(p)
        al = (1.0 if t0 == 0 else min(1, p * 3)) * out
        if al <= 0: continue
        cc = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))), Image.BILINEAR)
        if al < 1: cc.putalpha(cc.getchannel('A').point(lambda q: int(q * al)))
        im.alpha_composite(cc, (int((W - cc.width) / 2), int(y + c.height / 2 - cc.height / 2)))

BOTTOM = v.BOTTOM
def sub_at(t):
    for k, (a0, a1, _) in enumerate(SUBS):
        if a0 <= t < a1: return k, ease((t - a0) / 0.14)
    return None, 0

def render(out, t0, t1, frames=None):
    N0 = int(round(t0 * FPS)); N1 = N0 + 1 if frames else int(round((t1 or DUR) * FPS))
    if frames is None:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    live = {}
    for fi in range(N0, N1):
        t = fi / FPS
        for kk in [x for x in live if isinstance(x, tuple)]: live.pop(kk).close()
        act = [(j, sh) for j, sh in enumerate(SHOTS) if sh[0] - (XF if j else 0) <= t < sh[1]]
        layers = []
        for j, sh in act:
            if j not in live: live[j] = make(sh)
            layers.append((j, live[j].get(max(0, t - sh[0] + (XF if j else 0)))))
        img = layers[0][1]
        if len(layers) > 1:
            j2, im2 = layers[1]; img = transition(tr_of(j2), np.ascontiguousarray(img), np.ascontiguousarray(im2), min(1, max(0, (t - (SHOTS[j2][0] - XF)) / XF)))
        for j in [x for x in live if not isinstance(x, tuple) and t >= SHOTS[x][1]]: live.pop(j).close()
        im = Image.fromarray(np.ascontiguousarray(img)).convert('RGBA')
        if t < HOOK_END: hook_layer(t, im)
        else:
            trip = any(sh[0] <= t < sh[1] and isinstance(sh[2], tuple) for sh in SHOTS)
            if not trip: im.alpha_composite(BOTTOM)
            if TAG[0] <= t < TAG[1]: b.tag_layer(t, im)
            else:
                if not trip: b.kw_layer(t, im)
                k, p = sub_at(t)
                if k is not None and k not in SUBHIDE and not trip:   # cảnh motion không sub
                    si = SUBIMG[k]; y = SUB_BOTTOM - SUBBB[k][3] + int(14 * (1 - p))
                    s2 = si if p >= 1 else si.copy()
                    if p < 1: s2.putalpha(si.getchannel('A').point(lambda q: int(q * p)))
                    im.alpha_composite(s2, (0, y))
        fr = np.array(im.convert('RGB'))
        if frames is not None: Image.fromarray(fr).save(f'{out}_{t:06.2f}.jpg', quality=88)
        else: enc.stdin.write(fr.tobytes())
        if fi % 300 == 0: print(f'{t:.1f}/{DUR}', flush=True)
    for c in live.values(): c.close()
    if frames is None: enc.stdin.close(); enc.wait()

def audio(out):
    import soundfile as _sf; vv, _sr = _sf.read(S + '/voice.wav', dtype='float32'); assert _sr == SR
    vv = np.stack([vv, vv], 1) if vv.ndim == 1 else vv
    vv = vv[:int(DUR * SR)].copy(); rng = np.random.default_rng(3)
    def swish(d=0.45, g=0.10):
        n = int(d * SR); z = rng.standard_normal(n); sp = np.fft.rfft(z); fq = np.fft.rfftfreq(n, 1 / SR)
        sp *= np.exp(-((fq - 2500) / 2200) ** 2); z = np.fft.irfft(sp, n); z = z * np.sin(np.linspace(0, np.pi, n)) ** 2; z /= np.abs(z).max(); return np.stack([z, z], 1) * g
    def chime(g=0.09):
        n = int(1.6 * SR); tt = np.arange(n) / SR; z = np.zeros(n)
        for fq, amp in [(1046.5, 1), (1568, 0.5), (2093, 0.3), (2637, 0.15)]: z += amp * np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 3.2)
        z *= np.minimum(1, tt / 0.005); z /= np.abs(z).max(); return np.stack([z, z * 0.95], 1) * g
    def pop(g=0.06):
        n = int(0.12 * SR); tt = np.arange(n) / SR; z = np.sin(2 * np.pi * (500 + 900 * tt / 0.12) * tt) * np.exp(-tt * 35); return np.stack([z, z], 1) * g
    def bell(g=0.03, f0=1318.5):
        n = int(1.2 * SR); tt = np.arange(n) / SR
        z = sum(amp * np.sin(2 * np.pi * f0 * k * tt) * np.exp(-tt * (4 + 2 * k)) for k, amp in [(1, 1), (2, 0.35), (3, 0.12)])
        z *= np.minimum(1, tt / 0.004); z /= np.abs(z).max(); return np.stack([z * 0.9, z], 1) * g
    def add(sig, t):
        s = max(0, int(t * SR)); e = min(len(vv), s + len(sig)); vv[s:e] += sig[:e - s]
    add(pop(0.05), 0.02); add(pop(0.05), 0.2)
    add(swish(0.4, 0.04), HOOK_END - 0.25); add(chime(0.06), TAG[0] + 0.1)
    for sh in SHOTS:
        if isinstance(sh[2], tuple) and sh[2][0] == 'G':
            for j in range(4): add(pop(0.04), sh[0] + 0.08 + j * 0.14)
        elif isinstance(sh[2], tuple):
            add(pop(0.05), sh[0] + 0.25); add(bell(0.03), 115.78); add(swish(0.3, 0.03), 115.70)
    for a0, *_ in SHOTS[1:]: add(swish(0.45, 0.03), a0 - 0.3)
    for a0, a1, k, _ in KW[1:]: add(bell(0.02), a0)
    vv = np.clip(vv, -1, 1)
    o = wave.open(out, 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((vv * 32767).astype(np.int16).tobytes()); o.close()

if __name__ == '__main__':
    print('DUR', DUR, 'subs', len(SUBS), 'shots', len(SHOTS))
    for sh in SHOTS:
        if isinstance(sh[2], tuple): continue
        av = v.fdur(v.SRC(sh[2])) - sh[3] - 0.05; print(sh[2], round(sh[1] - sh[0], 1), 'k=%.2f' % max(1, (sh[1] - sh[0] + 0.7) / av))
    if A.mock is not None:
        for t in A.mock: render(A.out, t, t + 0.5 / FPS, frames=[t])
    else:
        render(A.out + '.v.mp4', 0, None); audio(A.out + '.a.wav'); print('done', A.out)
