#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh bộ hoạ tiết SVG gốc cho thiệp Happy New Year 2027.

Mọi hình đều được vẽ bằng code (không dùng asset tải về). Chạy:
    python tools/decor/generate_decor.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "images" / "decor"
OUT.mkdir(parents=True, exist_ok=True)
RNG = random.Random(2027)


def defs_common(prefix: str = "") -> str:
    return f"""
  <defs>
    <radialGradient id="{prefix}halo" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#ffe9b8" stop-opacity=".62"/>
      <stop offset=".45" stop-color="#f4cf87" stop-opacity=".22"/>
      <stop offset="1" stop-color="#f4cf87" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{prefix}petal" cx="50%" cy="42%" r="68%">
      <stop offset="0" stop-color="#fff8e3"/>
      <stop offset=".44" stop-color="#ffe3a4"/>
      <stop offset=".82" stop-color="#f3c873"/>
      <stop offset="1" stop-color="#dea54c"/>
    </radialGradient>
    <radialGradient id="{prefix}petalIn" cx="50%" cy="55%" r="62%">
      <stop offset="0" stop-color="#fffdf2" stop-opacity=".96"/>
      <stop offset=".7" stop-color="#ffe8b2" stop-opacity=".5"/>
      <stop offset="1" stop-color="#f6cf84" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{prefix}center" cx="42%" cy="36%" r="70%">
      <stop offset="0" stop-color="#ffe9a8"/>
      <stop offset=".55" stop-color="#e6a64e"/>
      <stop offset="1" stop-color="#a75a2a"/>
    </radialGradient>
    <linearGradient id="{prefix}bark" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#2e1a15"/>
      <stop offset=".45" stop-color="#5d3825"/>
      <stop offset=".8" stop-color="#7d4f30"/>
      <stop offset="1" stop-color="#4d2c1e"/>
    </linearGradient>
    <linearGradient id="{prefix}leaf" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#c4b05d"/>
      <stop offset=".5" stop-color="#8e8c45"/>
      <stop offset="1" stop-color="#58633a"/>
    </linearGradient>
    <linearGradient id="{prefix}bud" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffe6ac"/>
      <stop offset=".55" stop-color="#f0b85d"/>
      <stop offset="1" stop-color="#b26c2f"/>
    </linearGradient>
    <filter id="{prefix}soft" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="1.2"/>
    </filter>
  </defs>
"""


PETAL = "M0 3 C-15 -5 -23 -23 -14 -37 C-8 -46 8 -46 14 -37 C23 -23 15 -5 0 3Z"


def flower(x: float, y: float, scale: float = 1.0, rot: float = 0.0, prefix: str = "", glow: float = 1.0) -> str:
    """Một bông hoa mai 5 cánh, có lớp trong, nhị và quầng sáng."""
    petals = []
    veins = []
    for index in range(5):
        angle = index * 72
        petals.append(f'<path d="{PETAL}" transform="rotate({angle})" fill="url(#{prefix}petal)" stroke="#d19a4b" stroke-opacity=".5" stroke-width="1.2"/>')
        petals.append(f'<path d="{PETAL}" transform="rotate({angle + 36}) scale(.7)" fill="url(#{prefix}petalIn)" opacity=".85"/>')
        veins.append(f'<path d="M0 -5 C-1 -15 -2 -24 -2 -33" transform="rotate({angle + 36})" stroke="#fff6da" stroke-width=".8" stroke-opacity=".55" fill="none"/>')
    stamens = []
    for index in range(13):
        angle = (index / 13) * math.tau + RNG.uniform(-0.12, 0.12)
        length = RNG.uniform(10, 19)
        ex, ey = math.cos(angle) * length, math.sin(angle) * length
        stamens.append(
            f'<path d="M0 0 L{ex:.1f} {ey:.1f}" stroke="#b36a32" stroke-width="1.05" stroke-opacity=".85"/>'
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="1.9" fill="{"#ffe9a6" if index % 3 else "#fff6dc"}"/>'
        )
    return f"""
  <g class="blossom" transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({scale:.3f})">
    <circle cx="0" cy="0" r="68" fill="url(#{prefix}halo)" opacity="{0.78 * glow:.2f}"/>
    <g filter="url(#{prefix}soft)" opacity=".55" transform="translate(2 5)">
      {''.join(f'<path d="{PETAL}" transform="rotate({i * 72})" fill="#2a1712"/>' for i in range(5))}
    </g>
    <g>{"".join(petals)}</g>
    <g>{"".join(veins)}</g>
    <circle cx="0" cy="0" r="9.5" fill="url(#{prefix}center)"/>
    <circle cx="0" cy="0" r="5.2" fill="#f6c66e" opacity=".9"/>
    <g>{"".join(stamens)}</g>
    <circle cx="0" cy="0" r="2.7" fill="#fff3d2"/>
  </g>"""


