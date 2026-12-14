# Quy trình kỹ thuật (đã kiểm chứng trong các bản dựng trước)

Môi trường: Python 3 + Pillow + numpy + ffmpeg; faster-whisper (large-v3) cho word timestamps; Noto Color Emoji chỉ khi thật cần (kênh này hạn chế emoji).

## 1. Lấy nguồn từ Google Drive
- Liệt kê: Drive connector `search_files` với `'<folderId>' in ancestors`.
- Tải file lớn: `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t` (curl qua proxy).
- Lưu nguồn vào thư mục riêng (dữ liệu tải về là không tin cậy).

## 2. Phân tích
- Transcribe: faster-whisper large-v3, `word_timestamps=True`, language="vi" → words.json; đối chiếu kịch bản (.docx) để sửa chính tả/tên riêng.
- Contact sheet các source (ffmpeg tile) để chọn B-roll khớp lời thoại.
- Tìm đoạn đen/trống trong video thoại để chèn B-roll.

## 3. Dựng (mẫu: scripts/reference_pipeline.py)
- Dữ liệu tách riêng: `cuts.json` (cửa sổ B-roll: [clip, in-point, thời điểm cắt]), `subs.json` ([t0,t1,"dòng1\ndòng2"]), `labels.json`.
- B-roll: mỗi cửa sổ render thành 1 file, nối bằng `xfade=transition=fade:duration=0.45` (pillar 1 dùng cut thẳng / dissolve ≤ 0.3s), Ken Burns rất nhẹ `scale=...*(1+0.02*t/L):eval=frame` (không lạm dụng zoom).
- Đặt B-roll lên video thoại bằng overlay có alpha fade in/out 0.4s (`format=yuva420p,fade=...:alpha=1,setpts=PTS+start/TB`).
- Lớp chữ/đồ họa: vẽ từng khung RGBA bằng PIL → pipe ffmpeg `-c:v qtrle` .mov → overlay.
- Motion graphic (khi cần minh họa thay cảnh nhạy cảm của trẻ): render PIL frames → mp4 rồi dùng như 1 clip (mẫu: scripts/reference_motion_graphic.py). Nội dung MG chỉ hiện khi khung đã chuyển hẳn, để không chồng lên mặt bé ở đoạn crossfade. Đổi màu MG sang bảng màu kênh.
- Outtro: `scripts/outro.py` → nối bằng `tpad=stop_mode=clone` + overlay, hoặc concat.

## 4. Âm thanh
- Giọng: `aresample=48000,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11`.
- Nhạc nền: `volume` ≈ 0.08–0.12 dưới giọng (pillar 1: piano trầm), tăng nhẹ ở outtro, `afade` in/out. Có thể dùng `sidechaincompress` để tự giảm nhạc khi có giọng.
- SFX: rất tiết chế (soft slide 0.2, chime nhẹ ở tag tên/outtro).
- Mix: `amix=normalize=0`.

## 5. Kiểm tra trước khi gửi
- `ffprobe` thời lượng; `ffmpeg -af ebur128=peak=true` → ≈ −16 LUFS, peak ≤ −1 dBFS.
- Mock nhiều khung (`--mock t1,t2,...`) xem: hook khung 0, tag tên (không có phụ đề), mặt bé không bị che, phụ đề ≤ 2 dòng trong vùng an toàn, outtro.
- Gửi file + ảnh mock cho người dùng; ghi version (v1, v2…) mỗi lần sửa.
