#!/usr/bin/env python3
"""Sum up 4 December 2026's world news in one image.

A newspaper front page drawn entirely by this program: a masthead, one
lead story (the strongest El Nino on record), three story panels (the
Riemann prize riddle, India's women's reservation bills, Russia
summoning two ambassadors) and a ticker of the day's other headlines.

Pure Python 3 standard library. No image files, no fonts on disk, no
network. The page is rasterised on a 2x supersampled canvas with a
hand-made 5x7 bitmap font, box-downsampled, and encoded as a PNG with
``zlib``. The output is byte-for-byte deterministic: run it twice and
the two files are identical.

Writes ``entry.png`` into ``$MAKEFUN_OUTPUT_DIR``, else ``/output`` if
that directory exists, else ``./output``.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Canvas geometry and palette
# ---------------------------------------------------------------------------

W = 1024            # final image width
H = 1024            # final image height
SS = 2              # supersampling factor

PAPER = (243, 238, 226)
INK = (24, 24, 28)
FAINT = (108, 102, 92)
PANEL = (255, 253, 247)
PANEL_LINE = (24, 24, 28)
RED = (178, 34, 30)
BLUE = (30, 74, 138)
SKY = (120, 178, 214)
SEA = (38, 96, 150)
LAND = (96, 148, 92)
HEAT = (232, 116, 44)
HEAT_DEEP = (196, 52, 30)
GOLD = (214, 164, 52)
TEAL = (24, 128, 122)

# ---------------------------------------------------------------------------
# PNG encoding (stdlib only)
# ---------------------------------------------------------------------------


def _chunk(tag, payload):
    out = struct.pack(">I", len(payload)) + tag + payload
    out += struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
    return out


def encode_png(rgb, width, height):
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# Raster canvas (supersampled). Public draw calls take FINAL-image
# coordinates; they are scaled by SS internally.
# ---------------------------------------------------------------------------


class Canvas:
    def __init__(self, w, h, color):
        self.w = w * SS
        self.h = h * SS
        self.buf = bytearray(color) * (self.w * self.h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = int(x * SS), int(y * SS)
        x1, y1 = int((x + w) * SS), int((y + h) * SS)
        row = bytes(color) * max(0, x1 - x0)
        for yy in range(max(0, y0), min(self.h, y1)):
            i = (yy * self.w + max(0, x0)) * 3
            self.buf[i:i + len(row)] = row

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=2):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * SS
        for i in range(int(steps) + 1):
            fx = x0 + (x1 - x0) * i / steps
            fy = y0 + (y1 - y0) * i / steps
            self.rect(fx - t / 2, fy - t / 2, t, t, color)

    def disc(self, cx, cy, r, color):
        x0, x1 = int((cx - r) * SS), int((cx + r) * SS)
        y0, y1 = int((cy - r) * SS), int((cy + r) * SS)
        rr = (r * SS) ** 2
        ccx, ccy = cx * SS, cy * SS
        for yy in range(max(0, y0), min(self.h, y1)):
            for xx in range(max(0, x0), min(self.w, x1)):
                if (xx - ccx) ** 2 + (yy - ccy) ** 2 <= rr:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, t=3):
        steps = int(2 * 3.14159 * r * SS) + 8
        for i in range(steps):
            a = 2 * 3.14159 * i / steps
            fx = cx + r * _cos(a)
            fy = cy + r * _sin(a)
            self.rect(fx - t / 2, fy - t / 2, t, t, color)

    def downsample(self):
        out = bytearray(self.w // SS * self.h // SS * 3)
        ow = self.w // SS
        for y in range(self.h // SS):
            for x in range(ow):
                r = g = b = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * self.w + x * SS) * 3
                    for dx in range(SS):
                        i = base + dx * 3
                        r += self.buf[i]
                        g += self.buf[i + 1]
                        b += self.buf[i + 2]
                n = SS * SS
                o = (y * ow + x) * 3
                out[o] = r // n
                out[o + 1] = g // n
                out[o + 2] = b // n
        return bytes(out)


def _sin(a):
    # Tiny deterministic trig via Taylor series is overkill; use math.
    import math
    return math.sin(a)


def _cos(a):
    import math
    return math.cos(a)


# ---------------------------------------------------------------------------
# Hand-made 5x7 bitmap font (capitals, digits, basic punctuation).
# Each glyph is 7 rows of 5 pixels; '#' is ink, '.' is empty.
# ---------------------------------------------------------------------------

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "·": (".....", ".....", ".....", ".##..", ".##..", ".....", "....."),
}

# Characters that all render as the plain hyphen glyph.
_ALIASES = {"—": "-", "–": "-", "…": ".", "€": "E", "é": "E", "ü": "U"}


def _glyph(ch):
    ch = _ALIASES.get(ch, ch)
    return FONT.get(ch.upper(), FONT["?"])


def text_width(s, u, tracking=0.0):
    if not s:
        return 0
    return len(s) * (5 * u + tracking) - tracking


def draw_text(cv, x, y, s, u, color, bold=False, tracking=0.0):
    cx = x
    for ch in s:
        glyph = _glyph(ch)
        for row in range(7):
            line = glyph[row]
            for col in range(5):
                if line[col] == "#":
                    cv.rect(cx + col * u, y + row * u, u, u, color)
                    if bold:
                        cv.rect(cx + col * u + u * 0.45, y + row * u, u, u, color)
        cx += 5 * u + tracking
    return cx - tracking


def draw_text_centered(cv, cx, y, s, u, color, bold=False, tracking=0.0):
    w = text_width(s, u, tracking)
    return draw_text(cv, cx - w / 2, y, s, u, color, bold, tracking)


def wrap_text(s, u, max_width, tracking=0.0):
    words = s.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, u, tracking) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Procedural icons (simple, bold shapes that read at thumbnail size)
# ---------------------------------------------------------------------------


def icon_hot_globe(cv, cx, cy):
    """A globe wrapped in heat bands, with a thermometer riding high."""
    # heat halo rings (dashed by drawing arcs of dots)
    for r, col in ((118, HEAT), (134, HEAT_DEEP)):
        steps = 72
        for i in range(steps):
            if i % 2 == 0:
                a = 2 * 3.14159 * i / steps
                cv.rect(cx + r * _cos(a) - 3, cy + r * _sin(a) - 3, 6, 6, col)
    cv.disc(cx, cy, 96, SEA)
    # land masses
    for dx, dy, r in ((-38, -30, 30), (18, -48, 22), (44, 6, 30),
                      (-8, 34, 26), (-52, 22, 16), (30, 52, 14)):
        cv.disc(cx + dx, cy + dy, r, LAND)
    # hot equator band
    cv.rect(cx - 96, cy - 10, 192, 20, HEAT)
    cv.rect(cx - 96, cy - 3, 192, 6, HEAT_DEEP)
    # thermometer on the right
    tx = cx + 148
    cv.rect(tx, cy - 92, 16, 150, INK)
    cv.rect(tx + 3, cy - 89, 10, 144, PANEL)
    cv.rect(tx + 3, cy - 40, 10, 95, RED)
    cv.disc(tx + 8, cy + 74, 17, INK)
    cv.disc(tx + 8, cy + 74, 12, RED)
    for i, wdt in enumerate((10, 16, 10)):
        cv.rect(tx + 22, cy - 80 + i * 34, wdt, 4, INK)


def icon_critical_line(cv, x, y):
    """The Riemann critical line: every zero sits on Re = 1/2."""
    cv.line(x + 8, y + 78, x + 120, y + 78, INK, 2)
    cv.line(x + 64, y + 4, x + 64, y + 84, RED, 4)
    for dy in (14, 30, 47, 63):
        cv.disc(x + 64, y + dy, 5, GOLD)
    for dx, dy in ((22, 20), (100, 34), (30, 58), (96, 66)):
        cv.disc(x + dx, y + dy, 3, FAINT)
    draw_text(cv, x + 74, y + 66, "1/2", 1.8, RED, bold=True)


def icon_parliament(cv, x, y):
    """A domed parliament house with columns."""
    cv.disc(x + 60, y + 26, 24, INK)
    cv.rect(x + 36, y + 26, 48, 10, PAPER)
    cv.rect(x + 58, y + 2, 4, 12, INK)
    cv.rect(x + 62, y + 2, 14, 8, GOLD)
    cv.rect(x + 14, y + 34, 92, 8, INK)
    for i in range(4):
        cv.rect(x + 20 + i * 24, y + 46, 8, 30, INK)
    cv.rect(x + 10, y + 78, 100, 8, INK)


def icon_two_flags(cv, x, y):
    """French and Russian flags with a rupture mark between them."""
    cv.rect(x + 8, y + 4, 4, 80, INK)
    # France: vertical blue-white-red
    cv.rect(x + 12, y + 4, 12, 30, BLUE)
    cv.rect(x + 24, y + 4, 12, 30, PANEL)
    cv.frame(x + 12, y + 4, 36, 30, INK, 1)
    cv.rect(x + 36, y + 4, 12, 30, RED)
    # rupture zigzag
    pts = [(58, 10), (66, 26), (58, 40), (66, 56), (58, 72)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(x + ax, y + ay, x + bx, y + by, RED, 3)
    cv.rect(x + 84, y + 4, 4, 80, INK)
    # Russia: horizontal white-blue-red
    cv.rect(x + 88, y + 4, 36, 10, PANEL)
    cv.rect(x + 88, y + 14, 36, 10, BLUE)
    cv.rect(x + 88, y + 24, 36, 10, RED)
    cv.frame(x + 88, y + 4, 36, 30, INK, 1)


# ---------------------------------------------------------------------------
# Page composition
# ---------------------------------------------------------------------------


def panel(cv, x, y, w, h, fill=PANEL):
    cv.rect(x, y, w, h, fill)
    cv.frame(x, y, w, h, PANEL_LINE, 2)


def story_panel(cv, x, icon, headline, caption):
    y, w, h = 578, 304, 306
    panel(cv, x, y, w, h)
    icon(cv, x + 92, y + 14)
    hy = y + 112
    for ln in wrap_text(headline, 3.1, w - 36):
        draw_text(cv, x + 18, hy, ln, 3.1, INK, bold=True)
        hy += 28
    cy = hy + 8
    for ln in wrap_text(caption, 2.15, w - 36):
        draw_text(cv, x + 18, cy, ln, 2.15, FAINT)
        cy += 20


def compose():
    cv = Canvas(W, H, PAPER)

    # Masthead
    cv.rect(36, 26, W - 72, 4, INK)
    draw_text_centered(cv, W / 2, 42, "THE WORLD TODAY", 10, INK,
                       bold=True, tracking=2)
    cv.rect(36, 138, W - 72, 4, INK)
    draw_text(cv, 36, 118, "FRIDAY - 4 DECEMBER 2026", 2.6, INK, bold=True)
    draw_text(cv, W - 36 - text_width("ONE PICTURE - THE WHOLE DAY", 2.6),
              118, "ONE PICTURE - THE WHOLE DAY", 2.6, INK, bold=True)

    # Lead story: the record El Nino
    panel(cv, 36, 168, W - 72, 394)
    draw_text(cv, 60, 186, "CLIMATE - THE DAY'S BIG STORY", 3, RED, bold=True)
    hy = 216
    for ln in ("STRONGEST EL NINO", "ON RECORD"):
        draw_text(cv, 60, hy, ln, 6.4, INK, bold=True)
        hy += 58
    body = ("THE PACIFIC IS FORECAST TO AVERAGE 3.7C ABOVE NORMAL THIS "
            "WINTER - FAR BEYOND THE 2.6C PEAK OF 2015-16. 'IT IS "
            "LITERALLY OFF OUR MONITORING CHARTS,' THE WMO SAID IN "
            "GENEVA. THE PEAK LANDS THIS MONTH OR NEXT, AND THE ODDS "
            "OF IT HOLDING THROUGH MARCH ARE NEAR 100 PER CENT. "
            "RELIEF AGENCIES WARN 49 MILLION MORE PEOPLE COULD GO "
            "HUNGRY BY THE END OF 2027. GUTERRES CALLED IT 'A "
            "PLANETARY PRESSURE COOKER.'")
    by = 336
    for ln in wrap_text(body, 2.4, 566):
        draw_text(cv, 60, by, ln, 2.4, INK)
        by += 21
    icon_hot_globe(cv, 796, 365)

    # Three story panels
    story_panel(
        cv, 36, icon_critical_line,
        "CAN AN AI SHARE A $1M PRIZE?",
        "THE CLAY INSTITUTE IS UNDECIDED AFTER A CLAUDE-ASSISTED "
        "PROOF OF THE RIEMANN HYPOTHESIS.")
    story_panel(
        cv, 360, icon_parliament,
        "INDIA PASSES WOMEN'S RESERVATION BILLS",
        "THE 132ND AMENDMENT AND DELIMITATION BILL PASS BOTH "
        "HOUSES AFTER YEARS OF DEBATE.")
    story_panel(
        cv, 684, icon_two_flags,
        "RUSSIA SUMMONS FRENCH + BRITISH ENVOYS",
        "MOSCOW CALLS IN BOTH AMBASSADORS OVER A FAKE TRANSCRIPT "
        "OF A MACRON-BURNHAM CALL.")

    # Ticker
    cv.rect(36, 900, W - 72, 88, RED)
    draw_text(cv, 56, 908, "ALSO TODAY", 2.6, PANEL, bold=True)
    ticker = ("GUKESH DRAWS GAME 7 IN GENEVA + NEPAL FLOOD TOLL HITS "
              "5,366 + M5.5 QUAKE IN TURKEY'S CORUM + UN SEEKS $2.8BN "
              "FOR HORN OF AFRICA + VODAFONE'S EUR 433M AFRICA DEAL")
    ty = 930
    for ln in wrap_text(ticker, 2.5, W - 112):
        draw_text(cv, 56, ty, ln, 2.5, PANEL)
        ty += 20

    return cv.downsample()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "./output"
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(compose(), W, H)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png)
    print("wrote", os.path.join(out_dir, "entry.png"), len(png), "bytes")


if __name__ == "__main__":
    main()
