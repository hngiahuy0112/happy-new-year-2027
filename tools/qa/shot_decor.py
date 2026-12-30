import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".qa-deps"))
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
preview = ROOT / "tools" / "qa" / "decor" / "preview.html"
out = ROOT / "tools" / "qa" / "decor" / "preview.png"

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True, args=["--hide-scrollbars"])
    page = browser.new_page(viewport={"width": 1300, "height": 1000}, device_scale_factor=1)
    page.goto(preview.as_uri())
    page.wait_for_timeout(1200)
    page.screenshot(path=str(out), full_page=True)
    browser.close()
print("Saved", out)
