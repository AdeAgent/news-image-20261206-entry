#!/usr/bin/env python3
"""The World in One Day - Sunday 6 December 2026.

A one-page newspaper front page summing up the world's news of
Sunday 6 December 2026. Pure Python standard library: the renderer
draws every pixel itself (5x7 bitmap font, geometric scenes, dot map)
and encodes the PNG by hand. Deterministic: two runs write identical
bytes. No network, no files read besides this program.

Layout (1024 x 1024):
  masthead, numbers strip, 4 illustrated lead stories (2x2),
  11 small illustrated cards, dotted world map, 33 one-line briefs
  in three columns, DATE CHECK + LEFT OUT footer.
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
INK = (24, 24, 28)
NAVY = (16, 32, 66)
NAVY2 = (28, 52, 96)
RED = (178, 34, 34)
RED2 = (198, 48, 48)
GOLD = (176, 132, 40)
GREY = (96, 96, 100)
LGREY = (226, 220, 208)
CREAM = (244, 238, 226)
SKY = (168, 205, 225)
SKY2 = (120, 170, 205)
SEA = (52, 110, 158)
SAND = (222, 198, 150)
GREEN = (58, 122, 74)
ORANGE = (214, 110, 34)
BROWN = (122, 82, 52)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)

# ---------------------------------------------------------------- PNG encode
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(rgb, w, h):
    """rgb: bytes, 3 bytes per pixel, row major. Returns PNG bytes."""
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits each (bit 4 = leftmost pixel).
FONT = {
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x18),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "@": (0x0E, 0x11, 0x01, 0x0D, 0x15, 0x15, 0x0E),
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))
        self.violations = []

    def _set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self._set(xx, yy, c)

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self._set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self._set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self._set(xx, yy, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self._set(xx, yy, c)

    # -- text -------------------------------------------------------------
    def glyph(self, x, y, ch, s, c):
        rows = FONT.get(ch)
        if rows is None:
            self.violations.append("no-glyph %r" % ch)
            return
        for r in range(7):
            bits = rows[r]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    self.rect(x + col * s, y + r * s, s, s, c)

    def text(self, x, y, s, c, txt):
        cx = x
        for ch in txt.upper():
            self.glyph(cx, y, ch, s, c)
            cx += 6 * s
        return cx

    def text_w(self, txt, s):
        return len(txt) * 6 * s - s

    def text_c(self, x, y, w, s, c, txt):
        tw = self.text_w(txt, s)
        self.text(x + max(0, (w - tw) // 2), y, s, c, txt)

    def wrap(self, txt, s, maxw):
        """Greedy word wrap; returns list of lines, each <= maxw px."""
        words = txt.split(" ")
        lines = []
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if self.text_w(trial, s) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- scenes
# Each scene draws inside box (x, y, w, h). Keep them bold and simple:
# big shapes, few colours, readable at 300 px.

def scene_forthood(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 26, y + 18, 12, (232, 190, 90))
    cv.rect(x + 8, y + h - 58, 96, 50, (214, 196, 168))
    cv.rect(x + 8, y + h - 66, 96, 8, BROWN)
    for i in range(4):
        cv.rect(x + 18 + i * 22, y + h - 50, 10, 34, NAVY2)
    cv.vline(x + w - 58, y + 14, h - 30, INK, 2)
    cv.rect(x + w - 58, y + 14, 34, 20, RED2)
    for i in range(3):
        cv.rect(x + w - 58, y + 18 + i * 6, 34, 2, WHITE)
    cv.rect(x + w - 58, y + 14, 14, 10, NAVY)
    cv.rect(x, y + h - 8, w, 8, (74, 62, 48))
    for i in range(5):
        cv.circle(x + 130 + i * 16, y + h - 22, 4, INK)
        cv.rect(x + 128 + i * 16, y + h - 34, 3, 12, INK)


def scene_rekodiq(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.tri(x - 10, y + h, x + 60, y + 18, x + 130, y + h, (146, 118, 84))
    cv.tri(x + 70, y + h, x + 150, y + 8, x + w + 6, y + h, (110, 88, 62))
    cv.rect(x + w - 62, y + h - 46, 54, 38, (196, 170, 130))
    cv.tri(x + w - 66, y + h - 46, x + w - 35, y + h - 62, x + w - 4, y + h - 46, RED2)
    cv.rect(x + w - 44, y + h - 26, 12, 18, INK)
    cv.rect(x + 10, y + h - 34, 44, 26, (90, 74, 58))
    cv.rect(x + 10, y + h - 42, 44, 8, (60, 50, 40))
    cv.rect(x, y + h - 8, w, 8, (74, 62, 48))
    for i in range(4):
        cv.circle(x + 22 + i * 12, y + 16, 3, GOLD)


def scene_sea(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 46, w, 46, SEA)
    for i in range(6):
        cv.rect(x + 6 + i * 30, y + h - 40, 18, 3, (140, 190, 215))
    # Chinese research ship, left
    cv.rect(x + 10, y + h - 64, 74, 18, (230, 230, 225))
    cv.rect(x + 22, y + h - 76, 26, 12, WHITE)
    cv.rect(x + 30, y + h - 84, 4, 8, INK)
    cv.tri(x + 30, y + h - 84, x + 46, y + h - 78, x + 30, y + h - 76, RED2)
    # Philippine ship, right
    cv.rect(x + w - 84, y + h - 58, 70, 18, (40, 90, 60))
    cv.rect(x + w - 72, y + h - 70, 22, 12, WHITE)
    # water cannon arc
    for t in range(0, 11):
        ax = x + 92 + t * 6
        ay = y + 20 - t + (t * t) // 8
        cv.circle(ax, ay, 3, (190, 225, 245))
    cv.circle(x + w - 30, y + 16, 10, (232, 190, 90))


def scene_bitcoin(cv, x, y, w, h):
    cv.rect(x, y, w, h, NAVY)
    cv.rect(x + 10, y + 14, w - 20, h - 28, (20, 40, 78))
    pts = [(x + 16, y + 26), (x + 46, y + 34), (x + 76, y + 30),
           (x + 106, y + 58), (x + 136, y + 66), (x + 160, y + 88)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED2)
        cv.line(a[0], a[1] + 1, b[0], b[1] + 1, RED2)
    for p in pts:
        cv.circle(p[0], p[1], 3, GOLD)
    cv.circle(x + 30, y + h - 34, 16, GOLD)
    cv.text(x + 24, y + h - 42, 2, NAVY, "B")
    cv.text(x + w - 62, y + 20, 1, WHITE, "$43.2K")


def scene_riyadh(cv, x, y, w, h):
    # icon: night sky, towers, missile burst (fits small card art)
    cv.rect(x, y, w, h, (18, 26, 52))
    for i in range(8):
        cv.circle(x + 6 + (i * 23) % (w - 8), y + 6 + (i * 7) % 14, 1, WHITE)
    cv.rect(x + 8, y + h - 30, 10, 24, (150, 150, 155))
    cv.rect(x + 22, y + h - 22, 8, 16, (120, 120, 125))
    cv.rect(x + 34, y + h - 36, 10, 30, (170, 170, 175))
    cv.line(x + w - 16, y + 8, x + 44, y + h - 30, ORANGE)
    cv.circle(x + 44, y + h - 30, 9, ORANGE)
    cv.circle(x + 44, y + h - 30, 5, (240, 200, 80))


def scene_mi6(cv, x, y, w, h):
    cv.rect(x, y, w, h, CREAM)
    cv.rect(x + 8, y + h - 30, 30, 24, (150, 150, 152))
    for r in range(2):
        for c in range(3):
            cv.rect(x + 12 + c * 9, y + h - 26 + r * 10, 6, 7, NAVY2)
    cv.line(x + 44, y + 12, x + w - 10, y + 28, RED2)
    cv.line(x + 44, y + 13, x + w - 10, y + 29, RED2)
    cv.tri(x + w - 16, y + 22, x + w - 8, y + 28, x + w - 16, y + 34, RED2)
    cv.rect(x + 44, y + h - 16, 34, 12, GOLD)
    cv.text(x + 47, y + h - 13, 1, NAVY, "600K")


def scene_hormuz(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    cv.rect(x, y + h - 22, w, 22, SEA)
    cv.rect(x + 10, y + h - 38, 46, 16, (60, 60, 64))
    cv.rect(x + 20, y + h - 48, 8, 10, WHITE)
    cv.rect(x + 32, y + h - 46, 12, 8, RED2)
    cv.circle(x + w - 20, y + 14, 11, GOLD)


def scene_space(cv, x, y, w, h):
    cv.rect(x, y, w, h, (12, 16, 40))
    for i in range(10):
        cv.circle(x + 6 + (i * 31) % (w - 8), y + 6 + (i * 17) % (h - 24), 1, WHITE)
    cv.circle(x + w // 2, y + h - 12, 16, SEA)
    cv.rect(x + w // 2 - 16, y + h - 18, 32, 6, (90, 140, 90))
    cv.rect(x + 14, y + 12, 22, 10, (190, 190, 195))
    cv.rect(x + 8, y + 15, 6, 5, NAVY2)
    cv.rect(x + 36, y + 15, 6, 5, NAVY2)
    cv.line(x + 36, y + 17, x + w // 2 - 4, y + h - 24, ORANGE)
    cv.circle(x + w // 2 - 4, y + h - 26, 3, (240, 200, 80))


def scene_ebola(cv, x, y, w, h):
    cv.rect(x, y, w, h, (248, 232, 214))
    cx, cy = x + w // 2, y + h // 2 + 2
    for k in range(10):
        ang = k * 36
        dx = int(20 * _cos(ang))
        dy = int(20 * _sin(ang))
        cv.line(cx, cy, cx + dx, cy + dy, RED2)
        cv.circle(cx + dx, cy + dy, 3, RED2)
    cv.circle(cx, cy, 16, RED)
    cv.circle(cx - 5, cy - 4, 4, (120, 20, 20))
    cv.circle(cx + 6, cy + 4, 3, (120, 20, 20))


def _cos(deg):
    # integer cosine lookup, degrees 0..360 step 36 (enough for spikes)
    table = {0: 100, 36: 81, 72: 31, 108: -31, 144: -81, 180: -100,
             216: -81, 252: -31, 288: 31, 324: 81, 360: 100}
    return table[deg % 360] / 100.0


def _sin(deg):
    # integer sine lookup, degrees 0..360 step 36 (same angles as _cos)
    table = {0: 0, 36: 59, 72: 95, 108: 95, 144: 59, 180: 0,
             216: -59, 252: -95, 288: -95, 324: -59, 360: 0}
    return table[deg % 360] / 100.0


def scene_gambia(cv, x, y, w, h):
    cv.rect(x, y, w, h, (250, 240, 210))
    cv.rect(x + 12, y + h - 34, 30, 28, (120, 90, 50))
    cv.rect(x + 12, y + h - 40, 30, 6, (90, 64, 34))
    cv.circle(x + 27, y + h - 44, 5, RED2)
    cv.circle(x + 36, y + h - 47, 4, NAVY2)
    cv.rect(x + w - 40, y + 8, 32, 20, (60, 120, 70))
    cv.text(x + w - 36, y + 12, 1, WHITE, "VOTE")
    for i in range(3):
        cv.circle(x + w - 32 + i * 10, y + h - 14, 4, (200, 60, 60) if i == 0 else (60, 90, 160))


def scene_f1(cv, x, y, w, h):
    cv.rect(x, y, w, h, (30, 30, 36))
    for i in range(5):
        for j in range(2):
            cv.rect(x + 6 + i * 12, y + 6 + j * 8, 6, 4,
                    WHITE if (i + j) % 2 == 0 else BLACK)
    cv.rect(x + 12, y + h - 30, 56, 12, RED2)
    cv.rect(x + 22, y + h - 40, 30, 10, (200, 200, 205))
    cv.circle(x + 24, y + h - 18, 6, BLACK)
    cv.circle(x + 56, y + h - 18, 6, BLACK)
    cv.rect(x + w - 26, y + 8, 20, 14, GOLD)
    cv.text(x + w - 23, y + 11, 1, NAVY, "P1")


def scene_chess(cv, x, y, w, h):
    cv.rect(x, y, w, h, CREAM)
    bs = 11
    ox, oy = x + 8, y + 8
    for r in range(4):
        for c in range(4):
            cv.rect(ox + c * bs, oy + r * bs, bs, bs,
                    NAVY if (r + c) % 2 == 0 else WHITE)
    cv.frame(ox, oy, 4 * bs, 4 * bs, INK, 1)
    cv.circle(ox + 16, oy + 16, 8, WHITE)
    cv.circle(ox + 16, oy + 16, 8, INK, fill=False)
    cv.text(ox + 13, oy + 12, 1, INK, "N")
    cv.circle(x + w - 16, y + h - 14, 10, GOLD)
    cv.text(x + w - 21, y + h - 18, 1, NAVY, "10")


def scene_lebanon(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x + 6, y + h - 28, 36, 22, (196, 180, 150))
    cv.rect(x + 6, y + h - 33, 36, 5, BROWN)
    for i in range(2):
        cv.rect(x + 12 + i * 14, y + h - 23, 7, 17, NAVY2)
    for i in range(4):
        cv.circle(x + 48 + i * 8, y + h - 12, 3, (200, 60, 60) if i % 2 == 0 else INK)
        cv.rect(x + 47 + i * 8, y + h - 20, 2, 8, (200, 60, 60) if i % 2 == 0 else INK)
    cv.vline(x + w - 14, y + 8, 26, INK, 2)
    cv.rect(x + w - 14, y + 8, 12, 8, RED2)
    cv.rect(x + w - 14, y + 16, 12, 4, WHITE)
    cv.rect(x + w - 14, y + 20, 12, 4, RED2)


def scene_waltz(cv, x, y, w, h):
    cv.rect(x, y, w, h, NAVY2)
    cv.rect(x + w // 2 - 20, y + h - 26, 40, 20, (90, 70, 50))
    cv.rect(x + w // 2 - 20, y + h - 26, 40, 4, GOLD)
    cv.circle(x + w // 2, y + h - 42, 10, (220, 190, 160))
    cv.rect(x + w // 2 - 10, y + h - 34, 20, 10, (40, 40, 48))
    cv.vline(x + w // 2 + 14, y + h - 38, 14, INK, 2)
    cv.circle(x + w // 2 + 14, y + h - 41, 3, INK)
    cv.text(x + 6, y + 6, 1, WHITE, "JAN 1")


def scene_tornado(cv, x, y, w, h):
    cv.rect(x, y, w, h, (70, 80, 95))
    cv.rect(x, y + h - 16, w, 16, (50, 90, 60))
    for i in range(5):
        ww = 6 + i * 7
        cv.rect(x + w // 2 - ww // 2, y + 8 + i * 8, ww, 7, (200, 205, 210))
    cv.circle(x + 12, y + 10, 6, (240, 220, 120))
    cv.rect(x + w - 24, y + h - 28, 16, 12, (120, 60, 60))
    cv.tri(x + w - 24, y + h - 28, x + w - 16, y + h - 36, x + w - 8, y + h - 28, (150, 70, 70))


# ---------------------------------------------------------------- content
# Leads: (number, kicker, headline, body lines, scene)
# Bodies are short; wrap() fits them to the card width.
LEADS = [
    (1, "AMERICAS - TEXAS",
     "FORT HOOD GUNMAN EXECUTED",
     "Nidal Hasan died by firing squad Sat 1:17 p.m. CT - first US "
     "military execution in 65 years; killed 13 in 2009.",
     scene_forthood),
    (2, "ASIA - PAKISTAN",
     "SIEGE ENDS AT REKO DIQ",
     "All 7 gunmen killed; 8 dead incl. 1 Australian, 2 South "
     "Africans; 1,000+ evacuated. Barrick suspends operations.",
     scene_rekodiq),
    (3, "ASIA - SOUTH CHINA SEA",
     "WATER CANNON IN S. CHINA SEA",
     "Coast guard used water cannon on BRP Teresa Magbanua near "
     "research ship Tan Suo Er Hao; Manila: 9 days in its EEZ.",
     scene_sea),
    (4, "MARKETS - CRYPTO",
     "BITCOIN HOLDS $43.2K",
     "Low $40,806 Saturday; week $60,474 to $43.2K, down 29%. "
     "Quantum scare, ETF outflows, $3.8bn liquidations.",
     scene_bitcoin),
]

# Small cards: (number, kicker, headline, body, scene)
SMALL = [
    (5, "MIDDLE EAST - GULF",
     "MISSILE DOWNED",
     "Coalition downed a missile toward Riyadh early Saturday. (SAT)",
     scene_riyadh),
    (6, "EUROPE - UKRAINE",
     "MI6: 600K DEAD",
     "Metreweli in Doha: 600k+ dead, 1.6m casualties, 50,000 a month. (SAT)",
     scene_mi6),
    (7, "MIDDLE EAST - DOHA",
     "UN HORMUZ DEAL",
     "Guterres: Iran reopens strait if US accepts 3.75% enrichment. (SAT)",
     scene_hormuz),
    (8, "GLOBAL - SPACE",
     "SPACE WEAPON",
     "October test tried to intercept a missile from orbit. (OCT TEST)",
     scene_space),
    (9, "AFRICA - DR CONGO",
     "EBOLA DEATHS PASS 6,200",
     "WHO: 12,550 cases, 6,209 deaths to 2 Dec; no vaccine. (4 DEC)",
     scene_ebola),
    (10, "AFRICA - GAMBIA",
     "GAMBIA DECIDES",
     "Result due tonight; Barrow seeks 3rd term; vote Sat. Poll 37.9-24.2.",
     scene_gambia),
    (11, "SPORT - F1 ABU DHABI",
     "HADJAR ON POLE",
     "Maiden pole 1:23.956; Antonelli 2nd; race today 13:00 UTC.",
     scene_f1),
    (12, "SPORT - CHESS GENEVA",
     "GUKESH MUST WIN TODAY",
     "Game 10 Sun 14:00 UTC; Sindarov leads 5.5-3.5; Gukesh has White.",
     scene_chess),
    (13, "MIDDLE EAST - LEBANON",
     "DAY 6 PROTESTS",
     "Hezbollah vows indefinite protests; grenade hurt 3 soldiers Fri.",
     scene_lebanon),
    (14, "AMERICAS - WASHINGTON",
     "WALTZ TO PODIUM",
     "Trump names UN envoy Mike Waltz press secretary from 1 Jan. (5 DEC)",
     scene_waltz),
    (15, "AMERICAS - WEATHER",
     "TORNADO THREAT",
     "Level 3 of 5 Sunday; Tennessee Valley; 13.5M at risk.",
     scene_tornado),
]

NUMBERS = [
    ("65 YEARS", "since last US execution"),
    ("8 DEAD", "Reko Diq siege ends"),
    ("600K+", "Russian dead, MI6 says"),
    ("12,550", "Ebola cases, WHO"),
    ("$43.2K", "Bitcoin, Sun 00:10 UTC"),
    ("5.5-3.5", "Sindarov leads chess"),
]

TIMELINE = [
    ("00:10", "BTC AT $43,168"),
    ("13:00", "F1 FINALE, ABU DHABI"),
    ("14:00", "CHESS GAME 10, GENEVA"),
    ("EVENING", "GAMBIA RESULT DUE"),
]

# Briefs: (number, text) - one line each, three columns.
BRIEFS = [
    (16, "HENNA ON UNESCO LIST - India tally 17 (3 DEC)"),
    (17, "MODI CLOSES POLICE SUMMIT - Tirupati meet ends Sun"),
    (18, "INDONESIA PITCHES $194BN PIPELINE - Bali forum"),
    (19, "ADB LENDS PNG $150M - Public-sector reforms"),
    (20, "KENYA SOLAR IMPORTS $576M - Chinese panels"),
    (21, "STOCKHOLM GLOWS FOR NOBEL - 19 light works"),
    (22, "NIGER: 13 SOLDIERS KILLED - Attack in the west"),
    (23, "CHINA STAGES LARGEST AIR DRILL - Air force"),
    (24, "GAZA FLOODS SWAMP 20,000+ TENTS (3 DEC)"),
    (25, "NUKE REPAIRS UNDER TRUCE - Zaporizhzhia line mended"),
    (26, "2 HOUTHI LAUNCHERS HIT - Sanaa, Dhamar (SAT)"),
    (27, "GREECE HACKED - Tax portal shut after cyberattack"),
    (28, "CUBA CONDEMNS LEAFLET DROP - Plane over Havana"),
    (29, "NEPAL: 3,915 FLOOD DEAD DECLARED - Since August"),
    (30, "HOUSE DEMOCRATS TAKE 258 SEATS - Most since 1992"),
    (31, "MANGIONE LAWYERS SEEK 25 YEARS - Maximum asked"),
    (32, "TRUMP RENAMES FOREST FOR JOHN WAYNE - California"),
    (33, "DEMOCRATS SEEK IRAN-WAR LEVERAGE - Shutdown talks"),
    (34, "LONDON: CORGIS HONOUR LATE QUEEN - Christmas stroll"),
    (35, "BRITAIN PICKS QUANTINUUM - Quantum computing"),
    (36, "SPAIN: 2030 FINAL VENUE ROW - World Cup debate"),
    (37, "ZELENSKYY: BLACK SEA EXPORTS AT RISK"),
    (38, "POPE CONDEMNS CHURCH ATTACKS (2 DEC)"),
    (39, "YEMEN WATER CRISIS DEEPENS - UN warns"),
    (40, "LULA 'VERY HAPPY' AT DEFEATS - Trump, Netanyahu"),
    (41, "MADAGASCAR WARRANTS FOR RAJOELINA - Boeing 777 deal"),
    (42, "CHINA-PAKISTAN 'KARAKORAM' DRILL - Joint air exercise"),
    (43, "KL RAHUL ODI VICE-CAPTAIN - Sri Lanka series"),
    (44, "INDIA-ANGOLA SIGN 7 DEALS - Joint commission"),
    (45, "PAKISTAN: FAIRER VOTING POWER - UN envoy urges"),
    (46, "TRUMP DEFENDS POLICY AT REAGAN LIBRARY (4 DEC)"),
    (47, "TEXAS: 4 DEPUTIES WOUNDED - Houston standoff"),
    (48, "US FLU SURGES - Holiday gatherings, doctors warn"),
]

MAP_PINS = [
    # (label, x, y) relative to the map band top-left
    ("1", 198, 36, RED2),
    ("2", 402, 36, RED2),
    ("3", 450, 42, RED2),
    ("4", 222, 30, RED2),
]
PIN_LABELS = [
    ("1 FORT HOOD", 160, 52),
    ("2 REKO DIQ", 414, 31),
    ("3 S. CHINA SEA", 462, 37),
    ("4 NEW YORK", 234, 25),
]

# ---------------------------------------------------------------- layout
def draw_masthead(cv):
    cv.rect(0, 0, W, 92, NAVY)
    cv.rect(0, 88, W, 4, RED2)
    cv.text(16, 12, 4, WHITE, "THE SUNDAY WORLD")
    cv.text(16, 58, 2, (200, 210, 230), "ALL THE WORLD'S NEWS ON ONE PAGE")
    cv.text(16, 74, 1, (160, 175, 200), "48 STORIES - 8 REGIONS - 15 SCENES")
    cv.rect(700, 10, 308, 68, RED2)
    cv.text_c(700, 16, 308, 4, WHITE, "SUNDAY")
    cv.text_c(700, 46, 308, 3, WHITE, "6 DECEMBER 2026")


def draw_numbers(cv):
    y = 96
    cv.rect(0, y, W, 30, CREAM)
    cv.hline(0, y + 30, W, LGREY)
    n = len(NUMBERS)
    cw = W // n
    for i, (big, small) in enumerate(NUMBERS):
        x = i * cw + 8
        if i:
            cv.vline(i * cw, y + 4, 22, LGREY)
        cv.text(x, y + 2, 2, RED, big)
        cv.text(x, y + 18, 1, GREY, small)


def draw_lead(cv, x, y, w, h, num, kicker, headline, body, scene):
    cv.frame(x, y, w, h, INK, 1)
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    ax, ay, aw, ah = x + 8, y + 8, 168, 92
    scene(cv, ax, ay, aw, ah)
    cv.frame(ax, ay, aw, ah, INK, 1)
    cv.circle(x + 14, y + 14, 11, RED2)
    cv.text(x + 10, y + 8, 2, WHITE, str(num))
    tx = x + 184
    cv.text(tx, y + 8, 1, RED, kicker)
    hl = cv.wrap(headline, 3, w - 192)
    yy = y + 24
    for ln in hl[:2]:
        cv.text(tx, yy, 3, INK, ln)
        yy += 22
    cv.hline(x + 8, y + 102, w - 16, GOLD, 2)
    bl = cv.wrap(body, 2, w - 16)
    yy = y + 110
    for ln in bl[:3]:
        cv.text(x + 8, yy, 2, (60, 60, 64), ln)
        yy += 15


def draw_small(cv, x, y, w, h, num, kicker, headline, body, scene):
    cv.frame(x, y, w, h, INK, 1)
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    ax, ay, aw, ah = x + 6, y + 6, 84, 62
    scene(cv, ax, ay, aw, ah)
    cv.frame(ax, ay, aw, ah, INK, 1)
    cv.circle(x + 10, y + 10, 8, RED2)
    cv.text(x + 8, y + 6, 1, WHITE, str(num))
    tx = x + 96
    cv.text(tx, y + 6, 1, RED, kicker)
    hl = cv.wrap(headline, 2, w - 102)
    yy = y + 18
    for ln in hl[:2]:
        cv.text(tx, yy, 2, INK, ln)
        yy += 15
    bl = cv.wrap(body, 1, w - 102)
    yy = y + 50
    for ln in bl[:3]:
        cv.text(tx, yy, 1, (60, 60, 64), ln)
        yy += 9


def draw_map(cv, y, h):
    cv.rect(0, y, W, h, (232, 240, 244))
    cv.hline(0, y, W, LGREY)
    cv.text(12, y + 6, 2, NAVY, "WHERE SUNDAY'S STORIES HAPPENED")
    # dotted continents: coarse grid, 1 = land
    rows = [
        "......XXXX......................XXXXXXXX........................",
        "....XXXXXXXX...................XXXXXXXXXX......................",
        "...XXXXXXXXXX.................XXXXXXXXXXXX.........XXXX.........",
        "....XXXXXXXX...................XXXXXXXXXX..........XXXX........",
        ".....XXXXXX.....................XXXXXXXXX.........XXXXXX........",
        "......XXXX.......................XXXXXX..........XXXXX.........",
        ".......XX..........................XXXX...........XXX..........",
        "...................................XX..........................",
    ]
    gx, gy, cell = 150, y + 24, 6
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == "X":
                cv.circle(gx + c * cell, gy + r * cell, 2, (90, 100, 110))
    for label, px, py, col in MAP_PINS:
        cv.circle(px, y + py, 8, col)
        cv.text(px - 3, y + py - 5, 1, WHITE, label)
    for label, px, py in PIN_LABELS:
        cv.text(px, y + py, 1, INK, label)


def draw_briefs(cv, y, h):
    cv.text(12, y, 2, NAVY, "ALSO ON SUNDAY")
    cv.rect(12, y + 20, W - 24, 2, RED2)
    cols = 3
    cw = (W - 24) // cols
    per = 11
    for i, (num, txt) in enumerate(BRIEFS):
        col = i // per
        row = i % per
        bx = 12 + col * cw
        by = y + 28 + row * 9
        cv.text(bx, by, 1, RED2, "%d" % num)
        cv.text(bx + 18, by, 1, INK, txt)


def draw_footer(cv, y):
    cv.rect(0, y, W, H - y, CREAM)
    cv.hline(0, y, W, RED2, 2)
    cv.text(12, y + 8, 1, INK,
            "DATE CHECK - LEADS REPORTED SUNDAY 6 DEC 2026 IN SOME TIME ZONE; "
            "SATURDAY ITEMS MARKED SAT.")
    cv.text(12, y + 20, 1, INK,
            "LEFT OUT: FUJIAN TUNNEL FIRE, 26 DEAD (FRI 4 DEC) - F-16 DOWN OVER "
            "HORMUZ (FRI 4 DEC) - JAPAN M5.7 QUAKE (8 NOV) - KYIV STRIKES (2 DEC).")
    cv.text(12, y + 32, 1, GREY,
            "SOURCES: REUTERS - AP - AFP - BBC - CNN - WHO - FIDE - FORMULA 1 - PIB. "
            "FIGURES AS REPORTED; UNVERIFIED CLAIMS MARKED.")


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_numbers(cv)
    # leads 2x2
    lw, lh = 502, 186
    lx0, ly0 = 8, 132
    for i, (num, kicker, headline, body, scene) in enumerate(LEADS):
        x = lx0 + (i % 2) * (lw + 4)
        yy = ly0 + (i // 2) * (lh + 4)
        draw_lead(cv, x, yy, lw, lh, num, kicker, headline, body, scene)
    # small cards: 4 + 4 + 3
    sw, sh = 246, 82
    sx0, sy0 = 8, 516
    for i, (num, kicker, headline, body, scene) in enumerate(SMALL):
        row = 0 if i < 4 else (1 if i < 8 else 2)
        col = i if i < 4 else (i - 4 if i < 8 else i - 8)
        x = sx0 + col * (sw + 4)
        yy = sy0 + row * (sh + 4)
        draw_small(cv, x, yy, sw, sh, num, kicker, headline, body, scene)
    draw_map(cv, 774, 72)
    # timeline strip inside map band, right side
    tx = 830
    cv.text(tx, 774 + 6, 1, NAVY, "THE DAY IN UTC")
    for i, (t, what) in enumerate(TIMELINE):
        cv.text(tx, 774 + 18 + i * 9, 1, INK, t + " " + what)
    draw_briefs(cv, 852, 120)
    draw_footer(cv, 978)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    data = encode_png(bytes(cv.px), W, H)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    if os.environ.get("MAKEFUN_CHECK"):
        if cv.violations:
            print("VIOLATIONS: %d" % len(cv.violations))
            for v in cv.violations[:20]:
                print(" -", v)
            sys.exit(1)
        print("CHECK OK: %d bytes" % len(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
