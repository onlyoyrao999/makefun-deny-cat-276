#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Draws one 1024x1024 cartoon frame with the standard library only and
writes it to /output/entry.png (MAKEFUN_OUTPUT_DIR overrides the folder).

The gag, readable at thumbnail size: a huge orange cat sits squarely on
the keyboard, one paw still planted on the keys with keycaps popping
off, the other paw raised in a "stop / not me" wave, wide innocent eyes
glancing sideways under raised brows, a crooked halo, and a speech
bubble shouting NOT ME! -- while the glowing screen behind it shows
gibberish already SENT to the boss.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

INK = (58, 36, 24)
WALL = (255, 231, 194)
WALL2 = (255, 214, 160)
ORANGE = (245, 146, 44)
ORANGE_D = (214, 106, 28)
CREAM = (255, 243, 222)
PINK = (244, 140, 150)
NAVY = (38, 44, 74)
SCREEN = (196, 240, 255)
SCREEN_TXT = (30, 90, 130)
RED = (214, 40, 48)
WHITE = (255, 255, 255)
GOLD = (250, 196, 40)
KEY = (232, 236, 248)
KEY_D = (170, 180, 210)


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    start = (y * W + x0) * 3
    px[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        span(y, cx - dx, cx + dx, color)


def ellipse_outline(cx, cy, rx, ry, color, thick=9):
    steps = max(72, int(2 * math.pi * max(rx, ry) / 4))
    for i in range(steps + 1):
        a = 2 * math.pi * i / steps
        ellipse(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)),
                thick // 2 + 1, thick // 2 + 1, color)


def rrect(x0, y0, x1, y1, r, color):
    for y in range(y0, y1 + 1):
        if y < y0 + r:
            dy = y0 + r - y
            inset = r - int(math.sqrt(max(0, r * r - dy * dy)))
        elif y > y1 - r:
            dy = y - (y1 - r)
            inset = r - int(math.sqrt(max(0, r * r - dy * dy)))
        else:
            inset = 0
        span(y, x0 + inset, x1 - inset, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], color)


def line(x0, y0, x1, y1, color, thick=8):
    dist = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = thick // 2
    for i in range(dist + 1):
        ellipse(int(x0 + (x1 - x0) * i / dist),
                int(y0 + (y1 - y0) * i / dist), r, r, color)


