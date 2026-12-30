# A little wish · Happy New Year 2027 🎆

> Một món quà nhỏ gửi đến người thương: lời chúc **Happy New Year 2027**, một lá thư, nhạc nền gốc, pháo hoa và những vì sao.

**Link trang web:** https://hngiahuy0112.github.io/happy-new-year-2027/

![Ảnh xem trước Happy New Year 2027](assets/images/og-image.png)

Trang là một **static site** thuần HTML/CSS/JavaScript, không cần build, không backend, không cookie, không analytics. Chỉ cần mở lên, chạm “Mở lời chúc”, và gửi liên kết cho người ấy.

## ✨ Có gì trong món quà này?

- **Màn mở thiệp**: tiêu đề *Happy New Year 2027* cỡ lớn, huy hiệu sao – trăng, hoa mai vàng, đèn lồng, bầu trời sao lấp lánh. Chạm bất kỳ đâu để mở.
- **Nhạc nền gốc “Mùa của những khởi đầu”**: 80 giây, 100 BPM, 192 kbps; piano mềm, hộp nhạc, glockenspiel, dây, bass và nhịp lễ hội tiết chế. Tự động phát sau cú chạm mở thiệp, có nút bật/tắt (hoặc phím **M**) và thanh tiến trình cảm giác qua đĩa than xoay + equalizer.
- **Đếm ngược thời gian thực** đến 00:00 ngày 01/01/2027 theo múi giờ thiết bị. Khi năm mới gõ cửa, giao diện chuyển sang trạng thái chúc mừng và bắn thêm pháo hoa.
- **Lá thư cá nhân hoá**: lời chúc mặc định ấm áp, hoặc tự nhập tên người nhận, tên người gửi và lời chúc riêng (tối đa 420 ký tự).
- **Pháo hoa, confetti, sao băng, cực quang** vẽ hoàn toàn bằng Canvas/CSS, có xử lý `prefers-reduced-motion`.
- **Chia sẻ**: sao chép liên kết, dùng Web Share API trên thiết bị hỗ trợ (điện thoại), hoặc gửi trực tiếp. Nội dung cá nhân hoá được mã hoá vào URL — không lưu lên bất kỳ máy chủ nào.
- **Tự lưu nội dung**: tên, lời chúc, trạng thái đếm ngược và giao diện đều cập nhật ngay, không tải lại trang.
- **Tiếng Việt trọn vẹn**: font tự host (Cormorant Garamond + Be Vietnam Pro) có đủ dấu, không gọi Google Fonts hay CDN ngoài.
- **Tối ưu di động & trợ năng**: bố cục responsive 320 px → màn hình lớn, vùng chạm ≥ 44 px, focus rõ ràng, hỗ trợ bàn phím, `aria-label`, skip link, dialog dùng `<dialog>` gốc, tôn trọng giảm chuyển động.
- **Khi mở nhầm link**: trang 404 xinh xắn dẫn về thiệp.

## 🖼 Hình ảnh

| | |
|---|---|
| ![Màn mở thiệp — Happy New Year 2027](docs/screenshots/01-gate-desktop.webp) | ![Hero với pháo hoa và đếm ngược](docs/screenshots/02-hero-desktop.webp) |
| ![Lá thư trên nền giấy kem](docs/screenshots/03-letter-desktop.webp) | ![Trạng thái sau Giao thừa 2027](docs/screenshots/04-after-newyear-desktop.webp) |
| ![Hộp thoại cá nhân hoá lời chúc](docs/screenshots/05-dialog-desktop.webp) | ![Giao diện di động](docs/screenshots/06-hero-mobile.webp) |

Ảnh xem trước được lưu trong `docs/screenshots/` (WebP). Bộ ảnh kiểm thử đầy đủ hơn nằm trong `tools/qa/screens/` khi chạy `tools/qa/capture.py` (không đưa vào bản phát hành).

## 🚀 Chạy thử ở máy

Không cần cài dependency. Từ thư mục dự án:

```powershell
python -m http.server 8765 --bind 127.0.0.1
```

Mở http://127.0.0.1:8765/. Có thể dùng `npx serve` hoặc bất kỳ static server nào. (Không nên mở trực tiếp `file://` vì trình duyệt có thể chặn âm thanh/clipboard.)

## 💌 Cách cá nhân hoá

### Cách 1 — ngay trên trang

1. Chạm **Mở lời chúc** để vào thiệp.
2. Chọn **Cá nhân hoá** ở góc trên bên phải (hoặc **Tạo phiên bản riêng** ở cuối trang).
3. Nhập **Gửi đến**, **Từ**, **Lời chúc** → **Lưu & xem thiệp**.
4. Chạm **Sao chép** / **Chia sẻ ngay** / **Chia sẻ thiệp**.

### Cách 2 — dùng tham số URL

| Tham số | Ý nghĩa | Ví dụ |
|---|---|---|
| `to` | Tên người nhận (tối đa 32 ký tự) | `?to=Minh%20Anh` |
| `from` | Tên người gửi (tối đa 32 ký tự) | `?from=Gia` |
| `m` | Lời chúc, mã hoá **base64url UTF-8** (tối đa 420 ký tự) | do nút chia sẻ tạo |
| `msg` | Lời chúc dạng văn bản thường (tương thích ngược) | `?msg=Ch%C3%BAc%20b%E1%BA%A1n...` |

Ví dụ:

```
https://hngiahuy0112.github.io/happy-new-year-2027/?to=Minh%20Anh&from=Gia
```

