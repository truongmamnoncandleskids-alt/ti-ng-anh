# Mẫu tham chiếu v13 (mẫu 1 Sân khấu 3 khung + hook collage polaroid; v2: sub vàng viền xanh + từ khóa khung đỏ) — import v12build cho helper.
"""Dựng 'Vì sao Candles Kids Got Talent được tổ chức hàng năm' — EDIT PAGE SẾP, mẫu 1 (Sân khấu 3 khung) + hook 3 (collage polaroid).
Hook 0–3s: nền xanh + chữ vàng ánh kim + 5 polaroid tiết mục (video chạy) tung ra → cô Phượng + tag tên xanh 1/3 dưới (3.05–8.05) →
B-roll (cắt dọc 9:16 hoặc 3 khung + tiêu đề champagne) + phụ đề kem viền xanh, highlight khung xanh chữ champagne → cô kết → outro.
"""
import os, re, sys, json, math, wave, subprocess, argparse, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.argv, _argv = ['x', '/dev/null'], sys.argv
spec = importlib.util.spec_from_file_location('b', '/tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/tools/v12build.py')
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
sys.argv = _argv

S = '/tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/v13'
W, H, FPS, SR = 1080, 1920, 30, 48000
GREEN, CHAMP, CREAM, CHAR = b.GREEN, b.CHAMP, b.CREAM, b.CHAR
FT, BX, BB, PF, PI = b.FT, b.BX, b.BB, b.PF, b.PI
ease, ease_io, back = b.ease, b.ease_io, b.back
SRC = lambda n: f'{S}/dl/src/{n}.mp4'

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--mock', nargs='*', type=float)
A = ap.parse_args() if __name__ == '__main__' else None

DUR = 103.0
HOOK_END = 3.0
TAG = (3.05, 8.05)
GAP = (9.367, 95.533)                         # đoạn đen trong file thoại → phủ kín bằng B-roll

# ------------------------------------------------------------ phụ đề
words = [x for s in json.load(open(S + '/words.json')) for x in s['words']]
I0 = 36                                       # "Đó cũng chính là…" (sau tag tên)
CH = [  # '/' xuống dòng, {…} highlight, số = số từ transcript khi chữ đã sửa chính tả
    ('Đó cũng chính là',), ('{lý do} vì sao',), ('{năm nào} cô Phượng',), ('cũng {duy trì} cuộc thi',), ('{Candles Kids} / {Got Talent.}', 3),
    ('Với cô Phượng,',), ('đây {không đơn thuần}',), ('là một {sân chơi}',), ('để tìm kiếm',), ('những em bé / có {tài năng nổi bật},',),
    ('mà là {cơ hội}',), ('để mỗi đứa trẻ',), ('{khám phá} và {thể hiện}',), ('những {khả năng riêng} / của mình.',),
    ('Cô Phượng tin rằng',), ('mỗi em bé đều có',), ('một {thế mạnh riêng}.',),
    ('Có con yêu thích / {nghệ thuật},',), ('có con có khả năng / {ngôn ngữ},',), ('Có con lại thể hiện',), ('{tự tin} bản thân / trước {đám đông}.',),
    ('Điều mà chúng tôi / mong muốn',), ('không phải là / tất cả các con',), ('đều {giống nhau},',), ('mà là mỗi con',),
    ('đều được trao {cơ hội}',), ('để {phát triển} / {thế mạnh}',), ('của {chính mình}.',),
    ('Tại {Candles Kids},', 2), ('chúng tôi luôn hướng đến',), ('một {mục tiêu lớn hơn}',), ('việc trang bị / {kiến thức} cho trẻ.',),
    ('Đó là nuôi dưỡng / {nội lực}:',), ('{sự tự tin}, / {khả năng sáng tạo}',), ('và những / {giá trị tốt đẹp}',), ('bên trong / của mỗi đứa trẻ.',),
    ('Và {Got Talent}', 3), ('chính là một trong / những {hoạt động}',), ('giúp chúng tôi',), ('{hiện thực hóa}',), ('{định hướng giáo dục} ấy.',),
    ('Cô Phượng không mong',), ('tất cả các con đều',), ('trở thành những / {nghệ sĩ tài năng}.',),
    ('Cô Phượng chỉ mong',), ('mỗi đứa trẻ',), ('khi bước ra / từ {Candles Kids}', 5), ('sẽ có {niềm tin} / vào bản thân,',),
    ('biết mình / {có giá trị}',), ('và đủ {tự tin}',), ('bước vào một / {thế giới rộng lớn} phía trước.',),
    ('Bởi vì tại / {Candles Kids},', 5), ('chúng tôi không tìm kiếm',), ('một {ngôi sao duy nhất}.',),
    ('Chúng tôi / {không so sánh},',), ('{không áp đặt},',), ('không bắt trẻ / phải {giống nhau}.',),
    ('Chúng tôi muốn / mỗi đứa trẻ',), ('đều có cơ hội / {tỏa sáng}',), ('theo {cách riêng} / của mình.',),
    ('Chúng tôi không tìm kiếm',), ('một {ngôi sao duy nhất},',), ('mà chúng tôi mong muốn',), ('mỗi đứa trẻ / đều có {cơ hội}',),
    ('{tỏa sáng}',), ('theo {cách riêng} / của mình.',),
]
CH = [(re.sub(r'\}([.,?!:]+)', r'\1}', c[0]),) + tuple(c[1:]) for c in CH]
def plain(t): return t.replace('/', ' ').replace('{', '').replace('}', '')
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
assert SUBS[0][0] > TAG[1] - 0.05

