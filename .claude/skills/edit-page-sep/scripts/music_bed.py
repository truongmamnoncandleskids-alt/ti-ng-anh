"""Nhạc nền piano + pad nhẹ, ấm (tự tổng hợp — không bản quyền) cho video kênh C Phượng.

Usage: python3 music_bed.py OUT.wav SECONDS [--bpm 76] [--mood warm|calm] [--seed 3]
  warm : I–V–vi–IV (Đô trưởng), arpeggio nhẹ — dùng cho trụ cột giáo dục / truyền cảm hứng.
  calm : vi–IV–I–V chậm, ít nốt — dùng cho trụ cột lãnh đạo (piano trầm).
  happy: vui tươi, nảy (gợi ý --bpm 112) — ukulele gảy + glockenspiel giai điệu + bass nảy + vỗ tay/búng tay + trống nhẹ;
         dùng cho video các bé / sự kiện / tài năng. Khi mix để to hơn warm (~-8 dB, duck nhẹ).
Xuất WAV stereo 48 kHz, chuẩn hoá đỉnh -3 dBFS, fade in/out. Khi mix: để thấp hơn giọng rõ rệt (volume ~0.10–0.14 sau loudnorm giọng).
"""
import sys, math, argparse, wave
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('dur', type=float)
ap.add_argument('--bpm', type=float, default=76); ap.add_argument('--mood', default='warm'); ap.add_argument('--seed', type=int, default=3)
a = ap.parse_args()
SR = 48000; n = int(a.dur * SR); L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(a.seed)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def add(sig, at, g, pan=0.0):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(n, i + len(sig))
    if j > i:
        L[i:j] += g * (1 - pan) * sig[:j - i]; R[i:j] += g * (1 + pan) * sig[:j - i]


def piano(m, d=2.8, bright=1.0):
    tt = np.arange(int(d * SR)) / SR; f = hz(m)
    s = sum(amp * np.sin(2 * math.pi * f * h * tt + h) * np.exp(-tt * (1.8 + 1.4 * h / bright)) for h, amp in ((1, 1), (2, .4), (3, .16), (4, .07)))
    return s * np.minimum(1, tt / 0.008)


def pad(ms, d):
    tt = np.arange(int(d * SR)) / SR; s = np.zeros_like(tt)
    for m in ms:
        for det in (-0.1, 0.1):
            s += np.sin(2 * math.pi * hz(m + det) * tt) + 0.2 * np.sin(2 * math.pi * 2 * hz(m + det) * tt)
    env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, d - tt) / 0.8)
    return s / (2 * len(ms)) * env


def pluck(m, d=0.9):          # ukulele/guitar gảy (Karplus-Strong)
    f = hz(m); N = max(2, int(SR / f)); buf = rng.uniform(-1, 1, N); out = np.zeros(int(d * SR))
    for i in range(len(out)):
        out[i] = buf[i % N]; buf[i % N] = 0.996 * 0.5 * (buf[i % N] + buf[(i + 1) % N])
    return out * np.minimum(1, np.arange(len(out)) / 40)
def glock(m, d=1.2):
    tt = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2 * math.pi * f * tt) + .35 * np.sin(2 * math.pi * f * 2.76 * tt) * np.exp(-tt * 6)) * np.exp(-tt * 3.2) * np.minimum(1, tt / 0.002)
def bass(m, d=0.35):
    tt = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2 * math.pi * f * tt) + .3 * np.sin(4 * math.pi * f * tt)) * np.exp(-tt * 6) * np.minimum(1, tt / 0.004)
