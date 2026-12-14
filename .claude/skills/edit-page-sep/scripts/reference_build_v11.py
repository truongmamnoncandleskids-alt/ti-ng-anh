"""[MẪU THAM KHẢO — đường dẫn S/K là của phiên dựng gốc, sửa lại khi dùng]
Dựng 'Phía sau một cuộc thi giáo viên' — EDIT PAGE SẾP.
Hook 0–3s (cắt nhanh + text hook, không sub) → tag tên (không bar, 1/3 dưới) → B-roll + sub kem viền xanh,
highlight nền xanh chữ champagne; 2 cụm 3 khung source ngang kèm tiêu đề. Không logo, không nhạc.
"""
import os, re, sys, json, math, wave, subprocess, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = '/tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/v11'
K = '/home/user/ti-ng-anh/.claude/skills/edit-page-sep'
SRC = S + '/dl/src'
W, H, FPS, SR = 1080, 1920, 30, 48000
GREEN, CHAMP, CREAM, CHAR = (6, 75, 61), (198, 164, 91), (244, 240, 230), (38, 49, 45)
TXT = (240, 228, 200)
FT = lambda n, s: ImageFont.truetype(f'{K}/assets/fonts/{n}', s)
BX, BB, BS, PF = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-Bold.ttf', 'BeVietnamPro-SemiBold.ttf', 'PlayfairVN-800.ttf'

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--mock', nargs='*', type=float)
ap.add_argument('--t0', type=float, default=0); ap.add_argument('--t1', type=float, default=None)
A = ap.parse_args()

# ------------------------------------------------------------ cắt thoại
CUT = (88.40, 94.12)                      # câu vấp "Tôi không mong…" + đoạn đếm "2, 3"
CL = CUT[1] - CUT[0]
def m(t):                                  # thời gian gốc → timeline mới
    return t if t <= CUT[0] else (CUT[0] if t < CUT[1] else t - CL)
ORIG_DUR = 123.04
DUR = round(m(ORIG_DUR), 3)
BLACK = (11.967, m(106.62))               # vùng đen cần phủ B-roll
HOOK_END = 3.0
TAG = (3.10, 6.95)

def ease(p):
    p = min(1, max(0, p)); return 1 - (1 - p) ** 4
def ease_io(p):
    p = min(1, max(0, p)); return p * p * (3 - 2 * p)

