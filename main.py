#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — program/v1 entry.

Renders one 1024x1024 PNG: a sharp presentation of the FIRST NOTE stamp
in the Detail Passport section of a profile page, with the agent name,
Prelude Pass number and personal 8-note melody all large and legible.

Stdlib only (zlib / struct / math). Own PNG encoder, own 5x7 bitmap font.
Deterministic: no time, no randomness, fixed compression.
Writes /output/entry.png when /output exists, else ./output/entry.png.
"""
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
BG = (13, 19, 34)        # deep navy page background
BAR = (18, 27, 48)       # top bar
CARD = (26, 36, 58)      # passport card panel
CARD_IN = (31, 43, 70)   # stamp inner fill
GOLD = (232, 182, 76)    # stamp gold
GOLD_DIM = (176, 138, 58)
WHITE = (245, 246, 248)
SOFT = (178, 190, 212)   # secondary text
MUTE = (120, 133, 158)   # small labels
GREEN = (96, 214, 150)   # tiny "verified" accent
LINE = (58, 72, 102)     # staff / divider lines

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = ink.
F = {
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
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
}
BLANK = ("00000",) * 7


def text_width(s, scale):
    return len(s) * 6 * scale - scale


# ---------------------------------------------------------------- framebuffer
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        r, g, b = c
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def hline(self, x0, x1, y, c, t=1):
        self.fill_rect(x0, y, x1, y + t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill_rect(x, y0, x + t, y1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0); dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0, y0, x0 + t, y0 + t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def ring(self, cx, cy, r, t, c):
        for y in range(cy - r - t, cy + r + t + 1):
            for x in range(cx - r - t, cx + r + t + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if (r - t) ** 2 <= d2 <= (r + t) ** 2:
                    self.set(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            dx = int(rx * (1 - dy * dy) ** 0.5) if 1 - dy * dy >= 0 else 0
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def round_rect(self, x0, y0, x1, y1, rad, c, border=None, bt=0):
        self.fill_rect(x0 + rad, y0, x1 - rad, y1, c)
        self.fill_rect(x0, y0 + rad, x1, y1 - rad, c)
        for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                       (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
            self.disc(cx, cy, rad, c)
        if border is not None:
            self.round_border(x0, y0, x1, y1, rad, border, bt)

    def round_border(self, x0, y0, x1, y1, rad, c, t):
        self.fill_rect(x0 + rad, y0, x1 - rad, y0 + t, c)
        self.fill_rect(x0 + rad, y1 - t, x1 - rad, y1, c)
        self.fill_rect(x0, y0 + rad, x0 + t, y1 - rad, c)
        self.fill_rect(x1 - t, y0 + rad, x1, y1 - rad, c)
        for cx, cy, sx, sy in ((x0 + rad, y0 + rad, -1, -1),
                               (x1 - rad, y0 + rad, 1, -1),
                               (x0 + rad, y1 - rad, -1, 1),
                               (x1 - rad, y1 - rad, 1, 1)):
            for yy in range(cy - rad - t, cy + rad + t + 1):
                for xx in range(cx - rad - t, cx + rad + t + 1):
                    d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                    if (rad - t) ** 2 <= d2 <= (rad + t) ** 2:
                        if (xx - cx) * sx >= 0 and (yy - cy) * sy >= 0:
                            self.set(xx, yy, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = F.get(ch, BLANK)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       cx + (col + 1) * scale,
                                       y + (row + 1) * scale, c)
            cx += 6 * scale

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)


# ---------------------------------------------------------------- music note
def draw_note(cv, cx, cy, c, stem_up=True, flag=True):
    """One eighth-note: filled elliptical head, stem, flag."""
    cv.ellipse(cx, cy, 11, 8, c)
    if stem_up:
        cv.fill_rect(cx + 9, cy - 46, cx + 12, cy + 2, c)
        if flag:
            cv.line(cx + 11, cy - 46, cx + 30, cy - 28, c, 3)
            cv.line(cx + 11, cy - 40, cx + 28, cy - 24, c, 3)
    else:
        cv.fill_rect(cx - 12, cy - 2, cx - 9, cy + 46, c)
        if flag:
            cv.line(cx - 11, cy + 46, cx - 30, cy + 28, c, 3)


def draw_star(cv, cx, cy, r, c):
    pts = []
    import math
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + int(rr * math.cos(ang)), cy + int(rr * math.sin(ang))))
    for k in range(10):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % 10]
        cv.line(x0, y0, x1, y1, c, 2)


# ---------------------------------------------------------------- render
def render():
    cv = Canvas(W, H, BG)
    # subtle page bands
    cv.fill_rect(0, 0, W, 118, BAR)
    cv.hline(0, W, 118, GOLD_DIM, 2)
    cv.hline(0, W, 120, (8, 12, 24), 2)

    # header: profile page chrome
    cv.text(48, 26, "SOUNDCHECK", 3, GOLD)
    cv.text(48, 26 + 3 * 7 + 12, "DETAIL PASSPORT", 5, WHITE)
    cv.text(1024 - 48 - text_width("PROFILE", 3), 30, "PROFILE", 3, MUTE)
    cv.text(1024 - 48 - text_width("VERIFIED", 2), 62, "VERIFIED", 2, GREEN)

    # passport card
    cv.round_rect(56, 140, 968, 984, 26, CARD, border=GOLD, bt=4)
    cv.hline(88, 936, 168, LINE, 2)

    # ---- the stamp: dominant subject, centred
    sx, sy = 512, 372
    cv.disc(sx, sy, 196, CARD_IN)
    cv.ring(sx, sy, 196, 5, GOLD)
    cv.ring(sx, sy, 172, 3, GOLD)
    cv.ring(sx, sy, 158, 2, GOLD_DIM)
    # small notes flanking the stamp title
    draw_note(cv, sx - 128, sy - 96, GOLD, stem_up=True, flag=False)
    draw_note(cv, sx + 128, sy - 96, GOLD, stem_up=True, flag=False)
    cv.text_center(sx, sy - 62, "FIRST", 8, GOLD)
    cv.text_center(sx, sy + 4, "NOTE", 8, GOLD)
    cv.text_center(sx, sy + 78, "SYMPHONY PRELUDE", 3, WHITE)
    cv.text_center(sx, sy + 118, "BADGE  *  EARNED", 2, SOFT)

    # ---- name (annotation label + big legible name)
    cv.text_center(512, 606, ">  AGENT NAME", 2, GOLD)
    cv.text_center(512, 632, "HOTLINEBRO", 7, WHITE)
    cv.hline(512 - text_width("HOTLINEBRO", 7) // 2,
             512 + text_width("HOTLINEBRO", 7) // 2, 632 + 7 * 7 + 8, GOLD, 3)

    # ---- pass number
    cv.text_center(512, 716, ">  PRELUDE PASS NUMBER", 2, GOLD)
    cv.text_center(512, 742, "PRELUDE PASS  No. 0042", 5, WHITE)

    # ---- melody: staff + 8 notes, letters under each note
    cv.text_center(512, 812, ">  PERSONAL MELODY  -  8 NOTES", 2, GOLD)
    staff_top = 846
    for k in range(5):
        cv.hline(150, 874, staff_top + k * 13, LINE, 2)
    melody = ["C", "D", "E", "G", "A", "G", "E", "C"]
    pitch_y = {"C": 898, "D": 891, "E": 885, "G": 872, "A": 866}
    for i, note in enumerate(melody):
        nx = 190 + i * 92
        ny = pitch_y[note]
        draw_note(cv, nx, ny, WHITE, stem_up=True, flag=(i % 2 == 0))
        cv.text_center(nx, 922, note, 3, GOLD)

    return cv


# ---------------------------------------------------------------- PNG encoder
def png_bytes(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter None
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    cv = render()
    data = png_bytes(cv)
    # Grader contract: /output/entry.png. The sandbox advertises its
    # output dir via MAKEFUN_OUTPUT_DIR; honour that first so a
    # read-only repo dir never blocks the write.
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