def bud(x: float, y: float, scale: float = 1.0, rot: float = 0.0, prefix: str = "") -> str:
    return f"""
  <g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({scale:.3f})">
    <ellipse cx="0" cy="-7" rx="8.5" ry="13" fill="url(#{prefix}bud)"/>
    <path d="M0 5 C-5 1 -8 -4 -7 -11 C-3 -8 1 -6 4 -9 C8 -3 5 2 0 5Z" fill="url(#{prefix}leaf)" opacity=".9"/>
    <path d="M-2 -13 C0 -11 2 -9 3 -6" fill="none" stroke="#fff4d0" stroke-opacity=".55" stroke-width="1"/>
  </g>"""


def leaf(x: float, y: float, scale: float = 1.0, rot: float = 0.0, prefix: str = "", opacity: float = .8) -> str:
    return f"""
  <g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({scale:.3f})" opacity="{opacity:.2f}">
    <path d="M0 0 C8 -14 25 -22 43 -18 C32 -4 16 6 0 0Z" fill="url(#{prefix}leaf)" stroke="#d6c277" stroke-opacity=".35" stroke-width=".8"/>
    <path d="M3 -2 C14 -8 26 -14 38 -16" fill="none" stroke="#f1e3a5" stroke-opacity=".5" stroke-width=".9"/>
  </g>"""


def sparkle(x: float, y: float, size: float = 8, opacity: float = .8, color: str = "#ffe7b3") -> str:
    return f'<path d="M{x:.1f} {y - size:.1f} C{x + size * .16:.1f} {y - size * .16:.1f} {x + size * .16:.1f} {y - size * .16:.1f} {x + size:.1f} {y:.1f} C{x + size * .16:.1f} {y + size * .16:.1f} {x + size * .16:.1f} {y + size * .16:.1f} {x:.1f} {y + size:.1f} C{x - size * .16:.1f} {y + size * .16:.1f} {x - size * .16:.1f} {y + size * .16:.1f} {x - size:.1f} {y:.1f} C{x - size * .16:.1f} {y - size * .16:.1f} {x - size * .16:.1f} {y - size * .16:.1f} {x:.1f} {y - size:.1f}Z" fill="{color}" opacity="{opacity:.2f}"/>'


def branch(path: str, width: float, opacity: float = 1.0, prefix: str = "") -> str:
    highlight = f'<path d="{path}" fill="none" stroke="#e0a66a" stroke-opacity=".28" stroke-width="{max(1.0, width * 0.24):.1f}" stroke-linecap="round" transform="translate(-1.2 -1.2)"/>'
    return (
        f'<path d="{path}" fill="none" stroke="#1c100d" stroke-opacity=".45" stroke-width="{width + 3:.1f}" stroke-linecap="round" transform="translate(2 3)"/>'
        f'<path d="{path}" fill="none" stroke="url(#{prefix}bark)" stroke-width="{width:.1f}" stroke-linecap="round" opacity="{opacity:.2f}"/>'
        + highlight
    )


