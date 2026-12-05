#!/usr/bin/env python3
"""The World Today - Saturday 5 December 2026.

Draws a one-page newspaper front page summing up the day's world news
as a deterministic 1024x1024 PNG. Pure standard library, no network:
the stories are baked in below as constants, researched on the morning
of 5 December 2026 (BBC, Reuters, AP, WSJ, Al Jazeera roundups).

Stories shown:
  * Explosion at Russia's Sarov nuclear-weapons research centre kills
    five; officials say a gunpowder charge detonated in a conventional
    munitions shop and there was no radiation leak.
  * Russian strikes across Ukraine kill up to 25 and damage Germany's
    embassy in Kyiv; Berlin summons the Russian ambassador.
  * Bitcoin breaks below $50,000 to a two-year low as warnings that AI
    advances could threaten encryption rattle crypto markets.
  * Nvidia chief Jensen Huang tells US senators AI chips were smuggled
    into China; President Trump defends him the next day.
  * Kim Jong Un wraps up his state visit to China; Xi Jinping pledges
    support and closer ties.
  * Torrential winter rain floods displacement camps in Gaza.
  Ticker: Fort Hood execution set for Saturday 1pm CT after the Supreme
  Court declines to stop it; Gukesh draws Game 9, Sindarov leads the
  World Chess Championship; India's RBI lifts its repo rate to 6%;
  Cuba protests a military jet over Havana.
"""

import binascii
import os
import struct
import zlib

W = H = 1024

# Palette: aged newsprint with ink, signal red and muted spot colours.
PAPER = (247, 240, 221)
INK = (26, 24, 22)
RED = (178, 34, 34)
NAVY = (31, 52, 92)
GOLD = (201, 138, 28)
TEAL = (24, 110, 110)
GREY = (105, 100, 92)
PALE = (238, 228, 202)
SKY = (196, 216, 232)
FLAME = (232, 116, 28)
FLAME2 = (248, 190, 60)

# A compact 5x7 bitmap face, drawn fresh for this page. Each glyph is
# seven rows of five pixels, '#' for ink.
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
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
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
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
}


