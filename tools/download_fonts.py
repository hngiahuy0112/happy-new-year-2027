import re, pathlib, urllib.request

root = pathlib.Path(r"C:\Users\AD\Documents\deepseek-harness\default-workspace\happy-new-year-2027")
css = (root / "tools" / "fonts-google.css").read_text(encoding="utf-8")
blocks = re.findall(r"/\*\s*([\w-]+)\s*\*/\s*@font-face\s*\{([^}]+)\}", css)
wanted = {
    ("Be Vietnam Pro", "normal"): {"300", "400", "500", "600"},
    ("Cormorant Garamond", "normal"): {"500", "600"},
    ("Cormorant Garamond", "italic"): {"400", "500", "600"},
}
out_css = ["/* Self-hosted fonts — Cormorant Garamond & Be Vietnam Pro (SIL Open Font License) */"]
ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
count = 0
total = 0
for subset, body in blocks:
    if subset not in ("vietnamese", "latin"):
        continue
    family = re.search(r"font-family:\s*'([^']+)'", body).group(1)
    style = re.search(r"font-style:\s*(\w+)", body).group(1)
    weight = re.search(r"font-weight:\s*(\d+)", body).group(1)
    if weight not in wanted.get((family, style), set()):
        continue
    url = re.search(r"url\((https://[^)]+\.woff2)\)", body).group(1)
    slug = family.lower().replace(" ", "-")
    fname = f"{slug}-{weight}-{style}-{subset}.woff2"
    dest = root / "assets" / "fonts" / fname
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    dest.write_bytes(data)
    total += len(data)
    count += 1
    out_css.append(f"""@font-face {{
  font-family: '{family}';
  font-style: {style};
  font-weight: {weight};
  font-display: swap;
  src: url('../fonts/{fname}') format('woff2');
  unicode-range: {re.search(r'unicode-range:\s*([^;]+);', body).group(1)};
}}""")
    print(f"OK {fname} ({len(data)//1024} KB)")

(root / "assets" / "css" / "fonts.css").write_text("\n\n".join(out_css) + "\n", encoding="utf-8")
print(f"DONE: {count} files, {total/1024:.0f} KB")