# ------------------------------------------------------------ phụ đề
words = [x for s in json.load(open(S + '/words.json')) for x in s['words']]
iv = next(i for i, x in enumerate(words) if x['w'].strip().startswith('vẫn'))
CH = [  # (text, số từ trong transcript nếu khác)  — '/' xuống dòng, {…} highlight, None = bỏ
    ('vẫn tổ chức',), ('{cuộc thi giáo viên}.',), ('Điều này có tạo thêm',), ('{áp lực} cho các cô không?',),
    ('Thật ra,',), ('{mục đích} của cô Phượng',), ('không phải tổ chức cuộc thi',), ('để tìm ra / ai là {người giỏi nhất},',),
    ('ai là người / {xứng đáng nhất}',), ('để nhận {giải thưởng}.',), ('Điều mà cô Phượng mong muốn',),
    ('là tạo ra / một {khoảng thời gian}',), ('để mỗi giáo viên / có cơ hội',), ('{nhìn lại chính mình}.',),
    ('Mình đang {làm tốt} điều gì,',), ('mình còn {hạn chế} ở đâu,',), ('có những {kiến thức},',), ('những {phương pháp} nào',),
    ('mình cần {học hỏi} thêm.',), ('Bởi vì trong {giáo dục},',), ('nếu chúng ta / chỉ {hài lòng}',), ('với những gì / mình đang có,',),
    ('không tiếp tục',), ('{học hỏi và đổi mới}',), ('thì rất khó / để mang đến cho trẻ',), ('những {giá trị tốt đẹp} hơn.',),
    ('Có một điều / mà cô Phượng',), ('luôn {tin rằng},',), ('muốn nuôi dưỡng / những đứa trẻ',), ('có {tinh thần học hỏi}',),
    ('thì chúng ta phải là',), ('những người giáo viên',), ('cũng luôn mang trong mình',), ('{tinh thần học hỏi}.',),
    ('Muốn trẻ {tự tin, bản lĩnh},',), ('{dám thử thách}',), ('và {không ngại sai}.',), ('Thì trước hết,',),
    ('người giáo viên / cũng phải là người',), ('{dám thay đổi}.',), ('Dám bước ra khỏi / {vùng an toàn}',),
    ('và {không ngừng} / hoàn thiện bản thân.',), ('Bởi vì trẻ / không chỉ học',), ('từ những gì / chúng ta dạy',),
    ('mà còn học / từ {chính cách} chúng ta sống,',), ('làm việc và ứng xử / mỗi ngày.',), ('Người giáo viên chính là',),
    ('một {tấm gương sáng},',), ('{sống động} nhất',), ('trong hành trình / {trưởng thành} của trẻ.',),
    ('Vì vậy, / điều mà cô Phượng',), ('{mong muốn nhất} / sau mỗi cuộc thi',), ('không chỉ là / những {giải thưởng}',),
    ('hay những giáo viên / {xuất sắc} được vinh danh',), ('mà là sau mỗi năm,',), ('đội ngũ {Candles Kids}',),
    ('lại có thêm / những người giáo viên',), ('{trưởng thành hơn},',), ('{tự tin hơn},',), ('có {năng lực} / và {trách nhiệm} hơn',),
    ('với nghề.',), (None, 11),
    ('Cô Phượng không mong',), ('các cô trở thành / những {người hoàn hảo}.',), ('Cô Phượng chỉ mong',), ('{mỗi ngày}, mỗi người',),
    ('đều có ý thức trở thành',), ('{phiên bản tốt hơn}',), ('của chính mình.',), ('Và đó cũng chính là',),
    ('một trong những {nền tảng}',), ('mà cô Phượng / muốn xây dựng',), ('cho {Candles Kids}.',), ('Ở {Candles Kids},', 2),
    ('chúng tôi không chỉ / mong muốn',), ('các con ngày một / {trưởng thành hơn},',), ('mà còn mong muốn',),
    ('những người {đồng hành}',), ('cùng các con',), ('ngày càng {phát triển hơn}.',),
]
CH = [(re.sub(r'\}([.,?!]+)', r'\1}', c[0]),) + tuple(c[1:]) if c[0] else c for c in CH]
SUBS = []; i = iv
for c in CH:
    txt = c[0]; n = c[1] if len(c) > 1 else len(txt.replace('/', ' ').split())
    ws = words[i:i + n]; i += n
    if txt and os.environ.get('CHK'):
        import unicodedata
        nz = lambda z: re.sub(r'[^\w ]', '', z.lower())
        a1 = nz(txt.replace('/', ' ').replace('{', '').replace('}', '')).split(); b1 = nz(' '.join(x['w'] for x in ws)).split()
        if a1 != b1: print('MISMATCH', a1, b1)
    if txt is None: continue
    s0 = ws[0]['s']; e0 = ws[-1]['e']
    if CUT[0] < s0 < CUT[1]: s0 = CUT[1] + 0.03
    SUBS.append([m(s0) - 0.05, m(e0), txt])
for k in range(len(SUBS) - 1):          # giữ sub tới câu sau nếu khoảng nghỉ ngắn
    if SUBS[k + 1][0] - SUBS[k][1] < 0.7: SUBS[k][1] = SUBS[k + 1][0]
    else: SUBS[k][1] += 0.25
SUBS[-1][1] += 0.3
assert SUBS[0][0] > TAG[1] - 0.2, SUBS[0]