def branch_left_svg() -> str:
    p = ""
    p += defs_common()
    p += '<title>Cành hoa mai vàng — bố cục trái</title><desc>Cành hoa mai năm cánh vẽ thủ công, tông vàng champagne trên nền trong suốt.</desc>'
    # Cành chính và cành phụ
    p += branch("M-28 30 C70 28 132 72 190 126 C258 188 300 142 378 120 C445 101 502 142 548 214", 17)
    p += branch("M132 88 C168 170 218 246 304 296 C372 336 414 410 468 500", 12)
    p += branch("M188 126 C232 118 292 82 342 40", 8)
    p += branch("M304 296 C288 354 260 408 220 462 C198 492 176 520 150 552", 7)
    p += branch("M414 410 C448 448 474 512 492 580", 5)
    p += branch("M342 40 C366 22 394 12 424 8", 3.2)
    p += branch("M548 214 C566 238 580 264 588 292", 4)
    # Lá non rải rác
    for leaf_args in [(214, 210, .72, -34, .7), (360, 270, .66, 22, .62), (444, 355, .62, 34, .68), (262, 360, .58, -58, .62), (505, 185, .56, 15, .55), (148, 60, .56, 24, .5)]:
        p += leaf(*leaf_args)
    # Nụ
    for args in [(110, 54, .9, 18), (238, 252, .8, -30), (342, 264, .78, 28), (448, 462, .8, 42), (530, 250, .72, 60), (205, 458, .68, -52), (398, 70, .72, -20)]:
        p += bud(*args)
    # Bông hoa lớn nhỏ
    flowers = [
        (74, 58, 1.12, 12, 1.0), (156, 124, .92, -18, .9), (240, 88, 1.05, 28, 1.0),
        (302, 138, .84, 4, .85), (380, 108, .95, -8, .92), (445, 150, 1.02, 22, 1.0),
        (516, 208, .86, -14, .85), (210, 210, .82, 34, .82), (292, 294, .96, -22, .92),
        (362, 334, .88, 12, .86), (424, 398, .98, -12, .92), (470, 494, .82, 26, .8),
        (240, 404, .72, -8, .72), (140, 218, .64, 42, .66), (488, 582, .68, 14, .7),
    ]
    for (x, y, s, r, g) in flowers:
        p += flower(x, y, s, r, glow=g)
    for (x, y, s) in [(62, 150, 5), (336, 190, 4), (404, 238, 5), (266, 430, 4), (552, 130, 5), (120, 342, 3.5), (486, 292, 4), (580, 340, 4)]:
        p += sparkle(x, y, s, .7)
    for _ in range(18):
        p += f'<circle cx="{RNG.uniform(30, 600):.1f}" cy="{RNG.uniform(20, 650):.1f}" r="{RNG.uniform(.7, 2.1):.1f}" fill="#ffe7b3" opacity="{RNG.uniform(.15, .55):.2f}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 720" width="640" height="720" role="img" aria-labelledby="title alt">{p}</svg>'


def branch_right_svg() -> str:
    p = ""
    p += defs_common()
    p += '<title>Cành hoa mai vàng — bố cục phải</title><desc>Cành hoa mai mảnh vươn lên từ góc dưới bên phải, hoa năm cánh vàng champagne.</desc>'
    p += branch("M588 710 C520 650 482 582 438 500 C392 416 356 348 300 308 C250 272 208 244 158 188 C124 150 92 108 58 66", 14)
    p += branch("M438 500 C382 480 330 452 280 430 C238 412 198 398 158 408", 9)
    p += branch("M300 308 C278 258 288 198 318 148", 7)
    p += branch("M356 348 C400 318 430 278 450 228", 6)
    p += branch("M158 188 C132 176 106 172 78 174", 4)
    p += branch("M520 642 C542 666 554 690 560 706", 4)
    for leaf_args in [(396, 468, .7, 12, .66), (310, 384, .64, -28, .62), (256, 228, .6, 18, .58), (430, 276, .56, 42, .55), (202, 396, .56, -42, .5)]:
        p += leaf(*leaf_args)
    for args in [(544, 676, .86, 28), (476, 552, .78, 16), (402, 464, .74, 32), (270, 334, .7, -30), (270, 182, .7, -14), (420, 256, .68, 28), (120, 144, .66, 46), (236, 420, .66, -8)]:
        p += bud(*args)
    flowers = [
        (526, 614, 1.0, 12, .95), (488, 566, .86, -18, .88), (444, 500, 1.06, 20, .98),
        (400, 438, .88, -8, .88), (356, 350, 1.0, 16, .95), (304, 300, .9, -22, .88),
        (262, 264, .8, 32, .8), (206, 226, .98, -14, .9), (140, 166, .84, 22, .82),
        (320, 198, .88, 8, .86), (430, 266, .78, -20, .78), (280, 428, .82, 34, .82),
        (92, 94, .7, 8, .72), (560, 690, .72, 24, .72),
    ]
    for (x, y, s, r, g) in flowers:
        p += flower(x, y, s, r, glow=g)
    for (x, y, s) in [(500, 480, 5), (346, 280, 4), (224, 164, 5), (398, 560, 4), (282, 356, 4), (76, 40, 4), (470, 190, 4), (160, 280, 3.5)]:
        p += sparkle(x, y, s, .7)
    for _ in range(16):
        p += f'<circle cx="{RNG.uniform(40, 550):.1f}" cy="{RNG.uniform(30, 700):.1f}" r="{RNG.uniform(.7, 2):.1f}" fill="#ffe7b3" opacity="{RNG.uniform(.15, .5):.2f}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 720" width="560" height="720" role="img" aria-labelledby="title alt">{p}</svg>'