def kick():
    tt = np.arange(int(0.25 * SR)) / SR; return np.sin(2 * math.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
def clap(g=1.0):
    nn = int(0.18 * SR); tt = np.arange(nn) / SR; z = rng.standard_normal(nn)
    sp = np.fft.rfft(z); fq = np.fft.rfftfreq(nn, 1 / SR); sp *= np.exp(-((fq - 1600) / 900) ** 2); z = np.fft.irfft(sp, nn)
    env = sum(np.exp(-np.maximum(0, tt - o) * 60) * (tt >= o) for o in (0, .008, .017)) ; return z / np.abs(z).max() * env * g
def snap():
    nn = int(0.06 * SR); tt = np.arange(nn) / SR; z = rng.standard_normal(nn); z = np.diff(np.r_[0, z]); return z / np.abs(z).max() * np.exp(-tt * 90)

if a.mood == 'happy':
    prog = [[43, 55, 59, 62], [40, 52, 55, 59], [36, 48, 52, 55], [38, 50, 54, 57]]   # G – Em – C – D
    mel = [[74, 76, 79, 76], [71, 74, 76, 74], [72, 76, 79, 81], [78, 76, 74, 72]]
    beat = 60 / a.bpm; bar = 4 * beat; t = 0.0; k = 0
    while t < a.dur:
        ch = prog[k % 4]; intro = k < 2
        for i, (dt, up) in enumerate(((0, 0), (.75, 1), (1, 0), (1.5, 1), (2, 0), (2.75, 1), (3, 0), (3.5, 1))):   # nhịp gảy nảy
            for q, mm in enumerate(ch[1:] + [ch[1] + 12]):
                add(pluck(mm + 12, 0.7), t + dt * beat + (q if not up else 3 - q) * 0.009, 0.10 if not up else 0.07, 0.25)
        for b_, mm in ((0, ch[0]), (1.5, ch[0]), (2, ch[0] + 7), (3, ch[0] + 12), (3.5, ch[0] + 7)):
            add(bass(mm), t + b_ * beat, 0.30)
        if not intro:
            for b_ in (0, 2): add(kick(), t + b_ * beat, 0.32)
            for b_ in (1, 3): add(clap(), t + b_ * beat, 0.16, -0.1)
            if k % 4 == 3: add(clap(0.7), t + 3.5 * beat, 0.12, 0.1)
        for b_ in (0.5, 1.5, 2.5, 3.5): add(snap(), t + b_ * beat, 0.06, -0.3)
        if k % 8 >= 4 or (k % 8 < 4 and k % 2 == 1):                                  # giai điệu chuông xen kẽ
            for i, mm in enumerate(mel[k % 4]): add(glock(mm), t + (i * 1.0 + (0.5 if i % 2 else 0)) * beat * 0.9, 0.11, -0.2 + 0.13 * i)
        add(pad(ch[1:], bar + 0.6), t, 0.10)
        t += bar; k += 1
else:
    if a.mood == 'calm':
        prog = [[45, 57, 60, 64], [41, 53, 57, 60], [36, 48, 52, 55], [43, 55, 59, 62]]; per_bar = 4
    else:
        prog = [[36, 48, 52, 55], [43, 50, 55, 59], [45, 52, 57, 60], [41, 53, 57, 60]]; per_bar = 8
    beat = 60 / a.bpm; bar = 4 * beat; t = 0.0; k = 0
    while t < a.dur:
        ch = prog[k % len(prog)]
        add(pad(ch[1:] + [ch[1] + 12], bar + 0.8), t, 0.30, -0.1 if k % 2 else 0.1)
        add(piano(ch[0], 3.5, 0.8), t, 0.32)
        tones = [ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 24, ch[3] + 12, ch[2] + 12, ch[1] + 24, ch[3] + 12]
        for i in range(per_bar):
            tt = t + i * bar / per_bar + rng.uniform(-0.008, 0.008)
            if a.mood == 'calm' and i % 2:
                continue
            add(piano(tones[i % len(tones)]), tt, 0.20 + 0.04 * (i == 0), (-0.35 + 0.7 * i / per_bar))
        t += bar; k += 1

ir_n = int(1.8 * SR); tt = np.arange(ir_n) / SR                 # reverb nhẹ (FFT)
for ch in (L, R):
    ir = rng.standard_normal(ir_n) * np.exp(-tt * 2.6); ir[0] = 0
    m = 1 << int(np.ceil(np.log2(n + ir_n)))
    ch += np.fft.irfft(np.fft.rfft(ch, m) * np.fft.rfft(ir, m), m)[:n] / np.abs(ir).sum() * 5
x = np.arange(n) / SR; env = np.minimum(1, x / 1.5) * np.minimum(1, (a.dur - x) / 2.0)
L *= env; R *= env; pk = max(np.abs(L).max(), np.abs(R).max(), 1e-6); L *= 0.707 / pk; R *= 0.707 / pk
with wave.open(a.out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.stack([(L * 32767).astype(np.int16), (R * 32767).astype(np.int16)], 1).tobytes())
print('music ->', a.out, f'{a.dur:.1f}s')
