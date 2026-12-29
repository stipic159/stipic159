"""Draw the two pixel-art landscapes for the profile. No fonts or dependencies."""

from collections import defaultdict
from itertools import groupby, pairwise
from math import sin
from pathlib import Path
from random import Random
from xml.etree import ElementTree

OUT = Path(__file__).resolve().parents[1] / "assets" / "profile"
W, H = 400, 112
SHORE = 84

# Pixel lettering. Dots and descenders use the same grid as the landscape.
GLYPHS = {
    "s": ("011111", "110000", "110000", "011110", "000011", "000011", "111110"),
    "t": ("011000", "011000", "111110", "011000", "011000", "011000", "011000", "011001", "001110"),
    "i": ("11", "11", "00", "11", "11", "11", "11", "11", "11", "11"),
    "p": ("111110", "110011", "110011", "110011", "110011", "111110", "110000", "110000", "110000"),
    "c": ("011110", "110011", "110000", "110000", "110000", "110011", "011110"),
    "1": ("00110", "01110", "11110", "00110", "00110", "00110", "00110", "00110", "00110", "11111"),
    "5": (
        "111111",
        "110000",
        "110000",
        "110000",
        "111110",
        "000011",
        "000011",
        "000011",
        "110011",
        "011110",
    ),
    "9": (
        "011110",
        "110011",
        "110011",
        "110011",
        "110011",
        "011111",
        "000011",
        "000011",
        "000110",
        "011100",
    ),
}


class Canvas:
    """Combine adjacent pixels of a colour into horizontal SVG runs."""

    def __init__(self):
        self.rows = [[None] * W for _ in range(H)]

    def rect(self, c, x, y, w=1, h=1):
        a, b = max(0, x), min(W, x + w)
        if b > a:
            for j in range(max(y, 0), min(H, y + h)):
                self.rows[j][a:b] = [c] * (b - a)

    def line(self, c, x, y, u, v, w=1):
        n = max(abs(x - u), abs(y - v), 1)
        for k in range(n + 1):
            self.rect(c, round(x + (u - x) * k / n), round(y + (v - y) * k / n), w)

    def disc(self, c, x, y, r):
        for j in range(-r, r + 1):
            half = round((r * r - j * j) ** 0.5)
            self.rect(c, x - half, y + j, 2 * half + 1)

    def svg(self):
        rows = defaultdict(list)
        for y, row in enumerate(self.rows):
            x = 0
            for color, cells in groupby(row):
                length = len(list(cells))
                if color:
                    rows[color].append(f"M{x} {y}h{length}")
                x += length
        paths = "\n".join(f'<path stroke="#{c}" d="{"".join(d)}"/>' for c, d in rows.items())
        return f'<g transform="translate(0 .5)" fill="none">\n{paths}\n</g>'


def gradient(name, colors, y1, y2):
    stops = "".join(f'<stop offset="{at}%" stop-color="#{c}"/>' for at, c in colors)
    return (
        f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" '
        f'x1="0" x2="0" y1="{y1}" y2="{y2}">{stops}</linearGradient>'
    )


def ridge(points, rng, roughness=1):
    """Sample a jagged skyline through hand-placed peaks."""
    heights = []
    for (x, y), (u, v) in pairwise(points):
        for i in range(x, u):
            noise = sin(i * 0.42) * 0.6 + sin(i * 1.21) * 0.35 + rng.uniform(-0.6, 0.6)
            heights.append(round(y + (v - y) * (i - x) / (u - x) + noise * roughness))
    return heights


