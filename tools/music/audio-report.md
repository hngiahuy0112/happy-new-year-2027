# Báo cáo âm thanh — “Mùa của những khởi đầu”

> Bản nhạc nền **gốc** cho thiệp *Happy New Year 2027*. Toàn bộ âm thanh được tổng hợp 100% bằng code (NumPy), không sử dụng sample, loop hay bản thu có bản quyền.

## 1. Thông số kỹ thuật (đo trên file phát hành)

| Hạng mục | Giá trị |
|---|---|
| File | `assets/music/mua-cua-nhung-khoi-dau.mp3` |
| Định dạng | MP3, stereo, 44.1 kHz, 192 kbps CBR |
| Thời lượng | 80,000 giây (32 ô nhịp + 3,2 giây kết lắng) |
| Dung lượng | 1.921.848 bytes (~1,83 MB) |
| Loudness tích hợp | **−13,2 LUFS** (mục tiêu −14 → −12 LUFS) |
| Loudness range (LRA) | 6,4 LU |
| True peak | **−1,8 dBFS** (mục tiêu ≤ −1 dBTP) |
| Nhịp | 100 BPM, 4/4 |
| Giọng | D major, 32 bars |

Kiểm chứng bằng:

```powershell
ffprobe -v error -show_entries format=duration,bit_rate,size:stream=codec_name,sample_rate,channels -of default=noprint_wrappers=1 assets/music/mua-cua-nhung-khoi-dau.mp3
ffmpeg -hide_banner -nostats -i assets/music/mua-cua-nhung-khoi-dau.mp3 -filter_complex ebur128=peak=true -f null -
```

Kết quả đo lại trên MP3 sau khi mã hoá: **I = −13,2 LUFS; LRA = 6,4 LU; Peak = −1,8 dBFS**. Không có mẫu nào chạm ngưỡng clipping (0 dBFS); true peak còn dư 0,8 dB so với giới hạn −1 dBTP.

Trước khi mã hoá MP3, bản mix gốc được đo −14,7 LUFS / true peak −0,9 dBFS; sau bước tăng gain tĩnh và limiter look-ahead (ceiling −1,7 dBFS) đạt −13,0 LUFS / −1,6 dBFS. Bản MP3 cuối cùng giữ được −13,2 LUFS / −1,8 dBFS.

## 2. Cấu trúc & kịch bản âm nhạc

| Phần | Ô nhịp | Thời gian | Nội dung |
|---|---|---|---|
| Intro | 1–4 | 0,0 – 9,6 s | Hộp nhạc dạo câu mở đầu, pad ấm, glock lấp lánh, piano arpeggio nhẹ |
| Chủ đề A | 5–12 | 9,6 – 28,8 s | Piano mềm dẫn giai điệu, hộp nhạc & glock điểm xuyết, bass dịu, kick/clap/shaker vào dần |
| Chorus B | 13–20 | 28,8 – 48,0 s | Giai điệu vươn cao, dây cao (high strings) dày hơn, sleigh bells, nhịp đầy đủ, riser + crash mở màn |
| Bridge | 21–24 | 48,0 – 57,6 s | Lắng lại, piano độc tấu, pad mỏng, nhịp thưa, dồn nhịp dẫn vào cao trào |
| Finale A′ | 25–32 | 57,6 – 76,8 s | Chủ đề A trở lại rực rỡ, kết bằng hợp âm D trưởng lắng |
| Kết lắng (tail) | sau ô 32 | 76,8 – 80,0 s | Hộp nhạc & glock trả lời, hợp âm piano D, fade êm để lặp lại |

## 3. Nhạc cụ & phối khí

- **Piano mềm (felt piano):** cộng hưởng điều hoà (additive) có inharmonicity nhẹ, tiếng búa mềm, vòng phát tự nhiên và nhả phím riêng — dẫn giai điệu và chơi arpeggio.
- **Hộp nhạc & glockenspiel:** bộ điều hoà kim loại hơi lệch, decay ngắn — tạo chất “hộp quà”, lấp lánh.
- **Pad dây & high strings:** nhiều bè detune nhẹ, vibrato chậm, tấn công mềm — giữ nền hoà âm ấm.
- **Bass:** sine + hài 2/3, nén mềm, theo chân hợp âm.
- **Bộ gõ:** kick pitch-drop, clap nhiều lớp noise, shaker, sleigh bells, riser, crash và boom tiết chế ở các chuyển đoạn.
- **Reverb:** impulse response tự tạo (hall 2,25 s + room 0,55 s), convolution FFT; không dùng IR thu sẵn.
- **Hậu kỳ:** high-pass 28 Hz, fade đầu/cuối chống click, limiter look-ahead, chuẩn hoá loudness theo mục tiêu.

## 4. Kiểm tra chất lượng

- **Cấu trúc động:** waveform (`analysis/waveform.png`) cho thấy rõ các mức năng lượng intro → A → B → bridge lắng → A′ → tail; LRA 6,4 LU cho thấy bản nhạc có lên xuống tự nhiên, không bị nén bẹt.
- **Phổ:** spectrogram (`analysis/spectrogram.png`) thể hiện nền hài hoà liên tục, các lớp cao tần (glock/sleigh/shaker) và các mốc chuyển đoạn tại ~9,6 s, ~28,8 s, ~57,6 s.
- **Không clipping:** sample peak và true peak đều dưới 0 dBFS; không có khoảng im lặng bất thường.
- **Loop:** file kết thúc bằng fade 2,1 giây về im lặng và mở đầu bằng fade ngắn 35 ms; không có click ở biên file.
- **Lưu ý kiểm chứng:** môi trường tự động không có loa/monitor để nghe cảm tính; các kết luận trên dựa trên đo loudness/true peak, ffprobe, phân tích waveform/spectrogram và kiểm tra cấu trúc soạn nhạc. File đã sẵn sàng để nghe trực tiếp trên trang.

## 5. Tái tạo & bản quyền

```powershell
python tools/music/generate_track.py
```

- Script: `tools/music/generate_track.py` (Python 3.12 + NumPy; ffmpeg/ffprobe để đo và mã hoá).
- Bản master WAV 24-bit nếu cần: `tools/music/mua-cua-nhung-khoi-dau_master.wav` (được tạo khi chạy lại; không đưa vào bản phát hành để tiết kiệm dung lượng).
- Bản quyền: tác phẩm & bản thu gốc được sáng tác/tổng hợp riêng cho dự án này. Không dùng mẫu, giai điệu, bản thu hay loop của bên thứ ba. Bạn có thể tự do sử dụng cho thiệp cá nhân và chỉnh sửa tiếp.

## 6. Tệp bằng chứng

- `tools/music/analysis/metrics.json` — số liệu đo tự động.
- `tools/music/analysis/loudness-summary.txt` — bảng tổng kết EBU R128.
- `tools/music/analysis/waveform.png`, `tools/music/analysis/spectrogram.png` — biểu đồ minh hoạ.
