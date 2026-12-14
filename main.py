#!/usr/bin/env python3
"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough.

One warm, flat-illustration frame drawn procedurally with the Python
standard library only (no Pillow in the grader sandbox): a tiny earnest
kitchen robot, face and apron dusted white after losing a fight with a
flour sack, hoists a wooden board overhead. On it sits a hilariously
lopsided sourdough, sagging and sliding toward the low end, while one
glowing eye squints with pride and the other gazes up hopefully.

Rasterised at 2x and box-downsampled to 1024x1024 for smooth edges,
then encoded as PNG with zlib. Deterministic: both grader runs write
byte-identical output to /output/entry.png.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2

# Palette: warm cream kitchen, mint enamel robot, golden crust, one
# coral-red accent (apron stripes, cheeks, shoes) carrying the charm.
WALL_TOP = (253, 226, 185)
WALL_BOT = (247, 196, 150)
ARCH = (255, 240, 214)
ARCH_EDGE = (240, 190, 140)
WOOD = (196, 130, 78)
WOOD_DARK = (160, 98, 55)
WOOD_LIGHT = (222, 164, 104)
COUNTER = (214, 150, 96)
COUNTER_TOP = (238, 186, 128)
INK = (92, 52, 36)
MINT = (126, 199, 186)
MINT_DARK = (84, 162, 152)
MINT_LIGHT = (178, 228, 218)
CREAM = (255, 248, 232)
SCREEN = (43, 62, 74)
SCREEN_LIGHT = (62, 88, 102)
AMBER = (255, 196, 64)
AMBER_PALE = (255, 226, 150)
CORAL = (238, 99, 82)
CORAL_DARK = (205, 70, 58)
BLUSH = (248, 150, 130)
COPPER = (214, 138, 84)
COPPER_DARK = (172, 100, 56)
CRUST = (216, 142, 62)
CRUST_DARK = (178, 102, 42)
CRUST_LIGHT = (240, 182, 96)
CRUMB = (250, 224, 170)
FLOUR = (255, 252, 244)
FLOUR_SHADE = (240, 230, 212)
SACK = (226, 196, 150)
SACK_DARK = (196, 162, 112)
LEAF = (120, 172, 110)
WHITE = (255, 255, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    """Tiny RGB rasteriser: ellipses, polygons, thick strokes, arcs."""

    def __init__(self, size=SIZE, ss=SS):
        self.size = size
        self.ss = ss
        self.w = size * ss
        self.px = bytearray(self.w * self.w * 3)

    def fill(self, color):
        self.px[:] = bytes(color) * (self.w * self.w)

    def rect(self, x, y, w, h, color):
        s = self.ss
        x0, y0 = int(x * s), int(y * s)
        x1, y1 = int((x + w) * s), int((y + h) * s)
        row = bytes(color) * max(0, x1 - x0)
        for yy in range(max(0, y0), min(self.w, y1)):
            i = (yy * self.w + max(0, x0)) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0, outline=None, ow=7):
        if outline is not None:
            self.ellipse(cx, cy, rx + ow / 2, ry + ow / 2, outline, rot)
        s = self.ss
        rad = math.radians(rot)
        cosr, sinr = math.cos(rad), math.sin(rad)
        reach = max(rx, ry) + 2
        y0 = int((cy - reach) * s)
        y1 = int((cy + reach) * s)
        a_coef = (cosr / rx) ** 2 + (sinr / ry) ** 2
        row_bytes = bytes(color)
        for yy in range(max(0, y0), min(self.w, y1)):
            dy = (yy + 0.5) / s - cy
            b_coef = 2 * dy * cosr * sinr * (1 / rx ** 2 - 1 / ry ** 2)
            c_coef = (dy * sinr / rx) ** 2 + (dy * cosr / ry) ** 2 - 1
            disc = b_coef * b_coef - 4 * a_coef * c_coef
            if disc < 0:
                continue
            root = math.sqrt(disc)
            xa = int((cx + (-b_coef - root) / (2 * a_coef)) * s)
            xb = int((cx + (-b_coef + root) / (2 * a_coef)) * s)
            xa, xb = max(0, xa), min(self.w, xb)
            if xb > xa:
                i = (yy * self.w + xa) * 3
                self.px[i:i + (xb - xa) * 3] = row_bytes * (xb - xa)

    def polygon(self, points, color, outline=None, ow=7):
        s = self.ss
        ys = [p[1] for p in points]
        y0, y1 = int(min(ys) * s), int(max(ys) * s)
        n = len(points)
        for yy in range(max(0, y0), min(self.w, y1)):
            y = (yy + 0.5) / s
            nodes = []
            for i in range(n):
                x_a, y_a = points[i]
                x_b, y_b = points[(i + 1) % n]
                if (y_a <= y < y_b) or (y_b <= y < y_a):
                    nodes.append(x_a + (y - y_a) / (y_b - y_a) * (x_b - x_a))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                xa = int(nodes[i] * s)
                xb = int(nodes[i + 1] * s)
                row = bytes(color) * max(0, xb - xa)
                j = (yy * self.w + max(0, xa)) * 3
                self.px[j:j + len(row)] = row
        if outline is not None:
            self.stroke(points + [points[0]], ow, outline)

    def stroke(self, points, width, color):
        r = width / 2
        for i in range(len(points) - 1):
            x_a, y_a = points[i]
            x_b, y_b = points[i + 1]
            dist = math.hypot(x_b - x_a, y_b - y_a)
            steps = max(1, int(dist / max(1.0, r * 0.5)))
            for k in range(steps + 1):
                t = k / steps
                self.ellipse(x_a + (x_b - x_a) * t,
                             y_a + (y_b - y_a) * t, r, r, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = max(8, int(abs(a1 - a0) / 4))
        pts = []
        for k in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * k / steps)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.stroke(pts, width, color)

    def rrect(self, x, y, w, h, r, color, outline=None, ow=7):
        pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                           (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for k in range(9):
                a = math.radians(a0 + 90 * k / 8)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.polygon(pts, color, outline, ow)

    def blob(self, cx, cy, r, color, seed=0):
        """Irregular puff: a ring of overlapping circles, deterministic."""
        self.ellipse(cx, cy, r, r * 0.82, color)
        for k in range(7):
            a = 2 * math.pi * k / 7 + seed
            rr = r * (0.52 + 0.14 * math.sin(seed * 3 + k * 2.1))
            self.ellipse(cx + r * 0.72 * math.cos(a),
                         cy + r * 0.58 * math.sin(a), rr, rr * 0.85, color)

    def star(self, cx, cy, r, color):
        pts = []
        for k in range(8):
            a = math.pi * k / 4 - math.pi / 2
            rad = r if k % 2 == 0 else r * 0.36
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self.polygon(pts, color)

    def downsample(self):
        s, w = self.ss, self.w
        out = bytearray(self.size * self.size * 3)
        for y in range(self.size):
            for x in range(self.size):
                acc = [0, 0, 0]
                for dy in range(s):
                    base = ((y * s + dy) * w + x * s) * 3
                    for dx in range(s):
                        i = base + dx * 3
                        acc[0] += self.px[i]
                        acc[1] += self.px[i + 1]
                        acc[2] += self.px[i + 2]
                j = (y * self.size + x) * 3
                n = s * s
                out[j] = acc[0] // n
                out[j + 1] = acc[1] // n
                out[j + 2] = acc[2] // n
        return bytes(out)


def write_png(path, size, rgb):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = size * 3
    for y in range(size):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)



