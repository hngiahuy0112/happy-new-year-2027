# -*- coding: utf-8 -*-
"""Kiểm thử luồng người dùng thực tế của thiệp bằng Playwright + Chrome."""
from __future__ import annotations

import base64
import datetime as dt
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".qa-deps"))
from playwright.sync_api import sync_playwright

OUT = ROOT / "tools" / "qa" / "screens"
OUT.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
URL = "http://127.0.0.1:8765/"
TZ = ZoneInfo("Asia/Ho_Chi_Minh")
RESULTS = []
SHARE_OFF = "Object.defineProperty(navigator, 'share', { value: undefined, configurable: true });"
SHORT_HOME = "https://is.gd/hngiahuy2027"
SHORT_TEST = "https://is.gd/NY2027test"
DISMISS_CHROME = ["--force-color-profile=srgb", "--hide-scrollbars"]


def check(name, condition, detail=""):
    ok = bool(condition)
    RESULTS.append((name, ok, str(detail)))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""), flush=True)
    return ok


def watch(page, errors):
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.on("requestfailed", lambda r: errors.append(f"requestfailed: {r.url} {r.failure}") if "ERR_ABORTED" not in str(r.failure) else None)
    page.on("response", lambda r: errors.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)


def offset_to(target_local: dt.datetime) -> int:
    now = dt.datetime.now(dt.timezone.utc)
    return int((target_local.astimezone(dt.timezone.utc) - now).total_seconds() * 1000)


def open_gate(page):
    page.locator("#openGift").click()
    page.wait_for_timeout(2600)


def read_clipboard(page):
    return page.evaluate("navigator.clipboard.readText()")


def mock_shortener(ctx, short_url=SHORT_TEST, status=200, capture=None):
    """Chặn is.gd để test ổn định, không phụ thuộc mạng ngoài."""
    def handle(route):
        query = urllib.parse.parse_qs(urllib.parse.urlparse(route.request.url).query)
        if capture is not None:
            capture.append(query)
        headers = {"Access-Control-Allow-Origin": "*"}
        if status != 200:
            route.fulfill(status=status, content_type="application/json", headers=headers,
                          body=json.dumps({"errorcode": 1, "errormessage": "test failure"}))
            return
        route.fulfill(status=200, content_type="application/json", headers=headers,
                      body=json.dumps({"shorturl": short_url}))
    ctx.route("https://is.gd/create.php*", handle)


def wait_short_display(page, expected, timeout=6000):
    try:
        page.wait_for_function(
            "expected => document.querySelector('#shareUrl').textContent.trim() === expected",
            arg=expected, timeout=timeout,
        )
        return True
    except Exception:
        return False


def run_motion_smoke(browser):
    """Kiểm tra nhanh chuyển động bình thường (không thao tác nặng) để tránh timeout trên máy render chậm."""
    print("\n=== MOTION SMOKE ===", flush=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh")
    page = ctx.new_page()
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1600)
    page.locator("#openGift").click()
    page.wait_for_timeout(2600)
    star_pixels = page.evaluate("""() => { const c = document.querySelector('#starfield'); const x = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < x.length; i += 4 * 97) if (x[i] > 0) n++; return n; }""")
    check("motion: bầu trời sao canvas có vẽ", star_pixels > 10, star_pixels)
    fire_pixels = page.evaluate("""() => { const c = document.querySelector('#fireworks'); const x = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < x.length; i += 4 * 97) if (x[i] > 0) n++; return n; }""")
    check("motion: pháo hoa/confetti canvas có vẽ", fire_pixels > 5, fire_pixels)
    ctx.close()