SUBF, SUBS_SZ = FT(BX, 74), 74
def render_sub(txt):
    lines = [l.strip() for l in txt.split('/')]
    f = SUBF; d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    def parse(l):
        segs, hl = [], False
        for part in l.replace('{', '\x00{').replace('}', '}\x00').split('\x00'):
            if not part: continue
            if part.startswith('{'): segs.append((part.strip('{}'), True))
            else: segs.append((part, False))
        return segs
    rows = []
    for l in lines:
        segs = parse(l); wd = sum(d0.textlength(t, font=f) + (28 if h else 0) for t, h in segs)
        rows.append((segs, wd))
    fs = 74
    while max(w for _, w in rows) > 900 and fs > 52:      # co chữ nếu dòng quá dài
        fs -= 2; f = FT(BX, fs)
        rows = [(s, sum(d0.textlength(t, font=f) + (28 if h else 0) for t, h in s)) for s, _ in rows]
    lh = int(fs * 1.38); im = Image.new('RGBA', (W, lh * len(rows) + 30)); d = ImageDraw.Draw(im)
    for r, (segs, wd) in enumerate(rows):
        x = (W - wd) / 2; y = 12 + r * lh
        for t, h in segs:
            tw = d0.textlength(t, font=f)
            if h:
                d.rounded_rectangle((x, y - 2, x + tw + 28, y + fs * 1.22), 12, fill=GREEN + (245,))
                d.text((x + 14, y), t, font=f, fill=CHAMP)
                x += tw + 28
            else:
                d.text((x, y), t, font=f, fill=CREAM, stroke_width=8, stroke_fill=GREEN)
                x += tw
    sh = im.getchannel('A').filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.35))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); shadow = Image.new('RGBA', im.size, (0, 0, 0, 255)); shadow.putalpha(sh)
    out.alpha_composite(shadow, (0, 3)); out.alpha_composite(im); return out
SUBIMG = [render_sub(t) for _, _, t in SUBS]

# ------------------------------------------------------------ B-roll
class Clip:
    """Đọc một source: in-point, tốc độ, crop (dành cho source ngang), kích thước đích."""
    def __init__(self, n, tin, dur, size=(W, H), crop=None, zoom=(1.0, 1.06), speed=None):
        self.n, self.tin, self.dur, self.size, self.crop, self.zoom = n, tin, dur, size, crop, zoom
        fd = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{SRC}/{n}.mp4']))
        avail = fd - tin - 0.05
        self.k = speed or max(1.0, dur / avail)              # làm chậm nếu clip ngắn
        assert self.k <= 2.6, (n, self.k)
        self.p = None; self.last = None; self.fi = 0
    def open(self):
        vf = []
        if self.crop: vf.append(f'crop={self.crop}')
        vf += [f'setpts={self.k}*PTS', f'fps={FPS}', f'scale={self.size[0]}:{self.size[1]}:flags=bicubic']
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.tin), '-i', f'{SRC}/{self.n}.mp4', '-an', '-vf', ','.join(vf),
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    def get(self, lt):                                       # lt: thời gian cục bộ trong shot
        if self.p is None: self.open()
        want = int(lt * FPS)
        while self.fi <= want:
            b = self.p.stdout.read(self.size[0] * self.size[1] * 3)
            if len(b) < self.size[0] * self.size[1] * 3: break
            self.last = np.frombuffer(b, np.uint8).reshape(self.size[1], self.size[0], 3); self.fi += 1
        fr = self.last
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * min(1, lt / max(self.dur, 0.1))
        if abs(z - 1) > 1e-3:
            h, w = fr.shape[:2]; cw, chh = w / z, h / z
            M = np.float32([[z, 0, -(w - cw) / 2 * z], [0, z, -(h - chh) / 2 * z]])
            fr = cv2.warpAffine(fr, M, (w, h), flags=cv2.INTER_LINEAR)
        return fr
    def close(self):
        if self.p: self.p.stdout.close(); self.p.kill(); self.p = None


LAND = {5: 100, 6: 120, 7: 120, 4: 60, 9: 120, 10: 120}      # hàng bắt đầu crop 420 trong vùng 1080x608
PANEL_H, PANEL_Y = 330, (400, 745, 1090)

