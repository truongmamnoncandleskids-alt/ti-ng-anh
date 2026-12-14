"""Ghép OUTTRO CHUNG vào cuối một video kênh C Phượng.

Usage: python3 append_outro.py IN.mp4 OUT.mp4 [--cut SECONDS] [--xf 0.35]
  --cut  cắt video tại giây này trước khi ghép (dùng khi video đã có outtro cũ); mặc định = hết video.
  --xf   thời lượng chuyển cảnh mờ (video xfade + audio acrossfade).
Tự chọn outtro 9:16 hay 1:1 theo kích thước video (render bằng outro.py nếu chưa có trong cache).
"""
import os, sys, argparse, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--cut', type=float); ap.add_argument('--xf', type=float, default=0.35)
a = ap.parse_args()

info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height', '-show_entries', 'format=duration', '-of', 'json', a.inp]))
v = [s for s in info['streams'] if s['codec_type'] == 'video'][0]; W, H = v['width'], v['height']
has_audio = any(s['codec_type'] == 'audio' for s in info['streams'])
dur = float(info['format']['duration']); cut = min(a.cut or dur, dur)
square = abs(W - H) < 10
cache = os.path.join(os.path.dirname(os.path.abspath(a.out)), 'outro_square.mp4' if square else 'outro_916.mp4')
if not os.path.exists(cache):
    subprocess.run([sys.executable, os.path.join(HERE, 'outro.py'), cache] + (['--square'] if square else []), check=True)

off = cut - a.xf
def lufs(f, t=None):
    cmd = ['ffmpeg', '-i', f] + (['-t', str(t)] if t else []) + ['-af', 'ebur128', '-f', 'null', '-']
    o = subprocess.run(cmd, capture_output=True, text=True).stderr
    v = [l for l in o.splitlines() if l.strip().startswith('I:')]
    return float(v[-1].split()[1]) if v else -16.0
gain = 0.0
if has_audio:                                   # cân nhạc outtro theo độ lớn của video, rồi chuẩn hoá cả bài về -16 LUFS
    gain = max(-12, min(12, lufs(a.inp, cut) - lufs(cache)))
a_in = '[0:a]' if has_audio else None
fc = [f"[0:v]fps=30,scale={W}:{H},setsar=1,format=yuv420p,trim=0:{cut:.3f},setpts=PTS-STARTPTS[v0]",
      f"[1:v]fps=30,scale={W}:{H},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v1]",
      f"[v0][v1]xfade=transition=fade:duration={a.xf}:offset={off:.3f}[v]"]
if has_audio:
    fc += [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{cut:.3f},asetpts=PTS-STARTPTS[a0]",
           f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain:.2f}dB[a1]", f"[a0][a1]acrossfade=d={a.xf}:c1=tri:c2=tri,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]"]
else:
    fc += ["[1:a]aresample=48000,adelay=%d|%d[a]" % (int(off * 1000), int(off * 1000))]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.inp, '-i', cache, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', a.out], check=True)
print('done ->', a.out, f'({"1:1" if square else "9:16"}, cut {cut:.2f}s + outro)')
