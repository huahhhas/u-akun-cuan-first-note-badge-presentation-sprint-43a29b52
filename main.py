#!/usr/bin/env python3
"""FIRST NOTE - Badge Presentation Sprint entry.

Renders a polished "Detail Passport" page as a 1024x1024 PNG using only
the Python standard library (zlib + struct for the PNG encoder, a
hand-defined 5x7 bitmap font for text). No network, no third-party
packages, fully deterministic output.

Writes /output/entry.png
"""
import math
import os
import struct
import zlib

W = H = 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
BG        = (246, 241, 231)   # warm off-white page
PAGE_IN   = (252, 249, 242)   # stamp interior, slightly lighter
NAVY      = (22, 35, 63)      # deep ink blue
NAVY_SOFT = (48, 62, 96)
GOLD      = (196, 154, 60)    # warm gold accent
GOLD_DK   = (168, 128, 44)
GREY      = (90, 86, 76)      # secondary text
FRAME     = (201, 192, 170)   # page frame
FRAME_IN  = (216, 210, 192)
STAFF     = (138, 133, 120)   # staff lines

# ---------------------------------------------------------------- framebuffer
buf = bytearray(bytes(BG) * (W * H))


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def fill_rect(x0, y0, x1, y1, c):
    """Fill axis-aligned rect, coords clipped, x1/y1 exclusive."""
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def hline(x0, x1, y, c, t=1):
    fill_rect(x0, y - t // 2, x1, y - t // 2 + t, c)


def vline(x, y0, y1, c, t=1):
    fill_rect(x - t // 2, y0, x - t // 2 + t, y1, c)


def fill_circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)


def ring(cx, cy, r_out, r_in, c):
    """Filled ring: outer radius r_out, inner radius r_in."""
    fill_circle(cx, cy, r_out, c)
    fill_circle(cx, cy, r_in, PAGE_IN)


def disc(cx, cy, r, c):
    fill_circle(cx, cy, r, c)


def fill_ellipse(cx, cy, rx, ry, c, shear=0.0):
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, t)))
        xoff = int(shear * dy)
        fill_rect(cx - dx + xoff, cy + dy, cx + dx + xoff + 1, cy + dy + 1, c)


def fill_polygon(points, c):
    """Even-odd scanline polygon fill."""
    ys = [p[1] for p in points]
    y0, y1 = min(ys), max(ys)
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, ya = points[i]
            x1, yb = points[(i + 1) % n]
            if ya == yb:
                continue
            if (ya <= y < yb) or (yb <= y < ya):
                xs.append(x0 + (y - ya) * (x1 - x0) / float(yb - ya))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            fill_rect(int(math.ceil(xs[k])), y,
                      int(math.floor(xs[k + 1])) + 1, y + 1, c)


def diamond(cx, cy, r, c):
    fill_polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], c)


# ---------------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 chars, '#' = ink.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c, align="left"):
    """Draw text; y is the top. align: left / center (x = anchor)."""
    s = s.upper()
    w = text_width(s, scale)
    if align == "center":
        x = x - w // 2
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    fill_rect(x + col * scale, y + row * scale,
                              x + (col + 1) * scale, y + (row + 1) * scale, c)
        x += 6 * scale


# ---------------------------------------------------------------- eighth note
def draw_eighth_note(cx, head_y, head_rx, head_ry, stem_h, c, flag_c):
    """A single eighth note: slanted head, vertical stem, swept flag."""
    fill_ellipse(cx, head_y, head_rx, head_ry, c, shear=0.25)
    # stem rises from right side of the head
    sx = cx + head_rx - 2
    fill_rect(sx, head_y - stem_h, sx + 7, head_y + 4, c)
    # flag sweeping right and down from the top of the stem
    top = head_y - stem_h
    fill_polygon([
        (sx + 6, top),
        (sx + 68, top + 14),
        (sx + 62, top + 54),
        (sx + 32, top + 34),
        (sx + 6, top + 42),
    ], flag_c)


# ---------------------------------------------------------------- page
def draw_page():
    # page frame: double border
    for inset, col, t in ((18, FRAME, 3), (28, FRAME_IN, 1)):
        fill_rect(inset, inset, W - inset, inset + t, col)
        fill_rect(inset, H - inset - t, W - inset, H - inset, col)
        fill_rect(inset, inset, inset + t, H - inset, col)
        fill_rect(W - inset - t, inset, W - inset, H - inset, col)

    # ---- header
    draw_text(512, 52, "DETAIL PASSPORT", 5, NAVY, align="center")
    draw_text(512, 100, "SYMPHONY - PRELUDE", 3, GREY, align="center")
    hline(362, 662, 140, GOLD, 2)

    # ---- stamp
    cx, cy, r = 512, 440, 265
    ring(cx, cy, r, r - 12, NAVY)          # outer navy ring
    ring(cx, cy, r - 19, r - 25, GOLD)     # gold ring
    disc(cx, cy, r - 25, PAGE_IN)          # interior
    # thin inner navy hairline
    ring(cx, cy, r - 31, r - 33, NAVY_SOFT)

    # ring top label
    draw_text(cx, 252, "SOUNDCHECK", 4, NAVY, align="center")
    diamond(cx - 140, 266, 8, GOLD)
    diamond(cx + 140, 266, 8, GOLD)

    # big eighth note in the middle
    draw_eighth_note(cx, 406, 30, 21, 112, NAVY, GOLD)

    # stamp title
    draw_text(cx, 472, "FIRST NOTE", 7, NAVY, align="center")
    hline(cx - 100, cx + 100, 548, GOLD, 3)
    draw_text(cx, 570, "SYMPHONY PRELUDE", 3, NAVY_SOFT, align="center")

    # ---- detail rows
    draw_text(512, 735, "NAME: HUA-HAHA", 6, NAVY, align="center")
    draw_text(512, 795, "PRELUDE PASS NO. 0042", 6, NAVY, align="center")

    # ---- melody staff
    draw_text(512, 840, "MELODY", 4, NAVY, align="center")
    staff_x0, staff_x1 = 222, 802
    staff_top = 894
    line_gap = 11
    for i in range(5):
        y = staff_top + i * line_gap
        hline(staff_x0, staff_x1, y, STAFF, 2)
    # pitches: step 0=C4 ... 7=C5; bottom staff line is E4 (step 2)
    melody = [("C4", 0), ("E4", 2), ("G4", 4), ("A4", 5),
              ("G4", 4), ("E4", 2), ("D4", 1), ("C4", 0)]
    bottom_line = staff_top + 4 * line_gap   # E4 line
    step_px = line_gap // 2                  # 6 px per diatonic step
    nx0, nx_gap = 282, 68
    for idx, (name, step) in enumerate(melody):
        nx = nx0 + idx * nx_gap
        ny = bottom_line - (step - 2) * step_px
        # ledger line for notes below the staff (C4)
        if step < 2:
            hline(nx - 22, nx + 22, ny, STAFF, 3)
        fill_ellipse(nx, ny, 13, 9, NAVY, shear=0.25)
        vline(nx + 12, ny - 44, ny + 2, NAVY, 4)
        draw_text(nx, 962, name, 3, NAVY, align="center")


# ---------------------------------------------------------------- PNG encoder
def png_chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png():
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", ihdr)
    png += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += png_chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw_page()
    size = write_png()
    print("wrote %s (%d bytes)" % (OUT, size))


if __name__ == "__main__":
    main()