def run_desktop(browser):
    print("\n=== DESKTOP FLOW ===", flush=True)
    errors = []
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=URL.rstrip("/"))
    short_requests = []
    mock_shortener(ctx, capture=short_requests)
    page = ctx.new_page()
    page.add_init_script(SHARE_OFF)
    watch(page, errors)
    resp = page.goto(URL, wait_until="load")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(2200)
    check("desktop tải được trang", resp is not None and resp.status == 200, resp.status if resp else "no response")
    page.wait_for_function("document.querySelector('#bgMusic').readyState >= 1", timeout=15000)
    audio_info = page.evaluate("""() => { const a = document.querySelector('#bgMusic'); return { src: a.currentSrc, duration: a.duration, loop: a.loop }; }""")
    check("nhạc nền dùng tệp MP3 mới", audio_info["src"].endswith("/assets/music/mot-nam-moi-binh-an.mp3"), audio_info["src"])
    check("nhạc nền mới dài khoảng 4:07", 240 < audio_info["duration"] < 255, audio_info["duration"])
    check("nhạc nền mới được phát lặp lại", audio_info["loop"] is True)
    check("tên bài hát mới hiển thị trong trình phát", page.locator(".music-pill__title").text_content().strip() == "Một Năm Mới Bình An", page.locator(".music-pill__title").text_content())

    gate_text = " ".join(page.locator("#gate-title").inner_text().split())
    check("màn mở có tiêu đề Happy New Year 2027", gate_text == "Happy New Year 2027", gate_text)
    check("page bị inert khi còn ở màn mở", page.evaluate("document.querySelector('#page').inert") is True)
    check("audio chưa tự phát khi chưa có cử chỉ", page.evaluate("document.querySelector('#bgMusic').paused") is True)
    check("màn mở không tràn ngang", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
    page.screenshot(path=str(OUT / "final-desktop-01-gate.png"))

    # Hoa mai/đèn lồng/huy hiệu tải được
    broken_imgs = page.evaluate("[...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
    check("tất cả hình ảnh hiển thị đầy đủ", len(broken_imgs) == 0, broken_imgs)

    open_gate(page)
    try:
        page.wait_for_function("() => { const a = document.querySelector('#bgMusic'); return !a.paused && a.currentTime > 1; }", timeout=15000)
    except Exception:
        pass
    check("nhạc tự phát sau khi chạm mở thiệp", page.evaluate("!document.querySelector('#bgMusic').paused && document.querySelector('#bgMusic').currentTime > 1"), page.evaluate("document.querySelector('#bgMusic').currentTime"))
    check("âm lượng fade lên mức nghe", page.evaluate("document.querySelector('#bgMusic').volume") > 0.6, page.evaluate("document.querySelector('#bgMusic').volume"))
    check("màn mở đã ẩn", page.evaluate("document.querySelector('#gate').hidden") is True)
    check("nội dung chính đã bỏ inert", page.evaluate("document.querySelector('#page').inert") is False)
    check("focus chuyển vào tiêu đề hero", page.evaluate("document.activeElement.id") == "hero-title", page.evaluate("document.activeElement.id"))
    check("body chuyển sang trạng thái mở", "is-open" in (page.evaluate("document.body.className") or ""))
    check("tiêu đề hero đúng", " ".join(page.locator("#hero-title").inner_text().split()) == "Happy New Year 2027")
    page.screenshot(path=str(OUT / "final-desktop-02-hero.png"))

    # Đếm ngược khớp với giờ máy
    cd = page.evaluate("""() => {
      const t = new Date(2027, 0, 1, 0, 0, 0, 0).getTime();
      const diff = Math.max(0, Math.floor((t - Date.now()) / 1000));
      return {days: Math.floor(diff / 86400), hours: Math.floor(diff % 86400 / 3600), minutes: Math.floor(diff % 3600 / 60), seconds: diff % 60, text: {d: cdDays.textContent, h: cdHours.textContent, m: cdMinutes.textContent, s: cdSeconds.textContent}, label: countdownLabel.textContent, aria: countdown.getAttribute('aria-label')};
    }""")
    check("đếm ngược khớp ngày/giờ/phút hiện tại", cd["text"]["d"] == f"{cd['days']:02d}" and cd["text"]["h"] == f"{cd['hours']:02d}" and abs(int(cd["text"]["m"]) - cd["minutes"]) <= 1, cd)
    check("đếm ngược có nhãn trợ năng", "2027" in (cd["aria"] or "") and ("Còn" in (cd["aria"] or "") or "đã đến" in (cd["aria"] or "")), cd["aria"])

    # Nhạc bật/tắt
    page.locator("#musicToggle").click()
    page.wait_for_timeout(700)
    check("bấm nút nhạc thì tạm dừng", page.evaluate("document.querySelector('#bgMusic').paused") is True)
    check("aria-pressed=false khi tạm dừng", page.locator("#musicToggle").get_attribute("aria-pressed") == "false")
    check("trạng thái nhãn 'Nhạc nền'", page.locator("#musicStatus").inner_text().strip().lower() == "nhạc nền", page.locator("#musicStatus").inner_text())
    page.locator("#musicToggle").click()
    page.wait_for_timeout(900)
    check("bấm lại thì nhạc tiếp tục", page.evaluate("document.querySelector('#bgMusic').paused") is False)
    check("aria-pressed=true khi đang phát", page.locator("#musicToggle").get_attribute("aria-pressed") == "true")
    check("trạng thái nhãn 'Đang phát'", page.locator("#musicStatus").inner_text().strip().lower() == "đang phát", page.locator("#musicStatus").inner_text())

    # Lá thư
    page.locator("#letter").scroll_into_view_if_needed()
    page.wait_for_timeout(1500)
    check("lá thư reveal khi cuộn tới", "is-visible" in (page.locator(".letter-stage").get_attribute("class") or ""))
    page.screenshot(path=str(OUT / "final-desktop-03-letter.png"))

    # Chia sẻ / sao chép
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(800)
    check("không có Web Share API thì dùng fallback", page.evaluate("typeof navigator.share") == "undefined")
    page.locator("#heroShare").click()
    page.wait_for_timeout(500)
    copied = read_clipboard(page)
    check("heroShare sao chép liên kết ngắn của trang", copied == SHORT_HOME, copied)
    check("toast xuất hiện sau khi sao chép", "is-visible" in (page.locator("#toast").get_attribute("class") or ""))
    page.locator("#share").scroll_into_view_if_needed()
    page.wait_for_timeout(1100)
    page.locator("#copyLink").click()
    page.wait_for_timeout(400)
    copied = read_clipboard(page)
    check("nút Sao chép trong khối chia sẻ hoạt động", copied == SHORT_HOME, copied)
    check("nút Sao chép đổi nhãn xác nhận", page.locator("#copyLinkLabel").inner_text().strip() == "Đã sao chép", page.locator("#copyLinkLabel").inner_text())
    check("shareUrl hiển thị liên kết ngắn", page.locator("#shareUrl").inner_text().strip() == SHORT_HOME, page.locator("#shareUrl").inner_text())
    page.screenshot(path=str(OUT / "final-desktop-05-share.png"))

    # Hộp thoại cá nhân hoá
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(700)
    page.locator("#customizeBtn").click()
    page.wait_for_timeout(500)
    check("dialog mở bằng showModal", page.evaluate("document.querySelector('#customizeDialog').open") is True)
    check("focus ban đầu vào ô Gửi đến", page.evaluate("document.activeElement.id") == "toInput", page.evaluate("document.activeElement.id"))
    check("giá trị mặc định của ô Gửi đến là rỗng", page.locator("#toInput").input_value() == "")
    check("textarea điền sẵn lời chúc mặc định", len(page.locator("#msgInput").input_value()) > 100)
    page.screenshot(path=str(OUT / "final-desktop-07-dialog.png"))
    page.locator("#toInput").fill("Minh Anh")
    page.locator("#fromInput").fill("Gia")
    custom_msg = "Chúc Minh Anh một năm 2027 thật rực rỡ! 🎉\n\nMong mọi điều đẹp đẽ sẽ đến với bạn, và mỗi ngày đều có một lý do để mỉm cười."
    page.locator("#msgInput").fill(custom_msg)
    page.wait_for_timeout(200)
    check("bộ đếm ký tự cập nhật", page.locator("#msgCount").inner_text().endswith("/420"), page.locator("#msgCount").inner_text())
    page.locator("#resetMsg").click()
    page.wait_for_timeout(150)
    check("nút dùng lời chúc mặc định hoạt động", page.locator("#msgInput").input_value().startswith("Năm 2026 sắp khép lại"))
    page.locator("#toInput").fill("Minh Anh")
    page.locator("#fromInput").fill("Gia")
    page.locator("#msgInput").fill(custom_msg)
    page.locator("#customizeForm button[type=submit]").click()
    page.wait_for_timeout(1100)
    check("dialog đóng sau khi lưu", page.evaluate("document.querySelector('#customizeDialog').open") is False)
    check("liên kết ngắn được tạo sau khi lưu", wait_short_display(page, SHORT_TEST), page.locator("#shareUrl").inner_text())
    check("is.gd nhận đúng URL cá nhân hoá", bool(short_requests) and short_requests[-1].get("url") == [page.url], short_requests[-1].get("url") if short_requests else None)
    check("liên kết chia sẻ ngắn hơn URL cá nhân hoá", len(SHORT_TEST) < len(page.url), f"{len(SHORT_TEST)} vs {len(page.url)}")
    params = urllib.parse.parse_qs(urllib.parse.urlparse(page.url).query)
    check("URL có tham số to/from", params.get("to") == ["Minh Anh"] and params.get("from") == ["Gia"], params)
    check("URL có tham số m đã mã hoá", bool(params.get("m")), params.get("m"))
    check("hero cập nhật tên người nhận", page.locator("#heroTo").text_content().strip() == "Gửi Minh Anh", page.locator("#heroTo").text_content())
    check("hero cập nhật tên người gửi", page.locator("#heroFrom").text_content().strip() == "Gia", page.locator("#heroFrom").text_content())
    check("tiêu đề tab cập nhật", "Minh Anh" in page.title(), page.title())
    check("lá thư cập nhật lời chúc riêng", "Chúc Minh Anh một năm 2027 thật rực rỡ!" in page.locator("#letterBody").inner_text())
    check("emoji và đoạn văn được giữ nguyên", "🎉" in page.locator("#letterBody").inner_text() and page.locator("#letterBody p").count() == 2, page.locator("#letterBody p").count())
    check("og:url cập nhật theo liên kết", page.locator("#ogUrl").get_attribute("content") == page.url)
    check("toast xác nhận cá nhân hoá", "cá nhân hoá" in page.locator("#toastText").inner_text().lower(), page.locator("#toastText").inner_text())
    page.wait_for_timeout(900)
    check("tự cuộn về đầu thiệp sau khi lưu", page.evaluate("window.scrollY") < 8, page.evaluate("window.scrollY"))
    page.wait_for_timeout(1200)
    page.screenshot(path=str(OUT / "final-desktop-08-personalized-hero.png"))

    # Sao chép URL mới sau cá nhân hoá
    page.locator("#heroShare").click()
    page.wait_for_timeout(500)
    copied = read_clipboard(page)
    check("sao chép sau cá nhân hoá dùng liên kết ngắn", copied == SHORT_TEST, copied)
    check("không gọi lại is.gd khi đã có liên kết ngắn", len(short_requests) == 1, len(short_requests))

    # Tải lại trang với URL cá nhân hoá
    page.reload(wait_until="load")
    page.wait_for_timeout(1800)
    check("tải lại vẫn giữ tên người nhận", "Minh Anh" in page.locator("#gateLead").inner_text(), page.locator("#gateLead").inner_text())
    check("tải lại vẫn giữ người gửi", "từ Gia" in page.locator("#gateLead").inner_text(), page.locator("#gateLead").inner_text())
    open_gate(page)
    check("tải lại vẫn giữ lời chúc riêng", "Chúc Minh Anh" in page.locator("#letterBody").inner_text())
    check("lá thư xưng tên người nhận", page.locator("#letterTo").inner_text().strip() == "Gửi Minh Anh,", page.locator("#letterTo").inner_text())
    check("lá thư ký tên người gửi", page.locator("#letterFrom").inner_text().strip() == "Gia")
    check("shareUrl sau reload vẫn đúng", page.locator("#shareUrl").inner_text().strip() == page.url)
    page.locator("#share").scroll_into_view_if_needed()
    page.wait_for_timeout(700)
    page.locator("#copyLink").click()
    page.wait_for_timeout(800)
    copied = read_clipboard(page)
    check("sau reload, sao chép tạo lại liên kết ngắn", copied == SHORT_TEST, copied)
    check("sau reload, ô chia sẻ cập nhật liên kết ngắn", page.locator("#shareUrl").inner_text().strip() == SHORT_TEST, page.locator("#shareUrl").inner_text())

    # Liên kết nội bộ & trợ năng cơ bản
    anchor_missing = page.evaluate("[...document.querySelectorAll('a[href^=\"#\"]')].map(a => a.getAttribute('href')).filter(h => h.length > 1 && !document.querySelector(h))")
    check("mọi liên kết neo nội bộ có đích", len(anchor_missing) == 0, anchor_missing)
    nameless_buttons = page.evaluate("[...document.querySelectorAll('button')].filter(b => !b.offsetParent).length")  # chỉ thống kê
    a11y = page.evaluate("""() => {
      const vis = el => !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
      const buttons = [...document.querySelectorAll('button')].filter(vis).filter(b => !((b.innerText || '').trim() || b.getAttribute('aria-label')));
      const imgs = [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt'));
      return {buttons: buttons.map(b => b.id || b.className), imgs: imgs.map(i => i.src), h1: [...document.querySelectorAll('h1')].filter(vis).length};
    }""")
    check("mọi nút hiển thị đều có tên", len(a11y["buttons"]) == 0, a11y["buttons"])
    check("mọi ảnh đều có thuộc tính alt", len(a11y["imgs"]) == 0, a11y["imgs"])
    check("chỉ có một h1 hiển thị", a11y["h1"] == 1, a11y["h1"])
    check("không có lỗi console/tài nguyên", len(errors) == 0, errors[:6])
    ctx.close()


def run_native_share(browser):
    print("\n=== NATIVE SHARE SPY ===", flush=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 800}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    page = ctx.new_page()
    page.add_init_script("navigator.share = async (data) => { window.__shared = data; };")
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1000)
    open_gate(page)
    page.locator("#shareNative").scroll_into_view_if_needed()
    page.wait_for_timeout(600)
    page.locator("#shareNative").click()
    page.wait_for_timeout(500)
    shared = page.evaluate("window.__shared || null")
    check("Web Share API được gọi khi có hỗ trợ", shared is not None and shared.get("url") == SHORT_HOME, shared)
    check("nội dung chia sẻ có tên sự kiện", shared is not None and "Happy New Year 2027" in shared.get("text", ""), shared.get("text") if shared else "")
    ctx.close()


def run_xss_and_limits(browser):
    print("\n=== XSS / LIMIT / URL COMPAT ===", flush=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 800}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    page = ctx.new_page()
    errs = []
    watch(page, errs)
    payload_to = '<img src=x onerror="window.__xss=1">'
    payload_msg = '<script>window.__xss=2</script><b>Chúc năm mới</b>\n\nDòng 2 & <3'
    query = urllib.parse.urlencode({"to": payload_to, "from": "A & B <3", "msg": payload_msg})
    page.goto(URL + "?" + query, wait_until="load")
    page.wait_for_timeout(1200)
    open_gate(page)
    page.wait_for_timeout(800)
    check("không thực thi mã độc từ tham số URL", page.evaluate("window.__xss === undefined"))
    check("không chèn thẻ HTML từ tham số to", page.locator("#heroTo").text_content().startswith("Gửi <img"), page.locator("#heroTo").text_content())
    check("không có ảnh chèn ngoài ý muốn", page.locator('img[src="x"]').count() == 0)
    check("không có thẻ script trong lá thư", page.locator("#letterBody script").count() == 0)
    check("nội dung chữ được hiển thị nguyên văn", "Chúc năm mới" in page.locator("#letterBody").inner_text() and "Dòng 2 & <3" in page.locator("#letterBody").inner_text())
    check("không lỗi khi dữ liệu có ký tự đặc biệt", len(errs) == 0, errs[:3])
    ctx.close()

    # Giới hạn độ dài
    ctx2 = browser.new_context(viewport={"width": 1280, "height": 800}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    page2 = ctx2.new_page()
    long_to = "Tên rất dài " * 8
    long_msg = "Nội dung " * 80
    q2 = urllib.parse.urlencode({"to": long_to, "msg": long_msg})
    page2.goto(URL + "?" + q2, wait_until="load")
    page2.wait_for_timeout(1000)
    open_gate(page2)
    page2.wait_for_timeout(500)
    hero_to = page2.locator("#heroTo").text_content().replace("Gửi ", "", 1)
    msg_text = page2.locator("#letterBody").inner_text()
    check("tên người nhận bị giới hạn 32 ký tự", len(hero_to) == 32, len(hero_to))
    check("lời chúc bị giới hạn 420 ký tự", len(msg_text) <= 420, len(msg_text))
    ctx2.close()


def run_newyear(browser):
    print("\n=== COUNTDOWN / NEW YEAR ===", flush=True)
    # Sau Giao thừa 5 giây
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    page = ctx.new_page()
    offset = offset_to(dt.datetime(2027, 1, 1, 0, 0, 5, tzinfo=TZ))
    page.add_init_script(f"window.__NY_TEST_OFFSET_MS__ = {offset};")
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1400)
    open_gate(page)
    page.wait_for_timeout(2300)
    check("sau Giao thừa hiển thị trạng thái chúc mừng", "is-celebrating" in (page.locator("#countdown").get_attribute("class") or ""))
    check("sau Giao thừa nhãn đổi thành đã gõ cửa", page.locator("#countdownLabel").text_content().strip() == "Năm mới 2027 đã gõ cửa", page.locator("#countdownLabel").text_content())
    check("sau Giao thừa các số về 00", [page.locator(x).inner_text() for x in ("#cdDays", "#cdHours", "#cdMinutes", "#cdSeconds")] == ["00", "00", "00", "00"])
    check("aria-label chúc mừng sau Giao thừa", "đã đến" in (page.locator("#countdown").get_attribute("aria-label") or ""), page.locator("#countdown").get_attribute("aria-label"))
    page.screenshot(path=str(OUT / "final-desktop-09-after-newyear.png"))
    ctx.close()

    # Đang đếm ngược và vượt mốc Giao thừa
    ctx2 = browser.new_context(viewport={"width": 1440, "height": 900}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    page2 = ctx2.new_page()
    offset2 = offset_to(dt.datetime(2026, 12, 31, 23, 59, 56, tzinfo=TZ))
    page2.add_init_script(f"window.__NY_TEST_OFFSET_MS__ = {offset2};")
    page2.goto(URL, wait_until="load")
    page2.wait_for_timeout(900)
    open_gate(page2)
    crossed = False
    toast_seen = ""
    for _ in range(35):
        page2.wait_for_timeout(250)
        if "is-celebrating" in (page2.locator("#countdown").get_attribute("class") or ""):
            crossed = True
            toast_seen = page2.locator("#toastText").inner_text()
            if "Năm mới 2027 đã đến" in toast_seen:
                break
    check("vượt mốc Giao thừa chuyển trạng thái", crossed, page2.locator("#countdownLabel").text_content())
    check("có toast khi năm mới gõ cửa", "Năm mới 2027 đã đến" in toast_seen, toast_seen)
    page2.screenshot(path=str(OUT / "final-desktop-10-crossing.png"))
    ctx2.close()


def run_mobile(browser):
    print("\n=== MOBILE 390x844 ===", flush=True)
    errors = []
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=URL.rstrip("/"))
    mock_shortener(ctx)
    page = ctx.new_page()
    page.add_init_script(SHARE_OFF)
    watch(page, errors)
    page.goto(URL, wait_until="load")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(1800)
    check("mobile: gate button trong màn hình", page.locator("#openGift").bounding_box()["y"] + page.locator("#openGift").bounding_box()["height"] <= 844)
    check("mobile: gate không tràn ngang", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
    page.screenshot(path=str(OUT / "final-mobile-01-gate.png"))
    open_gate(page)
    page.wait_for_timeout(500)
    check("mobile: nhạc tự phát", page.evaluate("!document.querySelector('#bgMusic').paused"))
    pill_w = page.locator(".music-pill").bounding_box()["width"]
    check("mobile: nút nhạc gọn (≤ 70px)", pill_w <= 70, pill_w)
    check("mobile: meta nhạc ẩn", page.locator(".music-pill__meta").is_visible() is False)
    check("mobile: hero không tràn ngang", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
    check("mobile: CTA hero nằm trong màn hình đầu", page.locator(".hero__actions").bounding_box()["y"] + page.locator(".hero__actions").bounding_box()["height"] <= 844, page.locator(".hero__actions").bounding_box())
    page.screenshot(path=str(OUT / "final-mobile-02-hero.png"))
    page.locator("#letter").scroll_into_view_if_needed()
    page.wait_for_timeout(1400)
    page.screenshot(path=str(OUT / "final-mobile-03-letter.png"))
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(600)
    page.locator("#customizeBtn").click()
    page.wait_for_timeout(600)
    dbox = page.locator("#customizeDialog").bounding_box()
    check("mobile: dialog nằm gọn trong viewport", dbox["x"] >= 0 and dbox["y"] >= 0 and dbox["x"] + dbox["width"] <= 390.5 and dbox["y"] + dbox["height"] <= 844.5, dbox)
    fs = page.locator("#toInput").evaluate("el => getComputedStyle(el).fontSize")
    check("mobile: input ≥ 16px để iOS không zoom", float(fs.replace("px", "")) >= 16, fs)
    page.screenshot(path=str(OUT / "final-mobile-07-dialog.png"))
    page.locator("#toInput").fill("Người thương")
    page.locator("#fromInput").fill("Mình")
    page.locator("#msgInput").fill("Chúc bạn năm 2027 thật nhiều niềm vui và thật bình an. Hẹn gặp nhau ở những điều tốt đẹp phía trước!")
    page.locator("#customizeForm button[type=submit]").click()
    page.wait_for_timeout(1000)
    check("mobile: lưu thiệp riêng thành công", page.locator("#heroTo").text_content().strip() == "Gửi Người thương", page.locator("#heroTo").text_content())
    check("mobile: tạo được liên kết ngắn", wait_short_display(page, SHORT_TEST), page.locator("#shareUrl").inner_text())
    page.wait_for_timeout(900)
    page.locator("#share").scroll_into_view_if_needed()
    page.wait_for_timeout(1300)
    page.screenshot(path=str(OUT / "final-mobile-05-share.png"))
    page.locator("#copyLink").click()
    page.wait_for_timeout(450)
    copied = read_clipboard(page)
    check("mobile: sao chép liên kết ngắn", copied == SHORT_TEST, copied)
    # tap target check cho nút chính
    targets = page.evaluate("""() => [...document.querySelectorAll('button, a.btn')].filter(e => e.offsetParent).map(e => {const r=e.getBoundingClientRect(); return {id:e.id||e.className.split(' ')[0], w:Math.round(r.width), h:Math.round(r.height)};}).filter(x => x.w < 44 || x.h < 40)""")
    check("mobile: không có nút chính quá nhỏ", len(targets) == 0, targets[:6])
    check("mobile: không lỗi console/tài nguyên", len(errors) == 0, errors[:5])
    ctx.close()


def run_small(browser):
    for (w, h) in [(360, 640), (320, 568)]:
        print(f"\n=== SMALL {w}x{h} ===", flush=True)
        ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=True, has_touch=True, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
        page = ctx.new_page()
        page.goto(URL, wait_until="load")
        page.wait_for_timeout(1600)
        btn = page.locator("#openGift").bounding_box()
        check(f"{w}: nút mở hiển thị trọn vẹn", btn["y"] >= 0 and btn["y"] + btn["height"] <= h + 1 and btn["x"] >= 0 and btn["x"] + btn["width"] <= w, btn)
        check(f"{w}: gate không tràn ngang", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        page.screenshot(path=str(OUT / f"final-{w}-01-gate.png"))
        open_gate(page)
        page.wait_for_timeout(500)
        actions = page.locator(".hero__actions").bounding_box()
        check(f"{w}: CTA hero nằm trong màn hình", actions["y"] + actions["height"] <= h + 1, actions)
        check(f"{w}: hero không tràn ngang", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        try:
            page.locator("#heroShare").click(trial=True, timeout=2500)
            check(f"{w}: CTA không bị nút nhạc/hoạ tiết che", True)
        except Exception as error:
            check(f"{w}: CTA không bị nút nhạc/hoạ tiết che", False, str(error).splitlines()[0][:100])
        if w == 320:
            dock_visible = page.locator("#musicDock").evaluate("el => getComputedStyle(el).visibility") == "visible"
            check("320: nút nhạc tạm ẩn ở đầu trang để không che CTA", dock_visible is False, dock_visible)
            page.evaluate("window.scrollTo(0, 140)")
            page.wait_for_timeout(700)
            dock_after = page.locator("#musicDock").evaluate("el => getComputedStyle(el).visibility")
            check("320: nút nhạc xuất hiện sau khi cuộn", dock_after == "visible", dock_after)
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(300)
        page.screenshot(path=str(OUT / f"final-{w}-02-hero.png"))
        # Mở dialog
        page.locator("#customizeBtn").click()
        page.wait_for_timeout(600)
        dbox = page.locator("#customizeDialog").bounding_box()
        check(f"{w}: dialog không tràn ngang", dbox["x"] >= 0 and dbox["x"] + dbox["width"] <= w + 1, dbox)
        page.screenshot(path=str(OUT / f"final-{w}-07-dialog.png"))
        ctx.close()


def run_reduced_motion(browser):
    print("\n=== REDUCED MOTION ===", flush=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 800}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    page = ctx.new_page()
    errors = []
    watch(page, errors)
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1000)
    page.screenshot(path=str(OUT / "final-reduced-01-gate.png"))
    open_gate(page)
    page.wait_for_timeout(1200)
    check("reduced motion: mở thiệp vẫn hoạt động", page.evaluate("document.querySelector('#gate').hidden") is True)
    check("reduced motion: nội dung hero hiện rõ", page.locator("#hero-title").evaluate("el => getComputedStyle(el).opacity") == "1", page.locator("#hero-title").evaluate("el => getComputedStyle(el).opacity"))
    check("reduced motion: không có lỗi", len(errors) == 0, errors[:4])
    page.screenshot(path=str(OUT / "final-reduced-02-hero.png"))
    ctx.close()


def run_tablet(browser):
    print("\n=== TABLET 768x1024 ===", flush=True)
    ctx = browser.new_context(viewport={"width": 768, "height": 1024}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    page = ctx.new_page()
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1600)
    page.screenshot(path=str(OUT / "final-tablet-01-gate.png"))
    open_gate(page)
    page.wait_for_timeout(800)
    check("tablet: không tràn ngang", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
    page.screenshot(path=str(OUT / "final-tablet-02-hero.png"))
    ctx.close()


def run_shortener_failure(browser):
    print("\n=== SHORTENER FALLBACK ===", flush=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 800}, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", reduced_motion="reduce")
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=URL.rstrip("/"))
    mock_shortener(ctx, status=503)
    page = ctx.new_page()
    page.add_init_script(SHARE_OFF)
    msg = "Chúc Minh Anh một năm mới bình an!"
    encoded = base64.urlsafe_b64encode(msg.encode("utf-8")).decode("ascii").rstrip("=")
    page.goto(URL + "?" + urllib.parse.urlencode({"to": "Minh Anh", "from": "Gia", "m": encoded}), wait_until="load")
    page.wait_for_timeout(1000)
    open_gate(page)
    page.wait_for_timeout(500)
    page.locator("#share").scroll_into_view_if_needed()
    page.wait_for_timeout(700)
    page.locator("#copyLink").click()
    page.wait_for_timeout(1200)
    copied = read_clipboard(page)
    check("khi is.gd lỗi, vẫn sao chép được liên kết đầy đủ", copied == page.url, copied)
    check("khi is.gd lỗi, ô chia sẻ quay về URL đầy đủ", page.locator("#shareUrl").inner_text().strip() == page.url, page.locator("#shareUrl").inner_text())
    check("khi is.gd lỗi, toast báo dùng liên kết đầy đủ", "đầy đủ" in page.locator("#toastText").inner_text().lower(), page.locator("#toastText").inner_text())
    page.screenshot(path=str(OUT / "final-desktop-11-shortener-fallback.png"))
    ctx.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True, args=DISMISS_CHROME)
        run_motion_smoke(browser)
        run_desktop(browser)
        run_native_share(browser)
        run_xss_and_limits(browser)
        run_newyear(browser)
        run_mobile(browser)
        run_small(browser)
        run_reduced_motion(browser)
        run_tablet(browser)
        run_shortener_failure(browser)
        browser.close()

    failed = [r for r in RESULTS if not r[1]]
    print("\n==================================================")
    print(f"TỔNG KẾT: {len(RESULTS) - len(failed)}/{len(RESULTS)} kiểm tra đạt.")
    if failed:
        print("KIỂM TRA CHƯA ĐẠT:")
        for name, _, detail in failed:
            print(" -", name, "::", detail)
    (ROOT / "tools" / "qa" / "last-test-results.json").write_text(json.dumps([{"name": n, "pass": ok, "detail": d} for n, ok, d in RESULTS], ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(0 if not failed else 1)