def lantern_svg() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 440" width="200" height="440" role="img" aria-labelledby="title alt">
  <title>Đèn lồng vàng</title>
  <desc>Đèn lồng treo thân đỏ rượu vang với khung vàng, hoa văn ngôi sao và tua rua.</desc>
  <defs>
    <radialGradient id="glow" cx="50%" cy="48%" r="50%">
      <stop offset="0" stop-color="#ffd58a" stop-opacity=".52"/>
      <stop offset=".5" stop-color="#f4b86a" stop-opacity=".16"/>
      <stop offset="1" stop-color="#f4b86a" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff3d0"/>
      <stop offset=".28" stop-color="#f6d38f"/>
      <stop offset=".58" stop-color="#dba757"/>
      <stop offset=".82" stop-color="#f4cb80"/>
      <stop offset="1" stop-color="#b27634"/>
    </linearGradient>
    <linearGradient id="goldH" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#c18a43"/>
      <stop offset=".32" stop-color="#fff0c7"/>
      <stop offset=".62" stop-color="#eec47c"/>
      <stop offset="1" stop-color="#a96c2e"/>
    </linearGradient>
    <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#b73d58"/>
      <stop offset=".32" stop-color="#7c1e3a"/>
      <stop offset=".62" stop-color="#5a122c"/>
      <stop offset=".84" stop-color="#8d2843"/>
      <stop offset="1" stop-color="#3d0c21"/>
    </linearGradient>
    <radialGradient id="shine" cx="34%" cy="28%" r="65%">
      <stop offset="0" stop-color="#fff2d6" stop-opacity=".56"/>
      <stop offset=".35" stop-color="#ffcf8e" stop-opacity=".18"/>
      <stop offset="1" stop-color="#ffcf8e" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="bulb" cx="50%" cy="45%" r="55%">
      <stop offset="0" stop-color="#fff7dc" stop-opacity=".95"/>
      <stop offset=".5" stop-color="#ffd78e" stop-opacity=".55"/>
      <stop offset="1" stop-color="#ffb45d" stop-opacity="0"/>
    </radialGradient>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>
  </defs>

  <ellipse cx="100" cy="184" rx="96" ry="130" fill="url(#glow)"/>
  <circle cx="100" cy="178" r="108" fill="url(#bulb)" opacity=".5" filter="url(#soft)"/>

  <!-- dây treo -->
  <path d="M100 0 C100 22 99 40 100 58" fill="none" stroke="url(#goldH)" stroke-width="2.2"/>
  <ellipse cx="100" cy="62" rx="8.5" ry="8.5" fill="none" stroke="url(#gold)" stroke-width="3"/>
  <path d="M100 70 L100 80" stroke="url(#goldH)" stroke-width="3"/>

  <!-- nắp trên -->
  <rect x="68" y="79" width="64" height="15" rx="6" fill="url(#gold)"/>
  <rect x="74" y="75" width="52" height="8" rx="4" fill="#fff1c8" opacity=".65"/>
  <path d="M72 88 C86 98 114 98 128 88" fill="none" stroke="#7a4a22" stroke-opacity=".45" stroke-width="2"/>

  <!-- thân đèn -->
  <path d="M64 92 C38 108 29 145 30 181 C31 225 52 252 100 259 C148 252 169 225 170 181 C171 145 162 108 136 92 Z" fill="url(#glass)" stroke="url(#gold)" stroke-width="2.6"/>
  <path d="M64 92 C38 108 29 145 30 181 C31 225 52 252 100 259 C148 252 169 225 170 181 C171 145 162 108 136 92 Z" fill="url(#shine)"/>

  <!-- khung nan -->
  <g fill="none" stroke="url(#goldH)" stroke-linecap="round">
    <path d="M74 93 C58 124 55 222 80 256" stroke-width="2" opacity=".7"/>
    <path d="M88 93 C80 132 80 218 91 258" stroke-width="1.5" opacity=".55"/>
    <path d="M100 93 L100 259" stroke-width="1.6" opacity=".65"/>
    <path d="M112 93 C120 132 120 218 109 258" stroke-width="1.5" opacity=".55"/>
    <path d="M126 93 C142 124 145 222 120 256" stroke-width="2" opacity=".7"/>
    <path d="M36 156 C62 143 138 143 164 156" stroke-width="1.6" opacity=".6"/>
    <path d="M32 208 C60 222 140 222 168 208" stroke-width="1.6" opacity=".6"/>
    <path d="M48 234 C72 245 128 245 152 234" stroke-width="1.2" opacity=".45"/>
  </g>

  <!-- hoạ tiết hoa mai / sao giữa đèn -->
  <g transform="translate(100 177)">
    <circle r="28" fill="#4a1027" stroke="url(#goldH)" stroke-width="2"/>
    <circle r="23" fill="none" stroke="#f4cf87" stroke-opacity=".38" stroke-width=".9" stroke-dasharray="1 5"/>
    <g fill="url(#goldH)">
      <path d="M0 -19 C2.4 -7 6.3 -3 18 0 C6.3 3 2.4 7 0 19 C-2.4 7 -6.3 3 -18 0 C-6.3 -3 -2.4 -7 0 -19Z"/>
      <path d="M0 -19 C2.4 -7 6.3 -3 18 0 C6.3 3 2.4 7 0 19 C-2.4 7 -6.3 3 -18 0 C-6.3 -3 -2.4 -7 0 -19Z" transform="rotate(45) scale(.62)" opacity=".85"/>
    </g>
    <circle r="3.4" fill="#fff6da"/>
  </g>

  <!-- hoa văn nhỏ hai bên -->
  <g fill="#f9d998" opacity=".82">
    <circle cx="54" cy="133" r="2"/><circle cx="146" cy="133" r="2"/>
    <path d="M54 126 C55 129 56 130 59 131 C56 132 55 133 54 136 C53 133 52 132 49 131 C52 130 53 129 54 126Z"/>
    <path d="M146 126 C147 129 148 130 151 131 C148 132 147 133 146 136 C145 133 144 132 141 131 C144 130 145 129 146 126Z"/>
  </g>

  <!-- đáy đèn -->
  <rect x="68" y="254" width="64" height="14" rx="6" fill="url(#gold)"/>
  <rect x="74" y="258" width="52" height="7" rx="3.5" fill="#fff1c8" opacity=".55"/>
  <path d="M88 271 L112 271 L108 280 L92 280 Z" fill="#b87c39"/>
  <circle cx="100" cy="286" r="6.5" fill="url(#gold)"/>
  <path d="M100 292 L100 310" stroke="url(#goldH)" stroke-width="2.4"/>

  <!-- tua rua -->
  <g fill="none" stroke-linecap="round">
    <path d="M91 312 C83 344 81 380 82 416" stroke="#e9b86c" stroke-width="2.4"/>
    <path d="M95 312 C91 348 90 384 91 424" stroke="#ffdfa2" stroke-width="2"/>
    <path d="M100 312 C100 350 100 388 100 430" stroke="#f2c878" stroke-width="2.6"/>
    <path d="M105 312 C109 348 111 384 110 424" stroke="#ffdfa2" stroke-width="2"/>
    <path d="M109 312 C117 344 119 380 118 416" stroke="#e9b86c" stroke-width="2.4"/>
    <path d="M87 322 C78 348 74 372 73 396" stroke="#a85a3f" stroke-width="1.4" opacity=".8"/>
    <path d="M113 322 C122 348 126 372 127 396" stroke="#a85a3f" stroke-width="1.4" opacity=".8"/>
  </g>
  <g fill="#f8d48e">
    <circle cx="91" cy="312" r="2.5"/><circle cx="100" cy="312" r="2.7"/><circle cx="109" cy="312" r="2.5"/>
    <path d="M84 330 C92 334 108 334 116 330 L116 338 C108 342 92 342 84 338 Z" fill="#d99c4d"/>
    <circle cx="82" cy="416" r="2.2"/><circle cx="90" cy="424" r="2"/><circle cx="100" cy="430" r="2.5"/><circle cx="110" cy="424" r="2"/><circle cx="118" cy="416" r="2.2"/>
  </g>
