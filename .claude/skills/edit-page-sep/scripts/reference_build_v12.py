# Mẫu tham khảo: video "Tại sao tháng nào Candles Kids cũng tổ chức dã ngoại" (polaroid, sub trơn cố định dưới, từ khóa vàng kiểu hook, tag phía trên 5s, hook dịch riêng từng cảnh, RampClip, chèn clip bé nói giữ tiếng).
"""Dựng 'Tại sao tháng nào Candles Kids cũng tổ chức dã ngoại' — EDIT PAGE SẾP.
Hook 0–3s (cắt nhanh + text hook vàng, không sub) → tag tên phía trên (mẫu xanh đã chốt) →
B-roll + sub ĐEN TRẮNG (chữ trắng viền đen, highlight hộp trắng chữ đen, icon nơi chốn/thời gian) →
source ngang dựng thành cặp polaroid + chú thích ngày. Nhạc nền + SFX, outro chung.
"""
import os, re, sys, json, math, wave, subprocess, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = '/tmp/claude-0/-home-user-ti-ng-anh/9542c17e-cb34-5d17-a014-ef07d01df708/scratchpad/v12'
K = '/home/user/ti-ng-anh/.claude/skills/edit-page-sep'
W, H, FPS, SR = 1080, 1920, 30, 48000
GREEN, CHAMP, CREAM, CHAR = (6, 75, 61), (198, 164, 91), (244, 240, 230), (38, 49, 45)
WHITE, BLACK_ = (255, 255, 255), (0, 0, 0)
FT = lambda n, s: ImageFont.truetype(f'{K}/assets/fonts/{n}', s)
BX, BB, BS, PF, PI = 'BeVietnamPro-ExtraBold.ttf', 'BeVietnamPro-Bold.ttf', 'BeVietnamPro-SemiBold.ttf', 'PlayfairVN-800.ttf', 'PlayfairVN-600i.ttf'
SRCMAP = {k: S + '/' + v for k, v in json.load(open(S + '/srcmap.json')).items()}
ROT = {'L05', 'L06', 'L07'}                   # quay ngang → xoay 90° thành dọc

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--mock', nargs='*', type=float)
A = ap.parse_args() if __name__ == '__main__' else None

ORIG_DUR = 137.485
# clip bé nói giữ nguyên tiếng, chèn vào giữa thoại: (thời điểm gốc, source, in, out, phụ đề, tâm y sub)
INS = [(51.05, 'B03', 1.22, 2.80, 'Các bạn {vui lắm}!', 1400),
       (69.15, 'B01', 0.00, 2.42, 'Hôm nay {Candles Kids} / đi ra ngoài!', 1480),
       (137.30, 'B02', 0.45, 2.66, 'Tạm biệt / {tất cả mọi người}!', 1400)]
def ms(t): return t + sum(b1 - b0 for at, _, b0, b1, *_ in INS if at <= t + 1e-6)   # mốc bắt đầu
def me(t): return t + sum(b1 - b0 for at, _, b0, b1, *_ in INS if at < t - 1e-6)    # mốc kết thúc
def inv(tn):
    o = tn
    for at, _, b0, b1, *_ in INS:
        ns, d = me(at), b1 - b0
        if tn >= ns + d: o -= d
        elif tn >= ns: return at
    return o
DUR = round(ORIG_DUR + sum(b1 - b0 for _, _, b0, b1, *_ in INS), 3)
BLACK = (16.70, me(126.217))
HOOK_END = 3.0
TAG = (3.05, 8.05)

def ease(p):
    p = min(1, max(0, p)); return 1 - (1 - p) ** 4
def ease_io(p):
    p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def back(p):
    p = min(1, max(0, p)); c = 1.4; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