def sub_cream(txt, fs0=74):                   # phụ đề mặc định skill: kem viền xanh, highlight khung xanh chữ champagne
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    def rows_for(f):
        rows = []
        for l in txt.split('/'):
            segs = [(p[1:-1], True) if p.startswith('{') else (p, False) for p in re.split(r'(\{[^}]*\})', l.strip()) if p]
            rows.append((segs, sum(d0.textlength(t, font=f) + (28 if h else 0) for t, h in segs)))
        return rows
    fs = fs0; f = FT(BX, fs); rows = rows_for(f)
    while max(w for _, w in rows) > 900 and fs > 54: fs -= 2; f = FT(BX, fs); rows = rows_for(f)
    lh = int(fs * 1.38); im = Image.new('RGBA', (W, lh * len(rows) + 30)); d = ImageDraw.Draw(im)
    for r, (segs, wd) in enumerate(rows):
        x = (W - wd) / 2; y = 12 + r * lh
        for t, h in segs:
            tw = d0.textlength(t, font=f)
            if h:
                d.rounded_rectangle((x, y - 2, x + tw + 28, y + fs * 1.22), 12, fill=GREEN + (245,)); d.text((x + 14, y), t, font=f, fill=CHAMP); x += tw + 28
            else:
                d.text((x, y), t, font=f, fill=CREAM, stroke_width=8, stroke_fill=GREEN); x += tw
    sh = im.getchannel('A').filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.35))
    out = Image.new('RGBA', im.size); s2 = Image.new('RGBA', im.size, (0, 0, 0, 255)); s2.putalpha(sh); out.alpha_composite(s2, (0, 3)); out.alpha_composite(im)
    return out
def sub_gold(txt, fs0=74):                    # v2: chữ VÀNG ánh kim viền xanh, không highlight
    lines = [re.sub(r'\s+', ' ', plain(l)).strip() for l in txt.split('/')]
    d0 = ImageDraw.Draw(Image.new('L', (8, 8))); fs = fs0; f = FT(BX, fs)
    while max(d0.textlength(l, font=f) for l in lines) > 900 and fs > 54: fs -= 2; f = FT(BX, fs)
    lh = int(fs * 1.36); Hh = lh * len(lines) + 30
    st = Image.new('RGBA', (W, Hh)); ds = ImageDraw.Draw(st); m = Image.new('L', (W, Hh)); dm = ImageDraw.Draw(m)
    for r, l in enumerate(lines):
        x = (W - d0.textlength(l, font=f)) / 2; y = 12 + r * lh
        ds.text((x, y), l, font=f, fill=GREEN, stroke_width=9, stroke_fill=GREEN); dm.text((x, y), l, font=f, fill=255)
    g = np.zeros((Hh, 3), np.float32)
    for r in range(len(lines)):
        y0 = 12 + r * lh + fs * 0.18; y1 = 12 + r * lh + fs * 1.15
        for yy in range(Hh):
            if y0 - fs * 0.3 <= yy <= y1 + fs * 0.3:
                u = min(1, max(0, (yy - y0) / (y1 - y0)))
                g[yy] = np.array([252, 236, 180]) * (1 - u) + np.array([214, 172, 86]) * u if u > 0.5 or True else 0
    gold = Image.fromarray(np.broadcast_to(g[:, None, :], (Hh, W, 3)).astype(np.uint8)).convert('RGBA'); gold.putalpha(m)
    sh = st.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.4))
    out = Image.new('RGBA', st.size); s2 = Image.new('RGBA', st.size, (0, 0, 0, 255)); s2.putalpha(sh)
    out.alpha_composite(s2, (0, 4)); out.alpha_composite(st); out.alpha_composite(gold); return out
