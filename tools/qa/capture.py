import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".qa-deps"))
from playwright.sync_api import sync_playwright

OUT = ROOT / "tools" / "qa" / "screens"
OUT.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
URL = "http://127.0.0.1:8765/"

def inspect_page(page, label):
    state = page.evaluate("""() => {
        const a = document.querySelector('#bgMusic');
        const title = document.querySelector('.hero__title');
        return {
            title: document.title,
            audioPaused: a ? a.paused : null,
            audioVolume: a ? a.volume : null,
            audioCurrentTime: a ? a.currentTime : null,
            audioReadyState: a ? a.readyState : null,
            audioDuration: a ? a.duration : null,
            audioError: a && a.error ? a.error.code : null,
            bodyClass: document.body.className,
            gateHidden: document.querySelector('#gate')?.hidden,
            pageInert: document.querySelector('#page')?.hasAttribute('inert'),
            scrollY: Math.round(window.scrollY),
            titleRect: title ? title.getBoundingClientRect().toJSON() : null,
            docHeight: document.documentElement.scrollHeight,
            activeElement: document.activeElement && (document.activeElement.id || document.activeElement.tagName),
        };
    }""")
    print(label, json.dumps(state, ensure_ascii=False))

def run(viewport, tag, open_gate=True, full=False):
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--force-color-profile=srgb", "--hide-scrollbars"])
        context = browser.new_context(viewport=viewport, device_scale_factor=1, locale="vi-VN")
        page = context.new_page()
        errors = []
        page.on("console", lambda msg: errors.append(f"console[{msg.type}]: {msg.text}") if msg.type in ("error", "warning") else None)
        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on("requestfailed", lambda req: errors.append(f"requestfailed: {req.url} {req.failure}"))
        response = page.goto(URL, wait_until="load")
        page.wait_for_timeout(2200)
        print(f"[{tag}] status={response.status if response else None} title={page.title()!r}")
        if full:
            page.screenshot(path=str(OUT / f"{tag}-gate-full.png"), full_page=False)
        page.screenshot(path=str(OUT / f"{tag}-01-gate.png"))
        inspect_page(page, f"{tag} gate")
        if open_gate:
            page.locator("#openGift").click()
            page.wait_for_timeout(3000)
            inspect_page(page, f"{tag} hero")
            page.screenshot(path=str(OUT / f"{tag}-02-hero.png"))
            # scroll to letter
            page.locator("#letter").scroll_into_view_if_needed()
            page.wait_for_timeout(1600)
            page.screenshot(path=str(OUT / f"{tag}-03-letter.png"))
            # click music toggle to test
            page.locator("#musicToggle").click()
            page.wait_for_timeout(700)
            inspect_page(page, f"{tag} after music pause")
            page.locator("#musicToggle").click()
            page.wait_for_timeout(900)
            inspect_page(page, f"{tag} after music resume")
            # scroll wishes
            page.locator("#wishes").scroll_into_view_if_needed()
            page.wait_for_timeout(1400)
            page.screenshot(path=str(OUT / f"{tag}-04-wishes.png"))
            # scroll share
            page.locator("#share").scroll_into_view_if_needed()
            page.wait_for_timeout(1500)
            page.screenshot(path=str(OUT / f"{tag}-05-share.png"))
            # full page after triggering reveals
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(600)
            page.screenshot(path=str(OUT / f"{tag}-06-full.png"), full_page=True)
        print(f"[{tag}] errors:", errors if errors else "none")
        context.close()
        browser.close()

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "desktop"
    if mode == "desktop":
        run({"width": 1440, "height": 900}, "desktop")
    elif mode == "laptop":
        run({"width": 1366, "height": 768}, "laptop")
    elif mode == "mobile":
        run({"width": 390, "height": 844}, "mobile")
    elif mode == "mobile-small":
        run({"width": 360, "height": 640}, "mobile-small")