# ------------------------------------------------------------ icon (vẽ bằng PIL, supersample)
def icon(kind, D, bg=BLACK_, fg=WHITE):
    s = 4; n = D * s; im = Image.new('RGBA', (n, n)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, n - 1, n - 1), fill=bg + (255,)); d.ellipse((s * 3, s * 3, n - 1 - s * 3, n - 1 - s * 3), outline=fg + (255,), width=s * 2)
    c = n / 2; u = n / 100; Wt = fg + (255,); Bk = bg + (255,)
    if kind == 'pin':
        d.ellipse((c - 20 * u, 22 * u, c + 20 * u, 62 * u), fill=Wt); d.polygon([(c - 17 * u, 50 * u), (c + 17 * u, 50 * u), (c, 80 * u)], fill=Wt)
        d.ellipse((c - 8 * u, 34 * u, c + 8 * u, 50 * u), fill=Bk)
    elif kind == 'cal':
        d.rounded_rectangle((26 * u, 30 * u, 74 * u, 74 * u), 5 * u, fill=Wt); d.rectangle((26 * u, 30 * u, 74 * u, 42 * u), fill=Wt)
        d.rectangle((29 * u, 44 * u, 71 * u, 71 * u), fill=Bk)
        for i in range(3):
            for j in range(2): d.rectangle((33 * u + i * 13 * u, 49 * u + j * 11 * u, 41 * u + i * 13 * u, 56 * u + j * 11 * u), fill=Wt)
        d.rounded_rectangle((35 * u, 22 * u, 41 * u, 36 * u), 2 * u, fill=Wt); d.rounded_rectangle((59 * u, 22 * u, 65 * u, 36 * u), 2 * u, fill=Wt)
    elif kind == 'clock':
        d.ellipse((24 * u, 24 * u, 76 * u, 76 * u), outline=Wt, width=int(6 * u)); d.line((c, c, c, 34 * u), fill=Wt, width=int(6 * u)); d.line((c, c, 63 * u, 58 * u), fill=Wt, width=int(6 * u))
    elif kind == 'bus':
        d.rounded_rectangle((24 * u, 26 * u, 76 * u, 70 * u), 8 * u, fill=Wt)
        d.rectangle((30 * u, 33 * u, 70 * u, 49 * u), fill=Bk); d.line((c, 33 * u, c, 49 * u), fill=Wt, width=int(3 * u))
        d.ellipse((30 * u, 64 * u, 42 * u, 76 * u), fill=Wt, outline=Bk, width=int(3 * u)); d.ellipse((58 * u, 64 * u, 70 * u, 76 * u), fill=Wt, outline=Bk, width=int(3 * u))
        d.rectangle((30 * u, 56 * u, 36 * u, 60 * u), fill=Bk); d.rectangle((64 * u, 56 * u, 70 * u, 60 * u), fill=Bk)
    elif kind == 'shield':
        d.polygon([(c, 20 * u), (76 * u, 30 * u), (74 * u, 55 * u), (c, 82 * u), (26 * u, 55 * u), (24 * u, 30 * u)], fill=Wt)
        d.line([(38 * u, 50 * u), (47 * u, 60 * u), (63 * u, 40 * u)], fill=Bk, width=int(7 * u), joint='curve')
    elif kind == 'globe':
        r = 28 * u; d.ellipse((c - r, c - r, c + r, c + r), outline=Wt, width=int(5 * u))
        d.ellipse((c - 12 * u, c - r, c + 12 * u, c + r), outline=Wt, width=int(4 * u)); d.line((c, c - r, c, c + r), fill=Wt, width=int(4 * u))
        d.line((c - r, c, c + r, c), fill=Wt, width=int(4 * u)); d.line((c - 24 * u, c - 13 * u, c + 24 * u, c - 13 * u), fill=Wt, width=int(3 * u)); d.line((c - 24 * u, c + 13 * u, c + 24 * u, c + 13 * u), fill=Wt, width=int(3 * u))
    elif kind == 'bowl':
        d.pieslice((22 * u, 30 * u, 78 * u, 78 * u), 0, 180, fill=Wt); d.rectangle((40 * u, 72 * u, 60 * u, 76 * u), fill=Wt)
        for x in (38, 50, 62): d.arc((x * u - 5 * u, 22 * u, x * u + 5 * u, 34 * u), 90, 270, fill=Wt, width=int(3 * u)); d.arc((x * u - 5 * u, 32 * u, x * u + 5 * u, 44 * u), 270, 90, fill=Wt, width=int(3 * u))
    elif kind == 'book':
        d.polygon([(c, 34 * u), (22 * u, 28 * u), (22 * u, 70 * u), (c, 76 * u)], fill=Wt); d.polygon([(c, 34 * u), (78 * u, 28 * u), (78 * u, 70 * u), (c, 76 * u)], fill=Wt)
        d.line((c, 34 * u, c, 76 * u), fill=Bk, width=int(3 * u))
    elif kind == 'star':
        pts = [(c + (30 if i % 2 == 0 else 13) * u * math.sin(i * math.pi / 5), c + 3 * u - (30 if i % 2 == 0 else 13) * u * math.cos(i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=Wt)
    elif kind == 'heart':
        d.ellipse((24 * u, 28 * u, 52 * u, 56 * u), fill=Wt); d.ellipse((48 * u, 28 * u, 76 * u, 56 * u), fill=Wt); d.polygon([(26 * u, 47 * u), (74 * u, 47 * u), (c, 78 * u)], fill=Wt)
    elif kind == 'school':
        d.polygon([(c, 20 * u), (78 * u, 42 * u), (22 * u, 42 * u)], fill=Wt); d.rectangle((28 * u, 42 * u, 72 * u, 76 * u), fill=Wt)
        d.rectangle((44 * u, 56 * u, 56 * u, 76 * u), fill=Bk); d.ellipse((45 * u, 28 * u, 55 * u, 38 * u), fill=Bk)
    return im.resize((D, D), Image.LANCZOS)

# ------------------------------------------------------------ phụ đề (đen trắng)
words = [x for s in json.load(open(S + '/words.json')) for x in s['words']]
I0 = 23                                     # "Và đặc biệt quan trọng là…" (sau tag tên)
CH = [  # '/' xuống dòng, {…} highlight, [icon] icon tròn, số = số từ transcript nếu khác
    ('Và đặc biệt / {quan trọng} là',), ('có những [pin]{địa điểm}',), ('[cal]{hàng năm} trường',), ('cho các con {quay lại}.',),
    ('Và {sự thật} là',), ('đằng sau / mỗi [bus]{chuyến đi}',), ('có nhiều điều',), ('mà có thể / {ba mẹ chưa biết}.',),
    ('{Thứ nhất},',), ('chúng tôi muốn các con',), ('được {nhìn thấy}',), ('những {kiến thức} / được học [cal]{trong tháng}',),
    ('bằng chính / {đôi mắt} của mình.',), ('Thay vì / chỉ nghe cô kể',), ('về {cây cối}, {con vật}',), ('hay [globe]{thế giới xung quanh}.',),
    ('Các con được',), ('{tận mắt quan sát},', 3), ('{chạm vào}, {khám phá}',), ('và đặt những câu hỏi / của riêng mình.',),
    ('Với chúng tôi,',), ('đó là cách',), ('để {kiến thức}',), ('không chỉ nằm / trên các [book]{trang sách}',),
    ('hay trong / lời giảng của cô',), ('mà trở thành những / {trải nghiệm thực tế}',), ('của trẻ.',),
    ('Còn việc có những / [pin]{địa điểm} được {lặp lại},',), ('cô Phượng nghĩ',), ('đây là một điều / {rất thú vị}.',),
    ('Với {người lớn},',), ('một nơi đã đi rồi',), ('có thể sẽ / trở nên {nhàm chán}.',), ('Nhưng với {trẻ nhỏ}',),
    ('thì {không như vậy}.',), ('Bởi [cal]{mỗi năm},',), ('các con {lớn lên},',), ('{tư duy} và khả năng / {nhận thức}',),
    ('của các con / cũng {phát triển hơn}.',), ('Cùng một [pin]{địa điểm},',), ('cùng một {sự vật},',), ('nhưng ở {mỗi độ tuổi},',),
    ('các con lại có',), ('những {khám phá}',), ('và {cách suy nghĩ} / khác nhau.',), ('Đó cũng là lý do',),
    ('chúng ta có thể thấy',), ('một em bé ngồi / {khám phá} một món đồ',), ('[clock]{hàng giờ}',), ('mà {không biết chán}.',),
    ('Và có một điều nữa,',), ('khi các con / {ra ngoài}',), ('khỏi khuôn viên / của [school]{trường},',), ('{trách nhiệm} của giáo viên', 4),
    ('cũng {lớn hơn rất nhiều}.',), ('Các cô phải / {quan sát} kỹ hơn,',), ('{bao quát} tốt hơn',), ('và luôn đặt / [shield]{sự an toàn} của trẻ',),
    ('lên {hàng đầu}.',), ('Để có một [bus]{chuyến đi}',), ('tưởng chừng / rất đơn giản như vậy,',), ('nhưng mà / {ban giám hiệu}',),
    ('và {đội ngũ}',), ('đã phải chuẩn bị / {rất nhiều}.',), ('Từ [pin]{khảo sát địa điểm},',), ('làm việc với / {đơn vị tổ chức tour},',),
    ('lựa chọn, bố trí / {nhân sự} cho phù hợp,',), ('[bus]{phương tiện},',), ('đến chuẩn bị [bowl]{đồ ăn},',), ('những {đồ dùng} quan trọng',),
    ('phải mang theo / cho các con',), ('và những {phương án} / cần thiết cho các con.',), ('Bởi {định hướng}',), ('của {Candles Kids}',),
    ('không chỉ là đào tạo',), ('những {em bé ngoan} / trong [book]{lớp học}',), ('mà chúng tôi / mong muốn nuôi dưỡng',),
    ('những em bé / {tự tin, bản lĩnh}',), ('và có khả năng / {thích nghi}', 5), ('với [globe]{thế giới xung quanh}.',),
    ('Chúng tôi muốn các con',), ('không chỉ / {tự tin, bản lĩnh}',), ('ở trong [book]{lớp học},',), ('trong ngôi trường / của mình',),
    ('mà còn {tự tin}',), ('khi {bước ra} / [globe]{thế giới rộng lớn}',), ('bên ngoài.',), ('Bởi vì [globe]{thế giới}',),
    ('chính là / một [book]{lớp học lớn}.',), ('Và {mỗi trải nghiệm}',), ('đều có thể trở thành',), ('một [star]{bài học quý giá}',),
    ('cho trẻ.',), ('Tại {Candles Kids},',), ('chúng tôi không chỉ',), ('cho các con / đi {dã ngoại}',), ('là chỉ để {vui chơi}',),
    ('mà là để cho các con',), ('được {sống}, được {trải nghiệm},',), ('được {phát triển}',), ('và được {học hỏi}',),
    ('từ những điều / {thực tế}.',),
]
CH = [(re.sub(r'\}([.,?!]+)', r'\1}', c[0]),) + tuple(c[1:]) for c in CH]
def plain(t): return re.sub(r'\[\w+\]', '', t).replace('/', ' ').replace('{', '').replace('}', '')
SUBS = []; i = I0
for c in CH:
    txt = c[0]; n = c[1] if len(c) > 1 else len(plain(txt).split())
    ws = words[i:i + n]; i += n
    if os.environ.get('CHK'):
        nz = lambda z: re.sub(r'[^\w ]', '', z.lower())
        a1 = nz(plain(txt)).split(); b1 = nz(' '.join(x['w'] for x in ws)).split()
        if a1 != b1: print('MISMATCH', a1, b1)
    SUBS.append([ms(ws[0]['s']) - 0.05, me(ws[-1]['e']), txt])
assert i == len(words), (i, len(words))
for at, key, b0, b1, txt, _ in INS:
    SUBS.append([me(at) + 0.05, me(at) + (b1 - b0) - 0.02, re.sub(r'\}([.,?!]+)', r'\1}', txt)])
SUBS.sort(key=lambda x: x[0])
for k in range(len(SUBS) - 1):
    if SUBS[k + 1][0] - SUBS[k][1] < 0.7: SUBS[k][1] = SUBS[k + 1][0]
    else: SUBS[k][1] += 0.25
SUBS[-1][1] += 0.3
SUBS = [x for x in SUBS if x[0] >= TAG[1] - 0.05]          # không chạy sub khi tag tên đang hiện
assert SUBS[0][0] > TAG[1] - 0.05, SUBS[0]

def render_sub(txt, fs0=76):
    lines = [l.strip() for l in txt.split('/')]
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    def parse(l):
        out = []
        for part in re.split(r'(\{[^}]*\}|\[\w+\])', l):
            if not part: continue
            if part.startswith('{'): out.append(('h', part[1:-1]))
            elif part.startswith('['): out.append(('i', part[1:-1]))
            else: out.append(('t', part))
        return out
    def width(segs, f, fs):
        return sum(d0.textlength(t, font=f) + 30 if k == 'h' else (int(fs * 1.08) + 12 if k == 'i' else d0.textlength(t, font=f)) for k, t in segs)
    fs = fs0; f = FT(BX, fs); rows = [parse(l) for l in lines]
    while max(width(r, f, fs) for r in rows) > 900 and fs > 52: fs -= 2; f = FT(BX, fs)
    lh = int(fs * 1.40); im = Image.new('RGBA', (W, lh * len(rows) + 30)); d = ImageDraw.Draw(im)
    for r, segs in enumerate(rows):
        x = (W - width(segs, f, fs)) / 2; y = 12 + r * lh
        for k, t in segs:
            if k == 'h':
                tw = d0.textlength(t, font=f)
                d.rounded_rectangle((x, y - 2, x + tw + 30, y + fs * 1.24), 14, fill=WHITE + (250,), outline=BLACK_ + (255,), width=3)
                d.text((x + 15, y), t, font=f, fill=BLACK_); x += tw + 30
            elif k == 'i':
                D = int(fs * 1.08); im.alpha_composite(icon(t, D), (int(x), int(y + fs * 0.62 - D / 2 + 2))); x += D + 12
            else:
                d.text((x, y), t, font=f, fill=WHITE, stroke_width=8, stroke_fill=BLACK_); x += d0.textlength(t, font=f)
    sh = im.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.45))
    out = Image.new('RGBA', im.size); shadow = Image.new('RGBA', im.size, (0, 0, 0, 255)); shadow.putalpha(sh)
    out.alpha_composite(shadow, (0, 4)); out.alpha_composite(im); return out
