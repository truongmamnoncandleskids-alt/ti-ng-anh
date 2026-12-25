"""Chống rung source NẾU CẦN — EDIT PAGE SẾP (mục 5c, luật 5).

Usage:
  python3 stabilize.py IN.mp4 OUT.mp4 [--threshold 1.2] [--force] [--smooth 20]
  python3 stabilize.py IN.mp4 --check          # chỉ đo độ rung, không xuất file

Cách làm: đo rung tay (jitter) = độ lệch chuyển động khung-khung so với đường đi đã làm mượt
(phase correlation trên ảnh thu nhỏ rộng 320 px). Jitter > ngưỡng → chống rung 2 lượt bằng
ffmpeg vidstab (vidstabdetect → vidstabtransform, optzoom tự phóng nhẹ để không lộ viền đen,
unsharp nhẹ bù mềm ảnh). Jitter thấp → copy nguyên (không xử lý thừa, giữ chất lượng).
Giữ nguyên tiếng. Chỉ chống rung — không bộ lọc màu.
"""
import argparse, os, shutil, subprocess, tempfile
import numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out', nargs='?')
ap.add_argument('--threshold', type=float, default=1.2, help='jitter (px @320w) vượt mức này thì chống rung')
ap.add_argument('--smooth', type=int, default=20, help='số khung làm mượt (lớn = mượt hơn, crop nhiều hơn)')
ap.add_argument('--check', action='store_true'); ap.add_argument('--force', action='store_true')
a = ap.parse_args()


def jitter(path, max_frames=450):
    cap = cv2.VideoCapture(path); prev = None; d = []
    while len(d) < max_frames:
        ok, fr = cap.read()
        if not ok: break
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); h, w = g.shape
        g = cv2.resize(g, (320, int(320 * h / w))).astype(np.float32)
        if prev is not None:
            (dx, dy), _ = cv2.phaseCorrelate(prev, g); d.append((dx, dy))
        prev = g
    cap.release()
    if len(d) < 10: return 0.0
    p = np.cumsum(np.array(d), 0); k = 15
    sm = np.stack([np.convolve(np.pad(p[:, i], k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in range(2)], 1)
    return float(np.sqrt(((p - sm) ** 2).sum(1)).mean())


j = jitter(a.inp)
need = a.force or j > a.threshold
print(f'jitter={j:.2f}px  ngưỡng={a.threshold}  →  {"CHỐNG RUNG" if need else "ổn, giữ nguyên"}')
if a.check or not a.out: raise SystemExit
if not need:
    shutil.copyfile(a.inp, a.out); raise SystemExit
with tempfile.TemporaryDirectory() as td:
    trf = os.path.join(td, 't.trf')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.inp, '-vf', f'vidstabdetect=shakiness=6:accuracy=15:result={trf}', '-f', 'null', '-'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.inp, '-vf',
                    f'vidstabtransform=input={trf}:smoothing={a.smooth}:optzoom=1:interpol=bicubic,unsharp=5:5:0.6:3:3:0.3',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', a.out], check=True)
print('done', a.out, f'(jitter sau: {jitter(a.out):.2f}px)')