SUBIMG = [sub_gold(t) for _, _, t in SUBS]

RED = (184, 28, 24)                           # đỏ đậm #b81c18
def kw_red(txt):                              # từ khóa phía trên: khung đỏ, chữ trắng IN HOA
    txt = txt.rstrip('.,!?:').upper(); d0 = ImageDraw.Draw(Image.new('L', (8, 8))); fs = 66; f = FT(BX, fs)
    while d0.textlength(txt, font=f) + 70 > 900 and fs > 40: fs -= 2; f = FT(BX, fs)
    tw = d0.textlength(txt, font=f); w = int(tw + 70); h = int(fs * 1.6)
    im = Image.new('RGBA', (w + 30, h + 34))
    sh = Image.new('L', im.size); ImageDraw.Draw(sh).rounded_rectangle((15, 22, w + 15, h + 22), 18, fill=150)
    s2 = Image.new('RGBA', im.size, (40, 0, 0, 255)); s2.putalpha(sh.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(s2)
    d = ImageDraw.Draw(im); d.rounded_rectangle((15, 12, w + 15, h + 12), 18, fill=RED + (255,))
    d.text((15 + 35, 12 + (h - fs * 1.24) / 2), txt, font=f, fill=(255, 255, 255))
    return im
KW_SKIP = {'le9'}                             # mặt bé sát mép trên → không hiện từ khóa
KW_FIX = {'Candles Kids': 'Candles Kids Got Talent'}
KW = []
for a0, a1, t in SUBS:
    m_ = re.search(r'\{([^}]*)\}', t)
    if not m_: continue
    k = m_.group(1).rstrip('.,!?:'); k = KW_FIX.get(k, k) if 'Got Talent' in t else k
    if 'Got Talent' in t and k == 'Candles Kids Got Talent' and KW and KW[-1][2] == k.upper(): continue
    if KW and KW[-1][2] == k.upper() and a0 - KW[-1][1] < 0.3: KW[-1][1] = a1; continue
    KW.append([a0, a1, k.upper(), None])

# ------------------------------------------------------------ nguồn video
def fdur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

class Clip:
    """Đọc source ngang qua ffmpeg (crop/scale trong vf), làm chậm nếu cần (k ≤ 2.6), Ken Burns 1.0→1.06."""
    def __init__(self, n, tin, dur, vf, size, zoom=(1.0, 1.06)):
        self.n, self.tin, self.dur, self.vf, self.size, self.zoom = n, tin, dur, vf, size, zoom
        avail = fdur(SRC(n)) - tin - 0.05; self.k = max(1.0, dur / avail); assert self.k <= 2.6, (n, self.k)
        self.p = None; self.last = None; self.fi = 0
    def open(self):
        vf = [f'setpts={self.k}*PTS', f'fps={FPS}'] + self.vf + [f'scale={self.size[0]}:{self.size[1]}:flags=bicubic']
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

CW = 608                                      # bề ngang cắt dọc 9:16 từ khung 1920x1080
def x0_of(cx): return int(min(max(0, 1920 * cx - CW / 2), 1920 - CW))
def full_clip(n, tin, dur, cx): return Clip(n, tin, dur, [f'crop={CW}:1080:{x0_of(cx)}:0'], (W, H))

def _rad(k0=0.78, k1=0.38, cy=0.45):
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * cy) / H) ** 2)
    return np.clip(np.array(GREEN) * (k0 + k1 * np.clip(1 - r * 1.5, 0, 1)[..., None]), 0, 255).astype(np.uint8)