SUBF = FT(BX, 64)
def render_plain(txt):                      # phụ đề chạy tự nhiên: trắng viền đen, không highlight, cố định phía dưới
    lines = [re.sub(r'\s+', ' ', plain(l)).strip() for l in txt.split('/')]
    d0 = ImageDraw.Draw(Image.new('L', (8, 8))); fs = 64; f = SUBF
    while max(d0.textlength(l, font=f) for l in lines) > 900 and fs > 48: fs -= 2; f = FT(BX, fs)
    lh = int(fs * 1.34); im = Image.new('RGBA', (W, lh * len(lines) + 30)); d = ImageDraw.Draw(im)
    for r, l in enumerate(lines):
        d.text(((W - d0.textlength(l, font=f)) / 2, 12 + r * lh), l, font=f, fill=WHITE, stroke_width=7, stroke_fill=BLACK_)
    sh = im.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.45))
    out = Image.new('RGBA', im.size); shadow = Image.new('RGBA', im.size, (0, 0, 0, 255)); shadow.putalpha(sh)
    out.alpha_composite(shadow, (0, 4)); out.alpha_composite(im); return out
SUBIMG = [render_plain(t) for _, _, t in SUBS]
SUB_Y = 1515

# từ khóa nhảy lên phía trên (hộp trắng chữ đen IN HOA + icon nơi chốn/thời gian)
def kw_img_box(txt, ic):
    txt = txt.rstrip('.,!?').upper(); d0 = ImageDraw.Draw(Image.new('L', (8, 8))); fs = 62; f = FT(BX, fs)
    D = int(fs * 1.15) if ic else 0; gap = 16 if ic else 0
    while d0.textlength(txt, font=f) + D + gap + 64 > 900 and fs > 40: fs -= 2; f = FT(BX, fs); D = int(fs * 1.15) if ic else 0
    tw = d0.textlength(txt, font=f); w = int(tw + D + gap + 64); h = int(fs * 1.62)
    im = Image.new('RGBA', (w + 24, h + 28))
    sh = Image.new('L', im.size); ImageDraw.Draw(sh).rounded_rectangle((12, 18, w + 12, h + 18), 22, fill=140)
    s2 = Image.new('RGBA', im.size, (0, 0, 0, 255)); s2.putalpha(sh.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(s2)
    d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, w + 8, h + 8), 22, fill=WHITE + (255,), outline=BLACK_ + (255,), width=4)
    x = 8 + 32
    if ic: im.alpha_composite(icon(ic, D), (int(x), int(8 + (h - D) / 2))); x += D + gap
    d.text((x, 8 + (h - fs * 1.22) / 2), txt, font=f, fill=BLACK_)
    return im
