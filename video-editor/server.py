#!/usr/bin/env python3
"""Trình chỉnh video đơn giản chạy trên localhost.

    python3 server.py [THƯ_MỤC_VIDEO ...] [--port 8765]

Mở http://localhost:8765 . Chỉ dùng thư viện chuẩn của Python + ffmpeg/ffprobe.
"""
import hashlib, json, os, re, subprocess, sys, tempfile, threading, time, uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, 'static')
CACHE = os.path.join(HERE, '.cache')
OUTDIR = os.path.join(HERE, 'exports')
FONT = os.path.join(HERE, 'fonts', 'BeVietnamPro-ExtraBold.ttf')
VIDEO_EXT = ('.mp4', '.mov', '.m4v', '.webm', '.mkv')
W, H, FPS = 1080, 1920, 30

args = sys.argv[1:]
PORT = 8765
if '--port' in args:
    i = args.index('--port'); PORT = int(args[i + 1]); del args[i:i + 2]
MEDIA_DIRS = [os.path.abspath(a) for a in args] or [os.path.join(HERE, 'media')]
for d in (CACHE, OUTDIR, *MEDIA_DIRS):
    os.makedirs(d, exist_ok=True)

CLIPS = {}          # id -> info
JOBS = {}           # id -> {state, progress, file, error}


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height',
                          '-of', 'json', path], capture_output=True, text=True).stdout
    j = json.loads(out or '{}')
    st = j.get('streams', [])
    v = next((s for s in st if s.get('codec_type') == 'video'), {})
    return {'dur': float(j.get('format', {}).get('duration', 0) or 0), 'w': v.get('width', 0), 'h': v.get('height', 0),
            'audio': any(s.get('codec_type') == 'audio' for s in st)}


def natural(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]


def scan():
    found = {}
    for d in MEDIA_DIRS:
        for name in sorted(os.listdir(d), key=natural):
            p = os.path.join(d, name)
            if not (os.path.isfile(p) and name.lower().endswith(VIDEO_EXT)):
                continue
            st = os.stat(p)
            cid = hashlib.sha1(f'{p}|{st.st_size}|{st.st_mtime}'.encode()).hexdigest()[:12]
            if cid in CLIPS:
                found[cid] = CLIPS[cid]; continue
            info = probe(p)
            if info['dur'] <= 0:
                continue
            thumb = os.path.join(CACHE, cid + '.jpg')
            if not os.path.exists(thumb):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(min(1.0, info['dur'] / 2)), '-i', p, '-frames:v', '1',
                                '-vf', 'scale=160:-2', thumb])
            found[cid] = {'id': cid, 'name': name, 'path': p, **info}
    CLIPS.clear(); CLIPS.update(found)
    return [{k: v for k, v in c.items() if k != 'path'} for c in found.values()]


# ------------------------------------------------------------------ export
def esc_path(p):
    return p.replace('\\', '/').replace(':', '\\:').replace("'", "\\'")