TBG = _rad()

class Trip:
    """3 khung ngang xếp dọc trên nền xanh + tiêu đề champagne Playfair (mẫu 5b skill). Khung trượt vào lần lượt."""
    PH, PY = 330, (400, 745, 1090)
    def __init__(self, items, title, dur):
        self.dur = dur; self.cy = [c for _, _, c in items]
        self.cl = [Clip(n, tin, min(dur, 2.5 * (fdur(SRC(n)) - tin - 0.05)), [], (W, 608), zoom=(1.0, 1.05)) for n, tin, _ in items]   # clip quá ngắn: chậm tối đa 2.5× rồi giữ khung cuối
        im = Image.fromarray(TBG).convert('RGBA'); d = ImageDraw.Draw(im); fs = 72; f = FT(PF, fs)
        while d.textlength(title, font=f) > 900: fs -= 2; f = FT(PF, fs)
        o = b.gold_text(title, f); im.alpha_composite(o, (int((W - o.width) / 2), 224 + (72 - fs) // 2))
        d.line((W / 2 - 110, 382, W / 2 + 110, 382), fill=CHAMP + (255,), width=3)
        b.diamond(d, W / 2, 382, 6, CHAMP + (255,))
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
        for yb in (self.PY[0] + self.PH + 7, self.PY[1] + self.PH + 7):
            fr[yb - 1:yb + 2, W // 4:3 * W // 4] = CHAMP
        return fr
    def close(self):
        for c in self.cl: c.close()

# ------------------------------------------------------------ kế hoạch cảnh (mỗi source dùng 1 lần trong thân video)
# (bắt đầu, source | ('T', [(src, in, tâm y khung)…], tiêu đề), in-point)
PLAN = [
    (9.30, ('T', [('le2', 0.0, 0.45), ('le34', 0.3, 0.40), ('le10', 0.3, 0.42)], 'CANDLES KIDS GOT TALENT'), 0),
    (14.86, 'le3', 0.2), (17.46, 'le22', 0.5), (20.78, 'le1', 0.2), (23.30, 'le13', 0.3),
    (25.70, ('T', [('le23', 0.3, 0.42), ('le27', 0.3, 0.45), ('le24', 0.3, 0.30)], 'MỖI CON MỘT THẾ MẠNH'), 0),
    (29.44, 'le6', 0.2), (31.95, 'le21', 0.5), (34.70, 'le18', 0.3), (37.46, 'le9', 0.2), (40.14, 'le31', 0.2),
    (42.76, 'le25', 0.0), (45.38, 'le20', 0.2), (48.52, 'le12', 0.0),
    (51.86, ('T', [('le19', 0.3, 0.45), ('le26', 0.3, 0.45), ('le28', 0.3, 0.40)], 'NUÔI DƯỠNG NỘI LỰC'), 0),
    (56.40, 'le33', 0.2),
    (59.42, ('T', [('le5', 0.2, 0.40), ('le8', 0.2, 0.50), ('le15', 0.2, 0.45)], 'ĐỊNH HƯỚNG GIÁO DỤC'), 0),
    (63.48, 'le4', 0.2), (67.04, 'le17', 0.2), (70.60, 'le29', 0.0), (74.14, 'le7', 0.0), (77.70, 'le11', 0.2),
    (81.26, 'le14', 0.2), (84.82, 'le16', 0.2), (88.38, 'le30', 0.0), (91.94, 'le32', 0.0),
]
SHOT_END = 95.60
XF = 0.35

# tâm cắt dọc theo mặt bé (haar) — cache
CXP = S + '/cx.json'
CX = json.load(open(CXP)) if os.path.exists(CXP) else {}
CX_FIX = {'le3': 0.55, 'le22': 0.5, 'le1': 0.45, 'le13': 0.48, 'le6': 0.48, 'le21': 0.74, 'le18': 0.40, 'le9': 0.40, 'le31': 0.59, 'le25': 0.53,
          'le20': 0.58, 'le12': 0.5, 'le33': 0.46, 'le4': 0.5, 'le17': 0.36, 'le29': 0.72, 'le7': 0.58, 'le11': 0.5, 'le14': 0.58, 'le16': 0.5,
          'le30': 0.48, 'le32': 0.5}           # tâm bé (xem bảng source), haar chỉ tham khảo
_haar = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
def faces_of(n, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC(n), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3); g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    return [tuple(int(v) for v in f) for f in _haar.detectMultiScale(g, 1.1, 6, minSize=(60, 60))]
for _, s, tin in PLAN:
    if isinstance(s, str) and s not in CX:
        fs = faces_of(s, tin + 0.8)
        CX[s] = {'faces': fs, 'cx': (max(fs, key=lambda f: f[2])[0] + max(fs, key=lambda f: f[2])[2] / 2) / 1920 if fs else 0.5}
json.dump(CX, open(CXP, 'w'))
def cx_of(n): return CX_FIX.get(n, CX[n]['cx'])
SUBY_FIX = {'le30': 1500, 'le3': 1520, 'le22': 1520, 'le1': 1520, 'le13': 1520, 'le18': 1520, 'le12': 1520, 'le4': 1560, 'le17': 1520,
            'le7': 1520, 'le11': 1560, 'le14': 1520, 'le16': 1520, 'le32': 1520}   # soát từng câu: sub không che mặt người
def sub_y_full(n):                            # sub mặc định y≈1250; né mặt bé
    return SUBY_FIX.get(n, 1250)

SHOTS = []
for j, (t, s, tin) in enumerate(PLAN):
    a1 = PLAN[j + 1][0] if j + 1 < len(PLAN) else SHOT_END
    SHOTS.append([t, a1, s, tin, 1530 if isinstance(s, tuple) else sub_y_full(s)])

def make(sh):
    t0, t1, s, tin, _ = sh; dur = t1 - t0 + 2 * XF
    if isinstance(s, tuple): return Trip(s[1], s[2], dur)
    return full_clip(s, tin, dur, cx_of(s))

# ------------------------------------------------------------ hook: collage polaroid
CARDS = [('le7', 0.2, 0.50, -7, (250, 1140)), ('le23', 0.3, 0.47, 5, (820, 1110)), ('le29', 0.2, 0.66, -3, (540, 1300)),
         ('le27', 0.3, 0.42, 8, (240, 1560)), ('le30', 0.2, 0.48, -6, (840, 1560))]
CPW, CPH = 300, 400
def hook_bg():
    im = Image.fromarray(_rad(0.62, 0.5, 0.40)).convert('RGBA')
    def place(o, y, cap=920):
        if o.width - 40 > cap: o = o.resize((int(o.width * cap / (o.width - 40)), int(o.height * cap / (o.width - 40))), Image.LANCZOS)
        im.alpha_composite(o, (int((W - o.width) / 2), y)); return o
    y = 220
    place(b.gold_text('Vì sao năm nào', FT(PI, 86)), y)
    place(b.gold_text('CANDLES KIDS', FT(PF, 150)), y + 94)
    place(b.gold_text('GOT TALENT', FT(PF, 176)), y + 252)
    q = place(b.gold_text('CŨNG ĐƯỢC TỔ CHỨC?', FT(PF, 62), track=5), y + 476)
    d = ImageDraw.Draw(im); cy = y + 476 + q.height / 2 - 4; x0 = (W - q.width) / 2 + 14; x1 = (W + q.width) / 2 - 14
    d.line((max(90, x0 - 130), cy, x0 - 4, cy), fill=CHAMP + (255,), width=3); d.line((x1 + 4, cy, min(W - 90, x1 + 130), cy), fill=CHAMP + (255,), width=3)
    return im
HOOKBG = hook_bg()
CARD_T = [0.0 + 0.2 * k for k in range(5)]    # thời điểm từng polaroid tung ra
def hook_clips():
    out = []
    for n, tin, cx, _, _ in CARDS:
        sw = 506; x0 = int(min(max(0, 1920 * cx - sw / 2), 1920 - sw))
        out.append(Clip(n, tin, HOOK_END + 0.2, [f'crop={sw}:675:{x0}:169'], (CPW, CPH), zoom=(1.0, 1.04)))
    return out
_cshadow = {}
def hook_frame(t, clips):
    im = HOOKBG.copy()
    for k, ((n, tin, cx, ang, (px, py)), c) in enumerate(zip(CARDS, clips)):
        p = (t - CARD_T[k]) / 0.45
        if p <= 0: continue
        card = Image.new('RGBA', (CPW + 30, CPH + 70), (252, 251, 247, 255)); card.paste(Image.fromarray(c.get(t)), (15, 15))
        a = ang + 18 * (1 - ease(p)) * (1 if k % 2 else -1)
        r = card.rotate(a, resample=Image.BICUBIC, expand=True)
        sc = 0.55 + 0.45 * back(p)
        if abs(sc - 1) > 1e-3: r = r.resize((max(1, int(r.width * sc)), max(1, int(r.height * sc))), Image.BILINEAR)
        al = min(1, p * 3)
        sh = Image.new('RGBA', r.size, (0, 15, 10, 0)); sh.putalpha(r.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55 * al)))
        if al < 1: r.putalpha(r.getchannel('A').point(lambda v: int(v * al)))
        dy = int(90 * (1 - ease(p)))
        im.alpha_composite(sh, (px - r.width // 2 + 8, py - r.height // 2 + 14 + dy)); im.alpha_composite(r, (px - r.width // 2, py - r.height // 2 + dy))
    return np.array(im.convert('RGB'))

b.KW = KW; b.KWIMG = [kw_red(k) for _, _, k, _ in KW]; b.KW_Y = 236

# ------------------------------------------------------------ tag tên (mẫu xanh chốt, 1/3 dưới, căn trái)
b.TTOP = 1190
for l, dy in zip(b.TAGL, (52, 118, 172)): l.cy = b.TTOP + dy
b.TAG = TAG

_yy = np.arange(H)[:, None].astype(np.float32)
_g = np.clip((_yy - 1080) / 840, 0, 1) ** 1.5 * 0.55
BOTTOM = Image.fromarray(np.dstack([np.full((H, W), c, np.uint8) for c in GREEN] + [np.broadcast_to(_g * 255, (H, W)).astype(np.uint8)]), 'RGBA')

def sub_at(t):
    for k, (a0, a1, _) in enumerate(SUBS):
        if a0 <= t < a1: return k, ease((t - a0) / 0.14)
    return None, 0
def shot_y(t):
    for sh in SHOTS:
        if sh[0] <= t < sh[1]: return sh[4]
    return 1290                                # cảnh cô Phượng: dưới cằm, trên thân

def _nz(z): return re.sub(r'[^\w ]', '', z.lower()).split()
def _kw_shown(t): return not any(sh[0] - 0.05 <= t < sh[1] and (isinstance(sh[2], tuple) or sh[2] in KW_SKIP) for sh in SHOTS)
SUBHIDE = set()                               # sub trùng hoàn toàn từ khóa (đang hiện) → bỏ sub đoạn đó
for k, (a0, a1, txt) in enumerate(SUBS):
    if any(x[0] <= a0 + 0.01 < x[1] and _nz(x[2]) == _nz(plain(txt)) for x in KW) and _kw_shown((a0 + a1) / 2): SUBHIDE.add(k)
print('bỏ sub:', [plain(SUBS[k][2]) for k in sorted(SUBHIDE)])

def render(out, t0, t1, frames=None):
    N0 = int(round(t0 * FPS)); N1 = N0 + 1 if frames else int(round((t1 or DUR) * FPS))
    fsz = W * H * 3; nread = 0
    ar = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', S + '/dl/thoai.mp4', '-vf', f'fps={FPS}',
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    if frames is None:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    live = {}; hclips = None; base = None
    for fi in range(N0, N1):
        t = fi / FPS
        target = int(round((t - t0) * FPS))
        while nread <= target:
            bb = ar.stdout.read(fsz); nread += 1
            if len(bb) == fsz: base = np.frombuffer(bb, np.uint8).reshape(H, W, 3)
        fr = base
        if t < HOOK_END:
            if hclips is None: hclips = hook_clips()
            fr = hook_frame(t, hclips)
            if t > HOOK_END - 0.2:
                a = ease_io((t - (HOOK_END - 0.2)) / 0.2); fr = (fr * (1 - a) + base * a).astype(np.uint8)
        elif hclips:
            for c in hclips: c.close()
            hclips = []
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
            in_trip = any(sh[0] - 0.05 <= t < sh[1] and (isinstance(sh[2], tuple) or sh[2] in KW_SKIP) for sh in SHOTS)
            if not (TAG[0] <= t < TAG[1]) and not in_trip: b.kw_layer(t, im)
            if TAG[0] <= t < TAG[1]: b.tag_layer(t, im)
            else:
                k, p = sub_at(t)
                if k is not None and k not in SUBHIDE:
                    si = SUBIMG[k]; cy = shot_y((SUBS[k][0] + SUBS[k][1]) / 2)   # vị trí theo cảnh chiếm phần lớn câu
                    y = int(cy - si.height / 2 + 14 * (1 - p))
                    s2 = si if p >= 1 else si.copy()
                    if p < 1: s2.putalpha(si.getchannel('A').point(lambda v: int(v * p)))
                    im.alpha_composite(s2, (0, y))
        fr = np.array(im.convert('RGB'))
        if frames is not None: Image.fromarray(fr).save(f'{out}_{t:06.2f}.jpg', quality=88)
        else: enc.stdin.write(fr.tobytes())
        if fi % 300 == 0: print(f'{t:.1f}/{DUR}', flush=True)
    for c in list(live.values()) + (hclips or []): c.close()
    ar.kill()
    if frames is None: enc.stdin.close(); enc.wait()

# ------------------------------------------------------------ âm thanh: giọng nguyên + SFX
def audio(out):
    w = wave.open(S + '/voice.wav'); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    v = v[:int(DUR * SR)].copy()
    rng = np.random.default_rng(3)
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
    def shutter(g=0.06):
        n = int(0.09 * SR); tt = np.arange(n) / SR; z = rng.standard_normal(n) * np.exp(-tt * 70)
        spec = np.fft.rfft(z); fq = np.fft.rfftfreq(n, 1 / SR); spec *= (fq > 1500); z = np.fft.irfft(spec, n); z /= np.abs(z).max()
        return np.stack([z, z], 1) * g
    def add(sig, t):
        s = int(t * SR)
        if s < 0: sig = sig[-s:]; s = 0
        e = min(len(v), s + len(sig)); v[s:e] += sig[:e - s]
    add(thump(0.16), 0.0); add(swish(0.4, 0.07), 0.0)
    for k in range(len(CARDS)): add(swish(0.22, 0.035), CARD_T[k]); add(shutter(0.05), CARD_T[k] + 0.25)
    add(swish(0.4, 0.06), HOOK_END - 0.25); add(chime(0.07), TAG[0] + 0.1)
    for j, (a0, a1, s, *_) in enumerate(SHOTS):
        add(swish(0.45, 0.04 if j == 0 else 0.03), a0 - 0.3)
        if isinstance(s, tuple):
            for q in range(3): add(tick(0.03), a0 + 0.05 + q * 0.16 + 0.3)
    add(swish(0.45, 0.04), SHOT_END - 0.1)
    KEYS = ('Got Talent.', 'thế mạnh riêng', 'nội lực', 'hiện thực hóa', 'nghệ sĩ tài năng', 'ngôi sao duy nhất.', 'tỏa sáng}')
    for a0, a1, txt in SUBS:
        if any(k in txt for k in KEYS): add(bell(0.03), a0 + 0.02)
    v = np.clip(v, -1, 1)
    o = wave.open(out, 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((v * 32767).astype(np.int16).tobytes()); o.close()

if __name__ == '__main__':
    print('DUR', DUR, 'subs', len(SUBS), 'shots', len(SHOTS))
    if A.mock is not None:
        for t in A.mock: render(A.out, t, t + 0.5 / FPS, frames=[t])
    else:
        render(A.out + '.v.mp4', 0, None); audio(A.out + '.a.wav')
        print('done', A.out)
