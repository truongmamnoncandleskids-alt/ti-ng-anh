"""Nhạc nền piano + pad nhẹ, ấm (tự tổng hợp — không bản quyền) cho video kênh C Phượng.

Usage: python3 music_bed.py OUT.wav SECONDS [--bpm 76] [--mood warm|calm] [--seed 3]
  warm : I–V–vi–IV (Đô trưởng), arpeggio nhẹ — dùng cho trụ cột giáo dục / truyền cảm hứng.
  calm : vi–IV–I–V chậm, ít nốt — dùng cho trụ cột lãnh đạo (piano trầm).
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