KW = []
for a0, a1, t in SUBS:
    m_ = re.search(r'\[(\w+)\]\{([^}]*)\}', t) or re.search(r'()\{([^}]*)\}', t)
    if not m_: continue
    ic, k = m_.group(1) or None, m_.group(2)
    if KW and KW[-1][2] == k.rstrip('.,!?').upper() and a0 - KW[-1][1] < 0.3: KW[-1][1] = a1; continue
    KW.append([a0, a1, k.rstrip('.,!?').upper(), ic])
KWIMG = None
KW_Y = 232
def kw_layer(t, im):
    for j, (a0, a1, k, ic) in enumerate(KW):
        if a0 <= t < a1:
            p = back((t - a0) / 0.28); al = min(1, (t - a0) / 0.12)
            cont = j + 1 < len(KW) and KW[j + 1][0] - a1 < 0.05
            if not cont: al *= 1 - ease_io((t - (a1 - 0.15)) / 0.15)
            s = KWIMG[j]; dy = int(26 * (1 - ease((t - a0) / 0.4))); al = min(al, ease((t - a0) / 0.35) if not (j and KW[j - 1][1] >= a0 - 0.05) else al)
            s2 = s.copy()
            if al < 1: s2.putalpha(s2.getchannel('A').point(lambda v: int(v * al)))
            im.alpha_composite(s2, (int((W - s2.width) / 2), KW_Y + dy))

# ------------------------------------------------------------ B-roll
def fdur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

class Clip:
    def __init__(self, n, tin, dur, size=(W, H), zoom=(1.0, 1.06)):
        self.n, self.tin, self.dur, self.size, self.zoom = n, tin, dur, size, zoom
        self.path = SRCMAP[n]; avail = fdur(self.path) - tin - 0.05
        self.k = max(1.0, dur / avail); assert self.k <= 2.6, (n, self.k)
        self.p = None; self.last = None; self.fi = 0
    def open(self):
        vf = (['transpose=2'] if self.n in ROT else []) + [f'setpts={self.k}*PTS', f'fps={FPS}', f'scale={self.size[0]}:{self.size[1]}:flags=bicubic']
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.tin), '-i', self.path, '-an', '-vf', ','.join(vf),
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    def get(self, lt):
        if self.p is None: self.open()
        want = int(lt * FPS); nb = self.size[0] * self.size[1] * 3
        while self.fi <= want:
            b = self.p.stdout.read(nb)
            if len(b) < nb: break
            self.last = np.frombuffer(b, np.uint8).reshape(self.size[1], self.size[0], 3); self.fi += 1
        fr = self.last
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * min(1, lt / max(self.dur, 0.1))
        if abs(z - 1) > 1e-3:
            h, w = fr.shape[:2]
            M = np.float32([[z, 0, -(w * z - w) / 2], [0, z, -(h * z - h) / 2]])
            fr = cv2.warpAffine(fr, M, (w, h), flags=cv2.INTER_LINEAR)
        return fr
    def close(self):
        if self.p: self.p.stdout.close(); self.p.kill(); self.p = None

PW, PHh = 660, 371                          # ảnh trong polaroid (16:9)
BRD, CAPH = 22, 92
CARD = (PW + 2 * BRD, PHh + BRD + CAPH)
def _bg():
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.42) / H) ** 2)
    k = np.clip(1 - r * 1.5, 0, 1)[..., None]
    return np.clip(np.array(GREEN) * (0.72 + 0.42 * k), 0, 255).astype(np.uint8)
PBG = None

class Pola:
    """1–2 ảnh polaroid (source ngang) trên nền xanh, rơi nhẹ vào khung + chú thích & ngày."""
    POS = [((532, 690), -2.4), ((550, 1178), 2.0)]
    def __init__(self, items, dur):
        global PBG
        if PBG is None: PBG = _bg()
        self.dur = dur; self.items = items
        self.cl = [Clip(n, tin, dur, size=(PW, PHh), zoom=(1.0, 1.05)) for n, tin, _, _ in items]
        self.caps = []; self.shadows = []
        for j, (n, tin, cap, date) in enumerate(items):
            cp = Image.new('RGBA', (CARD[0], CAPH)); d = ImageDraw.Draw(cp)
            f1 = FT(PI, 38); f2 = FT(BB, 27); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
            d.text((BRD + 6, 18), cap, font=f1, fill=CHAR)
            dw = d0.textlength(date, font=f2); D = 40
            x2 = CARD[0] - BRD - 8 - dw; d.text((x2, 32), date, font=f2, fill=CHAR)
            cp.alpha_composite(icon('cal', D), (int(x2 - D - 10), 26))
            self.caps.append(cp)
            ang = self.POS[j][1]
            m = Image.new('L', (CARD[0] + 80, CARD[1] + 80)); ImageDraw.Draw(m).rectangle((40, 40, 40 + CARD[0], 40 + CARD[1]), fill=255)
            m = m.rotate(ang, resample=Image.BICUBIC, expand=True).filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.55))
            sh = Image.new('RGBA', m.size, (0, 18, 12, 255)); sh.putalpha(m); self.shadows.append(sh)
    def get(self, lt):
        im = Image.fromarray(PBG).convert('RGBA')
        for j, c in enumerate(self.cl):
            p = (lt - 0.10 - j * 0.38) / 0.55
            if p <= 0: continue
            (cx, cy), ang = self.POS[j]
            card = Image.new('RGBA', CARD, (252, 251, 247, 255))
            card.paste(Image.fromarray(c.get(lt)), (BRD, BRD)); card.alpha_composite(self.caps[j], (0, PHh + BRD))
            r = card.rotate(ang, resample=Image.BICUBIC, expand=True)
            sc = 1.18 - 0.18 * ease(p); al = min(1, p * 2.2)
            dy = int(-70 * (1 - ease(p)))
            sh = self.shadows[j]
            if abs(sc - 1) > 1e-3:
                r = r.resize((int(r.width * sc), int(r.height * sc)), Image.BILINEAR)
                sh = sh.resize((int(sh.width * sc), int(sh.height * sc)), Image.BILINEAR)
            if al < 1:
                r.putalpha(r.getchannel('A').point(lambda v: int(v * al))); sh = sh.copy(); sh.putalpha(sh.getchannel('A').point(lambda v: int(v * al)))
            im.alpha_composite(sh, (int(cx - sh.width / 2 + 10), int(cy - sh.height / 2 + 18 + dy)))
            im.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2 + dy)))
        return np.array(im.convert('RGB'))
    def close(self):
        for c in self.cl: c.close()