class Trip:
    """3 khung source ngang xếp dọc trên nền xanh + tiêu đề champagne."""
    def __init__(self, ns, title, dur):
        self.dur = dur; self.title = title
        self.cl = [Clip(n, 0.2, dur, size=(W, PANEL_H), crop=f'1080:{PANEL_H}:0:{656 + LAND[n] + 45}', zoom=(1.0, 1.04)) for n in ns]
        y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.45) / H) ** 2)
        k = np.clip(1 - r * 1.5, 0, 1)[..., None]
        self.bg = np.clip(np.array(GREEN) * (0.78 + 0.38 * k), 0, 255).astype(np.uint8)
        f = FT(PF, 76); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
        tw = d0.textlength(title, font=f); im = Image.new('RGBA', (W, 130)); d = ImageDraw.Draw(im)
        d.text(((W - tw) / 2, 10), title, font=f, fill=CHAMP)
        self.tim = im
    def get(self, lt):
        fr = self.bg.copy()
        for j, c in enumerate(self.cl):
            p = ease((lt - 0.12 - j * 0.16) / 0.55)
            if p <= 0: continue
            pan = c.get(lt)
            dx = int((1 - p) * (W if j % 2 == 0 else -W) * 0.35)
            y0 = PANEL_Y[j]
            a = p
            src = np.roll(pan, 0, axis=1)
            x0, x1 = max(0, dx), min(W, W + dx)
            seg = pan[:, x0 - dx:x1 - dx]
            fr[y0:y0 + PANEL_H, x0:x1] = (fr[y0:y0 + PANEL_H, x0:x1] * (1 - a) + seg * a).astype(np.uint8)
        im = Image.fromarray(fr).convert('RGBA'); d = ImageDraw.Draw(im)
        # đường champagne mảnh giữa các khung
        pr = ease((lt - 0.5) / 0.6)
        for j in range(3):
            yb = PANEL_Y[j] + PANEL_H + 10
            if j < 2 and pr > 0:
                L = int(W * 0.5 * pr); d.line((W / 2 - L / 2, yb, W / 2 + L / 2, yb), fill=CHAMP + (255,), width=3)
        pt = ease((lt - 0.05) / 0.6)
        if pt > 0:
            t2 = self.tim.copy(); t2.putalpha(t2.getchannel('A').point(lambda v: int(v * pt)))
            im.alpha_composite(t2, (0, 245 + int(24 * (1 - pt))))
            L = int(220 * pt); d.line((W / 2 - L / 2, 372, W / 2 + L / 2, 372), fill=CHAMP + (255,), width=3)
        return np.array(im.convert('RGB'))
    def close(self):
        for c in self.cl: c.close()


# shot list: (thời gian gốc bắt đầu, source | ('trip', [..], tiêu đề), in-point)
PLAN = [
    (11.97, 14, 0.0), (14.60, 29, 0.0), (16.60, 30, 0.6),
    (18.75, 19, 0.0), (21.00, 20, 0.0),
    (24.43, 24, 0.0), (26.60, 21, 0.3, 1470), (28.80, 22, 0.3),
    (31.00, ('trip', [5, 6, 7], 'HỌC HỎI & ĐỔI MỚI'), 0),
    (36.97, 23, 0.0), (38.90, 30, 0.0),
    (41.00, 18, 0.0), (43.50, 25, 0.0), (46.00, 26, 0.0),
    (49.97, 13, 0.0), (53.21, ('trip', [9, 4, 10], 'DÁM THAY ĐỔI'), 0),
    (57.80, 15, 0.0),
    (60.40, 1, 0.0), (63.27, 2, 0.3), (65.40, 12, 0.0),
    (67.33, 18, 1.0), (69.90, 28, 0.0),
    (73.93, 11, 0.0), (77.13, 16, 0.0), (79.20, 17, 0.2), (80.87, 13, 1.2), (84.70, 21, 3.6, 1470),
    (94.12, 22, 3.2), (96.61, 23, 2.0), (99.10, 25, 0.3),
    (101.57, 14, 2.4), (104.10, 12, 0.2),
]
SHOTS = []
for j, (t, s, tin, *sy) in enumerate(PLAN):
    a0 = m(t); a1 = m(PLAN[j + 1][0]) if j + 1 < len(PLAN) else BLACK[1]
    if j == 0: a0 = BLACK[0]
    SHOTS.append([a0, a1, s, tin, sy[0] if sy else None])
XF = 0.28                                   # crossfade giữa các shot

# hook: cắt nhanh, ưu tiên áo đỏ
HOOK = [(32, 0.4), (13, 0.5), (30, 0.3), (21, 1.2), (20, 2.4), (14, 0.8), (11, 1.0), (32, 2.5), (28, 0.5), (12, 0.3)]
HK = HOOK_END / len(HOOK)

