# A little wish · Happy New Year 2027 🎆

> Một món quà nhỏ gửi đến người thương: lời chúc **Happy New Year 2027**, một lá thư, nhạc nền “Một Năm Mới Bình An”, pháo hoa và những vì sao.

**Link trang web:** https://hngiahuy0112.github.io/happy-new-year-2027/<br>
**Link ngắn:** https://is.gd/hngiahuy2027

![Ảnh xem trước Happy New Year 2027](assets/images/og-image.png)

Trang là một **static site** thuần HTML/CSS/JavaScript, không cần build, không backend riêng, không cookie, không analytics. Chỉ cần mở lên, chạm “Mở lời chúc”, và gửi liên kết cho người ấy.

## ✨ Có gì trong món quà này?

- **Màn mở thiệp**: tiêu đề *Happy New Year 2027* cỡ lớn, huy hiệu sao – trăng, hoa mai vàng, đèn lồng, bầu trời sao lấp lánh. Chạm bất kỳ đâu để mở.
- **Nhạc nền “Một Năm Mới Bình An” — Sơn Tùng M-TP**: bản MP3 320 kbps, dài 4:07, được phát lặp lại. Nhạc tự động phát sau cú chạm mở thiệp, có nút bật/tắt (hoặc phím **M**), đĩa than xoay và equalizer theo trạng thái phát.
- **Đếm ngược thời gian thực** đến 00:00 ngày 01/01/2027 theo múi giờ thiết bị. Khi năm mới gõ cửa, giao diện chuyển sang trạng thái chúc mừng và bắn thêm pháo hoa.
- **Lá thư cá nhân hoá**: lời chúc mặc định ấm áp, hoặc tự nhập tên người nhận, tên người gửi và lời chúc riêng (tối đa 420 ký tự).
- **Pháo hoa, confetti, sao băng, cực quang** vẽ hoàn toàn bằng Canvas/CSS, có xử lý `prefers-reduced-motion`.
- **Chia sẻ gọn gàng**: nút sao chép hoặc Web Share API trên thiết bị hỗ trợ tạo liên kết ngắn `https://is.gd/…` cho cả nội dung cá nhân hoá. Nếu is.gd không phản hồi, trang tự quay về liên kết đầy đủ để không làm mất lời chúc.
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
4. Chạm **Sao chép** / **Chia sẻ ngay** / **Chia sẻ thiệp**. Trang tạo sẵn liên kết ngắn ngay sau khi lưu; liên kết này được dùng khi sao chép hoặc chia sẻ.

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