# shot list: (thời gian bắt đầu, source | ('pola', [(src, in, chú thích, ngày)…]), in-point)
PLAN = [  # mỗi source chỉ dùng 1 lần trong thân video
    (11.19, 'P07', 0.0), (14.73, 'P04', 0.8),   # cảnh cô áo trắng đưa lên đầu
    (16.70, 'P01', 0.3), (19.11, 'L05', 0.5),
    (21.33, ('pola', [('L08', 0.5, 'Tận tay khám phá', 'Tháng 06/2025'), ('L09', 0.3, 'Ngắm khu vườn thú', 'Tháng 06/2025')]), 0),
    (25.53, 'L07', 0.3), (28.49, 'P02', 0.5),
    (30.91, ('pola', [('L10', 0.5, 'Học qua trải nghiệm', 'Tháng 06/2025'), ('L15', 2.0, 'Tự tay làm bánh', 'Tháng 01/2026')]), 0),
    (37.03, 'P44', 1.0),
    (39.91, 'P09', 0.2), (42.57, 'P19', 0.5),
    (44.87, 'P15', 0.3), (48.81, 'P23', 0.2),
    (51.05, 'P30', 1.0), (54.57, 'P32', 1.0),
    (58.05, 'P35', 1.0), (60.67, 'P40', 0.5),
    (62.81, ('pola', [('L18', 0.5, 'Say mê nặn bột', 'Tháng 01/2026'), ('L17', 0.3, 'Lớp học giữa thiên nhiên', 'Tháng 01/2026')]), 0),
    (69.15, 'P06', 0.5),
    (72.71, 'P38', 0.5), (75.03, 'P26', 0.5),
    (78.11, 'P41', 0.3),
    (80.77, 'P05', 0.3), (83.51, 'P12', 0.3),
    (86.99, 'P11', 0.3),
    (90.05, ('pola', [('L12', 0.0, 'Xe đưa đón an toàn', 'Tháng 10/2025'), ('L13', 0.5, 'Cùng nhau lên đường', 'Tháng 10/2025')]), 0),
    (93.51, 'P18', 0.3), (97.43, 'P13', 0.5),
    (99.71, ('pola', [('L11', 0.3, 'Tập trung trước giờ đi', 'Tháng 10/2025'), ('L16', 0.5, 'Không gian học mới', 'Tháng 01/2026')]), 0),
    (104.29, 'P37', 0.3),
    (108.19, ('pola', [('L03', 0.0, 'Thăm các chú bộ đội', 'Tháng 12/2025'), ('L01', 0.0, 'Tham quan vườn rau', 'Tháng 12/2025')]), 0),
    (113.57, 'P14', 0.3), (116.79, 'P24', 0.3),
    (119.29, 'P27', 0.5), (121.55, 'P42', 0.5), (123.59, 'P45', 0.3),
]
SHOTS = []
for j, (t, s, tin) in enumerate(PLAN):
    a1 = me(PLAN[j + 1][0]) if j + 1 < len(PLAN) else BLACK[1]
    SHOTS.append([ms(t), a1, s, tin, None, 0.0])
XF = 0.35
for at, key, b0, b1, txt, sy in INS:                 # cảnh bé nói (có tiếng) — khớp hình với tiếng
    tin = max(0.0, b0 - XF); SHOTS.append([me(at), me(at) + b1 - b0, key, tin, sy, XF - (b0 - tin), 'K'])
SHOTS.sort(key=lambda x: x[0])
XF = 0.35
SUBY_PATH = S + '/suby.json'
SUBY = json.load(open(SUBY_PATH)) if os.path.exists(SUBY_PATH) else {}
SUBY_FIX = {'80.77': 1100, '83.51': 1460, '113.57': 1460, '72.71': 1460, '48.81': 1460, '86.99': 1400, '104.29': 1400, '123.59': 1400, '71.17': 1460}                              # chỉnh tay sau khi xem mock
for sh in SHOTS:
    if len(sh) > 6: continue
    key = f'{inv(sh[0]):.2f}'
    sh[4] = 1490 if isinstance(sh[2], tuple) else SUBY_FIX.get(key, SUBY.get(key, 1250))

HOOK = [('B06', 0.4, 105), ('P31', 0.8, 280), ('B07', 1.0, 380), ('P24', 1.0, 205), ('B04', 1.2, 155), ('P21', 0.5, 155), ('P30', 2.0, 300), ('B05', 1.5, 80), ('P10', 0.5, 205), ('P42', 2.0, 255)]   # (source, in, dịch xuống px: mặt bé ≈ y1180, ngay dưới chữ hook)
HK = HOOK_END / len(HOOK)