def sky(night):
    if night:
        colors = [(0, "09172b"), (34, "12374d"), (64, "1c747e"), (87, "54c8ac"), (100, "ffd69a")]
        lake = [(0, "64b7aa"), (42, "287d82"), (100, "123948")]
        sun, halo = "ffefba", "94ffce"
    else:
        colors = [(0, "79c9c7"), (32, "b3e4d7"), (58, "ffebc1"), (90, "ffb381"), (100, "f79471")]
        lake = [(0, "ffe3ae"), (40, "97cec1"), (100, "529d9b")]
        sun, halo = "fffdf0", "fff7bc"
    base = f"""<defs>
{gradient("sky", colors, 0, 76)}
{gradient("lake", lake, SHORE, H)}
<radialGradient id="glow">
  <stop stop-color="#{halo}" stop-opacity=".64"/>
  <stop offset="1" stop-color="#{halo}" stop-opacity="0"/>
</radialGradient>
</defs>
<path fill="url(#sky)" d="M0 0h400v84H0z"/>
<ellipse cx="243" cy="43" rx="113" ry="76" fill="url(#glow)"/>
<path fill="url(#lake)" d="M0 84h400v28H0z"/>
<ellipse cx="243" cy="85" rx="69" ry="35" fill="url(#glow)"/>"""
    stars, clouds = Canvas(), Canvas()
    r = Random(159)
    if night:
        for _ in range(178):
            x, y = r.randrange(W), r.randrange(56)
            if 24 < x < 207 and 20 < y < 62:
                continue
            stars.rect(r.choice(["487690", "498594", "2a616f", "85b9b6", "fef6cc"]), x, y)
    for x, y, w in [
        (0, 48, 40),
        (43, 55, 49),
        (156, 53, 43),
        (214, 40, 28),
        (262, 27, 42),
        (279, 44, 52),
        (353, 32, 63),
        (110, 58, 100),
    ]:
        for _ in range(10):
            length = r.randint(3, w // 2)
            offset = r.randrange(w - length)
            j = round((offset + length / 2 - w / 2) ** 2 / (w * w) * 16)
            clouds.rect(
                "9aedce" if night else "fffdf2",
                x + offset,
                y + j + r.randint(-1, 1),
                length,
                r.randint(1, 2),
            )
    if not night:
        for x, y, n in [(20, 20, 51), (120, 12, 65), (303, 14, 55), (376, 5, 38)]:
            for _ in range(13):
                clouds.rect(
                    "fffcdf", x + r.randint(0, n // 2), y + r.randint(0, 4), r.randint(3, n // 2)
                )
    orb = Canvas()
    orb.disc(sun, 243, 33, 13)
    if night:
        for x, y, w in [
            (238, 26, 4),
            (236, 28, 5),
            (235, 29, 2),
            (248, 37, 5),
            (248, 38, 3),
            (245, 40, 2),
            (237, 34, 2),
        ]:
            orb.rect("f8db9c", x, y, w)
    return (
        base
        + stars.svg()
        + orb.svg()
        + f'<g opacity="{0.30 if night else 0.62}">{clouds.svg()}</g>'
    )


def peaks(c, night, rng):
    # The far bank of the lake, from snow line down to the trees.
    far = ridge(
        [
            (0, 41),
            (17, 56),
            (31, 48),
            (49, 60),
            (64, 56),
            (92, 65),
            (120, 60),
            (145, 63),
            (166, 56),
            (180, 61),
            (207, 45),
            (215, 51),
            (224, 49),
            (246, 64),
            (258, 60),
            (276, 45),
            (283, 47),
            (295, 39),
            (330, 60),
            (366, 41),
            (400, 53),
        ],
        rng,
        1.6,
    )
    mid = ridge(
        [
            (0, 48),
            (35, 61),
            (74, 71),
            (100, 64),
            (125, 73),
            (151, 64),
            (171, 69),
            (202, 56),
            (212, 61),
            (219, 60),
            (235, 67),
            (252, 70),
            (282, 58),
            (336, 66),
            (400, 46),
        ],
        rng,
    )
    near = ridge(
        [
            (0, 54),
            (37, 62),
            (61, 69),
            (90, 72),
            (111, 71),
            (145, 79),
            (180, 72),
            (194, 68),
            (203, 72),
            (228, 77),
            (241, 79),
            (264, 74),
            (315, 66),
            (400, 46),
        ],
        rng,
        0.6,
    )
    rock, snow, lit, hill, trees, bank = (
        ("38868a", "a3dcc3", "67b9ac", "236371", "144455", "0e3645")
        if night
        else ("c99383", "fff9df", "ffe1b7", "7e9892", "4f8282", "2f626a")
    )
    for x, y in enumerate(far):
        c.rect(rock, x, y, 1, SHORE - y)
        side = 1 if x < 243 else -1
        if far[(x + side * 3) % W] > y:
            c.rect(lit, x, y, 1, rng.randint(1, 6))
            if y < 52:
                c.rect(snow, x, y, 1, rng.randint(1, max(2, 54 - y)))
        elif y < 48:
            c.rect(lit, x, y, 1, rng.randint(1, 3))
        c.rect(hill, x, mid[x], 1, SHORE - mid[x])
        t = near[x] - rng.randrange(4)
        c.rect(trees, x, t, 1, SHORE - t)
        t = (near[x] + SHORE) // 2 - rng.randrange(3)
        c.rect(bank, x, t, 1, SHORE - t)
    for x in (
        94,
        97,
        103,
        109,
        113,
        119,
        124,
        128,
        134,
        147,
        150,
        155,
        158,
        160,
        169,
        173,
        189,
        218,
        221,
        225,
        230,
        257,
    ):
        c.rect(
            rng.choice(["ffb467", "ffe4a0"]) if night else "e5b077",
            x,
            rng.randint(80, 82),
            rng.randint(1, 2),
        )


def water(c, night, rng):
    blues = ("60c3b4", "244f62", "3e9797") if night else ("94cbbc", "5a9994", "efebc2")
    for _ in range(272):
        x, y = rng.randrange(310), rng.randrange(SHORE, H)
        c.rect(rng.choice(blues), x, y, rng.randint(1, 10))
    for k in range(H - SHORE):
        width = 3 + k // 3
        c.rect(
            "ffe29c" if night else "ffebba", 243 + rng.randint(-2, 2) - width, SHORE + k, width * 2
        )
        for j in range(4):
            col = rng.choice(blues) if j == 0 else ("ffefb6" if night else "fff5d5")
            c.rect(
                col, 243 + rng.randint(-width - 6, width + 6) - 3, SHORE + k, rng.randrange(1, 9)
            )
    for x in (109, 127, 148, 156, 169, 219, 222, 230, 258, 283):
        for j in range(rng.randrange(1, 7)):
            c.rect("edc183", x + rng.randint(-2, 1), SHORE + rng.randint(1, 10), 2)


def pine(c, colors, rng, x, ground, height, side=1):
    dark, light = colors
    top = ground - height
    c.rect(dark, x, top, max(1, height // 32), height)
    for k in range(3, height - 1):
        reach = int((0.6 + 0.4 * (k % max(4, height // 7)) / (max(4, height // 7) - 1)) * k * 0.24)
        a = rng.randint(-1, 1) if reach > 1 else 0
        b = rng.randint(-1, 1) if reach > 1 else 0
        row = min(ground - 1, top + k + reach // 2)
        c.rect(dark, x - reach + a, row, 2 * reach + 1 - a + b)
        if reach > 0:
            c.rect(dark, x - reach + 1, row - 1, 2 * reach - 1, 2)
            if rng.random() < 0.5:
                c.rect(light, x - side * reach, row, rng.randrange(1, reach // 2 + 2))


def peninsula(c, night, rng):
    front, shade, rim, green, moss = (
        ("071624", "0e2834", "265561", "154049", "478479")
        if night
        else ("163843", "22505a", "48968b", "306d69", "82b375")
    )
    far = ("0c3442", "225364") if night else ("38706e", "54897c")
    for x in range(-5, 96, 4):
        pine(c, far, rng, x, 93, max(7, int(32 - x * 0.28) + rng.randint(-5, 9)), -1)
    for x in range(309, 407, 4):
        pine(c, far, rng, x, 82, rng.randrange(17, 45))
    # Long opposite shores with a lit edge facing the water.
    land = ridge(
        [
            (0, 67),
            (31, 85),
            (52, 91),
            (96, 94),
            (121, 100),
            (154, 104),
            (169, 111),
            (183, 115),
            (215, 124),
            (264, 116),
            (285, 104),
            (294, 89),
            (310, 85),
            (324, 80),
            (361, 78),
            (398, 72),
            (400, 71),
        ],
        rng,
        1.4,
    )
    for x, y in enumerate(land):
        c.rect(front, x, y, 1, H - y)
        c.rect(shade, x, y, 1, rng.randint(1, 10))
        if rng.random() < 0.7:
            c.rect(green, x, y, 1, rng.randint(1, 4))
    for _ in range(165):
        x = rng.randint(0, W - 1)
        y = land[x] + rng.randint(-1, 8)
        c.rect(rng.choice((front, shade, rim, green)), x, y, rng.randint(1, 5))
    for x, y, h in [
        (46, 92, 32),
        (69, 97, 24),
        (58, 97, 33),
        (15, 94, 59),
        (26, 97, 42),
        (37, 101, 47),
        (5, 92, 85),
        (76, 100, 14),
        (86, 102, 21),
        (101, 103, 15),
        (351, 79, 51),
        (369, 85, 68),
        (378, 81, 44),
        (393, 85, 88),
        (400, 84, 66),
    ]:
        pine(c, (shade if x % 2 == 0 else front, green), rng, x, y, h, 1 if x > 200 else -1)
    for x, y, h in [(0, 103, 69), (21, 108, 52), (352, 91, 36), (382, 84, 53), (399, 98, 81)]:
        pine(c, (front, shade), rng, x, y, h, 1 if x > 200 else -1)
    for _ in range(98):
        x = rng.randrange(W)
        y = land[x] + rng.randint(2, 7)
        c.rect(rng.choice((green, moss)), x, y, rng.randrange(1, 4))
    for x, y in [(61, 103), (74, 102), (115, 108), (364, 89), (373, 94), (394, 90)]:
        c.rect("ffc479" if night else "ffd98b", x, y, 2)
        c.rect("ef9054", x + 4, y - 2)


def station(c, night):
    """Radio cabin, timber pier, mast and overhead wires."""
    ink, shadow, board, roof, trim = (
        ("081824", "153141", "315362", "1c3e4c", "75b6a4")
        if night
        else ("1a3540", "3e5554", "915747", "31565d", "abd9ba")
    )
    sill, gold, lamp = ("ac5734", "ffad53", "fff1a1") if night else ("b46c44", "ffe4a3", "fff4d1")
    # Walkway over the lake.
    c.rect(ink, 264, 91, 42, 3)
    c.rect(board, 265, 90, 35)
    c.rect(trim, 266, 90, 15)
    for x in range(268, 300, 9):
        c.rect(ink, x, 88, 2, 12)
        c.rect(shadow, x - 2, 100, 6)
        c.rect(board, x + 1, 88, 1, 6)
        c.rect(shadow, x + 2, 96, 1, 4)
        c.rect(trim, x, 88, 2)
    c.rect(ink, 274, 85, 2, 7)
    c.rect(ink, 273, 81, 4, 5)
    c.rect(gold, 274, 82, 2, 3)
    c.rect(lamp, 274, 82, 1, 2)
    for x, y, w in [
        (271, 94, 8),
        (273, 95, 5),
        (272, 97, 5),
        (274, 99, 4),
        (271, 101, 3),
        (273, 104, 4),
    ]:
        c.rect(gold, x, y, w)
    # Radio mast and its beacon.
    for sign in (-1, 1):
        c.line(ink, 337, 22, 337 + 6 * sign, 75)
    for j in range(6):
        x, y = 337, 27 + 7 * j
        a, b = round((y - 22) / 9), round((y - 15) / 9)
        c.line(shadow, x - a, y, x + b, y + 7)
        c.line(ink, x + a, y, x - b, y + 7)
        c.rect(ink, 337 - b, y + 7, 2 * b + 1)
    c.rect(ink, 337, 10, 1, 18)
    for span, y in [(3, 17), (5, 22), (4, 30)]:
        c.rect(ink, 337 - span, y, 2 * span + 1)
        c.rect(ink, 337 - span, y - 3, 1, 7)
        c.rect(ink, 337 + span, y - 3, 1, 7)
        c.rect(trim, 337 - span, y - 3)
    for start, end, sy, ey, sag in [
        (283, 337, 65, 33, 8),
        (283, 337, 67, 33, 10),
        (337, 400, 33, 40, 9),
        (337, 400, 34, 32, 8),
    ]:
        for i in range(end - start + 1):
            t = i / (end - start)
            c.rect(shadow, start + i, round(sy + (ey - sy) * t + sag * 4 * t * (1 - t)))
    c.rect(ink, 282, 62, 2, 28)
    c.rect(ink, 279, 64, 8)
    c.rect(ink, 280, 62, 1, 4)
    c.rect(ink, 285, 62, 1, 4)
    # The long wall and gable of the cabin.
    c.rect(ink, 296, 63, 51, 22)
    c.rect(shadow, 298, 66, 21, 17)
    for y in range(68, 83, 3):
        c.rect(board, 298, y, 20)
        c.rect(shadow, 321, y, 24)
    c.rect(shadow, 296, 85, 51, 3)
    for x in (296, 302, 316, 322, 330, 344):
        c.rect(ink, x, 86, 2, 6)
    c.rect(sill, 297, 83, 22)
    c.rect(gold, 296, 83, 14)
    c.rect(ink, 329, 46, 5, 14)
    c.rect(board, 329, 46, 2, 9)
    c.rect(ink, 328, 45, 7, 2)
    c.rect(trim, 328, 45, 6)
    for i in range(17):
        c.rect(ink, 307 - i, 49 + i, 2 * i + 1)
        c.rect(roof, 308 + i, 49 + i, 26)
        if i % 4 == 0:
            c.rect(shadow, 308 + i, 49 + i, 26)
        c.rect(trim, 306 - i, 49 + i, 3)
        c.rect(shadow, 306 - i, 50 + i, 3)
        c.rect(board, 307 + i, 49 + i, 2)
    c.rect(trim, 306, 48, 28)
    c.rect(ink, 322, 65, 30, 2)
    for x in (316, 324, 330):
        c.line(shadow, x, 49, x + 15, 64)
    c.rect(ink, 294, 66, 2, 17)
    c.rect(ink, 320, 66, 2, 17)
    c.rect(sill, 300, 68, 14, 14)
    c.rect(ink, 301, 68, 12, 14)
    for x, y, w, h in [(302, 69, 4, 11), (308, 69, 4, 11), (325, 70, 6, 6), (338, 70, 5, 6)]:
        c.rect(sill, x - 1, y - 1, w + 2, h + 2)
        c.rect(gold, x, y, w, h)
        c.rect(lamp, x + 1, y + 1, w - 2, h - 1)
        c.rect(shadow, x, y + 2, w)
        if w > 4:
            c.rect(ink, x + 2, y, 1, h)
    c.rect(ink, 307, 68, 1, 14)
    c.rect(ink, 300, 81, 14)
    c.rect(sill, 296, 77, 24)
    for x in range(296, 322, 4):
        c.rect(ink, x, 78, 1, 5)
    c.rect(gold, 296, 76, 15)
    c.rect(lamp, 296, 76, 5)
    # The mint identicon from the profile, in the attic window.
    c.rect("75d6bc", 302, 59, 10, 2)
    c.rect("75d6bc", 302, 61, 4, 2)
    c.rect("75d6bc", 308, 61, 4, 2)
    c.rect("75d6bc", 306, 63, 2, 2)
    for i in range(6):
        c.rect(ink, 298 - 2 * i, 84 + i, 9)
        c.rect(board, 298 - 2 * i, 84 + i, 5)
        c.rect(gold, 298 - 2 * i, 84 + i)


def nameplate(night):
    c = Canvas()
    light, accent, shadow = (
        ("fff7db", "84f2cc", "081f2f") if night else ("122f40", "115e62", "ffedbc")
    )
    for d, e in [(1, 2), (0, 0)]:
        x = 33
        for char in "stipic159":
            glyph = GLYPHS[char]
            y = 24 + 3 * (3 if char == "p" else (10 - len(glyph)))
            color = shadow if d else (accent if char.isdigit() else light)
            for i, row in enumerate(glyph):
                for j, v in enumerate(row):
                    if v == "1":
                        c.rect(color, x + 3 * j + d, y + 3 * i + e, 3, 3)
            x += 3 * len(glyph[0]) + 4
    return c.svg() + f'<path class="cursor" fill="#{accent}" d="M{x + 1} 50h14v4h-14z"/>'


def animation(night):
    if night:
        stars = "".join(
            f'<path class="star" style="animation-delay:-{0.61 * i:.2f}s" '
            f'd="M{x} {y}h1v2h2v1h-2v2h-1v-2h-2v-1h2z"/>'
            for i, (x, y) in enumerate(
                [(30, 22), (93, 8), (194, 11), (213, 33), (269, 9), (312, 20), (359, 12)]
            )
        )
    else:
        stars = '<path fill="#385a65" d="M203 20h3v1h2v1h1v-1h2v-1h3v1h-2v1h-2v1h-3v-1h-2v-1h-2zM217 16h3v1h2v-1h3v1h-2v1h-4v-1h-2z"/>'
    return f"""<style>
@keyframes twinkle {{ 0%,100% {{opacity:.3}} 50% {{opacity:1}} }}
@keyframes signal {{ 0%,20% {{opacity:1}} 40%,95% {{opacity:.2}} }}
@media (prefers-reduced-motion:no-preference) {{
  .star {{ animation:twinkle 3s ease-in-out infinite }}
  .lamp {{ animation:signal 3.6s ease infinite }}
  .cursor {{ animation:twinkle 2.4s ease-in-out infinite }}
  .glints {{ animation:twinkle 4s ease-in-out infinite }}
}}
</style>
<g fill="#fff8d9">{stars}</g>
<g fill="#ff7753" class="lamp">
  <path opacity=".2" d="M334 5h7v7h-7z"/>
  <path d="M336 7h3v3h-3z"/><path fill="#fff6d8" d="M337 8h1v1h-1z"/>
</g>
<path class="glints" fill="#fffbe0" d="M183 91h6v1h-6zM231 94h7v1h-7zM209 101h5v1h-5zM251 104h9v1h-9zM238 88h11v1h-11zM244 107h4v1h-4zM162 97h9v1h-9z"/>"""


def banner(night):
    c, rng = Canvas(), Random(159)
    peaks(c, night, rng)
    water(c, night, rng)
    peninsula(c, night, rng)
    station(c, night)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="336" viewBox="0 0 400 112" shape-rendering="crispEdges" role="img">
<title>stipic159</title>
{sky(night)}
{c.svg()}
{nameplate(night)}
{animation(night)}
</svg>
"""


if __name__ == "__main__":
    for theme in ("light", "dark"):
        markup = banner(theme == "dark")
        ElementTree.fromstring(markup)
        (OUT / f"hero-{theme}.svg").write_text(markup, encoding="utf-8", newline="\n")