def hex_color(c, default='white'):
    return '0x' + c[1:] if isinstance(c, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', c) else default


def run_export(job, proj):
    tmp = tempfile.mkdtemp(prefix='exp_', dir=CACHE)
    try:
        segs = [s for s in proj.get('timeline', []) if s.get('clipId') in CLIPS]
        if not segs:
            raise ValueError('Timeline đang trống')
        ins, fc, cat = [], [], []
        total = 0.0
        for i, s in enumerate(segs):
            c = CLIPS[s['clipId']]
            a = max(0.0, float(s['in'])); b = min(c['dur'], float(s['out'])); d = b - a
            if d <= 0.05:
                raise ValueError(f'Đoạn {i + 1} quá ngắn')
            ins += ['-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', c['path']]
            fc.append(f'[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,'
                      f'format=yuv420p,trim=0:{d:.3f},setpts=PTS-STARTPTS[v{i}]')
            if c['audio']:
                fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{d:.3f},asetpts=PTS-STARTPTS,apad,atrim=0:{d:.3f}[a{i}]')
            else:
                fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[a{i}]')
            cat.append(f'[v{i}][a{i}]'); total += d
        fc.append(''.join(cat) + f'concat=n={len(segs)}:v=1:a=1[vc][ac]')
        last = 'vc'
        for k, t in enumerate(proj.get('texts', [])):
            txt = str(t.get('text', '')).strip()
            if not txt:
                continue
            tf = os.path.join(tmp, f't{k}.txt')
            with open(tf, 'w', encoding='utf-8') as f:
                f.write(txt)
            st = max(0.0, float(t.get('start', 0))); en = st + max(0.1, float(t.get('dur', 2)))
            size = int(max(12, min(300, float(t.get('size', 72)))))
            y = max(0.0, min(1.0, float(t.get('y', 0.2))))
            bw = int(max(0, min(30, float(t.get('stroke', 6)))))
            box = ''
            if t.get('box'):
                box = f":box=1:boxcolor={hex_color(t.get('boxColor'), 'black')}@0.85:boxborderw={int(size * 0.35)}"
            fc.append(f"[{last}]drawtext=fontfile='{esc_path(FONT)}':textfile='{esc_path(tf)}':fontsize={size}:"
                      f"fontcolor={hex_color(t.get('color'))}:borderw={bw}:bordercolor={hex_color(t.get('strokeColor'), 'black')}"
                      f"{box}:line_spacing={int(size * 0.2)}:text_align=C:x=(w-text_w)/2:y=({y:.4f}*h)-text_h/2:"
                      f"enable='between(t,{st:.3f},{en:.3f})'[t{k}]")
            last = f't{k}'
        out = os.path.join(OUTDIR, time.strftime('video_%Y%m%d_%H%M%S.mp4'))
        cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[ac]',
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-b:a', '192k',
               '-movflags', '+faststart', '-progress', 'pipe:1', '-nostats', out]
        job['state'] = 'running'
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for line in p.stdout:
            m = re.match(r'out_time_us=(\d+)', line.strip())
            if m:
                job['progress'] = min(0.99, int(m.group(1)) / 1e6 / total)
        err = p.stderr.read(); p.wait()
        if p.returncode != 0:
            raise RuntimeError(err.strip()[-800:] or 'ffmpeg lỗi')
        job.update(state='done', progress=1.0, file=os.path.basename(out))
    except Exception as e:  # noqa: BLE001 – report any failure to the page
        job.update(state='error', error=str(e))


# ------------------------------------------------------------------ http
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *a):
        pass

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def send_file(self, path, ctype):
        size = os.path.getsize(path); rng = self.headers.get('Range')
        start, end = 0, size - 1
        m = re.match(r'bytes=(\d*)-(\d*)', rng or '')
        if m:
            if m.group(1):
                start = int(m.group(1)); end = int(m.group(2)) if m.group(2) else size - 1
            else:
                start = size - int(m.group(2))
            end = min(end, size - 1)
            self.send_response(206); self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        else:
            self.send_response(200)
        self.send_header('Content-Type', ctype); self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(end - start + 1)); self.end_headers()
        with open(path, 'rb') as f:
            f.seek(start); left = end - start + 1
            try:
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk); left -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path == '/':
            return self.send_file(os.path.join(STATIC, 'index.html'), 'text/html; charset=utf-8')
        if path == '/api/clips':
            return self.send_json({'clips': scan(), 'dirs': MEDIA_DIRS})
        m = re.fullmatch(r'/media/([0-9a-f]{12})', path)
        if m and m.group(1) in CLIPS:
            return self.send_file(CLIPS[m.group(1)]['path'], 'video/mp4')
        m = re.fullmatch(r'/thumb/([0-9a-f]{12})', path)
        if m and os.path.exists(os.path.join(CACHE, m.group(1) + '.jpg')):
            return self.send_file(os.path.join(CACHE, m.group(1) + '.jpg'), 'image/jpeg')
        m = re.fullmatch(r'/api/job/([0-9a-f]{32})', path)
        if m and m.group(1) in JOBS:
            return self.send_json(JOBS[m.group(1)])
        m = re.fullmatch(r'/exports/(video_\d{8}_\d{6}\.mp4)', path)
        if m and os.path.exists(os.path.join(OUTDIR, m.group(1))):
            return self.send_file(os.path.join(OUTDIR, m.group(1)), 'video/mp4')
        if path == '/font.ttf':
            return self.send_file(FONT, 'font/ttf')
        self.send_json({'error': 'not found'}, 404)

    def do_POST(self):
        if urlparse(self.path).path != '/api/export':
            return self.send_json({'error': 'not found'}, 404)
        n = int(self.headers.get('Content-Length', 0) or 0)
        try:
            proj = json.loads(self.rfile.read(n) or b'{}')
        except json.JSONDecodeError:
            return self.send_json({'error': 'JSON không hợp lệ'}, 400)
        jid = uuid.uuid4().hex
        JOBS[jid] = {'id': jid, 'state': 'queued', 'progress': 0.0}
        threading.Thread(target=run_export, args=(JOBS[jid], proj), daemon=True).start()
        self.send_json({'job': jid})


if __name__ == '__main__':
    scan()
    print(f'Thư mục video: {", ".join(MEDIA_DIRS)}  ({len(CLIPS)} clip)')
    print(f'Mở http://localhost:{PORT}')
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