</svg>"""


def badge_svg() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" width="240" height="240" role="img" aria-labelledby="title alt">
  <title>Huy hiệu sao và trăng</title>
  <desc>Huy hiệu tròn viền vàng với ngôi sao tám cánh, trăng lưỡi liềm và những vì sao nhỏ.</desc>
  <defs>
    <radialGradient id="halo" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#ffe6b0" stop-opacity=".5"/>
      <stop offset=".56" stop-color="#f4cf87" stop-opacity=".18"/>
      <stop offset="1" stop-color="#f4cf87" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff7e1"/>
      <stop offset=".3" stop-color="#f9dda4"/>
      <stop offset=".62" stop-color="#e3b164"/>
      <stop offset=".86" stop-color="#f6d596"/>
      <stop offset="1" stop-color="#bc8139"/>
    </linearGradient>
    <radialGradient id="star" cx="38%" cy="32%" r="72%">
      <stop offset="0" stop-color="#fff9ec"/>
      <stop offset=".4" stop-color="#ffe3ac"/>
      <stop offset=".78" stop-color="#e7b568"/>
      <stop offset="1" stop-color="#b97f38"/>
    </radialGradient>
    <radialGradient id="moon" cx="35%" cy="30%" r="70%">
      <stop offset="0" stop-color="#fff9e8"/>
      <stop offset=".5" stop-color="#ffe2a8"/>
      <stop offset="1" stop-color="#d9a154"/>
    </radialGradient>
    <mask id="crescentCut">
      <rect width="240" height="240" fill="black"/>
      <circle cx="120" cy="120" r="37" fill="white"/>
      <circle cx="136" cy="109" r="31" fill="black"/>
    </mask>
    <filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.4"/></filter>
  </defs>

  <circle cx="120" cy="120" r="120" fill="url(#halo)"/>
  <g fill="none" stroke="url(#gold)" stroke-linecap="round">
    <circle cx="120" cy="120" r="108" stroke-width="1.5" opacity=".8"/>
    <circle cx="120" cy="120" r="101" stroke-width=".8" opacity=".5" stroke-dasharray="1.5 6"/>
    <circle cx="120" cy="120" r="88" stroke-width="1.1" opacity=".62"/>
    <path d="M120 4 L122 21 L120 36 L118 21 Z" opacity=".9"/>
    <path d="M120 204 L122 219 L120 236 L118 219 Z" opacity=".9"/>
    <path d="M4 120 L21 118 L36 120 L21 122 Z" opacity=".9"/>
    <path d="M204 120 L219 118 L236 120 L219 122 Z" opacity=".9"/>
  </g>

  <!-- chấm sao quanh vòng -->
  <g fill="#ffe6b0">
    <circle cx="120" cy="12" r="2.2" opacity=".9"/><circle cx="120" cy="228" r="2.2" opacity=".9"/>
    <circle cx="12" cy="120" r="2.2" opacity=".9"/><circle cx="228" cy="120" r="2.2" opacity=".9"/>
    <circle cx="43.2" cy="43.2" r="1.6" opacity=".7"/><circle cx="196.8" cy="43.2" r="1.6" opacity=".7"/>
    <circle cx="43.2" cy="196.8" r="1.6" opacity=".7"/><circle cx="196.8" cy="196.8" r="1.6" opacity=".7"/>
    <circle cx="76" cy="14" r="1.3" opacity=".6"/><circle cx="164" cy="14" r="1.3" opacity=".6"/>
    <circle cx="76" cy="226" r="1.3" opacity=".6"/><circle cx="164" cy="226" r="1.3" opacity=".6"/>
    <circle cx="15" cy="77" r="1.3" opacity=".6"/><circle cx="15" cy="163" r="1.3" opacity=".6"/>
    <circle cx="225" cy="77" r="1.3" opacity=".6"/><circle cx="225" cy="163" r="1.3" opacity=".6"/>
  </g>

  <!-- vầng sáng trung tâm -->
  <circle cx="120" cy="120" r="66" fill="url(#halo)" opacity=".9"/>

  <!-- trăng lưỡi liềm phía sau ngôi sao -->
  <g mask="url(#crescentCut)">
    <circle cx="120" cy="120" r="37" fill="url(#moon)"/>
  </g>

  <!-- ngôi sao 8 cánh -->
  <g filter="url(#soft)" opacity=".55">
    <path d="M120 58 C125 92 140 107 174 112 C140 117 125 132 120 174 C115 132 100 117 66 112 C100 107 115 92 120 58Z" fill="#f3be6f"/>
    <path d="M120 58 C125 92 140 107 174 112 C140 117 125 132 120 174 C115 132 100 117 66 112 C100 107 115 92 120 58Z" transform="rotate(45 120 120)" fill="#f3be6f" opacity=".8"/>
  </g>
  <g>
    <path d="M120 54 C125.5 93 139 106.5 178 112 C139 117.5 125.5 131 120 170 C114.5 131 101 117.5 62 112 C101 106.5 114.5 93 120 54Z" fill="url(#star)" stroke="#fff3d6" stroke-opacity=".6" stroke-width=".9"/>
    <path d="M120 54 C125.5 93 139 106.5 178 112 C139 117.5 125.5 131 120 170 C114.5 131 101 117.5 62 112 C101 106.5 114.5 93 120 54Z" transform="rotate(45 120 120) scale(.6)" transform-origin="120 120" fill="url(#star)" opacity=".86" stroke="#fff3d6" stroke-opacity=".5" stroke-width=".8"/>
    <path d="M120 80 C122 102 127 108 149 112 C127 116 122 122 120 144 C118 122 113 116 91 112 C113 108 118 102 120 80Z" fill="#fff9ec" opacity=".55"/>
    <circle cx="120" cy="112" r="4.2" fill="#fffdf5"/>
    <circle cx="120" cy="112" r="8.4" fill="none" stroke="#ffe5ad" stroke-opacity=".6" stroke-width="1"/>
  </g>

  <!-- sao lấp lánh -->
  <g fill="#fff0c9">
    <path d="M191 70 C192 77 194 79 201 80 C194 81 192 83 191 90 C190 83 188 81 181 80 C188 79 190 77 191 70Z" opacity=".95"/>
    <path d="M49 164 C50 169 51 170 56 171 C51 172 50 173 49 178 C48 173 47 172 42 171 C47 170 48 169 49 164Z" opacity=".8"/>
    <path d="M168 180 C168.7 184 169.3 184.6 173 185.4 C169.3 186.2 168.7 186.8 168 191 C167.3 186.8 166.7 186.2 163 185.4 C166.7 184.6 167.3 184 168 180Z" opacity=".75"/>
    <circle cx="185" cy="153" r="1.5" opacity=".66"/><circle cx="62" cy="62" r="1.4" opacity=".6"/>
  </g>
</svg>"""