def arc(cx, cy, r, a0, a1, color, thick=8):
    steps = max(24, int(abs(a1 - a0) * r / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
                thick // 2, thick // 2, color)


FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 01010 00100 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    ":": "00000 00100 00100 00000 00100 00100 00000",
    ";": "00000 00100 00100 00000 00100 00100 01000",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    "?": "01110 10001 00001 00110 00100 00000 00100",
    ".": "00000 00000 00000 00000 00000 00000 00100",
    ",": "00000 00000 00000 00000 00100 00100 01000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text(x, y, s, scale, color):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT["?"]).split()
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(cx + col_i * scale, y + row_i * scale,
                         cx + col_i * scale + scale - 1,
                         y + row_i * scale + scale - 1, color)
        cx += 6 * scale
    return cx


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw():
    # Wall with a soft two-tone split.
    rect(0, 0, W - 1, 700, WALL)
    rect(0, 700, W - 1, H - 1, WALL2)

    # ---- Monitor (behind the cat, right side) ----
    rrect(438, 36, 992, 528, 28, INK)
    rrect(452, 50, 978, 514, 20, NAVY)
    rrect(476, 74, 954, 452, 12, SCREEN)
    # Screen glow lines + gibberish the cat just typed.
    text(610, 96, "TO: BOSS", 6, SCREEN_TXT)
    line(610, 152, 930, 152, SCREEN_TXT, 5)
    text(595, 176, "ASDFGHJKL;", 6, SCREEN_TXT)
    text(595, 234, "QWERTYUIOP", 6, SCREEN_TXT)
    text(595, 292, "ZXCVBNM???", 6, SCREEN_TXT)
    # Big red SENT stamp -- the twist: it already went out.
    rrect(688, 360, 944, 446, 14, WHITE)
    rrect(696, 368, 936, 438, 10, RED)
    text(816 - text_width("SENT!", 8) // 2, 380, "SENT!", 8, WHITE)
    ellipse(715, 484, 16, 16, GOLD)  # monitor power light

    # ---- Cat body (sitting squarely on the desk/keyboard) ----
    ellipse(372, 792, 308, 238, INK)
    ellipse(372, 788, 292, 224, ORANGE)
    ellipse(372, 830, 168, 150, CREAM)  # belly

    # Tail curling out to the left with stripes.
    arc(120, 850, 105, math.radians(150), math.radians(330), INK, 46)
    arc(120, 850, 105, math.radians(150), math.radians(330), ORANGE, 34)
    for a_deg in (185, 225, 265):
        a = math.radians(a_deg)
        ellipse(int(120 + 105 * math.cos(a)), int(850 + 105 * math.sin(a)),
                12, 20, ORANGE_D)

    # ---- Ears ----
    for pts in ([(150, 300), (118, 128), (318, 196)],
                [(470, 196), (648, 128), (616, 300)]):
        polygon(pts, INK)
        cx = sum(p[0] for p in pts) // 3
        cy = sum(p[1] for p in pts) // 3
        inner = [(cx + (p[0] - cx) * 55 // 100, cy + (p[1] - cy) * 55 // 100)
                 for p in pts]
        polygon(inner, PINK)

    # ---- Head: huge, front and centre-left ----
    ellipse(384, 452, 302, 272, INK)
    ellipse(384, 448, 288, 258, ORANGE)
    # Forehead stripes.
    for dx in (-110, -38, 38, 110):
        line(384 + dx, 212, 384 + dx, 282, ORANGE_D, 22)
    # Cheek stripes.
    for sx, ex in ((108, 196), (660, 572)):
        line(sx, 470, ex, 492, ORANGE_D, 18)
        line(sx + 8, 540, ex, 548, ORANGE_D, 18)

    # Crooked halo -- far too innocent.
    ellipse_outline(384, 168, 118, 30, GOLD, 14)

    # Muzzle.
    ellipse(384, 592, 168, 104, CREAM)
    # Nose + tiny shocked "o" mouth.
    polygon([(356, 548), (412, 548), (384, 580)], PINK)
    ellipse(384, 626, 30, 38, INK)
    ellipse(384, 632, 18, 24, (150, 60, 70))
    # Whiskers.
    for y0, y1 in ((560, 536), (592, 592), (624, 650)):
        line(238, y0, 92, y1, INK, 6)
        line(530, y0, 642, y1, INK, 6)
    # Blush.
    ellipse(196, 574, 44, 26, PINK)
    ellipse(572, 574, 44, 26, PINK)

    # Huge innocent eyes, glancing sideways away from the screen.
    for cx in (268, 500):
        ellipse(cx, 430, 76, 92, WHITE)
        ellipse_outline(cx, 430, 76, 92, INK, 8)
        ellipse(cx - 26, 408, 34, 44, INK)       # pupils look up-left
        ellipse(cx - 38, 388, 13, 16, WHITE)     # sparkle
        ellipse(cx - 8, 430, 7, 9, WHITE)
    # Raised worried brows.
    arc(268, 330, 78, math.radians(205), math.radians(335), INK, 13)
    arc(500, 330, 78, math.radians(205), math.radians(335), INK, 13)

    # ---- Keyboard across the bottom ----
    polygon([(28, 812), (996, 812), (1024, 1024), (0, 1024)], NAVY)
    line(28, 812, 996, 812, INK, 10)
    rows = [(838, 884, 66), (896, 946, 72), (958, 1012, 78)]
    for ri, (y0, y1, kw) in enumerate(rows):
        x = 52 + ri * 18
        while x + kw < 986:
            rrect(x, y0, x + kw - 10, y1, 8, KEY_D)
            rrect(x, y0, x + kw - 10, y1 - 8, 8, KEY)
            x += kw
    # Space bar.
    rrect(330, 958, 700, 1004, 10, KEY_D)
    rrect(330, 958, 700, 996, 10, KEY)

    # ---- Paw still planted on the keys (the smoking gun) ----
    line(520, 760, 606, 872, INK, 96)
    line(520, 760, 606, 872, ORANGE, 80)
    ellipse(622, 892, 104, 66, INK)
    ellipse(622, 888, 92, 56, CREAM)
    for dx in (-56, -19, 19, 56):  # toe beans pressing keys
        ellipse(622 + dx, 916, 17, 15, PINK)
    ellipse(622, 872, 30, 22, PINK)
    # Keycaps popping off around the guilty paw.
    for kx, ky, ang in ((470, 826, -18), (776, 812, 22), (838, 886, 40)):
        rrect(kx - 34, ky - 26, kx + 34, ky + 26, 10, INK)
        rrect(kx - 27, ky - 19, kx + 27, ky + 19, 8, KEY)
        text(kx - 15, ky - 17, "?", 5, RED)

    # ---- Other paw raised in a frantic "stop, not me" wave ----
    line(612, 724, 742, 590, INK, 92)
    line(612, 724, 742, 590, ORANGE, 76)
    ellipse(766, 548, 84, 96, INK)
    ellipse(766, 548, 72, 84, CREAM)
    for dx, dy in ((-44, -52), (-15, -66), (15, -66), (44, -52)):
        ellipse(766 + dx, 548 + dy, 16, 20, PINK)
    ellipse(766, 566, 32, 26, PINK)
    # Motion arcs for the wave.
    arc(766, 548, 128, math.radians(-150), math.radians(-95), INK, 9)
    arc(766, 548, 128, math.radians(-85), math.radians(-30), INK, 9)
    arc(766, 548, 162, math.radians(-140), math.radians(-100), INK, 9)
    arc(766, 548, 162, math.radians(-80), math.radians(-40), INK, 9)

    # Nervous sweat drops flying off the guilty head.
    for sx, sy in ((64, 330), (96, 440)):
        polygon([(sx, sy - 44), (sx - 24, sy + 18), (sx + 24, sy + 18)],
                (70, 170, 235))
        ellipse(sx, sy + 18, 24, 24, (70, 170, 235))
        ellipse(sx - 8, sy + 8, 7, 10, WHITE)

    # ---- Speech bubble: the denial ----
    polygon([(210, 150), (300, 150), (330, 238)], WHITE)
    line(210, 150, 330, 238, INK, 7)
    line(300, 150, 330, 238, INK, 7)
    rrect(14, 18, 442, 168, 44, INK)
    rrect(24, 28, 432, 158, 38, WHITE)
    text(228 - text_width("NOT ME!", 9) // 2, 58, "NOT ME!", 9, RED)


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def validate(data):
    """Gate check: whole PNG, 1024x1024, at most 1 MiB."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (1024, 1024), (width, height)
    assert len(data) <= 1024 * 1024, len(data)


def main():
    draw()
    data = png_bytes()
    validate(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError:
        with open("entry.png", "wb") as fh:
            fh.write(data)


if __name__ == "__main__":
    main()
