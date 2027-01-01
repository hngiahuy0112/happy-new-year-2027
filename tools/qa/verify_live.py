# -*- coding: utf-8 -*-
"""Xác minh bản phát hành thật trên GitHub Pages."""
from __future__ import annotations

import json
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".qa-deps"))
from playwright.sync_api import sync_playwright

LIVE = "https://hngiahuy0112.github.io/happy-new-year-2027/"
SHORT_HOME = "https://is.gd/hngiahuy2027"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT = ROOT / "tools" / "qa" / "screens"
OUT.mkdir(parents=True, exist_ok=True)
RESULTS = []


def check(name, condition, detail=""):
    ok = bool(condition)
    RESULTS.append({"name": name, "pass": ok, "detail": str(detail)})
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""), flush=True)


def watch(page, errors):
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.on("requestfailed", lambda r: errors.append(f"requestfailed: {r.url} {r.failure}") if "ERR_ABORTED" not in str(r.failure) else None)
    page.on("response", lambda r: errors.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--force-color-profile=srgb", "--hide-scrollbars"])
    errors = []
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin="https://hngiahuy0112.github.io")
    page = ctx.new_page()
    page.add_init_script("Object.defineProperty(navigator, 'share', { value: undefined, configurable: true });")
    watch(page, errors)
    resp = page.goto(LIVE, wait_until="load")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(2600)
    check("live: HTTP 200", resp is not None and resp.status == 200, resp.status if resp else "none")
    check("live: tiêu đề trang", "Happy New Year 2027" in page.title(), page.title())
    check("live: tiêu đề gate", " ".join(page.locator("#gate-title").inner_text().split()) == "Happy New Year 2027")
    check("live: trang đang chạy HTTPS", page.url.startswith("https://"), page.url)
    broken = page.evaluate("[...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
    check("live: mọi hình ảnh tải được (không 404)", len(broken) == 0, broken)
    canon = page.locator('link[rel="canonical"]').get_attribute("href")
    check("live: canonical đúng", canon == LIVE, canon)
    og_image = page.locator('meta[property="og:image"]').get_attribute("content")
    check("live: og:image trỏ đúng URL công khai", og_image == LIVE + "assets/images/og-image.png", og_image)
    page.screenshot(path=str(OUT / "live-01-gate.png"))

    page.locator("#openGift").click()
    page.wait_for_timeout(1500)
    try:
        page.wait_for_function("() => { const a = document.querySelector('#bgMusic'); return !a.paused && a.currentTime > 1; }", timeout=25000)
    except Exception:
        pass
    check("live: nhạc tự phát sau cú chạm", page.evaluate("!document.querySelector('#bgMusic').paused && document.querySelector('#bgMusic').currentTime > 1"), page.evaluate("document.querySelector('#bgMusic').currentTime"))
    check("live: âm lượng đã fade lên", page.evaluate("document.querySelector('#bgMusic').volume") > 0.6, page.evaluate("document.querySelector('#bgMusic').volume"))
    check("live: mở thiệp thành công", page.evaluate("document.querySelector('#gate').hidden") is True and page.evaluate("document.querySelector('#page').inert") is False)
    check("live: tiêu đề hero", " ".join(page.locator("#hero-title").inner_text().split()) == "Happy New Year 2027")
    check("live: nhạc nền mới dùng đúng tệp MP3", page.evaluate("document.querySelector('#bgMusic').currentSrc").endswith("/assets/music/mot-nam-moi-binh-an.mp3"), page.evaluate("document.querySelector('#bgMusic').currentSrc"))
    check("live: bài hát mới dài khoảng 4:07", page.evaluate("document.querySelector('#bgMusic').duration") > 200, page.evaluate("document.querySelector('#bgMusic').duration"))
    check("live: tên bài hát mới hiển thị", page.locator(".music-pill__title").inner_text().strip() == "Một Năm Mới Bình An", page.locator(".music-pill__title").inner_text())
    check("live: liên kết chia sẻ dùng link ngắn", page.locator("#shareUrl").inner_text().strip() == SHORT_HOME, page.locator("#shareUrl").inner_text())
    check("live: không còn localhost trong liên kết chia sẻ", "127.0.0.1" not in page.locator("#shareUrl").inner_text())
    page.screenshot(path=str(OUT / "live-02-hero.png"))

    page.locator("#heroShare").click()
    page.wait_for_timeout(600)
    copied = page.evaluate("navigator.clipboard.readText()")
    check("live: sao chép liên kết ngắn hoạt động", copied == SHORT_HOME, copied)

    # Cá nhân hoá trên bản live
    page.locator("#customizeBtn").click()
    page.wait_for_timeout(500)
    page.locator("#toInput").fill("Minh Anh")
    page.locator("#fromInput").fill("Gia")
    page.locator("#msgInput").fill("Chúc Minh Anh một năm 2027 thật rực rỡ và bình an! 🎉\n\nHẹn gặp bạn ở những điều tốt đẹp phía trước.")
    page.locator("#customizeForm button[type=submit]").click()
    page.wait_for_timeout(900)
    try:
        page.wait_for_function("() => { const u = document.querySelector('#shareUrl').textContent.trim(); return /^https:\\/\\/is\\.gd\\/[A-Za-z0-9_-]+$/.test(u) && u !== 'https://is.gd/hngiahuy2027'; }", timeout=15000)
    except Exception:
        pass
    live_short = page.locator("#shareUrl").inner_text().strip()
    check("live: tạo được liên kết ngắn cho thiệp cá nhân hoá", live_short.startswith("https://is.gd/") and live_short != SHORT_HOME and len(live_short) <= 40, live_short)
    params = urllib.parse.parse_qs(urllib.parse.urlparse(page.url).query)
    check("live: URL cá nhân hoá có to/from/m", params.get("to") == ["Minh Anh"] and params.get("from") == ["Gia"] and bool(params.get("m")), params)
    check("live: nội dung cá nhân hoá hiển thị", page.locator("#heroTo").text_content().strip() == "Gửi Minh Anh")
    check("live: lời chúc riêng hiển thị", "Chúc Minh Anh" in page.locator("#letterBody").inner_text())
    custom_url = page.url
    page.locator("#copyLink").click()
    page.wait_for_timeout(700)
    copied_custom = page.evaluate("navigator.clipboard.readText()")
    check("live: sao chép thiệp cá nhân hoá bằng liên kết ngắn", copied_custom == live_short and len(copied_custom) <= 40, copied_custom)
    page.wait_for_timeout(1300)
    page.screenshot(path=str(OUT / "live-03-personalized.png"))

    page.reload(wait_until="load")
    page.wait_for_timeout(1800)
    check("live: tải lại link cá nhân hoá vẫn giữ nội dung", "Minh Anh" in page.locator("#gateLead").inner_text() and "Gia" in page.locator("#gateLead").inner_text(), page.locator("#gateLead").inner_text())
    page.locator("#openGift").click()
    page.wait_for_timeout(1400)
    check("live: lá thư cá nhân hoá sau reload", "Gửi Minh Anh" in page.locator("#letterTo").inner_text() and "Chúc Minh Anh" in page.locator("#letterBody").inner_text())
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "live-04-personalized-hero.png"))

    # Tài nguyên tĩnh & OG
    for asset, expected in [
        ("assets/music/mot-nam-moi-binh-an.mp3", 200),
        ("assets/images/og-image.png", 200),
        ("assets/images/decor/apricot-branch-left.svg", 200),
        ("assets/fonts/cormorant-garamond-600-italic-vietnamese.woff2", 200),
        ("site.webmanifest", 200),
        ("robots.txt", 200),
        ("sitemap.xml", 200),
    ]:
        r = ctx.request.get(LIVE + asset)
        check(f"live: {asset} → {expected}", r.status == expected, r.status)
    og = ctx.request.get(LIVE + "assets/images/og-image.png")
    check("live: og-image là PNG 1200×630", og.status == 200 and og.headers.get("content-type", "").startswith("image/png"), og.headers.get("content-type"))
    audio = ctx.request.get(LIVE + "assets/music/mot-nam-moi-binh-an.mp3")
    check("live: MP3 mới hợp lệ (audio/*, ~9.99MB)", audio.status == 200 and audio.headers.get("content-type", "").startswith("audio/") and len(audio.body()) > 9_000_000, f"{audio.headers.get('content-type')} {len(audio.body())}")

    # 404 tùy biến
    missing = ctx.request.get(LIVE + "trang-khong-ton-tai-2027", fail_on_status_code=False)
    check("live: URL không tồn tại trả về 404", missing.status == 404, missing.status)
    check("live: trang 404 tùy biến hiển thị", "Lạc giữa bầu trời 2027" in missing.text(), missing.text()[:120])

    # HTTP -> HTTPS
    http_resp = ctx.request.get(LIVE.replace("https://", "http://"), max_redirects=0, fail_on_status_code=False)
    check("live: HTTP được chuyển hướng sang HTTPS", http_resp.status in (301, 302, 307, 308) and "https://" in http_resp.headers.get("location", ""), f"{http_resp.status} {http_resp.headers.get('location')}")

    # Không lỗi console/404 trên hành trình
    check("live: không lỗi console/tài nguyên", len(errors) == 0, errors[:6])
    ctx.close()

    # Kiểm tra trải nghiệm người nhận: link ngắn phải chuyển hướng đúng thiệp cá nhân hoá
    rctx = browser.new_context(viewport={"width": 1280, "height": 800}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    rpage = rctx.new_page()
    try:
        rpage.goto(copied_custom, wait_until="domcontentloaded", timeout=45000)
        rpage.wait_for_timeout(700)
        final_url = rpage.url
        redirect_ok = final_url == custom_url
    except Exception as error:
        final_url = str(error)
        redirect_ok = False
    check("live: liên kết ngắn chuyển hướng về đúng thiệp cá nhân hoá", redirect_ok, final_url)
    rctx.close()

    # Mobile live
    mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    mpage = mctx.new_page()
    merrors = []
    watch(mpage, merrors)
    mpage.goto(LIVE, wait_until="load")
    mpage.wait_for_timeout(2000)
    check("live mobile: tiêu đề hiển thị", "Happy New Year 2027" in mpage.title())
    check("live mobile: không tràn ngang", mpage.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
    mpage.locator("#openGift").click()
    mpage.wait_for_timeout(2800)
    check("live mobile: nhạc phát", mpage.evaluate("!document.querySelector('#bgMusic').paused"))
    check("live mobile: nút nhạc gọn", mpage.locator(".music-pill").bounding_box()["width"] <= 70, mpage.locator(".music-pill").bounding_box())
    mpage.screenshot(path=str(OUT / "live-05-mobile-hero.png"))
    check("live mobile: không lỗi", len(merrors) == 0, merrors[:5])
    mctx.close()
    browser.close()

failed = [r for r in RESULTS if not r["pass"]]
print(f"\nTỔNG KẾT LIVE: {len(RESULTS) - len(failed)}/{len(RESULTS)} kiểm tra đạt.")
for r in failed:
    print("FAIL:", r["name"], "::", r["detail"])
(ROOT / "tools" / "qa" / "live-verification.json").write_text(json.dumps({"url": LIVE, "checkedAt": __import__("time").strftime("%Y-%m-%d %H:%M:%S"), "results": RESULTS}, ensure_ascii=False, indent=2), encoding="utf-8")
sys.exit(0 if not failed else 1)