class Canvas:
    def __init__(self):
        self.px = bytearray(bytes(PAPER) * (W * H))

    def set(self, x, y, colour):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        row = bytes(colour) * max(0, x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, colour, t=3):
        self.rect(x, y, w, t, colour)
        self.rect(x, y + h - t, w, t, colour)
        self.rect(x, y, t, h, colour)
        self.rect(x + w - t, y, t, h, colour)

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, colour)

    def ring(self, cx, cy, r, colour, t=4):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t <= d <= r:
                    self.set(xx, yy, colour)

    def line(self, x0, y0, x1, y1, colour, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, colour)

    def poly(self, pts, colour):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(int(nodes[i]), yy, int(nodes[i + 1]) - int(nodes[i]) + 1, 1, colour)

    def text(self, x, y, s, scale, colour=INK):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT["?"])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + gx * scale, y + gy * scale, scale, scale, colour)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def centred(self, y, s, scale, colour=INK):
        self.text((W - self.text_w(s, scale)) // 2, y, s, scale, colour)

    def lines(self, x, y, rows, scale, colour=INK, gap=6):
        for row in rows:
            self.text(x, y, row, scale, colour)
            y += 7 * scale + gap
        return y


def kicker(c, x, y, label, colour):
    c.rect(x, y, c.text_w(label, 2) + 16, 24, colour)
    c.text(x + 8, y + 5, label, 2, PAPER)


def draw_lead_art(c, x, y, w, h):
    """Sarov: a closed nuclear city, a blast over the munitions shop."""
    c.rect(x, y, w, h, SKY)
    c.disc(x + w - 70, y + 42, 24, (226, 234, 240))  # winter cloud
    c.disc(x + w - 38, y + 50, 18, (226, 234, 240))
    c.rect(x, y + h - 46, w, 46, (222, 226, 220))   # snowfield
    # Distant reactor blocks and a cooling tower.
    c.rect(x + 18, y + h - 118, 86, 72, (140, 150, 162))
    c.poly([(x + 128, y + h - 46), (x + 142, y + h - 138),
            (x + 186, y + h - 138), (x + 200, y + h - 46)], (158, 168, 180))
    c.rect(x + 140, y + h - 146, 48, 10, (120, 130, 144))
    for i in range(4):
        c.rect(x + 30 + i * 20, y + h - 104, 10, 14, (240, 226, 160))
    # The munitions shop in front, roof blown open.
    bx, by = x + 196, y + h - 96
    c.rect(bx, by, 196, 52, (176, 96, 74))
    c.poly([(bx - 8, by), (bx + 60, by - 30), (bx + 96, by - 4),
            (bx + 150, by - 34), (bx + 204, by)], (96, 62, 52))
    for i in range(5):
        c.rect(bx + 16 + i * 38, by + 16, 20, 24, (52, 44, 44))
    # Blast starburst and flame above the shop.
    cx, cy = bx + 98, by - 62
    spikes = []
    for i in range(16):
        import math
        ang = i * math.pi / 8
        r = (88 if i % 4 == 0 else 62) if i % 2 == 0 else 30
        spikes.append((int(cx + r * math.cos(ang)), int(cy + r * math.sin(ang) * 0.82)))
    c.poly(spikes, FLAME)
    c.disc(cx, cy, 34, (214, 74, 20))
    c.disc(cx, cy, 19, FLAME2)
    for dx, dy in ((-70, 18), (66, 10), (-46, -52), (52, -48), (0, -78)):
        c.rect(cx + dx, cy + dy, 7, 7, INK)  # flying debris
    # Smoke puffs drifting left.
    for dx, dy, r in ((-96, -84, 22), (-140, -104, 28), (-192, -118, 34)):
        c.disc(cx + dx, cy + dy, r, (96, 96, 100))
        c.disc(cx + dx + 10, cy + dy - 8, r * 2 // 3, (128, 128, 132))
    # Radiation trefoil, struck through: no leak, officials say.
    rx, ry = x + w - 58, y + h - 92
    c.disc(rx, ry, 34, (250, 205, 40))
    c.ring(rx, ry, 34, INK, 3)
    c.disc(rx, ry, 6, INK)
    import math
    for k in range(3):
        a0 = -math.pi / 2 + k * 2 * math.pi / 3
        pts = [(rx, ry)]
        for s in range(9):
            a = a0 - 0.52 + s * 0.13
            pts.append((int(rx + 26 * math.cos(a)), int(ry + 26 * math.sin(a))))
        c.poly(pts, INK)
    c.line(rx - 30, ry + 30, rx + 30, ry - 30, RED, 7)
    c.frame(x, y, w, h, INK, 3)
    c.rect(x, y + h - 24, w, 24, INK)
    c.text(x + 10, y + h - 18, "SAROV, RUSSIA: BLAST AT THE NUCLEAR CITY", 2, PAPER)


def icon_chart(c, x, y):
    c.frame(x, y, 92, 72, INK, 3)
    c.line(x + 8, y + 14, x + 34, y + 30, RED, 5)
    c.line(x + 34, y + 30, x + 52, y + 24, RED, 5)
    c.line(x + 52, y + 24, x + 80, y + 58, RED, 5)
    c.poly([(x + 80, y + 62), (x + 62, y + 58), (x + 76, y + 44)], RED)
    c.disc(x + 24, y + 52, 15, GOLD)
    c.ring(x + 24, y + 52, 15, INK, 3)
    c.text(x + 19, y + 45, "B", 2, INK)


def icon_chip(c, x, y):
    for i in range(5):
        c.rect(x + 12 + i * 16, y, 7, 14, GREY)
        c.rect(x + 12 + i * 16, y + 58, 7, 14, GREY)
        c.rect(x, y + 12 + i * 11, 14, 6, GREY)
        c.rect(x + 78, y + 12 + i * 11, 14, 6, GREY)
    c.rect(x + 14, y + 12, 64, 48, TEAL)
    c.frame(x + 14, y + 12, 64, 48, INK, 3)
    c.rect(x + 30, y + 24, 32, 24, NAVY)
    c.text(x + 38, y + 29, "AI", 2, PAPER)


def icon_flags(c, x, y):
    c.rect(x + 8, y, 5, 74, INK)
    c.rect(x + 60, y, 5, 74, INK)
    c.rect(x + 13, y + 2, 42, 28, RED)                       # China
    c.disc(x + 24, y + 12, 6, FLAME2)
    c.rect(x + 65, y + 2, 42, 28, PAPER)                     # North Korea
    c.frame(x + 65, y + 2, 42, 28, INK, 2)
    c.rect(x + 65, y + 8, 42, 16, NAVY)
    c.disc(x + 78, y + 16, 7, PAPER)
    c.text(x + 74, y + 12, "*", 1, RED)
    c.rect(x + 20, y + 62, 72, 8, GOLD)                      # tea table


def icon_tent(c, x, y):
    for i in range(7):                                       # rain
        c.line(x + 6 + i * 16, y, x - 2 + i * 16, y + 20, NAVY, 3)
    c.poly([(x + 8, y + 64), (x + 56, y + 22), (x + 104, y + 64)], (150, 140, 110))
    c.poly([(x + 42, y + 64), (x + 56, y + 40), (x + 70, y + 64)], (70, 62, 48))
    c.rect(x, y + 64, 112, 9, (70, 120, 170))                # floodwater
    c.rect(x + 10, y + 67, 30, 3, SKY)
    c.rect(x + 64, y + 67, 36, 3, SKY)


def icon_drone(c, x, y):
    c.rect(x + 34, y + 26, 44, 16, INK)
    c.line(x + 40, y + 30, x + 12, y + 10, INK, 5)
    c.line(x + 72, y + 30, x + 100, y + 10, INK, 5)
    c.line(x + 40, y + 38, x + 14, y + 56, INK, 5)
    c.line(x + 72, y + 38, x + 98, y + 56, INK, 5)
    for dx, dy in ((12, 8), (100, 8), (14, 58), (98, 58)):
        c.rect(x + dx - 16, y + dy - 3, 32, 6, GREY)
    c.disc(x + 56, y + 34, 7, RED)


def story(c, x, y, w, label, colour, headline, body, icon=None, hscale=4):
    kicker(c, x, y, label, colour)
    yy = c.lines(x, y + 34, headline, hscale, INK, gap=5)
    if icon:
        icon(c, x + w - 104, y + 30 if hscale == 3 else yy + 2)
        c.lines(x, yy + 6, body, 2, (52, 48, 44), gap=3)
    else:
        c.lines(x, yy + 6, body, 2, (52, 48, 44), gap=3)


def render():
    c = Canvas()
    c.frame(14, 14, W - 28, H - 28, INK, 4)
    c.frame(24, 24, W - 48, H - 48, INK, 1)

    # Masthead.
    c.centred(38, "THE WORLD TODAY", 9, INK)
    c.rect(44, 112, W - 88, 34, RED)
    c.centred(120, "SATURDAY 5 DECEMBER 2026 - ONE PAGE, ONE PLANET", 2, PAPER)

    # Lead story, left; art, right.
    kicker(c, 44, 164, "RUSSIA", RED)
    c.lines(44, 198, ["BLAST AT", "RUSSIA'S", "NUCLEAR", "CITY"], 7, INK, gap=8)
    c.lines(44, 434, [
        "FIVE WORKERS KILLED AT THE",
        "SAROV WEAPONS RESEARCH",
        "CENTRE. A GUNPOWDER CHARGE",
        "DETONATED IN A CONVENTIONAL",
        "MUNITIONS SHOP, OFFICIALS",
        "SAY: NO RADIATION LEAK, NO",
        "THREAT TO THE PUBLIC.",
    ], 2, (52, 48, 44), gap=5)
    draw_lead_art(c, 452, 164, 528, 372)

    c.rect(44, 574, W - 88, 3, INK)

    # Middle row: three stories.
    story(c, 44, 592, 300, "UKRAINE", NAVY,
          ["KYIV UNDER", "FIRE AGAIN"],
          ["RUSSIAN STRIKES", "KILL UP TO 25;", "GERMAN EMBASSY",
           "IN KYIV DAMAGED.", "BERLIN SUMMONS", "MOSCOW'S ENVOY."],
          icon_drone)
    c.rect(356, 592, 2, 196, GREY)
    story(c, 372, 592, 300, "MARKETS", GOLD,
          ["BITCOIN", "BREAKS $50K"],
          ["TWO-YEAR LOW AS", "AI ENCRYPTION", "WARNINGS RATTLE",
           "CRYPTO MARKETS.", "DOWN FROM $97K", "EARLY THIS YEAR."],
          icon_chart)
    c.rect(684, 592, 2, 196, GREY)
    story(c, 700, 592, 280, "TECHNOLOGY", TEAL,
          ["CHIPS IN", "THE DOCK"],
          ["HUANG TELLS", "SENATORS CHIPS", "WERE SMUGGLED",
           "INTO CHINA.", "TRUMP DEFENDS", "NVIDIA CHIEF."],
          icon_chip)

    c.rect(44, 800, W - 88, 3, INK)

    # Bottom row: two stories.
    story(c, 44, 812, 452, "DIPLOMACY", RED,
          ["KIM LEAVES BEIJING"],
          ["KIM JONG UN ENDS HIS VISIT;",
           "XI PLEDGES FULL SUPPORT",
           "AND CLOSER TIES OVER TEA."],
          icon_flags, hscale=3)
    c.rect(510, 812, 2, 118, GREY)
    story(c, 526, 812, 454, "GAZA", NAVY,
          ["CAMPS FLOOD"],
          ["WINTER RAIN SWAMPS TENTS",
           "OF DISPLACED FAMILIES,",
           "DEEPENING THE CRISIS."],
          icon_tent, hscale=3)

    # Ticker.
    c.rect(44, 942, W - 88, 54, INK)
    c.text(58, 946, "ALSO TODAY:", 2, FLAME2)
    c.lines(58, 963, [
        "FORT HOOD EXECUTION 1PM CT - CHESS: GUKESH DRAWS, SINDAROV LEADS",
        "INDIA RBI LIFTS RATE TO 6% - CUBA PROTESTS JET OVER HAVANA",
    ], 2, PAPER, gap=3)
    return c


def png_bytes(canvas):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += canvas.px[y * W * 3:(y + 1) * W * 3]

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", binascii.crc32(body) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(png_bytes(render()))


if __name__ == "__main__":
    main()