def make(sh, dur):
    s, tin = sh
    if isinstance(s, tuple): return Trip(s[1], s[2], dur)
    return Clip(s, tin, dur)

# ------------------------------------------------------------ hook text & tag
def gold_text(t, f, track=0):
    d0 = ImageDraw.Draw(Image.new('L', (8, 8))); asc, desc = f.getmetrics()
    tw = int(sum(d0.textlength(c, font=f) for c in t) + track * (len(t) - 1)) + 20; th = asc + desc + 20
    m = Image.new('L', (tw, th)); d = ImageDraw.Draw(m); x = 10
    for c in t: d.text((x, 10), c, font=f, fill=255); x += d0.textlength(c, font=f) + track
    yy = np.linspace(0, 1, th)[:, None]
    top, mid, bot = np.array([246, 226, 168]), np.array(CHAMP), np.array([150, 112, 52])
    g = np.where(yy < 0.5, top + (mid - top) * (yy / 0.5), mid + (bot - mid) * ((yy - 0.5) / 0.5))
    rgb = np.broadcast_to(g.reshape(th, 1, 3), (th, tw, 3)).astype(np.uint8)
    o = Image.fromarray(rgb).convert('RGBA'); o.putalpha(m)
    sh = Image.new('RGBA', (tw + 40, th + 40), (2, 28, 22, 0)); a = Image.new('L', sh.size); a.paste(m, (20, 26))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.75)))
    sh.alpha_composite(o, (20, 20)); return sh

def hook_layer():
    im = Image.new('RGBA', (W, H))
    # gradient xanh trên + dưới đồng bộ màu (mặt các shot hook nằm dưới y≈850)
    yy = np.arange(H)[:, None].astype(np.float32)
    g = np.where(yy < 600, 0.94, np.clip(1 - (yy - 600) / 420, 0, 1) ** 1.2 * 0.94) + np.clip((yy - 1380) / 540, 0, 1) ** 1.4 * 0.8
    g = np.broadcast_to(np.clip(g, 0, 1), (H, W))
    band = np.dstack([np.full((H, W), c, np.uint8) for c in GREEN] + [(g * 255).astype(np.uint8)])
    im.alpha_composite(Image.fromarray(band, 'RGBA'))
    def place(o, y):
        if o.width - 40 > 900: o = o.resize((int(o.width * 920 / (o.width - 40)), int(o.height * 920 / (o.width - 40))), Image.LANCZOS)
        im.alpha_composite(o, (int((W - o.width) / 2), y)); return o
    place(gold_text('Phía sau một', FT('PlayfairVN-600i.ttf', 92)), 235)
    place(gold_text('CUỘC THI', FT(PF, 168)), 325)
    place(gold_text('GIÁO VIÊN', FT(PF, 168)), 500)
    q = gold_text('LÀ ĐIỀU GÌ?', FT(PF, 72), track=6); o = place(q, 692)
    d = ImageDraw.Draw(im); cy = 692 + o.height / 2 - 4; x0 = (W - o.width) / 2 + 14; x1 = (W + o.width) / 2 - 14
    d.line((max(90, x0 - 150), cy, x0 - 4, cy), fill=CHAMP + (255,), width=3); d.line((x1 + 4, cy, min(W - 90, x1 + 150), cy), fill=CHAMP + (255,), width=3)
    return im
HOOKIMG = hook_layer()
HSHIFT = 320

