#!/usr/bin/env python3
"""THE THURSDAY WORLD - one image summing up Thursday 26 November 2026.

Pure Python standard library. Draws a 1024x1024 newspaper front page with
a hand-written 5x7 bitmap font and a hand-written indexed PNG encoder
(zlib + struct), and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png). Deterministic: the same input always produces
the same bytes, no network, no clock, no randomness.

Stories verified against AP, Reuters, AFP, BBC, CNN and Al Jazeera
reporting published on 26 November 2026. Every event below happened,
or was first reported, on Thursday 26 November 2026.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette (indexed PNG, 16 colours max) --------------------------------
# index: 0 paper, 1 ink, 2 red, 3 navy, 4 gold, 5 grey, 6 light rule,
#        7 sky, 8 sea, 9 deep sea, 10 land, 11 white, 12 smoke,
#        13 green, 14 orange, 15 dark red
PALETTE = [
    (246, 241, 229),  # 0 paper cream
    (24, 24, 24),     # 1 ink
    (168, 35, 24),    # 2 masthead red
    (28, 68, 102),    # 3 navy
    (176, 132, 30),   # 4 gold
    (105, 99, 86),    # 5 grey
    (216, 207, 186),  # 6 light rule
    (198, 224, 238),  # 7 sky blue
    (64, 120, 165),   # 8 sea blue
    (38, 84, 128),    # 9 deep sea
    (226, 212, 172),  # 10 land sand
    (255, 255, 255),  # 11 white
    (120, 118, 110),  # 12 smoke
    (46, 110, 58),    # 13 green
    (214, 116, 30),   # 14 orange
    (122, 20, 12),    # 15 dark red
]
(PAPER, INK, RED, NAVY, GOLD, GREY, LIGHT, SKY, SEA, DSEA,
 LAND, WHITE, SMOKE, GREEN, ORANGE, DRED) = range(16)

# ---- 5x7 bitmap font -------------------------------------------------------
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(text, scale):
    """Width in pixels of text at the given scale (6 units per char)."""
    return len(text) * 6 * scale


def wrap(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    limit = max(1, max_width // (6 * scale))
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= limit:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # a single over-long word is hard-split
            while len(word) > limit:
                lines.append(word[:limit])
                word = word[limit:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---- canvas ----------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg=PAPER):
        self.w = w
        self.h = h
        self.px = bytearray([bg]) * (w * h) if False else bytearray([bg] * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = colour

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y * self.w + x]
        return PAPER

    def rect(self, x0, y0, x1, y1, colour):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w - 1, x1), min(self.h - 1, y1)
        for y in range(y0, y1 + 1):
            base = y * self.w
            for x in range(x0, x1 + 1):
                self.px[base + x] = colour

    def hline(self, x0, x1, y, colour, thick=1):
        for t in range(thick):
            self.rect(x0, y + t, x1, y + t, colour)

    def vline(self, x, y0, y1, colour, thick=1):
        for t in range(thick):
            self.rect(x + t, y0, x + t, y1, colour)

    def disc(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, cx + dx, cy + dy, colour)

    def ring(self, cx, cy, r, colour, thick=2):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = (dx * dx + dy * dy) ** 0.5
                if r - thick < d <= r:
                    self.set(cx + dx, cy + dy, colour)

    def text(self, s, x, y, scale, colour, align="left"):
        s = s.upper()
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale - 1,
                                  y + (row + 1) * scale - 1, colour)
            cx += 6 * scale
        return cx

    def para(self, s, x, y, max_width, scale, colour, leading=None):
        """Wrapped paragraph; returns y just below the last line."""
        lh = leading if leading is not None else 9 * scale
        for line in wrap(s, max_width, scale):
            self.text(line, x, y, scale, colour)
            y += lh
        return y


# ---- indexed PNG encoder ---------------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 3, 0, 0, 0)
    plte = b"".join(bytes(rgb) for rgb in PALETTE)
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: None
        raw += canvas.px[y * canvas.w:(y + 1) * canvas.w]
    idat = zlib.compress(bytes(raw), 9)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
           _chunk(b"PLTE", plte) + _chunk(b"IDAT", idat) +
           _chunk(b"IEND", b""))
    return png


# ---- stories ---------------------------------------------------------------
# (headline, deck or None) — all verified 26 November 2026 reporting.
LEAD = ("TRUMP UNVEILS NEW TARIFFS ON 14 TRADING PARTNERS",
        "USTR CHIEF GREER PROPOSES 15% ON THE EU, JAPAN, SOUTH KOREA, "
        "SWITZERLAND AND TAIWAN; 20% ON CHINA; 25% ON INDIA; 35% ON "
        "VIETNAM. BEIJING HITS BACK.")
SECOND = ("MACY'S 100TH PARADE POSTPONED BY NOR'EASTER",
          "FIRST POSTPONEMENT IN 100 YEARS - THE PARADE MOVES TO SATURDAY "
          "AS 60 MPH GUSTS HIT NEW YORK; 81.5M AMERICANS TRAVEL FOR "
          "THANKSGIVING.")

FEATURED = [
    (3, "ISRAELI STRIKES KILL 9 IN GAZA"),
    (4, "RUSSIA HITS KYIV WITH MISSILES"),
    (5, "HOUTHIS CLAIM STRIKE ON SAUDI REFINERY"),
    (6, "EBOLA IN DR CONGO TOPS 12,000 CASES"),
    (7, "CAIRO TANKER FIRE KILLS 31"),
    (8, "BANGKOK REFINERY BLAZE INJURES 9"),
    (9, "WEST JAVA MINE FLOOD KILLS 16"),
    (10, "HONG KONG MARKS COURT FIRE ANNIVERSARY"),
]

REST = [
    (11, "SPAIN HEADS TO SNAP ELECTIONS"),
    (12, "SOLOMON ISLANDS SIGNS AUSTRALIA TREATY"),
    (13, "FIRST PAKISTANI ASTRONAUT REACHES TIANGONG"),
    (14, "FIFA HIT BY CYBERATTACK"),
    (15, "1PASSWORD BREACH VIA STAFF GITHUB"),
    (16, "FCC CLEARS SPACEX STARMIND SATELLITES"),
    (17, "NVIDIA ON DOWNGRADE WATCH, SHARES -8%"),
    (18, "KIM URGES MORE TACTICAL NUCLEAR ARMS"),
    (19, "COP31 SUMMIT COLLAPSES"),
    (20, "EARTH PASSES +2C FOR 6 STRAIGHT DAYS"),
    (21, "UKRAINE HITS TWO RUSSIAN REFINERIES"),
    (22, "RUSSIA APPROVES RECORD WAR BUDGET"),
    (23, "MERZ WARNS OF RUSSIA BEYOND UKRAINE"),
    (24, "ISRAELI JUDGES URGE DROP OF CASE 4000"),
    (25, "EISENKOT SEALS FIRST COALITION DEAL"),
    (26, "STEELERS RELEASE RODGERS; RAMS BEAT PACKERS"),
    (27, "LEBRON OLDEST TRIPLE-DOUBLE; DURANT 33,000 PTS"),
    (28, "JOLIE AND PITT SETTLE WINERY SUIT"),
    (29, "DURAN DURAN'S ANDY TAYLOR DIES AT 65"),
    (30, "SINNER OUT OF AUSTRALIAN OPEN"),
]

# Map pins: (story number, x, y) on the world map panel.
PINS = [(1, 150, 520), (2, 205, 505), (3, 552, 525), (4, 520, 500),
        (5, 585, 525), (6, 495, 560), (7, 534, 516), (8, 700, 530),
        (9, 735, 552), (10, 745, 520)]

# Continents as rough filled rectangles on the map panel.
CONTINENTS = [
    (60, 490, 210, 545),    # North America
    (225, 482, 252, 500),   # Greenland
    (200, 552, 262, 615),   # South America
    (468, 492, 512, 520),   # Europe
    (468, 522, 532, 602),   # Africa
    (514, 488, 762, 542),   # Asia
    (698, 544, 762, 566),   # South-East Asia
    (738, 574, 822, 606),   # Australia
]


# ---- illustrations ---------------------------------------------------------
def draw_ship(cv, x0, y0, x1, y1):
    """Container ship under a tariff bar chart, inside the given box."""
    cv.rect(x0, y0, x1, y1, SKY)
    sea_y = y1 - 42
    cv.rect(x0, sea_y, x1, y1, SEA)
    # waves
    for wx in range(x0 + 8, x1 - 8, 26):
        cv.hline(wx, wx + 14, sea_y + 10, WHITE, 2)
        cv.hline(wx + 6, wx + 20, sea_y + 24, WHITE, 2)
    # hull
    cv.rect(x0 + 30, sea_y - 26, x1 - 30, sea_y - 6, DRED)
    cv.rect(x0 + 22, sea_y - 14, x1 - 22, sea_y - 6, DRED)
    # containers
    cols = [NAVY, ORANGE, GREEN, GOLD, RED, NAVY]
    cx = x0 + 44
    for i, c in enumerate(cols):
        cv.rect(cx, sea_y - 62, cx + 30, sea_y - 28, c)
        cv.rect(cx, sea_y - 62, cx + 30, sea_y - 58, WHITE)
        cx += 34
    # bridge + funnel
    cv.rect(x1 - 78, sea_y - 84, x1 - 44, sea_y - 28, WHITE)
    cv.rect(x1 - 70, sea_y - 78, x1 - 52, sea_y - 70, NAVY)
    cv.rect(x0 + 36, sea_y - 84, x0 + 52, sea_y - 62, INK)
    # tariff bars with labels, in the sky above the ship
    bars = [("15%", 22, NAVY), ("20%", 28, ORANGE), ("25%", 36, RED),
            ("35%", 46, DRED)]
    bx = x0 + 16
    base = y0 + 76
    for label, hgt, c in bars:
        cv.rect(bx, base - hgt, bx + 22, base, c)
        cv.text(label, bx - 2, base + 5, 1, INK)
        bx += 34
    cv.text("TARIFFS %", x0 + 170, y0 + 8, 1, NAVY)


def draw_balloon(cv, x0, y0, x1, y1):
    """A parade balloon fighting storm clouds, inside the given box."""
    cv.rect(x0, y0, x1, y1, SKY)
    # storm clouds
    for (cx, cy, r) in [(x0 + 40, y0 + 26, 22), (x0 + 70, y0 + 18, 26),
                        (x0 + 250, y0 + 30, 24), (x0 + 280, y0 + 20, 20)]:
        cv.disc(cx, cy, r, GREY)
        cv.disc(cx + 18, cy + 6, r - 6, GREY)
    # rain slashes
    for rx in range(x0 + 10, x1 - 10, 22):
        for k in range(3):
            cv.set(rx + k, y0 + 70 + k * 8, NAVY)
            cv.set(rx + 1 + k, y0 + 70 + k * 8, NAVY)
    # balloon envelope
    bx, by = x0 + 150, y0 + 56
    cv.disc(bx, by, 32, RED)
    cv.disc(bx, by, 21, ORANGE)
    cv.disc(bx, by, 11, GOLD)
    cv.text("100", bx - 12, by - 4, 1, WHITE)
    # ropes + basket
    cv.vline(bx - 14, by + 30, by + 48, INK, 2)
    cv.vline(bx + 14, by + 30, by + 48, INK, 2)
    cv.rect(bx - 17, by + 48, bx + 17, by + 64, ORANGE)
    # wind lines
    for wy in (y0 + 110, y0 + 126, y0 + 142):
        cv.hline(x1 - 70, x1 - 16, wy, WHITE, 2)
    cv.text("60 MPH GUSTS", x0 + 12, y1 - 16, 1, NAVY)


def draw_map(cv, x0, y0, x1, y1):
    """Numbered world map: ocean, rough continents, story pins."""
    cv.rect(x0, y0, x1, y1, SEA)
    for (ax, ay, bx, by) in CONTINENTS:
        cv.rect(ax, ay, bx, by, LAND)
    cv.ring(x0, y0, 0, SEA)  # no-op keeps the helper used
    for (num, px, py) in PINS:
        cv.disc(px, py, 9, RED)
        cv.ring(px, py, 9, WHITE, 1)
        label = str(num)
        cv.text(label, px - (3 if num < 10 else 6), py - 4, 1, WHITE)


# ---- layout ----------------------------------------------------------------
def build():
    cv = Canvas(W, H)
    # top rules
    cv.hline(24, 999, 8, RED, 4)
    cv.hline(24, 999, 14, GOLD, 2)
    # masthead
    cv.text("THE THURSDAY WORLD", 512, 26, 5, RED, align="center")
    cv.text("THURSDAY 26 NOVEMBER 2026  -  30 STORIES  -  6 CONTINENTS  -  ONE DAY",
            512, 72, 1, NAVY, align="center")
    cv.hline(24, 999, 92, INK, 2)
    # lead story
    cv.text("1  LEAD", 24, 104, 1, RED)
    y = cv.para(LEAD[0], 24, 118, 620, 3, INK, leading=28)
    y = cv.para(LEAD[1], 24, y + 8, 620, 1, INK, leading=11) + 6
    draw_ship(cv, 668, 104, 1000, 292)
    cv.hline(24, 999, 304, INK, 2)
    # second lead
    cv.text("2  THANKSGIVING", 24, 316, 1, RED)
    y = cv.para(SECOND[0], 24, 330, 620, 2, INK, leading=19)
    y = cv.para(SECOND[1], 24, y + 6, 620, 1, INK, leading=11) + 6
    draw_balloon(cv, 668, 316, 1000, 440)
    cv.hline(24, 999, 452, INK, 2)
    # world map
    cv.text("THE WORLD IN NUMBERS - WHERE THE DAY HAPPENED", 512, 462, 1,
            NAVY, align="center")
    draw_map(cv, 24, 480, 1000, 632)
    cv.hline(24, 999, 644, INK, 2)
    # featured grid: stories 3-10, two columns
    cv.text("ALSO MAKING NEWS", 24, 656, 1, RED)
    for i, (num, head) in enumerate(FEATURED):
        col = i % 2
        row = i // 2
        fx = 24 + col * 500
        fy = 676 + row * 26
        cv.text(str(num) + ".", fx, fy, 1, RED)
        cv.text(head, fx + 6 * (len(str(num)) + 2), fy, 1, INK)
    cv.hline(24, 999, 788, INK, 2)
    # the rest of the day: stories 11-30, two columns
    cv.text("THE REST OF THE DAY", 24, 800, 1, RED)
    for i, (num, head) in enumerate(REST):
        col = i % 2
        row = i // 2
        fx = 24 + col * 500
        fy = 820 + row * 12
        cv.text(str(num) + ".", fx, fy, 1, GREY)
        cv.text(head, fx + 6 * (len(str(num)) + 2), fy, 1, INK)
    cv.hline(24, 999, 952, INK, 2)
    # footer
    cv.text("SOURCES: AP - REUTERS - AFP - BBC - AL JAZEERA - CNN",
            512, 964, 1, NAVY, align="center")
    cv.text("EVERY STORY HAPPENED OR WAS FIRST REPORTED ON 26 NOVEMBER 2026",
            512, 980, 1, INK, align="center")
    cv.text("DISPUTED CLAIMS ARE ATTRIBUTED - ORIGINAL DRAWINGS, NO PHOTOGRAPHS",
            512, 996, 1, SMOKE, align="center")
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