> **Lưu ý riêng tư:** lời chúc và tên nằm ngay trong liên kết (mã hoá base64 để URL gọn, **không phải mã hoá bảo mật**). Ai có liên kết đều đọc được nội dung. Trang không gửi dữ liệu đi đâu, không lưu máy chủ, không theo dõi người xem.

## 🗂 Cấu trúc

```
happy-new-year-2027/
├── index.html                 # Trang chính (một file, nội dung tĩnh + các vùng động)
├── 404.html                   # Trang báo lỗi thân thiện
├── site.webmanifest           # Manifest PWA-lite
├── robots.txt, sitemap.xml    # SEO cơ bản
├── .nojekyll                  # GitHub Pages phục vụ nguyên trạng
├── assets/
│   ├── css/fonts.css          # @font-face tự host
│   ├── css/styles.css         # Toàn bộ giao diện, animation, responsive
│   ├── js/app.js              # Tương tác, nhạc, đếm ngược, canvas, chia sẻ
│   ├── fonts/*.woff2          # Cormorant Garamond + Be Vietnam Pro (tiếng Việt)
│   ├── images/
│   │   ├── decor/             # Hoa mai, đèn lồng, huy hiệu, sao treo (SVG gốc)
│   │   ├── skyline.svg        # Thành phố đêm + vòng quay + tháp
│   │   ├── og-image.png       # Ảnh chia sẻ 1200×630
│   │   ├── favicon.svg, icon-192.png, icon-512.png, apple-touch-icon.png
│   │   └── noise.png          # Hạt nhiễu giấy/film
│   └── music/
│       ├── mua-cua-nhung-khoi-dau.mp3
│       └── track-info.json
└── tools/
    ├── decor/generate_decor.py      # Vẽ lại toàn bộ hoạ tiết SVG
    ├── images/*.py, icon.html, og.html
    ├── music/generate_track.py      # Soạn & tổng hợp lại nhạc nền
    ├── music/audio-report.md        # Báo cáo đo loudness/true peak/cấu trúc
    └── qa/                          # Script kiểm thử Playwright + ảnh chụp
```

## 🎼 Nhạc nền & hoạ tiết

- **“Mùa của những khởi đầu”** — sáng tác & tổng hợp 100% bằng code cho dự án này: 100 BPM, D major, 32 ô nhịp, intro → A → B → bridge → A′ → kết lắng. Đo trên file phát hành: **−13,2 LUFS**, **true peak −1,8 dBFS**, LRA 6,4 LU. Chi tiết và bằng chứng tại [`tools/music/audio-report.md`](tools/music/audio-report.md).
- Không dùng sample, loop hay bản thu của bên thứ ba. Tái tạo bằng `python tools/music/generate_track.py` (cần NumPy, ffmpeg/ffprobe).
- Hoạ tiết hoa mai, đèn lồng, huy hiệu, ngôi sao treo và skyline đều là **vector gốc** sinh từ code trong `tools/decor/` và `tools/images/`.
- Font: **Cormorant Garamond** & **Be Vietnam Pro** (SIL Open Font License), tự host trong `assets/fonts/`.

## 🧪 Kiểm thử

Đã kiểm tra bằng Chrome/Playwright:

- **106/106 kiểm tra tự động đạt** — kết quả chi tiết trong [`tools/qa/last-test-results.json`](tools/qa/last-test-results.json).
- Mở thiệp bằng chuột thật → nhạc tự phát (`paused=false`, volume fade lên 0,72), pháo hoa/confetti chạy, focus chuyển vào hero, nội dung sau màn mở hiện đúng.
- Bật/tắt nhạc (nút và phím **M**); trạng thái `aria-pressed`, đĩa than/equalizer thay đổi theo.
- Đếm ngược trước Giao thừa và kịch bản sau 00:00 01/01/2027 (đồng hồ giả lập).
- Cá nhân hoá tên/lời chúc, giới hạn ký tự, mã hoá URL, tải lại URL vẫn giữ nội dung, chống chèn HTML.
- Sao chép liên kết, fallback clipboard, Web Share (khi có/không có), toast phản hồi.
- Ảnh chụp ở 1440×900, 1366×768, 768×1024, 390×844, 360×640, 320×568.
- Kiểm tra lỗi console, tài nguyên 404, accessibility cơ bản, `prefers-reduced-motion`.

Chạy lại nhanh:

```powershell
python tools/qa/capture.py desktop
python tools/qa/capture.py mobile
```

(Cần môi trường Python có Playwright; script tự thêm `.qa-deps` cạnh workspace. Server phải chạy ở `127.0.0.1:8765`.)

## ☁️ Triển khai lên GitHub Pages

Repo: https://github.com/hngiahuy0112/happy-new-year-2027

```powershell
git init -b main
git add .
git commit -m "feat: Happy New Year 2027 interactive greeting card"
git remote add origin https://github.com/hngiahuy0112/happy-new-year-2027.git
git push -u origin main
```

Sau đó bật Pages (đã thực hiện trong phiên này):

```powershell
gh api --method POST repos/hngiahuy0112/happy-new-year-2027/pages -f "source[branch]=main" -f "source[path]=/"
```

Hoặc vào **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)`**.

## 📄 Giấy phép

Mã nguồn, nội dung chữ, nhạc nền và minh hoạ gốc: **MIT** (xem [`LICENSE`](LICENSE)). Font bên thứ ba tuân theo SIL Open Font License.

---

Made with ♥ for a brighter 2027. · *Một chút ánh sáng cho một khởi đầu mới.*
