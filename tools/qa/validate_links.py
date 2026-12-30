import re, json
from pathlib import Path
root = Path(r"C:\Users\AD\Documents\deepseek-harness\default-workspace\happy-new-year-2027")
missing = []
# HTML references
html = (root / "index.html").read_text(encoding="utf-8")
for attr, url in re.findall(r'(src|href)="([^"]+)"', html):
    if url.startswith(("http://", "https://", "#", "mailto:", "data:")):
        continue
    p = (root / url.split("?")[0]).resolve()
    if not p.exists():
        missing.append(f"index.html {attr}={url}")
# CSS url()
for css in (root / "assets" / "css").glob("*.css"):
    text = css.read_text(encoding="utf-8")
    for url in re.findall(r'url\(["\']?([^"\')]+)', text):
        if url.startswith(("data:", "http")):
            continue
        p = (css.parent / url.split("?")[0]).resolve()
        if not p.exists():
            missing.append(f"{css.name} url={url}")
# manifest
manifest = json.loads((root / "site.webmanifest").read_text(encoding="utf-8"))
for icon in manifest["icons"]:
    if not (root / icon["src"]).exists():
        missing.append("manifest icon " + icon["src"])
# inline JSON-LD refs not needed
# README local links/images
readme = (root / "README.md").read_text(encoding="utf-8")
for url in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', readme):
    if url.startswith(("http", "#")):
        continue
    p = (root / url.split("#")[0]).resolve()
    if not p.exists():
        missing.append(f"README link={url}")
print("MISSING:", missing if missing else "none")
print("Total project files:", sum(1 for p in root.rglob('*') if p.is_file()))
size = sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
print("Project size (all incl. ignored QA):", round(size/1024/1024, 2), "MB")