def ornament_svg() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 210" width="120" height="210" role="img" aria-labelledby="title alt">
  <title>Ngôi sao treo trang trí</title>
  <desc>Ngôi sao vàng treo trên dây mảnh, có quầng sáng và tua rua nhỏ.</desc>
  <defs>
    <radialGradient id="halo" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#ffe4ad" stop-opacity=".58"/>
      <stop offset=".52" stop-color="#f4cf87" stop-opacity=".18"/>
      <stop offset="1" stop-color="#f4cf87" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff8e4"/>
      <stop offset=".28" stop-color="#f8dca4"/>
      <stop offset=".58" stop-color="#e6b466"/>
      <stop offset=".82" stop-color="#f7d796"/>
      <stop offset="1" stop-color="#bd8239"/>
    </linearGradient>
    <linearGradient id="goldDark" x1="1" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#d59d4e"/>
      <stop offset="1" stop-color="#a46b2e"/>
    </linearGradient>
    <filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2"/></filter>
  </defs>

  <circle cx="60" cy="92" r="60" fill="url(#halo)"/>
  <path d="M60 0 L60 46" fill="none" stroke="#f2cf8e" stroke-width="1.4" opacity=".8"/>
  <circle cx="60" cy="47" r="4.5" fill="none" stroke="url(#gold)" stroke-width="2"/>
  <path d="M60 52 L60 59" stroke="#f3cb84" stroke-width="2.2"/>

  <!-- ngôi sao 5 cánh -->
  <g transform="translate(60 101)">
    <g filter="url(#soft)" opacity=".45" transform="translate(2 4)">
      <path d="M0 -46 L13.5 -14.5 L47.5 -12.5 L21 9.5 L29.5 43 L0 24.5 L-29.5 43 L-21 9.5 L-47.5 -12.5 L-13.5 -14.5Z" fill="#9c5b28"/>
    </g>
    <path d="M0 -48 L13.5 -15 L48 -13 L21 10 L30 45 L0 25.5 L-30 45 L-21 10 L-48 -13 L-13.5 -15Z" fill="url(#gold)" stroke="#fff2d0" stroke-opacity=".65" stroke-width="1.2"/>
    <!-- các mặt phẳng tạo chiều sâu -->
    <path d="M0 -48 L0 25.5 L-30 45 L-21 10 L-48 -13 L-13.5 -15Z" fill="url(#goldDark)" opacity=".4"/>
    <path d="M0 -48 L13.5 -15 L21 10 L0 25.5Z" fill="#fff8e8" opacity=".24"/>
    <path d="M0 -27 L7.8 -8.7 L27.5 -7.5 L12.2 5.7 L17 25.8 L0 14.8 L-17 25.8 L-12.2 5.7 L-27.5 -7.5 L-7.8 -8.7Z" fill="none" stroke="#fff6de" stroke-opacity=".55" stroke-width=".9"/>
    <circle cx="0" cy="-1" r="4.2" fill="#fff9e9"/>
    <circle cx="0" cy="-1" r="8" fill="none" stroke="#ffe9b8" stroke-opacity=".6" stroke-width="1"/>
  </g>

  <!-- lấp lánh -->
  <g fill="#fff2cf">
    <path d="M93 50 C94 56 95.5 57.5 101 58.5 C95.5 59.5 94 61 93 67 C92 61 90.5 59.5 85 58.5 C90.5 57.5 92 56 93 50Z" opacity=".9"/>
    <path d="M24 125 C24.7 129 25.6 130 29.5 130.8 C25.6 131.6 24.7 132.6 24 136.6 C23.3 132.6 22.4 131.6 18.5 130.8 C22.4 130 23.3 129 24 125Z" opacity=".7"/>
    <circle cx="99" cy="119" r="1.6" opacity=".65"/>
  </g>

  <!-- đính và tua -->
  <path d="M60 148 L60 160" stroke="#e7b86c" stroke-width="2.2"/>
  <circle cx="60" cy="163" r="5.5" fill="url(#gold)"/>
  <g fill="none" stroke-linecap="round">
    <path d="M53 171 C47 184 45 194 46 205" stroke="#f3cb83" stroke-width="1.8"/>
    <path d="M57 170 C54 184 53 195 54 208" stroke="#ffe1a8" stroke-width="1.5"/>
    <path d="M60 170 L60 210" stroke="#eebf72" stroke-width="2"/>
    <path d="M63 170 C66 184 67 195 66 208" stroke="#ffe1a8" stroke-width="1.5"/>
    <path d="M67 171 C73 184 75 194 74 205" stroke="#f3cb83" stroke-width="1.8"/>
  </g>
</svg>"""


def main() -> None:
    files = {
        "apricot-branch-left.svg": branch_left_svg(),
        "apricot-branch-right.svg": branch_right_svg(),
        "lantern-gold.svg": lantern_svg(),
        "celestial-badge.svg": badge_svg(),
        "star-ornament.svg": ornament_svg(),
    }
    for name, content in files.items():
        path = OUT / name
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {name}: {path.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