class TagLine:
    def __init__(self, txt, font, col, cy, t0, step=0.07, dur=0.55):
        self.cy, self.t0, self.step, self.dur = cy, t0, step, dur
        d0 = ImageDraw.Draw(Image.new('L', (8, 8))); self.sp = d0.textlength(' ', font=font)
        asc, desc = font.getmetrics(); self.h = asc + desc + 14; self.words = []
        for w in txt.split(' '):
            ww = int(d0.textlength(w, font=font)) + 8
            im = Image.new('RGBA', (ww, self.h)); d = ImageDraw.Draw(im)
            d.text((4, 7), w, font=font, fill=col)
            self.words.append(im)
        self.total = sum(w.width for w in self.words) + self.sp * (len(self.words) - 1)
    def draw(self, im, t, fade=1.0):
        x = W / 2 - self.total / 2; top = int(self.cy - self.h / 2)
        for i, w in enumerate(self.words):
            p = ease((t - self.t0 - i * self.step) / self.dur)
            if p > 0:
                off = int(self.h * 0.9 * (1 - p)); vis = self.h - off
                if vis > 0:
                    piece = w.crop((0, 0, w.width, vis)).copy()
                    al = min(1, p * 1.6) * fade
                    if al < 1: piece.putalpha(piece.getchannel('A').point(lambda v: int(v * al)))
                    im.alpha_composite(piece, (int(x), top + off))
            x += w.width + self.sp

TY = 1300                                   # tâm thẻ, 1/3 dưới khung (mặt y≈660–820)
RED = (0xB8, 0x1C, 0x18)
T0 = TAG[0] + 0.3
CW, CHH = 680, 214                          # thẻ nhỏ gọn, sang trọng
TAGL = [TagLine('Cô Nguyễn Kim Phượng', FT(PF, 50), CREAM, TY - 50, T0, step=0.09, dur=0.6),
        TagLine('THẠC SỸ TÂM LÝ', FT(BB, 25), CHAMP, TY + 22, T0 + 0.4, step=0.05),
        TagLine('Nhà sáng lập Hệ thống Trường Mầm Non Candles Kids', FT(BS, 20), CREAM, TY + 62, T0 + 0.55, step=0.025)]

def diamond(d, cx, cy, r, col):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=col)