> **Lưu ý riêng tư:** lời chúc và tên nằm ngay trong liên kết (mã hoá base64 để URL gọn, **không phải mã hoá bảo mật**). Ai có liên kết đều đọc được nội dung. Trang không có backend riêng, không lưu máy chủ, không theo dõi người xem.
>
> **Khi rút gọn liên kết:** để tạo link ngắn, URL đầy đủ (gồm tên người nhận, người gửi và lời chúc) được gửi tới **is.gd**, dịch vụ bên thứ ba, và is.gd lưu liên kết chuyển hướng. Trang chỉ gọi is.gd khi bạn bấm sao chép / chia sẻ, hoặc ngay sau khi lưu thiệp cá nhân hoá; is.gd có thể ghi nhật ký truy cập theo chính sách của họ. Bạn có thể sao chép thủ công URL đầy đủ trên thanh địa chỉ nếu không muốn nội dung đi qua is.gd.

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
│       ├── mot-nam-moi-binh-an.mp3      # nhạc nền hiện tại
│       ├── mua-cua-nhung-khoi-dau.mp3   # bản nhạc cũ, lưu trữ
│       └── track-info.json
└── tools/
    ├── decor/generate_decor.py      # Vẽ lại toàn bộ hoạ tiết SVG
    ├── images/*.py, icon.html, og.html
    ├── music/generate_track.py      # (lưu trữ) soạn bản nhạc cũ
    ├── music/audio-report.md        # Báo cáo âm thanh của bản nhạc cũ
    └── qa/                          # Script kiểm thử Playwright + ảnh chụp
```

## 🎼 Nhạc nền & hoạ tiết

- **Nhạc nền hiện tại: “Một Năm Mới Bình An” — Sơn Tùng M-TP**, MP3 320 kbps, 44,1 kHz, stereo, dài 4:07, do chủ dự án cung cấp. Trang chỉ phát lại tệp gốc; tệp này **không thuộc giấy phép MIT** của mã nguồn và cần có quyền phù hợp nếu phát hành công khai. Thông tin tệp nằm trong [`assets/music/track-info.json`](assets/music/track-info.json).
- **Bản lưu trữ “Mùa của những khởi đầu”**: bản instrumental cũ được sáng tác & tổng hợp bằng code cho dự án (80 giây, 100 BPM, 192 kbps; đo được −13,2 LUFS, true peak −1,8 dBFS). Tệp vẫn được giữ trong `assets/music/` để tham khảo nhưng không còn được trang phát. Báo cáo cũ ở [`tools/music/audio-report.md`](tools/music/audio-report.md); có thể tạo lại bằng `python tools/music/generate_track.py`.
- Hoạ tiết hoa mai, đèn lồng, huy hiệu, ngôi sao treo và skyline đều là **vector gốc** sinh từ code trong `tools/decor/` và `tools/images/`.
- Font: **Cormorant Garamond** & **Be Vietnam Pro** (SIL Open Font License), tự host trong `assets/fonts/`.

## 🧪 Kiểm thử

Đã kiểm tra bằng Chrome/Playwright:

- **120/120 kiểm tra tự động đạt** — kết quả chi tiết trong [`tools/qa/last-test-results.json`](tools/qa/last-test-results.json).
- **43/43 kiểm tra bản live đạt** — xác minh trên GitHub Pages: nhạc mới phát thật, MP3 tải được, tạo link ngắn is.gd cho thiệp cá nhân hoá và mở link ngắn chuyển hướng đúng nội dung.
- Mở thiệp bằng chuột thật → nhạc tự phát (`paused=false`, volume fade lên 0,72), pháo hoa/confetti chạy, focus chuyển vào hero, nội dung sau màn mở hiện đúng.
- Bật/tắt nhạc (nút và phím **M**); trạng thái `aria-pressed`, đĩa than/equalizer thay đổi theo.
- Đếm ngược trước Giao thừa và kịch bản sau 00:00 01/01/2027 (đồng hồ giả lập).
- Cá nhân hoá tên/lời chúc, giới hạn ký tự, mã hoá URL, tải lại URL vẫn giữ nội dung, chống chèn HTML.
- Rút gọn liên kết qua is.gd, cache theo nội dung, sao chép link ngắn, fallback link đầy đủ khi dịch vụ lỗi, fallback clipboard, Web Share (khi có/không có), toast phản hồi. Test cục bộ mock is.gd để chạy ổn định; [`tools/qa/verify_live.py`](tools/qa/verify_live.py) kiểm tra trực tiếp bản phát hành và liên kết ngắn thật.
- Ảnh chụp ở 1440×900, 1366×768, 768×1024, 390×844, 360×640, 320×568.
- Kiểm tra lỗi console, tài nguyên 404, accessibility cơ bản, `prefers-reduced-motion`.

Chạy lại nhanh:

```powershell
python tools/qa/test_flow.py
python tools/qa/capture.py desktop
python tools/qa/capture.py mobile
```

(Cần môi trường Python có Playwright; script tự thêm `.qa-deps` cạnh workspace. Server phải chạy ở `127.0.0.1:8765`. Bộ test chức năng chạy ở chế độ giảm chuyển động để tránh timeout khi máy render chậm, kèm một lượt kiểm tra chuyển động bình thường ở `run_motion_smoke`.)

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

Mã nguồn, nội dung chữ và minh hoạ gốc: **MIT** (xem [`LICENSE`](LICENSE)). Bản nhạc cũ “Mùa của những khởi đầu” cũng thuộc MIT. Nhạc nền hiện tại “Một Năm Mới Bình An” — Sơn Tùng M-TP do chủ dự án cung cấp, **không thuộc MIT**. Font bên thứ ba tuân theo SIL Open Font License.

---

Made with ♥ for a brighter 2027. · *Một chút ánh sáng cho một khởi đầu mới.*