class RampClip(Clip):
    """Lấy FULL clip + đường cong tốc độ kiểu CapCut 'Dựng phim' (nhanh–chậm–nhanh) + lùi khung (zoom out, nền mờ)."""
    SC = 0.84
    def __init__(self, n, tin, dur):
        self.n, self.tin, self.dur, self.size, self.zoom = n, tin, dur, (W, H), (1.0, 1.0)
        self.path = SRCMAP[n]; self.L = fdur(self.path) - tin - 0.08
        self.k = 1.0; self.p = None; self.last = None; self.fi = 0
    def open(self):
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.tin), '-i', self.path, '-an', '-vf', f'fps=60,scale={W}:{H}:flags=bicubic',
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    def remap(self, lt):
        u = min(1, max(0, lt / self.dur))
        return (0.35 * u + 2.6 * ((2 * u - 1) ** 3 + 1) / 6) / (0.35 + 2.6 / 3) * self.L
    def get(self, lt):
        if self.p is None: self.open()
        want = int(self.remap(lt) * 60); nb = W * H * 3
        while self.fi <= want:
            b = self.p.stdout.read(nb)
            if len(b) < nb: break
            self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3); self.fi += 1
        fr = self.last
        bg = cv2.resize(cv2.GaussianBlur(cv2.resize(fr, (W // 8, H // 8)), (0, 0), 6), (W, H), interpolation=cv2.INTER_LINEAR)
        bg = (bg.astype(np.float32) * 0.8).astype(np.uint8)
        w2, h2 = int(W * self.SC), int(H * self.SC); sm = cv2.resize(fr, (w2, h2), interpolation=cv2.INTER_AREA)
        x0, y0 = (W - w2) // 2, 40; bg[y0:y0 + h2, x0:x0 + w2] = sm
        return bg

def make(sh, dur):
    s, tin = sh
    if s == 'P07': return RampClip(s, tin, dur)
    if isinstance(s, tuple): return Pola(s[1], dur)
    return Clip(s, tin, dur)

# ------------------------------------------------------------ nhãn địa điểm (sticker)
def sticker(lines):
    f1 = FT(BX, 40); f2 = FT(BB, 30); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    D = 66; w = int(max(d0.textlength(lines[0], font=f1), d0.textlength(lines[1], font=f2) + 42)) + D + 70
    im = Image.new('RGBA', (w + 20, 150)); d = ImageDraw.Draw(im)
    sh = Image.new('L', im.size); ImageDraw.Draw(sh).rounded_rectangle((10, 14, w + 10, 136), 26, fill=150)
    s2 = Image.new('RGBA', im.size, (0, 0, 0, 255)); s2.putalpha(sh.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(s2)
    d.rounded_rectangle((6, 6, w + 6, 128), 26, fill=WHITE + (255,), outline=BLACK_ + (255,), width=3)
    im.alpha_composite(icon('pin', D), (26, 34))
    d.text((26 + D + 20, 20), lines[0], font=f1, fill=BLACK_)
    im.alpha_composite(icon('cal', 32), (26 + D + 20, 80)); d.text((26 + D + 62, 76), lines[1], font=f2, fill=BLACK_)
    return im
STICK = [(ms(40.10), ms(42.45), sticker(['Công viên Văn hóa Đầm Sen', '15.12.2026']), (90, 700))]
def sticker_layer(t, im):
    for a0, a1, s, (x, y) in STICK:
        if a0 <= t < a1:
            p = back((t - a0) / 0.45); fo = 1 - ease_io((t - (a1 - 0.3)) / 0.3)
            sc = max(0.05, 0.6 + 0.4 * p); s2 = s.resize((int(s.width * sc), int(s.height * sc)), Image.BILINEAR)
            al = min(1, (t - a0) / 0.2) * fo
            if al < 1: s2.putalpha(s2.getchannel('A').point(lambda v: int(v * al)))
            im.alpha_composite(s2, (int(x + s.width * (1 - sc) / 2), int(y + s.height * (1 - sc) / 2)))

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

def kw_img(txt, ic):                        # từ khóa vàng ánh kim kiểu hook (Playfair 800) + icon tròn champagne
    o = gold_text(txt, FT(PF, 100), track=2)
    cap = 800 if ic else 900
    if o.width - 40 > cap: o = o.resize((int(o.width * cap / (o.width - 40)), int(o.height * cap / (o.width - 40))), Image.LANCZOS)
    g = Image.new('RGBA', (o.width, o.height + 26)); g.alpha_composite(o)
    dd = ImageDraw.Draw(g); cx = g.width / 2; yl = o.height + 8
    dd.line((cx - 120, yl, cx - 14, yl), fill=CHAMP + (255,), width=3); dd.line((cx + 14, yl, cx + 120, yl), fill=CHAMP + (255,), width=3)
    dd.polygon([(cx, yl - 6), (cx + 6, yl), (cx, yl + 6), (cx - 6, yl)], fill=CHAMP + (255,)); o = g
    if not ic: return o
    D = 84; im = Image.new('RGBA', (o.width + D + 14, max(o.height, D + 40)))
    ico = icon(ic, D, bg=CHAMP, fg=GREEN)
    sh = Image.new('RGBA', (D + 30, D + 30)); a = Image.new('L', sh.size); a.paste(ico.getchannel('A'), (15, 20))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.6))); im.alpha_composite(sh, (5, int((im.height - D) / 2) - 15))
    im.alpha_composite(ico, (20, int((im.height - D) / 2) - 4)); im.alpha_composite(o, (D + 14, int((im.height - o.height) / 2))); return im
KWIMG = [kw_img(k, ic) for _, _, k, ic in KW]
_yt = np.arange(H)[:, None].astype(np.float32)
_gt = np.where(_yt < 400, 0.88, np.clip(1 - (_yt - 400) / 280, 0, 1) ** 1.3 * 0.88)
TOPG = Image.fromarray(np.dstack([np.full((H, W), c, np.uint8) for c in GREEN] + [np.broadcast_to(_gt * 255, (H, W)).astype(np.uint8)]), 'RGBA')
HSHIFT = 500
def hook_layer():
    im = Image.new('RGBA', (W, H))
    yy = np.arange(H)[:, None].astype(np.float32)
    g = np.where(yy < 820, 0.95, np.clip(1 - (yy - 820) / 380, 0, 1) ** 1.2 * 0.95) + np.clip((yy - 1500) / 420, 0, 1) ** 1.4 * 0.75
    g = np.broadcast_to(np.clip(g, 0, 1), (H, W))
    im.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), c, np.uint8) for c in GREEN] + [(g * 255).astype(np.uint8)]), 'RGBA'))
    def place(o, y, cap=920):
        if o.width - 40 > cap: o = o.resize((int(o.width * cap / (o.width - 40)), int(o.height * cap / (o.width - 40))), Image.LANCZOS)
        im.alpha_composite(o, (int((W - o.width) / 2), y)); return o
    place(gold_text('Tại sao tháng nào', FT(PI, 82)), 228)
    place(gold_text('CANDLES KIDS', FT(PF, 150)), 318)
    place(gold_text('CŨNG TỔ CHỨC', FT(PF, 112)), 478)
    place(gold_text('DÃ NGOẠI', FT(PF, 176)), 588)
    q = gold_text('CHO CÁC CON?', FT(PF, 64), track=6); o = place(q, 796)
    d = ImageDraw.Draw(im); cy = 796 + o.height / 2 - 4; x0 = (W - o.width) / 2 + 14; x1 = (W + o.width) / 2 - 14
    d.line((max(90, x0 - 150), cy, x0 - 4, cy), fill=CHAMP + (255,), width=3); d.line((x1 + 4, cy, min(W - 90, x1 + 150), cy), fill=CHAMP + (255,), width=3)
    return im