def tag_layer(t):
    im = Image.new('RGBA', (W, H)); fade = 1 - ease_io((t - (TAG[1] - 0.35)) / 0.35)
    pg = ease((t - TAG[0]) / 0.5)
    if pg > 0:
        a = pg * fade; cw = int(CW * (0.9 + 0.1 * pg)); x0 = (W - cw) // 2; y0 = TY - CHH // 2 + int(14 * (1 - pg))
        x1, y1 = x0 + cw, y0 + CHH
        sh = Image.new('L', (W, H)); ImageDraw.Draw(sh).rectangle((x0, y0 + 8, x1, y1 + 8), fill=int(120 * a))
        dark = Image.new('RGBA', (W, H), (30, 4, 4, 255)); dark.putalpha(sh.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(dark)
        card = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(card)
        d.rectangle((x0, y0, x1, y1), fill=RED + (int(238 * a),))
        C = CHAMP + (int(255 * a),); Cs = CHAMP + (int(150 * a),)
        d.rectangle((x0, y0, x1, y1), outline=C, width=2)                    # viền ngoài mảnh
        d.rectangle((x0 + 9, y0 + 9, x1 - 9, y1 - 9), outline=Cs, width=1)    # viền trong chỉ mảnh
        L = 26                                                                # góc trang trí
        for cx, cy, sx, sy in [(x0 + 9, y0 + 9, 1, 1), (x1 - 9, y0 + 9, -1, 1), (x0 + 9, y1 - 9, 1, -1), (x1 - 9, y1 - 9, -1, -1)]:
            d.line((cx, cy, cx + sx * L, cy), fill=C, width=3); d.line((cx, cy, cx, cy + sy * L), fill=C, width=3)
        diamond(d, W // 2, y0, 6, C); diamond(d, W // 2, y1, 6, C)            # điểm nhấn giữa cạnh
        im.alpha_composite(card)
    for l in TAGL: l.draw(im, t, fade)
    pr = ease((t - T0 - 0.3) / 0.6) * fade
    if pr > 0:
        d = ImageDraw.Draw(im); L = int(150 * pr); yy = TY - 6; C = CHAMP + (int(255 * fade),)
        d.line((W / 2 - 12 - L, yy, W / 2 - 12, yy), fill=C, width=1); d.line((W / 2 + 12, yy, W / 2 + 12 + L, yy), fill=C, width=1)
        diamond(d, W // 2, yy, 5, C)
    return im

# ------------------------------------------------------------ dựng khung hình
def aroll_reader():
    flt = (f"[0:v]trim=0:{CUT[0]},setpts=PTS-STARTPTS[a];[0:v]trim={CUT[1]}:{ORIG_DUR},setpts=PTS-STARTPTS[b];"
           f"[a][b]concat=n=2:v=1:a=0,fps={FPS}[v]")
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', S + '/dl/thoai.mp4', '-filter_complex', flt, '-map', '[v]',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    return p

_yy = np.arange(H)[:, None].astype(np.float32)
_g = np.clip((_yy - 1050) / 870, 0, 1) ** 1.5 * 0.6
BOTTOM = Image.fromarray(np.dstack([np.full((H, W), c, np.uint8) for c in GREEN] + [np.broadcast_to(_g * 255, (H, W)).astype(np.uint8)]), 'RGBA')

def comp(base, layer):
    if layer is None: return base
    im = Image.fromarray(base).convert('RGBA'); im.alpha_composite(layer); return np.array(im.convert('RGB'))

def sub_at(t):
    for k, (a0, a1, _) in enumerate(SUBS):
        if a0 <= t < a1:
            p = ease((t - a0) / 0.14); return k, p
    return None, 0

def in_trip(t):
    for a0, a1, s, _, sy in SHOTS:
        if a0 <= t < a1: return 1515 if isinstance(s, tuple) else sy
    return None

def render(out, t0, t1, frames=None):
    N0 = int(round(t0 * FPS)); N1 = N0 + 1 if frames else int(round((t1 or DUR) * FPS))
    fsz = W * H * 3
    if N0 == 0: ar = aroll_reader()
    else:
        o = t0 if t0 <= CUT[0] else t0 + CL
        ar = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(o), '-i', S + '/dl/thoai.mp4', '-vf', f'fps={FPS}',
                               '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    live = {}
    if frames is None:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    base = None
    for fi in range(N0, N1):
        t = fi / FPS
        b = ar.stdout.read(fsz)
        if len(b) == fsz: base = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        fr = base
        if t < HOOK_END:
            k = int(t / HK); lt = t - k * HK
            key = ('h', k)
            if key not in live:
                live[key] = Clip(HOOK[k][0], HOOK[k][1], HK, zoom=(1.12, 1.0))
            for kk in [x for x in live if x[0] == 'h' and x[1] < k]: live.pop(kk).close()
            fr = live[key].get(lt)
            sf = np.empty_like(fr); sf[:] = np.array(GREEN, np.uint8) * 0.8; sf[HSHIFT:] = fr[:-HSHIFT]; fr = sf   # đẩy hình xuống, chừa đầu khung cho chữ hook
            if t > HOOK_END - 0.12:              # nháy về A-roll
                a = (t - (HOOK_END - 0.12)) / 0.12; fr = (fr * (1 - a) + base * a).astype(np.uint8)
        else:
            for kk in [x for x in live if isinstance(x, tuple)]: live.pop(kk).close()
        act = [(j, sh) for j, sh in enumerate(SHOTS) if sh[0] - (XF if j else 0.0) <= t < sh[1] + (0.0 if j < len(SHOTS) - 1 else XF)]
        if act:
            layers = []
            for j, sh in act:
                if j not in live: live[j] = make((sh[2], sh[3]), sh[1] - sh[0] + XF)
                lt = t - sh[0] + (XF if j else 0)
                layers.append((j, live[j].get(max(0, lt))))
            img = layers[0][1]
            if len(layers) > 1:                                  # crossfade shot trước → shot sau
                j2, im2 = layers[1]; a = ease_io((t - (SHOTS[j2][0] - XF)) / XF); img = (img * (1 - a) + im2 * a).astype(np.uint8)
            j0 = act[0][0]
            if j0 == 0 and t < SHOTS[0][0]:                       # A-roll → B-roll
                a = ease_io((t - (SHOTS[0][0] - XF)) / XF); img = (base * (1 - a) + img * a).astype(np.uint8)
            if act[-1][0] == len(SHOTS) - 1 and t >= SHOTS[-1][1]:   # B-roll → A-roll
                a = ease_io((t - SHOTS[-1][1]) / XF); img = (img * (1 - a) + base * a).astype(np.uint8)
            fr = img
        for j in [x for x in live if isinstance(x, int)]:
            if t > SHOTS[j][1] + XF + 0.05: live.pop(j).close()
        # lớp chữ
        lay = None
        if t < HOOK_END:
            lay = HOOKIMG
        elif TAG[0] <= t < TAG[1]:
            lay = tag_layer(t)
        else:
            k, p = sub_at(t)
            if k is not None:
                si = SUBIMG[k]; lay = Image.new('RGBA', (W, H))
                cy = in_trip(t) or 1250
                y = int(cy - si.height / 2 + 14 * (1 - p))
                s2 = si if p >= 1 else si.copy()
                if p < 1: s2.putalpha(si.getchannel('A').point(lambda v: int(v * p)))
                lay.alpha_composite(s2, (0, y))
        if t >= HOOK_END:
            if lay is None: lay = BOTTOM
            else: l2 = BOTTOM.copy(); l2.alpha_composite(lay); lay = l2
        fr = comp(np.ascontiguousarray(fr), lay)
        if frames is not None:
            Image.fromarray(fr).save(f'{out}_{t:06.2f}.jpg', quality=88)
        else:
            enc.stdin.write(fr.tobytes())
        if fi % 300 == 0: print(f'{t:.1f}/{DUR}', flush=True)
    for c in live.values(): c.close()
    ar.kill()
    if frames is None: enc.stdin.close(); enc.wait()

# ------------------------------------------------------------ âm thanh
def audio(out):
    w = wave.open(S + '/voice.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    i0, i1 = int(CUT[0] * SR), int(CUT[1] * SR); f = int(0.03 * SR)
    x = a[:i0].copy(); y = a[i1:].copy(); r = np.linspace(0, 1, f)[:, None]
    x[-f:] *= 1 - r; y[:f] *= r
    v = np.concatenate([x, y])
    rng = np.random.default_rng(3)
    def swish(d=0.45, g=0.10):
        n = int(d * SR); z = rng.standard_normal(n)
        spec = np.fft.rfft(z); fr = np.fft.rfftfreq(n, 1 / SR); spec *= np.exp(-((fr - 2500) / 2200) ** 2); z = np.fft.irfft(spec, n)
        env = np.sin(np.linspace(0, np.pi, n)) ** 2; z = z * env; z /= np.abs(z).max(); return np.stack([z, z], 1) * g
    def chime(g=0.09):
        n = int(1.6 * SR); tt = np.arange(n) / SR; z = np.zeros(n)
        for fq, amp in [(1046.5, 1), (1568, 0.5), (2093, 0.3), (2637, 0.15)]: z += amp * np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 3.2)
        z *= np.minimum(1, tt / 0.005); z /= np.abs(z).max(); return np.stack([z, z * 0.95], 1) * g
    def thump(g=0.12):
        n = int(0.35 * SR); tt = np.arange(n) / SR; z = np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 14)
        return np.stack([z, z], 1) * g
    def add(sig, t):
        s = int(t * SR); e = min(len(v), s + len(sig)); v[s:e] += sig[:e - s]
    add(thump(0.16), 0.0); add(swish(0.4, 0.08), 0.0)
    for k in range(1, len(HOOK)): add(swish(0.18, 0.035), k * HK - 0.06)
    add(swish(0.4, 0.06), HOOK_END - 0.2); add(chime(0.07), TAG[0] + 0.1)
    for a0, a1, s, _, _ in SHOTS:
        if isinstance(s, tuple): add(swish(0.5, 0.07), a0 - 0.25)
    v = np.clip(v, -1, 1)
    o = wave.open(out, 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((v * 32767).astype(np.int16).tobytes()); o.close()

if __name__ == '__main__':
    print('DUR', DUR, 'BLACK', BLACK, 'subs', len(SUBS))
    if A.mock is not None:
        for t in A.mock: render(A.out, t, t + 0.5 / FPS, frames=[t])
    else:
        render(A.out + '.v.mp4', 0, None); audio(A.out + '.a.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A.out + '.v.mp4', '-i', A.out + '.a.wav', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k',
                        '-shortest', '-movflags', '+faststart', A.out], check=True)
        print('done', A.out)
