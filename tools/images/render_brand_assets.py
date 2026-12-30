import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".qa-deps"))
from playwright.sync_api import sync_playwright
from PIL import Image

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
IMAGES = ROOT / "assets" / "images"


def render(page, source: Path, width: int, height: int, out: Path):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(source.as_uri(), wait_until="load")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(600)
    page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": width, "height": height})
    print("Saved", out, out.stat().st_size)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--force-color-profile=srgb", "--hide-scrollbars"])
    page = browser.new_page(viewport={"width": 512, "height": 512}, device_scale_factor=1)
    render(page, ROOT / "tools" / "images" / "icon.html", 512, 512, IMAGES / "icon-512.png")
    page.set_viewport_size({"width": 1200, "height": 630})
    render(page, ROOT / "tools" / "og.html", 1200, 630, IMAGES / "og-image.png")
    browser.close()

icon = Image.open(IMAGES / "icon-512.png").convert("RGB")
icon.resize((192, 192), Image.LANCZOS).save(IMAGES / "icon-192.png", optimize=True)
icon.resize((180, 180), Image.LANCZOS).save(IMAGES / "apple-touch-icon.png", optimize=True)
print("Saved icon-192.png & apple-touch-icon.png")