HOOKIMG = hook_layer()

class TagLine:
    def __init__(self, txt, font, col, cy, t0, step=0.07, dur=0.55, lx=None):
        self.cy, self.t0, self.step, self.dur, self.lx = cy, t0, step, dur, lx
        d0 = ImageDraw.Draw(Image.new('L', (8, 8))); self.sp = d0.textlength(' ', font=font)
        asc, desc = font.getmetrics(); self.h = asc + desc + 14; self.words = []
        for w in txt.split(' '):
            ww = int(d0.textlength(w, font=font)) + 8
            im = Image.new('RGBA', (ww, self.h)); ImageDraw.Draw(im).text((4, 7), w, font=font, fill=col); self.words.append(im)
    def draw(self, im, t, fade=1.0):
        x = self.lx; top = int(self.cy - self.h / 2)
        for i, w in enumerate(self.words):
            p = ease((t - self.t0 - i * self.step) / self.dur)
            if p > 0:
                off = int(self.h * 0.9 * (1 - p)); vis = self.h - off
                if vis > 0:
                    piece = w.crop((0, 0, w.width, vis)).copy(); al = min(1, p * 1.6) * fade
                    if al < 1: piece.putalpha(piece.getchannel('A').point(lambda v: int(v * al)))
                    im.alpha_composite(piece, (int(x), top + off))
            x += w.width + self.sp

TX, TH, TXT_X = 0, 225, 90; TTOP = 252          # tag tên PHÍA TRÊN (trên đầu cô Phượng), mẫu xanh đã chốt
T0 = TAG[0] + 0.25
TAGL = [TagLine('Cô Nguyễn Kim Phượng', FT(PF, 54), CREAM, TTOP + 52, T0, step=0.08, dur=0.55, lx=TXT_X),
        TagLine('THẠC SỸ TÂM LÝ', FT(BB, 25), CHAMP, TTOP + 118, T0 + 0.35, step=0.05, lx=TXT_X + 146),
        TagLine('Nhà sáng lập Hệ thống Mầm non CANDLES KIDS', FT(PI, 30), CREAM, TTOP + 172, T0 + 0.5, step=0.035, lx=TXT_X)]
_xs = np.arange(W)[None, :].astype(np.float32)
_PA = (np.clip(1 - (_xs - 640) / 320, 0, 1) * (_xs >= TX))[0]
def diamond(d, cx, cy, r, col): d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=col)
def tag_layer(t, im):
    fade = 1 - ease_io((t - (TAG[1] - 0.3)) / 0.3); pg = ease((t - TAG[0]) / 0.5)
    if pg > 0:
        reach = TX + (W - TX) * pg
        al = (_PA * np.clip((reach - _xs[0]) / 120, 0, 1) * 240 * fade).astype(np.uint8)
        m = Image.new('L', (W, H)); m.paste(Image.fromarray(np.tile(al, (TH, 1))), (0, TTOP))
        pnl = Image.new('RGBA', (W, H), GREEN + (255,)); pnl.putalpha(m); im.alpha_composite(pnl)
        d = ImageDraw.Draw(im); C = CHAMP + (int(255 * fade),)
        d.line((TXT_X - 30, TTOP + TH / 2 - (TH / 2 - 28) * pg, TXT_X - 30, TTOP + TH / 2 + (TH / 2 - 28) * pg), fill=C, width=3)
        L = int(420 * pg); d.line((TX, TTOP, TX + L, TTOP), fill=C, width=1); d.line((TX, TTOP + TH, TX + L, TTOP + TH), fill=C, width=1)
    for l in TAGL: l.draw(im, t, fade)
    pr = ease((t - T0 - 0.3) / 0.5) * fade
    if pr > 0:
        d = ImageDraw.Draw(im); C = CHAMP + (int(255 * fade),); yy = TTOP + 118
        diamond(d, TXT_X + 8, yy, 5, C); d.line((TXT_X + 20, yy, TXT_X + 20 + int(110 * pr), yy), fill=C, width=1)

# ------------------------------------------------------------ dựng khung hình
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
    return 1250

