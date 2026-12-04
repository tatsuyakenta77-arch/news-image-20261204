#!/usr/bin/env python3
"""news-image-20261204: draw a one-page newspaper front page that sums up
the world's news of Friday 4 December 2026, as one deterministic 1024x1024
PNG written to /output/entry.png.

Python standard library only. No network, no clock, no randomness: running
the program twice writes byte-identical output. The image is drawn
procedurally (a small built-in 5x7 bitmap font, rectangles, lines, circles
and triangles) and encoded as PNG by hand with zlib.

Stories (all reported on 4 December 2026, in any time zone):
  - Kyiv declares Friday 4 December a day of mourning after Russian strikes
    kill 13 people in the city over two days; a missile hits a shopping
    centre and Germany summons Moscow's envoy after its embassy is damaged.
  - The UN weather agency says the 2026/27 El Nino is the strongest on
    record and will peak in December-January; November was the first month
    more than 2C above pre-industrial times.
  - India's parliament passes bills for a 850-seat house with 33% of seats
    reserved for women.
  - Kim Jong Un arrives in Beijing by armoured train, his first state visit
    to China in 15 years.
  - 91 countries at the UN General Assembly back a call for Russia to
    return Ukrainian children taken since 2022; the EU plans 90 billion
    euros for Kyiv from frozen Russian assets.
  - The US November jobs report is due on Friday: forecast 86,000 new jobs
    and unemployment steady at 4.1%.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (18, 18, 18)
RED = (185, 28, 28)
GREY = (112, 108, 98)
RULE = (190, 184, 168)
BLUE = (30, 64, 120)
GOLD = (198, 158, 38)
SMOKE = (150, 146, 136)
FLAME = (214, 96, 32)
GREEN = (34, 110, 72)

# ---------------------------------------------------------------- canvas

canvas = bytearray(W * H * 3)
for _i in range(W * H):
    canvas[_i * 3] = PAPER[0]
    canvas[_i * 3 + 1] = PAPER[1]
    canvas[_i * 3 + 2] = PAPER[2]


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        canvas[o] = color[0]
        canvas[o + 1] = color[1]
        canvas[o + 2] = color[2]


def fill_rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        for xx in range(x0, x1):
            canvas[o] = color[0]
            canvas[o + 1] = color[1]
            canvas[o + 2] = color[2]
            o += 3


def rect(x, y, w, h, color, t=1):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def hline(x, y, w, color, t=1):
    fill_rect(x, y, w, t, color)


def line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def circle(cx, cy, r, color, t=2):
    for a in range(0, 360):
        x = cx + int(r * math.cos(math.radians(a)))
        y = cy + int(r * math.sin(math.radians(a)))
        fill_rect(x, y, t, t, color)


def fill_triangle(x0, y0, x1, y1, x2, y2, color):
    ys = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = ys
    if ay == cy:
        return
    for y in range(ay, cy + 1):
        if y < by:
            t = (y - ay) / (by - ay) if by != ay else 0.0
            xa = ax + (bx - ax) * t
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
        else:
            t = (y - by) / (cy - by) if cy != by else 0.0
            xa = bx + (cx - bx) * t
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
        x_start = int(min(xa, xb))
        x_end = int(max(xa, xb))
        fill_rect(x_start, y, x_end - x_start + 1, 1, color)


# ---------------------------------------------------------------- font
# A small 5x7 bitmap font, drawn from scratch for this entry. Each glyph is
# 7 rows of 5 cells; '1' is ink, '0' is empty.

FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
}

FONT.update({
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '\u00b0': ("01100", "10010", "10010", "01100", "00000", "00000", "00000"),
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
})


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, color):
    text = text.upper()
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx - x


def draw_text_centred(cx, y, text, scale, color):
    w = text_width(text, scale)
    draw_text(cx - w // 2, y, text, scale, color)


def wrap_text(text, max_chars):
    words = text.split(' ')
    lines = []
    cur = ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, text, scale, color, max_chars, line_gap=4):
    lines = wrap_text(text, max_chars)
    for i, ln in enumerate(lines):
        draw_text(x, y + i * (7 * scale + line_gap), ln, scale, color)
    return y + len(lines) * (7 * scale + line_gap)


# ---------------------------------------------------------------- png

def chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += canvas[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    data = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + chunk(b'IEND', b''))
    return data

# ---------------------------------------------------------------- pictures

def draw_skyline(x0, y_base, x1):
    """Kyiv skyline in silhouette, with smoke and a small flame."""
    heights = [150, 210, 120, 250, 180, 230, 140, 200, 110, 240, 170, 130]
    bw = (x1 - x0) // len(heights)
    for i, h in enumerate(heights):
        bx = x0 + i * bw
        fill_rect(bx + 2, y_base - h, bw - 4, h, INK)
        # lit windows
        for wy in range(y_base - h + 12, y_base - 8, 26):
            for wx in range(bx + 8, bx + bw - 10, 16):
                fill_rect(wx, wy, 5, 7, GOLD)
    # church dome on the tallest tower
    fill_circle(x0 + 3 * bw + bw // 2, y_base - 250, 16, INK)
    fill_rect(x0 + 3 * bw + bw // 2 - 1, y_base - 282, 3, 16, INK)
    fill_rect(x0 + 3 * bw + bw // 2 - 6, y_base - 278, 13, 3, INK)
    # smoke columns
    for cx, cy, r in [(x0 + 60, y_base - 240, 14), (x0 + 70, y_base - 268, 18),
                      (x0 + 52, y_base - 296, 22), (x0 + 230, y_base - 260, 15),
                      (x0 + 244, y_base - 290, 19)]:
        fill_circle(cx, cy, r, SMOKE)
    # flame on a rooftop
    fx = x0 + 9 * bw + bw // 2
    fill_triangle(fx - 12, y_base - 238, fx + 12, y_base - 238,
                  fx, y_base - 282, FLAME)
    fill_triangle(fx - 6, y_base - 238, fx + 6, y_base - 238,
                  fx, y_base - 262, GOLD)


def draw_sun_thermo(x, y):
    """Sun with rays and a thermometer for the El Nino card."""
    cx, cy = x + 52, y + 42
    for a in range(0, 360, 30):
        x1 = cx + int(34 * math.cos(math.radians(a)))
        y1 = cy + int(34 * math.sin(math.radians(a)))
        x2 = cx + int(46 * math.cos(math.radians(a)))
        y2 = cy + int(46 * math.sin(math.radians(a)))
        line(x1, y1, x2, y2, GOLD)
    fill_circle(cx, cy, 30, GOLD)
    fill_circle(cx, cy, 22, (232, 190, 60))
    # thermometer
    tx = x + 128
    rect(tx, y + 4, 18, 62, INK, 2)
    fill_rect(tx + 3, y + 24, 12, 40, RED)
    fill_circle(tx + 9, y + 68, 13, RED)
    fill_circle(tx + 9, y + 68, 8, (232, 80, 80))
    draw_text(tx + 26, y + 44, "+2C", 2, RED)


def draw_parliament(x, y):
    """Parliament house with dome, columns and flag for the India card."""
    # dome: a semicircle whose flat bottom sits on the entablature
    fill_circle(x + 120, y + 54, 34, BLUE)
    fill_rect(x + 86, y + 54, 68, 34, PAPER)
    # flag pole and flag
    fill_rect(x + 119, y + 2, 3, 18, INK)
    fill_triangle(x + 122, y + 2, x + 146, y + 7, x + 122, y + 12, RED)
    # entablature and columns
    fill_rect(x + 52, y + 54, 136, 8, INK)
    for i in range(5):
        fill_rect(x + 58 + i * 26, y + 62, 10, 26, INK)
    fill_rect(x + 40, y + 88, 160, 6, INK)
    # steps
    fill_rect(x + 30, y + 94, 180, 4, GREY)


def draw_train(x, y):
    """Armoured train for the Kim in Beijing card."""
    # body
    fill_rect(x + 20, y + 22, 210, 42, BLUE)
    fill_rect(x + 20, y + 14, 210, 8, (22, 48, 92))
    # windows
    for i in range(5):
        fill_rect(x + 34 + i * 40, y + 32, 24, 18, (214, 228, 240))
    # stripe
    fill_rect(x + 20, y + 54, 210, 4, GOLD)
    # wheels
    for wx in [x + 48, x + 118, x + 188]:
        fill_circle(wx, y + 70, 10, INK)
        fill_circle(wx, y + 70, 4, GREY)
    # rails
    hline(x + 8, y + 82, 234, INK, 3)
    hline(x + 8, y + 92, 234, INK, 3)
    for tx in range(x + 16, x + 240, 22):
        fill_rect(tx, y + 82, 6, 13, GREY)
    # smoke
    fill_circle(x + 236, y + 8, 10, SMOKE)
    fill_circle(x + 250, y - 2, 13, SMOKE)


def draw_stat_box(x, y, w, number, label):
    rect(x, y, w, 76, RULE, 2)
    draw_text(x + 12, y + 8, number, 3, RED)
    draw_wrapped(x + 12, y + 36, label, 2, INK, (w - 24) // 12)


# ---------------------------------------------------------------- page

def build_page():
    # masthead
    draw_text_centred(W // 2, 30, "THE WORLD IN ONE DAY", 6, INK)
    draw_text_centred(W // 2, 92, "FRIDAY 4 DECEMBER 2026", 3, RED)
    hline(28, 126, 968, INK, 3)
    hline(28, 132, 968, INK, 1)

    # ---- lead story: Kyiv
    draw_text(28, 152, "KYIV \u2022 UKRAINE", 2, RED)
    draw_text(28, 180, "KYIV MOURNS AFTER", 4, INK)
    draw_text(28, 214, "DEADLY STRIKES", 4, INK)
    draw_wrapped(28, 262,
                 "RUSSIAN STRIKES KILL 13 IN KYIV IN TWO DAYS. A MISSILE "
                 "HITS A SHOPPING CENTRE; GERMANY SUMMONS MOSCOW'S ENVOY.",
                 2, INK, 53)
    draw_text(28, 330, "FRIDAY IS A DAY OF MOURNING IN THE CAPITAL.",
              2, RED)
    draw_skyline(700, 440, 996)
    draw_stat_box(28, 360, 196, "13", "KILLED IN KYIV IN TWO DAYS")
    draw_stat_box(240, 360, 196, "918", "DRONES RUSSIA SAYS IT DOWNED")
    draw_stat_box(452, 360, 196, "F-16", "THE ANSWER TO SHAHED DRONES")
    hline(28, 452, 968, INK, 2)

    # ---- row 1: three cards
    cards1 = [
        (28, "CLIMATE \u2022 UNITED NATIONS", "STRONGEST EL NINO ON RECORD",
         "UN: PEAK DUE IN DECEMBER OR JANUARY. NOVEMBER FIRST PASSED 2\u00b0C.",
         draw_sun_thermo),
        (357, "INDIA \u2022 NEW DELHI", "INDIA PASSES WOMEN'S QUOTA",
         "PARLIAMENT APPROVES A 850-SEAT HOUSE WITH 33% OF SEATS "
         "RESERVED FOR WOMEN.",
         draw_parliament),
        (686, "CHINA \u2022 BEIJING", "KIM ARRIVES IN BEIJING",
         "NORTH KOREA'S LEADER MAKES HIS FIRST STATE VISIT TO CHINA "
         "IN 15 YEARS.",
         draw_train),
    ]
    for cx, kicker, head, sub, drawer in cards1:
        drawer(cx + 32, 470)
        draw_text(cx, 576, kicker, 2, RED)
        draw_wrapped(cx, 600, head, 3, INK, 15)
        draw_wrapped(cx, 656, sub, 2, INK, 23)
    fill_rect(348, 464, 2, 260, RULE)
    fill_rect(677, 464, 2, 260, RULE)
    hline(28, 736, 968, INK, 2)

    # ---- row 2: two cards
    draw_text(28, 752, "UNITED NATIONS", 2, RED)
    draw_wrapped(28, 776, "UN: BRING THE CHILDREN HOME", 3, INK, 24)
    draw_wrapped(28, 832,
                 "91 NATIONS BACK A CALL FOR RUSSIA TO RETURN UKRAINIAN "
                 "CHILDREN. EU PLANS 90BN EUROS FOR KYIV.",
                 2, INK, 36)
    fill_rect(501, 748, 2, 136, RULE)
    draw_text(522, 752, "UNITED STATES \u2022 ECONOMY", 2, RED)
    draw_wrapped(522, 776, "US JOBS REPORT DUE TODAY", 3, INK, 24)
    draw_wrapped(522, 812,
                 "FORECAST: 86,000 NEW JOBS IN NOVEMBER, UNEMPLOYMENT "
                 "STEADY AT 4.1%. THE LAST BIG NUMBER BEFORE THE FED "
                 "DECIDES ON RATES.",
                 2, INK, 36)
    hline(28, 896, 968, INK, 2)

    # ---- also today strip
    draw_text(28, 912, "ALSO TODAY:", 2, RED)
    draw_wrapped(28, 936,
                 "UAE QUITS SUDAN PEACE QUAD \u2022 UN SEEKS $2.8BN FOR HORN "
                 "OF AFRICA HUNGER \u2022 NVIDIA CHIEF GRILLED IN SENATE "
                 "\u2022 AI PROVES RIEMANN HYPOTHESIS, $1M PRIZE IN QUESTION "
                 "\u2022 TURKEY QUAKE 5.5 \u2022 GUKESH DRAWS GAME 7",
                 2, INK, 78)


def main():
    build_page()
    data = encode_png()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
