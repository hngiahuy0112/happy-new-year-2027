#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tạo skyline, noise, favicon và các icon tĩnh cho thiệp 2027 (không cần asset ngoài)."""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / "assets" / "images"
IMAGES.mkdir(parents=True, exist_ok=True)
rng = random.Random(2701)


def make_noise() -> None:
    rng_np = np.random.default_rng(2701)
    size = 160
    base = rng_np.normal(128, 18, (size, size))
    # làm mềm nhẹ để noise trông như giấy/hạt phim
    base = (base + np.roll(base, 1, 0) + np.roll(base, 1, 1) + np.roll(base, -1, 0)) / 4
    base = np.clip(base, 0, 255).astype(np.uint8)
    img = Image.fromarray(base, mode="L").convert("RGB")
    img.save(IMAGES / "noise.png", optimize=True)
    print("noise.png")


def make_skyline() -> None:
    far = []
    near = []
    windows = []
    x = -20
    while x < 1620:
        w = rng.uniform(34, 80)
        h = rng.uniform(55, 140)
        far.append(f'<rect x="{x:.1f}" y="{320 - h:.1f}" width="{w:.1f}" height="{h:.1f}"/>')
        if rng.random() < 0.25:
            far.append(f'<rect x="{x + w * 0.38:.1f}" y="{320 - h - 16:.1f}" width="{w * 0.24:.1f}" height="16"/>')
        x += w + rng.uniform(1, 16)

    x = -40
    while x < 1640:
        w = rng.uniform(30, 84)
        h = rng.uniform(70, 190)
        if rng.random() < 0.14:
            h *= 1.25
        top = 320 - h
        near.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.2"/>')
        # rooftop shapes
        roll = rng.random()
        if roll < 0.25:
            near.append(f'<rect x="{x + w * 0.25:.1f}" y="{top - 12:.1f}" width="{w * 0.5:.1f}" height="12" rx="1"/>')
            near.append(f'<rect x="{x + w * 0.42:.1f}" y="{top - 32:.1f}" width="{w * 0.16:.1f}" height="20" rx="1"/>')
            near.append(f'<path d="M{x + w * 0.5:.1f} {top - 32:.1f} v-22" stroke="#0a0b20" stroke-width="2"/>')
        elif roll < 0.45:
            near.append(f'<path d="M{x + w * 0.5:.1f} {top:.1f} v-28" stroke="#0a0b20" stroke-width="2"/>')
            near.append(f'<circle cx="{x + w * 0.5:.1f}" cy="{top - 27:.1f}" r="2.2" fill="#ff9fae" opacity=".8"/>')
        elif roll < 0.62:
            near.append(f'<path d="M{x + w * 0.15:.1f} {top:.1f} L{x + w * 0.5:.1f} {top - 15:.1f} L{x + w * 0.85:.1f} {top:.1f}Z"/>')

        # windows: lưới thưa, có chọn lọc để trông tự nhiên
        cols = max(1, int(w // 12))
        rows = max(1, int(h // 17))
        for row in range(rows):
            for col in range(cols):
                if rng.random() < 0.38:
                    wx = x + (col + 0.5) * (w / cols) - 1.6
                    wy = top + 10 + row * 16 + rng.uniform(-1, 1)
                    if wy < 302:
                        roll_w = rng.random()
                        color = "#ffd58a" if roll_w < 0.76 else "#ffb2a1" if roll_w < 0.93 else "#b6d4ff"
                        op = rng.uniform(0.34, 0.82)
                        windows.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="3.1" height="5.2" rx=".6" fill="{color}" opacity="{op:.2f}"/>')
        x += w + rng.uniform(3, 18)

    # Ferris wheel
    cx, cy, radius = 1292, 158, 94
    wheel = [f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="#18173a" stroke-width="5"/>',
             f'<circle cx="{cx}" cy="{cy}" r="{radius - 11}" fill="none" stroke="#f4cf87" stroke-opacity=".22" stroke-width="1.4"/>']
    for index in range(16):
        angle = index * math.tau / 16
        ex, ey = cx + math.cos(angle) * radius, cy + math.sin(angle) * radius
        wheel.append(f'<path d="M{cx} {cy} L{ex:.1f} {ey:.1f}" stroke="#2a2952" stroke-width="1.4" opacity=".9"/>')
        if index % 2 == 0:
            wheel.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4.4" fill="#0b0c22" stroke="#f4cf87" stroke-opacity=".7" stroke-width="1.4"/>')
            wheel.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="1.5" fill="#ffd993" opacity=".9"/>')
    wheel += [f'<path d="M{cx} {cy} L{cx - 50} 320 M{cx} {cy} L{cx + 50} 320" stroke="#111029" stroke-width="5"/>',
              f'<path d="M{cx} {cy} L{cx - 50} 320 M{cx} {cy} L{cx + 50} 320" stroke="#f4cf87" stroke-opacity=".18" stroke-width="1.4"/>',
              f'<circle cx="{cx}" cy="{cy}" r="8" fill="#0a0b20" stroke="#f4cf87" stroke-opacity=".55" stroke-width="2"/>',
              f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="#ffe7b3"/>']

    # Tháp quan sát
    tower = ['<g>',
             '<path d="M246 320 L252 118 L274 118 L280 320Z" fill="#080a1d"/>',
             '<path d="M263 118 L263 58 M256 86 L270 86" stroke="#0a0b20" stroke-width="3" stroke-linecap="round"/>',
             '<circle cx="263" cy="57" r="2.6" fill="#ff9fae"/>',
             '<path d="M244 150 Q263 136 282 150 L283 165 Q263 150 243 165Z" fill="#0a0b20"/>',
             '<path d="M245 151 Q263 138 281 151" fill="none" stroke="#f4cf87" stroke-opacity=".45" stroke-width="1.4"/>',
             '<rect x="252" y="172" width="22" height="48" rx="2" fill="#0a0b20"/>',
             '<g fill="#ffd58a" opacity=".55"><rect x="256" y="180" width="3" height="6"/><rect x="263" y="180" width="3" height="6"/><rect x="270" y="180" width="2.6" height="6"/><rect x="256" y="195" width="3" height="6"/><rect x="264" y="195" width="3" height="6"/><rect x="271" y="195" width="2.4" height="6"/></g>',
             '<path d="M250 270 L257 270 L255 320 L244 320Z" fill="#f4cf87" opacity=".16"/>',
             '</g>']

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 320" width="1600" height="320" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
  <defs>
    <linearGradient id="far" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#302b66"/><stop offset="1" stop-color="#141433"/>
    </linearGradient>
    <linearGradient id="near" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#11122f"/><stop offset="1" stop-color="#050612"/>
    </linearGradient>
    <radialGradient id="horizon" cx="50%" cy="100%" r="68%">
      <stop offset="0" stop-color="#ffb276" stop-opacity=".34"/>
      <stop offset=".45" stop-color="#e0807d" stop-opacity=".13"/>
      <stop offset="1" stop-color="#e0807d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="baseFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#050714" stop-opacity="0"/>
      <stop offset=".72" stop-color="#050714" stop-opacity=".35"/>
      <stop offset="1" stop-color="#050714" stop-opacity=".92"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="1600" height="320" fill="url(#horizon)"/>
  <g fill="url(#far)" opacity=".82">{''.join(far)}</g>
  <g opacity=".88">{''.join(wheel)}</g>
  <g fill="url(#near)" stroke="#2e2b55" stroke-opacity=".28" stroke-width=".8">{''.join(near)}</g>
  {''.join(tower)}
  <g>{''.join(windows)}</g>
  <rect x="0" y="250" width="1600" height="70" fill="url(#baseFade)"/>
</svg>'''
    (IMAGES / "skyline.svg").write_text(svg, encoding="utf-8")
    print("skyline.svg", round((IMAGES / "skyline.svg").stat().st_size / 1024, 1), "KB")


def make_favicon() -> None:
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#1b1b4c"/><stop offset=".55" stop-color="#0d0e2a"/><stop offset="1" stop-color="#3b142c"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="46%" r="55%">
      <stop offset="0" stop-color="#ffd994" stop-opacity=".42"/><stop offset="1" stop-color="#ffd994" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="star" cx="38%" cy="32%" r="72%">
      <stop offset="0" stop-color="#fffaf0"/><stop offset=".42" stop-color="#ffe2a8"/><stop offset=".8" stop-color="#e6b160"/><stop offset="1" stop-color="#b87e38"/>
    </radialGradient>
  </defs>
  <rect x="0" y="0" width="64" height="64" rx="16" fill="url(#bg)"/>
  <circle cx="32" cy="30" r="27" fill="url(#glow)"/>
  <rect x="2.2" y="2.2" width="59.6" height="59.6" rx="14" fill="none" stroke="#f4cf87" stroke-opacity=".42" stroke-width="1.2"/>
  <g transform="translate(32 29)">
    <path d="M0 -18 C2.6 -7 6 -3.6 17 0 C6 3.6 2.6 7 0 18 C-2.6 7 -6 3.6 -17 0 C-6 -3.6 -2.6 -7 0 -18Z" fill="url(#star)"/>
    <path d="M0 -18 C2.6 -7 6 -3.6 17 0 C6 3.6 2.6 7 0 18 C-2.6 7 -6 3.6 -17 0 C-6 -3.6 -2.6 -7 0 -18Z" transform="rotate(45) scale(.58)" fill="url(#star)" opacity=".86"/>
    <circle r="2.6" fill="#fffaf0"/>
  </g>
  <text x="32" y="55.5" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="10.5" font-weight="700" letter-spacing="1.4" fill="#ffe7b3">2027</text>
</svg>'''
    (IMAGES / "favicon.svg").write_text(svg, encoding="utf-8")
    print("favicon.svg")


if __name__ == "__main__":
    make_noise()
    make_skyline()
    make_favicon()