def render(out, t0, t1, frames=None):
    N0 = int(round(t0 * FPS)); N1 = N0 + 1 if frames else int(round((t1 or DUR) * FPS))
    fsz = W * H * 3
    o0 = inv(t0); nread = 0
    ar = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(o0), '-i', S + '/dl/thoai.mp4', '-vf', f'fps={FPS}',
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    live = {}
    if frames is None:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    base = None
    for fi in range(N0, N1):
        t = fi / FPS
        target = int(round((inv(t) - o0) * FPS))
        while nread <= target:
            b = ar.stdout.read(fsz); nread += 1
            if len(b) == fsz: base = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        fr = base
        if t < HOOK_END:
            k = int(t / HK); lt = t - k * HK; key = ('h', k)
            if key not in live: live[key] = Clip(HOOK[k][0], HOOK[k][1], HK, zoom=(1.12, 1.0))
            for kk in [x for x in live if isinstance(x, tuple) and x[1] < k]: live.pop(kk).close()
            fr = live[key].get(lt)
            sf = np.empty_like(fr); sf[:] = (np.array(GREEN) * 0.8).astype(np.uint8); hs = HOOK[k][2]; sf[hs:] = fr[:H - hs]; fr = sf
            if t > HOOK_END - 0.12:
                a = (t - (HOOK_END - 0.12)) / 0.12; fr = (fr * (1 - a) + base * a).astype(np.uint8)
        else:
            for kk in [x for x in live if isinstance(x, tuple)]: live.pop(kk).close()
        def gap_after(j): return j == len(SHOTS) - 1 or SHOTS[j + 1][0] > SHOTS[j][1] + 0.01
        act = [(j, sh) for j, sh in enumerate(SHOTS) if sh[0] - XF <= t < sh[1] + (XF if gap_after(j) else 0.0)]
        if act:
            layers = []
            for j, sh in act:
                if j not in live: live[j] = make((sh[2], sh[3]), sh[1] - sh[0] + XF)
                layers.append((j, live[j].get(max(0, t - sh[0] + XF - sh[5]))))
            img = layers[0][1]
            if len(layers) > 1:
                j2, im2 = layers[1]; a = ease_io((t - (SHOTS[j2][0] - XF)) / XF); img = (img * (1 - a) + im2 * a).astype(np.uint8)
            if len(layers) == 1:
                j1 = layers[0][0]
                if t < SHOTS[j1][0]:
                    a = ease_io((t - (SHOTS[j1][0] - XF)) / XF); img = (base * (1 - a) + img * a).astype(np.uint8)
                elif t >= SHOTS[j1][1]:
                    a = ease_io((t - SHOTS[j1][1]) / XF); img = (img * (1 - a) + base * a).astype(np.uint8)
            fr = img
        for j in [x for x in live if isinstance(x, int)]:
            if t > SHOTS[j][1] + XF + 0.05: live.pop(j).close()
        im = Image.fromarray(np.ascontiguousarray(fr)).convert('RGBA')
        if t < HOOK_END:
            im.alpha_composite(HOOKIMG)
        else:
            im.alpha_composite(BOTTOM)
            if not (TAG[0] <= t < TAG[1]): im.alpha_composite(TOPG)
            sticker_layer(t, im)
            if not (TAG[0] <= t < TAG[1]): kw_layer(t, im)
            if TAG[0] <= t < TAG[1]: tag_layer(t, im)
            else:
                k, p = sub_at(t)
                if k is not None:
                    si = SUBIMG[k]; cy = SUB_Y
                    y = int(cy - si.height / 2 + 14 * (1 - p))
                    s2 = si if p >= 1 else si.copy()
                    if p < 1: s2.putalpha(si.getchannel('A').point(lambda v: int(v * p)))
                    im.alpha_composite(s2, (0, y))
        fr = np.array(im.convert('RGB'))
        if frames is not None: Image.fromarray(fr).save(f'{out}_{t:06.2f}.jpg', quality=88)
        else: enc.stdin.write(fr.tobytes())
        if fi % 300 == 0: print(f'{t:.1f}/{DUR}', flush=True)
    for c in live.values(): c.close()
    ar.kill()
    if frames is None: enc.stdin.close(); enc.wait()

# ------------------------------------------------------------ âm thanh
def audio(out):
    w = wave.open(S + '/voice.wav'); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    f = int(0.03 * SR); r = np.linspace(0, 1, f)[:, None]
    vr = np.sqrt(np.mean(v[np.abs(v[:, 0]) > 0.02] ** 2)); parts = []; prev = 0
    for at, key, b0, b1, *_ in INS:
        seg = v[int(prev * SR):int(at * SR)].copy()
        if prev > 0: seg[:f] *= r
        seg[-f:] *= 1 - r; parts.append(seg)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(b0), '-t', str(b1 - b0), '-i', SRCMAP[key], '-vn', '-ac', '2', '-ar', str(SR),
                              '-af', 'highpass=f=90', '-f', 's16le', '-'], capture_output=True).stdout
        k = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
        k = np.pad(k, ((0, max(0, int((b1 - b0) * SR) - len(k))), (0, 0)))[:int((b1 - b0) * SR)]
        kr = np.sqrt(np.mean(k[np.abs(k[:, 0]) > 0.02] ** 2)); k *= min(vr / max(kr, 1e-4), 0.95 / max(np.abs(k).max(), 1e-4))
        k[:f] *= r; k[-f:] *= 1 - r; parts.append(k); prev = at
    seg = v[int(prev * SR):].copy(); seg[:f] *= r; parts.append(seg)
    v = np.concatenate(parts)[:int(DUR * SR)]
    rng = np.random.default_rng(3)
    def swish(d=0.45, g=0.10):
        n = int(d * SR); z = rng.standard_normal(n)
        spec = np.fft.rfft(z); fr = np.fft.rfftfreq(n, 1 / SR); spec *= np.exp(-((fr - 2500) / 2200) ** 2); z = np.fft.irfft(spec, n)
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
    def shutter(g=0.06):                     # tiếng "tách" nhẹ khi polaroid rơi xuống
        n = int(0.09 * SR); tt = np.arange(n) / SR; z = rng.standard_normal(n) * np.exp(-tt * 70)
        spec = np.fft.rfft(z); fr = np.fft.rfftfreq(n, 1 / SR); spec *= (fr > 1500); z = np.fft.irfft(spec, n); z /= np.abs(z).max()
        return np.stack([z, z], 1) * g
    def pop(g=0.06):
        n = int(0.12 * SR); tt = np.arange(n) / SR; z = np.sin(2 * np.pi * (500 + 900 * tt / 0.12) * tt) * np.exp(-tt * 35)
        return np.stack([z, z], 1) * g
    def add(sig, t):
        s = int(t * SR)
        if s < 0: sig = sig[-s:]; s = 0
        e = min(len(v), s + len(sig)); v[s:e] += sig[:e - s]
    add(thump(0.16), 0.0); add(swish(0.4, 0.08), 0.0)
    for k in range(1, len(HOOK)): add(swish(0.18, 0.035), k * HK - 0.06)
    add(swish(0.4, 0.06), HOOK_END - 0.2); add(chime(0.07), TAG[0] + 0.1)
    for j, (a0, a1, s, *_) in enumerate(SHOTS):
        if isinstance(s, tuple):
            add(swish(0.5, 0.06), a0 - 0.3)
            for q in range(len(s[1])): add(shutter(0.05), a0 + 0.10 + q * 0.38 + 0.38); add(tick(0.03), a0 + 0.10 + q * 0.38 + 0.4)
        else:
            add(swish(0.45, 0.045 if j == 0 else 0.03), a0 - 0.3)
    add(swish(0.45, 0.04), BLACK[1] - 0.2)
    for a0, a1, _, _ in STICK: add(pop(0.05), a0 + 0.02); add(tick(0.03), a0 + 0.2)
    KEYS = ('ba mẹ chưa biết', 'nhìn thấy', 'trải nghiệm thực tế', 'rất thú vị', 'không như vậy', 'sự an toàn', 'rất nhiều.',
            'tự tin, bản lĩnh', 'lớp học lớn', 'bài học quý giá', 'dã ngoại')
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