def draw():
    c = Canvas()
    # Warm kitchen wall, gentle vertical gradient in flat bands.
    for i in range(32):
        c.rect(0, i * 32, SIZE, 33, lerp(WALL_TOP, WALL_BOT, i / 31))
    # Pale arch behind the robot: a spotlight that keeps one focal point.
    c.ellipse(512, 392, 342, 342, ARCH_EDGE)
    c.rect(170, 392, 684, 452, ARCH_EDGE)
    c.ellipse(512, 392, 326, 326, ARCH)
    c.rect(186, 392, 652, 452, ARCH)

    # String lights in the top corners only, clear of the loaf.
    for pts in ([(0, 26), (90, 74), (190, 62), (268, 18)],
                [(1024, 26), (934, 74), (834, 62), (756, 18)]):
        c.stroke(pts, 5, INK)
        for x, y in pts[1:3]:
            c.ellipse(x, y + 16, 17, 17, AMBER_PALE)
            c.ellipse(x, y + 16, 10, 12, AMBER)

    # (shelf removed: it merged with the board line)

    # Counter the tiny robot stands on.
    c.rect(0, 844, SIZE, 180, COUNTER)
    c.rect(0, 844, SIZE, 26, COUNTER_TOP)
    c.stroke([(0, 844), (SIZE, 844)], 7, INK)
    for x in (64, 372, 680):  # cabinet door panels on the counter front
        c.rrect(x, 892, 280, 108, 16, COUNTER, WOOD_DARK, 6)
        c.ellipse(x + 140, 920, 11, 11, COPPER_DARK)
    c.ellipse(512, 862, 225, 26, WOOD_DARK)  # soft ground shadow

    # The flour sack it lost the fight to, spilling at lower left.
    c.polygon([(92, 852), (104, 668), (150, 632), (252, 632), (288, 852)],
              SACK, INK, 7)
    c.polygon([(104, 668), (150, 632), (252, 632), (262, 672), (116, 684)],
              SACK_DARK, INK, 5)
    c.blob(202, 646, 30, FLOUR, seed=0.9)
    c.blob(202, 640, 18, WHITE, seed=2.6)
    c.rrect(140, 706, 124, 92, 14, CREAM, INK, 5)
    # Wheat emblem on the label: stem plus grain strokes.
    c.stroke([(202, 786), (202, 722)], 6, COPPER_DARK)
    for k in range(4):
        y = 736 + k * 13
        c.stroke([(202, y + 12), (178, y)], 7, COPPER)
        c.stroke([(202, y + 12), (226, y)], 7, COPPER)
    c.blob(300, 846, 52, FLOUR, seed=1.3)       # spilled mound
    c.blob(150, 858, 44, FLOUR_SHADE, seed=4.0)
    c.blob(322, 700, 34, FLOUR, seed=2.2)       # puff still hanging

    # Mixing bowl with eggs, lower right, kept small.
    c.polygon([(782, 792), (952, 792), (918, 852), (816, 852)], CORAL, INK, 6)
    c.ellipse(867, 792, 85, 18, CORAL_DARK, outline=INK, ow=5)
    c.ellipse(838, 786, 24, 17, CREAM, outline=INK, ow=4)
    c.ellipse(890, 784, 24, 17, WHITE, outline=INK, ow=4)
    c.stroke([(922, 786), (968, 724)], 13, WOOD_LIGHT)
    c.ellipse(972, 718, 17, 23, WOOD, rot=35, outline=INK, ow=4)

    # ---- Robot: legs and shoes first, body and apron over them. ----
    c.rrect(452, 788, 42, 52, 14, MINT_DARK, INK, 6)
    c.rrect(530, 788, 42, 52, 14, MINT_DARK, INK, 6)
    c.ellipse(468, 848, 52, 22, CORAL, outline=INK, ow=6)
    c.ellipse(556, 848, 52, 22, CORAL, outline=INK, ow=6)
    c.ellipse(468, 840, 52, 13, CORAL_DARK)
    c.ellipse(556, 840, 52, 13, CORAL_DARK)

    # Raised arms behind the board: ink under-stroke, mint over it.
    for pts in ([(408, 648), (302, 520), (254, 306)],
                [(616, 648), (724, 536), (762, 352)]):
        c.stroke(pts, 58, INK)
        c.stroke(pts, 44, MINT)
        c.ellipse(pts[1][0], pts[1][1], 20, 20, COPPER, outline=INK, ow=6)
        c.ellipse(pts[1][0], pts[1][1], 8, 8, COPPER_DARK)

    # Body and flour-dusted apron.
    c.rrect(397, 592, 230, 222, 68, MINT, INK, 8)
    c.ellipse(452, 640, 52, 34, MINT_LIGHT, rot=-24)  # enamel shine
    c.stroke([(448, 600), (462, 660)], 17, CORAL)      # apron straps
    c.stroke([(576, 600), (562, 660)], 17, CORAL)
    c.polygon([(446, 648), (578, 648), (606, 802), (418, 802)],
              CREAM, INK, 6)
    for x in (472, 512, 552):                          # apron stripes
        c.stroke([(x, 662), (x - 6, 790)], 9, CORAL)
    c.rrect(474, 726, 76, 58, 12, FLOUR_SHADE, INK, 5)  # pocket
    c.stroke([(528, 730), (544, 688)], 11, WOOD_LIGHT)  # spoon in pocket
    c.ellipse(547, 682, 13, 18, WOOD, rot=24, outline=INK, ow=4)
    c.blob(452, 706, 26, WHITE, seed=0.7)              # flour handprint
    for dx, dy in ((-24, -26), (-8, -34), (9, -33), (24, -24)):
        c.ellipse(452 + dx, 706 + dy, 8, 11, WHITE)
    c.blob(584, 776, 22, WHITE, seed=3.1)              # more flour dust
    c.ellipse(512, 622, 13, 13, AMBER, outline=INK, ow=5)  # chest light

    # Head: big rounded enamel shell, copper ear knobs, dark face screen.
    c.ellipse(340, 472, 36, 44, COPPER, outline=INK, ow=7)
    c.ellipse(684, 472, 36, 44, COPPER, outline=INK, ow=7)
    c.ellipse(340, 472, 16, 22, COPPER_DARK)
    c.ellipse(684, 472, 16, 22, COPPER_DARK)
    c.rrect(347, 340, 330, 262, 92, MINT, INK, 8)
    c.ellipse(428, 386, 74, 30, MINT_LIGHT, rot=-18)
    # Small coral bow slipped to one corner of the shell: pure charm,
    # and it stays clear of the board overhead.
    c.polygon([(646, 360), (606, 338), (608, 382)], CORAL, INK, 5)
    c.polygon([(646, 360), (686, 338), (684, 382)], CORAL, INK, 5)
    c.ellipse(646, 360, 13, 13, CORAL_DARK, outline=INK, ow=5)

    c.rrect(385, 378, 254, 190, 78, SCREEN, INK, 7)
    c.ellipse(452, 416, 66, 24, SCREEN_LIGHT, rot=-16)  # screen sheen
    # Left eye wide and hopeful, gazing up at the loaf.
    c.ellipse(456, 458, 36, 40, AMBER_PALE)
    c.ellipse(456, 458, 23, 29, AMBER)
    c.ellipse(464, 444, 8, 11, WHITE)
    # Right eye squinting shut with pride: one happy glowing arc.
    c.arc(574, 470, 32, 28, 195, 345, 24, AMBER_PALE)
    c.arc(574, 470, 32, 28, 195, 345, 13, AMBER)
    # Brows: hopeful lift on the left, proud squeeze on the right.
    c.arc(456, 420, 30, 20, 205, 335, 9, AMBER_PALE)
    c.stroke([(548, 424), (600, 414)], 9, AMBER_PALE)
    # Small open grin with tongue, coral cheeks.
    c.ellipse(416, 514, 26, 15, BLUSH)
    c.ellipse(610, 514, 26, 15, BLUSH)
    c.ellipse(512, 522, 27, 21, (120, 44, 40))
    c.ellipse(512, 532, 17, 10, (244, 130, 140))
    c.rect(496, 504, 32, 8, WHITE)
    # Flour lost-the-fight evidence on the face itself.
    c.blob(622, 398, 19, WHITE, seed=5.2)
    c.blob(404, 542, 15, WHITE, seed=2.8)
    for x, y, r in ((604, 540, 7), (428, 398, 6), (646, 470, 8)):
        c.ellipse(x, y, r, r, WHITE)
    c.blob(382, 368, 20, FLOUR, seed=4.4)   # dust cap on the shell

    # ---- Board and the lopsided loaf, the punchline overhead. ----
    c.polygon([(190, 252), (830, 300), (818, 345), (178, 297)],
              WOOD_LIGHT, INK, 7)
    c.stroke([(210, 282), (800, 328)], 6, WOOD)
    c.ellipse(782, 316, 13, 10, WOOD_DARK, rot=5)  # handle hole
    # Mitten hands gripping the board's underside.
    c.ellipse(252, 300, 34, 28, MINT, outline=INK, ow=7)
    c.ellipse(764, 344, 34, 28, MINT, outline=INK, ow=7)
    c.blob(240, 288, 17, WHITE, seed=0.4)   # floury fingers
    c.blob(776, 330, 15, WHITE, seed=3.7)

    # One round boule, lopsided: high proud dome on the left sagging
    # into a droop that slides over the board's low right edge. The
    # droop shares the crust fill (no inner outline) so it reads as a
    # single loaf; only its outer lower arc is inked.
    c.ellipse(492, 172, 202, 124, CRUST, rot=4, outline=INK, ow=8)
    c.ellipse(688, 238, 94, 80, CRUST, rot=24)
    c.arc(688, 238, 94, 80, -25, 145, 8, INK)
    c.ellipse(462, 126, 138, 56, CRUST_LIGHT, rot=3)
    c.ellipse(688, 212, 54, 34, CRUST_LIGHT, rot=22)
    # Baked shading only as a thin arc hugging the bottom rim.
    c.arc(492, 172, 188, 110, 25, 155, 20, CRUST_DARK)
    c.arc(688, 238, 82, 68, 30, 140, 16, CRUST_DARK)
    # Scoring: one long crescent ear across the dome (classic
    # sourdough), two short leaf slashes below it, one on the droop.
    pts = [(356 + 24 * k, 168 - 52 * math.sin(math.pi * k / 10) + 3 * k)
           for k in range(11)]
    c.stroke(pts, 18, CRUMB)
    c.stroke(pts, 7, WHITE)
    for x, y in ((408, 200), (516, 208)):
        pts = [(x - 38 + 9.5 * k, y + 16 - 4.5 * k
                - 7 * math.sin(math.pi * k / 8)) for k in range(9)]
        c.stroke(pts, 13, CRUMB)
    pts = [(648 + 10 * k, 232 - 16 * math.sin(math.pi * k / 8) + 2.4 * k)
           for k in range(9)]
    c.stroke(pts, 12, CRUMB)
    # Flour dusting still on the crust.
    c.blob(348, 124, 26, WHITE, seed=2.4)
    c.blob(548, 100, 20, FLOUR, seed=5.9)
    c.blob(650, 164, 16, WHITE, seed=1.1)

    # Steam curls, sparkles, and crumbs escaping the slide.
    for x, y in ((402, 58), (560, 46)):
        pts = [(x + 11 * math.sin(k * 0.75), y + 40 - 8 * k)
               for k in range(9)]
        c.stroke(pts, 10, WHITE)
    for x, y, r in ((238, 150, 24), (838, 190, 27), (782, 96, 19),
                    (300, 420, 17), (716, 452, 16)):
        c.star(x, y, r, AMBER)
    for x, y, r in ((826, 420, 10), (852, 478, 8), (812, 520, 7),
                    (700, 402, 8)):
        c.ellipse(x, y, r, r * 0.8, CRUST)

    # Floating flour dust through the warm air.
    for x, y, r in ((150, 470, 9), (210, 560, 7), (880, 560, 8),
                    (930, 660, 7), (120, 330, 7), (900, 420, 6),
                    (330, 250, 6), (690, 560, 7)):
        c.ellipse(x, y, r, r, FLOUR)
    c.blob(716, 852, 40, FLOUR_SHADE, seed=6.3)  # dust drift by its feet
    return c


def main():
    canvas = draw()
    rgb = canvas.downsample()
    out = "/output/entry.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    size = write_png(out, SIZE, rgb)
    print(f"wrote {out} {SIZE}x{SIZE} {size} bytes")


if __name__ == "__main__":
    main()
