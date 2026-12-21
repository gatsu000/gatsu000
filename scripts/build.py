"""Draw the Gatsu homepage. Only the static artwork needs the source photograph."""

import argparse
import json
from datetime import date, timedelta
from itertools import pairwise
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"

K, B, C, P, V, G, R = "#000000", "#0D0EB0", "#323FBC", "#7885B1", "#C8C8D8", "#55C22A", "#C8302C"
W, D, N = "#F5F7FF", "#444D74", "#101641"
NN = Image.Resampling.NEAREST

# Seven scanlines per glyph. Bit 4 is the left edge.
glyphs = """
A 0e11111f111111 B 1e11111e11111e C 0f10101010100f D 1e11111111111e
E 1f10101e10101f F 1f10101e101010 G 0f10101711110f H 1111111f111111
I 07020202020207 J 1f01010101110e K 11121418141211 L 1010101010101f
M 111b1515111111 N 11191513111111 O 0e11111111110e P 1e11111e101010
Q 0e11111115120d R 1e11111e141211 S 0f10100e01011e T 1f040404040404
U 1111111111110e V 11111111110a04 W 1111111515150a X 11110a040a1111
Y 11110a04040404 Z 1f01020408101f
a 00000e010f110f b 10101e1111111e c 00000f1010100f d 01010f1111110f
e 00000e111f100f f 0304040e040404 g 00000f1111110f h 10101e11111111
i 02000602020207 j 01000301010106 k 101011121c1211 l 06020202020207
m 00001a15151515 n 00001e11111111 o 00000e1111110e p 00001e1111111e
q 000f11110f0101 r 00001718101010 s 00000f100e011e t 00081e08080806
u 0000111111110f v 00001111110a04 w 0000111115150a x 0000110a040a11
y 0000111111110f z 00001f0204081f
0 0e11131519110e 1 040c040404040e 2 0e11010204081f 3 1e01010e01011e
4 02060a121f0202 5 1f10101e01011e 6 0e10101e11110e 7 1f010204080808
8 0e11110e11110e 9 0e11110f01010e
. 00000000000001 , 00000000000303 / 01010204081010 - 0000000f000000
: 00010000000100 + 0004041f040400 ' 01010000000000 _ 0000000000001f · 00000001000000
""".split()  # noqa: SIM905 - Keep the bitmap font readable as a table.
font = {" ": ([0] * 7, 3)}
for char, encoded in zip(glyphs[::2], glyphs[1::2]):
    rows = bytes.fromhex(encoded)
    font[char] = (rows, max(rows).bit_length())


def label(im, x, y, s, color, size=3, align="left", bold=0):
    width = sum(font[c][1] + 1 for c in s) - 1
    descenders = {"g": [1, 14], "p": [16, 16], "y": [1, 14], ",": [1, 2]}
    height = 9 if any(c in descenders for c in s) else 7
    stamp = Image.new("1", (width, height))
    pos = 0
    for c in s:
        rows, cols = font[c]
        for row, bits in enumerate([*rows, *descenders.get(c, [])]):
            for col in range(cols):
                if bits & 1 << (cols - 1 - col):
                    stamp.putpixel((pos + col, row), 1)
        pos += cols + 1
    sx, sy = size if isinstance(size, tuple) else (size, size)
    w, h = round(width * sx), round(height * sy)
    mask = stamp.resize((w, h), NN)
    x -= {"left": 0, "center": w // 2, "right": w}[align]
    assert 0 <= x and x + w + bold <= im.width and y + h <= im.height, (s, x, w)
    for i in range(bold + 1):
        im.paste(color, (x + i, y, x + w + i, y + h), mask)
    return w


def box(im, x, y, w, h, fill):
    im.paste(fill, (x, y, x + w, y + h))


def bevel(im, x, y, w, h, face=V, light=W, shade=D, t=2):
    box(im, x, y, w, h, shade)
    box(im, x, y, w - t, h - t, light)
    box(im, x + t, y + t, w - 2 * t, h - 2 * t, face)


def save(im, name):
    im.resize((2 * im.width, 2 * im.height), NN).save(OUT / (name + ".png"), optimize=True)


def spark(im, x, y, r, color):
    for i in range(-r, r + 1):
        half = max(0, r // 3 - abs(i))
        box(im, x - half, y + i, 2 * half + 1, 1, color)
        box(im, x + i, y - half, 1, 2 * half + 1, color)


def header():
    # CC0 Shinjuku alley, see research/img/LICENSES.md. Dither before scaling.
    photo = (
        Image.open(ROOT / "research/img/alley.jpg").convert("L").resize((600, 400), Image.Resampling.LANCZOS)
    )
    lum = np.asarray(photo.crop((0, 36, 600, 246)), dtype=float)
    bayer = np.array([[0, 2], [3, 1]])
    for _ in range(2):
        bayer = np.tile(bayer, (2, 2)) * 4 + np.kron([[0, 2], [3, 1]], np.ones(bayer.shape))
    # Keep the lanterns legible while the shadows go to solid black.
    levels = np.interp(lum, [0, 24, 70, 126, 224, 255], [0, 0, 0.8, 1.8, 2.8, 3])
    threshold = (np.tile(bayer, (27, 75))[:210] + 0.5) / 64
    bg = Image.new("RGB", (600, 210), K)
    for i, color in enumerate([B, C, P]):
        bg.paste(color, (0, 0, 600, 210), Image.fromarray(levels > i + threshold))
    # Original wide, forward-slanted chrome alphabet. Coordinates in a 40 x 36 em.
    alphabet = [
        [
            (40, 0),
            (40, 8),
            (13, 8),
            (11, 10),
            (11, 26),
            (13, 28),
            (28, 28),
            (28, 22),
            (19, 22),
            (19, 14),
            (39, 14),
            (39, 36),
            (6, 36),
            (0, 30),
            (0, 7),
            (7, 0),
        ],
        [(0, 36), (0, 8), (8, 0), (33, 0), (39, 6), (39, 36), (28, 36), (28, 25), (11, 25), (11, 36)],
        [(0, 0), (40, 0), (40, 9), (26, 9), (26, 36), (14, 36), (14, 9), (0, 9)],
        [
            (40, 0),
            (40, 8),
            (12, 8),
            (12, 13),
            (33, 13),
            (39, 19),
            (39, 30),
            (33, 36),
            (0, 36),
            (0, 28),
            (27, 28),
            (27, 23),
            (6, 23),
            (0, 17),
            (0, 6),
            (6, 0),
        ],
        [
            (0, 0),
            (11, 0),
            (11, 26),
            (13, 28),
            (26, 28),
            (28, 26),
            (28, 0),
            (39, 0),
            (39, 29),
            (32, 36),
            (6, 36),
            (0, 30),
        ],
    ]
    mask = Image.new("L", bg.size)
    draw = ImageDraw.Draw(mask)

    def letter(i, points, color):
        draw.polygon(
            [(55 + i * 92 + round(2.15 * x) + (36 - y) // 2, 46 + round(2.25 * y)) for x, y in points], color
        )

    for i, points in enumerate(alphabet):
        letter(i, points, 255)
    letter(1, [(11, 17), (11, 11), (14, 8), (26, 8), (28, 10), (28, 17)], 0)
    outline = mask.filter(ImageFilter.MaxFilter(11))
    bg.paste(K, (0, 10), outline)
    bg.paste(K, (0, 0), outline)
    for dy, color in [(8, B), (6, C), (4, N), (0, W)]:
        bg.paste(color, (0, dy), mask)
    bevel_mask = mask.filter(ImageFilter.MinFilter(5))
    bg.paste(P, (0, 0), bevel_mask)
    bg.paste(N, (-1, -1), bevel_mask)
    fill = mask.filter(ImageFilter.MinFilter(9))
    chrome = Image.new("RGB", bg.size)
    for y0, y1, color in [
        (46, 52, C),
        (52, 56, P),
        (56, 62, V),
        (62, 78, W),
        (78, 81, V),
        (81, 84, P),
        (84, 86, D),
        (86, 91, N),
        (91, 97, B),
        (97, 104, C),
        (104, 109, P),
        (109, 111, C),
        (111, 115, P),
        (115, 118, V),
        (118, 128, W),
    ]:
        box(chrome, 0, y0, 600, y1 - y0, color)
    bg.paste(chrome, (0, 0), fill)
    box(bg, 127, 143, 346, 30, K)
    label(bg, 300, 148, "PERSONAL HOMEPAGE", W, (2.5, 3), "center")
    for i in range(6):
        for x in [134 + 6 * i, 462 - 6 * i]:
            box(bg, x, 149, 4, 18, G)
    # A narrow, stepped reflection crosses only the chrome faces.
    frames = []
    yy, xx = np.indices((210, 600))
    bands = np.array(fill) > 0
    # Step the colored reflections up by one shade around the bright edge.
    tones = [W, V, P, C, B, N]
    reflection = np.array(bg)
    for light, dark in pairwise(tones):
        reflection[(reflection == ImageColor.getrgb(dark)).all(axis=2)] = ImageColor.getrgb(light)
    reflection = Image.fromarray(reflection)
    for t in range(96):
        frame = bg.copy()
        distance = xx + yy // 2 - (t * 8 + 42)
        for lo, hi, col in [(0, 25, reflection), (25, 31, W), (38, 44, reflection)]:
            shine = bands & (distance >= lo) & (distance < hi) & (yy >= 84)
            frame.paste(col, (0, 0, 600, 210), Image.fromarray(shine))
        for x, y, phase in [(90, 46, 2), (281, 65, 13), (473, 127, 26), (54, 132, 34), (551, 44, 41)]:
            r = max(0, 14 - 2 * abs((t - 2 * phase + 48) % 96 - 48))
            if r:
                spark(frame, x, y, r + 1, N)
                spark(frame, x, y, r, W)
        frames.append(frame.resize((1200, 420), NN))
    frames[4].save(OUT / "alley.png")
    frames[0].save(
        OUT / "alley.gif", save_all=True, append_images=frames[1:], duration=40, loop=0, disposal=1
    )


def buttons(panel, narrow):
    for i in range(8):
        im = Image.new("RGB", (88, 31))
        d = ImageDraw.Draw(im)
        if i == 0:
            bevel(im, 0, 0, 88, 31, t=1)
            box(im, 3, 3, 21, 25, K)
            d.polygon(
                [
                    (6, 24),
                    (6, 16),
                    (9, 13),
                    (9, 8),
                    (12, 5),
                    (16, 5),
                    (19, 9),
                    (19, 15),
                    (22, 22),
                    (18, 26),
                    (9, 26),
                ],
                P,
            )
            d.ellipse((9, 13, 18, 25), W)
            box(im, 10, 10, 2, 2, K)
            box(im, 15, 10, 2, 2, K)
            box(im, 12, 12, 3, 2, R)
            label(im, 27, 7, "LINUX", K, (2, 2.4))
        if i == 1:
            bevel(im, 0, 0, 88, 31, N, P, K, 1)
            d.polygon([(17, 2), (30, 15), (17, 28), (4, 15)], "#FF562D")
            d.line([(12, 7), (23, 18)], N, 2)
            box(im, 16, 11, 2, 11, N)
            for x, y in [(17, 12), (23, 18), (17, 22)]:
                d.ellipse((x - 2, y - 2, x + 2, y + 2), N)
            label(im, 37, 5, "GIT", W, 3)
        if i == 2:
            bevel(im, 0, 0, 88, 31, K, G, D, 1)
            for row in range(7):
                box(im, 5 + 2 * (3 - abs(row - 3)), 8 + 2 * row, 4, 2, G)
            box(im, 15, 20, 10, 3, G)
            label(im, 32, 7, "BASH", G, (2.2, 2.4))
        if i == 3:
            bevel(im, 0, 0, 88, 31, P, W, D, 1)
            box(im, 2, 3, 84, 25, N)
            label(im, 9, 6, "PYTHON", W, (2, 2.3))
            box(im, 8, 24, 71, 2, C)
        if i == 4:
            bevel(im, 0, 0, 88, 31, G, W, D, 1)
            label(im, 44, 2, "OPEN", K, (3, 1.8), "center", 1)
            label(im, 44, 16, "SOURCE", K, (2, 1.8), "center", 1)
        if i == 5:
            kde = "#0874C9"
            bevel(im, 0, 0, 88, 31, kde, "#65C7FF", B, 1)
            for x, y in [(15, 3), (23, 6), (25, 13), (23, 20), (15, 23), (7, 20), (5, 13), (7, 6)]:
                box(im, x, y, 5, 5, W)
            d.ellipse((7, 5, 27, 25), W)
            d.ellipse((11, 9, 23, 21), kde)
            label(im, 17, 12, "K", W, 1, "center", 1)
            label(im, 35, 7, "KDE", N, (2.8, 2.7))
            label(im, 34, 5, "KDE", W, (2.8, 2.7))
        if i == 6:
            bevel(im, 0, 0, 88, 31, t=1)
            for j, col in enumerate([K, B, C, P, G, R, W]):
                box(im, 3 + 12 * j, 3, 11, 6, col)
            label(im, 44, 11, "CS", K, (3, 2.5), "center", 1)
        if i == 7:
            bevel(im, 0, 0, 88, 31, "#E3F3FF", W, "#4586C3", 1)
            blue = "#0878E5"
            for y, xs in [(4, (13,)), (8, (8, 13)), (12, (3, 8, 13, 18))]:
                for x in xs:
                    box(im, x, y, 4, 3, blue)
            d.polygon(
                [
                    (2, 16),
                    (21, 16),
                    (23, 14),
                    (22, 9),
                    (25, 12),
                    (25, 16),
                    (22, 18),
                    (19, 23),
                    (14, 26),
                    (8, 26),
                    (4, 23),
                ],
                blue,
            )
            box(im, 6, 18, 2, 2, W)
            # Condensed capitals keep the long label sharp at native size.
            letters = {
                "D": "e99999e",
                "O": "6999996",
                "C": "7888887",
                "K": "9ac8ca9",
                "E": "f88e88f",
                "R": "e99eca9",
            }
            for j, c in enumerate("DOCKER"):
                for row, bits in enumerate(letters[c]):
                    for col in range(4):
                        if int(bits, 16) & (8 >> col):
                            box(im, 28 + j * 10 + col * 2, 8 + row * 2, 2, 2, N)
        if narrow:
            x, y = 370 + 190 * (i % 2), 119 + 70 * (i // 2)
            panel.paste(im.resize((176, 62), NN), (x, y))
        else:
            x, y = 376 + 200 * (i % 4), 168 + 88 * (i // 4)
            panel.paste(im.resize((190, 67), NN), (x, y))


def window(im, title):
    w, h = im.size
    bevel(im, 0, 0, w, h, V, W, K, 2)
    bevel(im, 2, 2, w - 4, h - 4, V, V, D, 2)
    box(im, 6, 6, w - 12, 36, B)
    # Floppy in title bar
    box(im, 15, 12, 24, 24, K)
    box(im, 17, 13, 20, 22, P)
    box(im, 20, 13, 14, 9, V)
    box(im, 28, 14, 3, 7, K)
    box(im, 20, 25, 14, 10, W)
    box(im, 22, 27, 10, 2, R)
    label(im, 50, 13, title, W, 3, bold=1)
    for x in (w - 99, w - 69, w - 37):
        bevel(im, x, 11, 26, 26, V, W, K)
    box(im, w - 93, 29, 12, 3, K)
    box(im, w - 64, 16, 16, 15, K)
    box(im, w - 62, 20, 12, 9, V)
    for i in range(14):
        for j in (i, 13 - i):
            box(im, w - 32 + i, 16 + j, 3, 2, K)


def computer(im, left, top):
    # Isometric CRT, drive, coiled mouse lead and a keyboard
    pic = Image.new("RGBA", (160, 134))
    d = ImageDraw.Draw(pic)

    def poly(col, *pts):
        d.polygon(pts, col, outline=K, width=2)

    poly(P, (0, 115), (37, 76), (153, 87), (159, 104), (115, 134), (12, 134))
    d.line([(126, 107), (153, 100), (156, 81), (150, 74), (109, 73)], K, width=3)
    poly(D, (26, 76), (56, 58), (139, 59), (139, 86), (109, 103), (26, 103))
    poly(W, (26, 76), (56, 58), (139, 59), (109, 76))
    bevel(pic, 27, 77, 81, 25, V, W, D)
    box(pic, 71, 82, 30, 7, D)
    box(pic, 73, 84, 27, 3, K)
    box(pic, 92, 90, 7, 3, W)
    box(pic, 73, 90, 4, 2, R)
    box(pic, 33, 83, 7, 6, D)
    box(pic, 34, 84, 5, 4, G)
    for j in range(8):
        box(pic, 33 + j * 4, 94, 2, 4, D)
    poly(D, (24, 13), (50, 0), (106, 0), (134, 10), (134, 49), (100, 69), (24, 69))
    poly(P, (26, 13), (51, 1), (106, 1), (134, 10), (102, 18))
    poly(W, (26, 13), (51, 1), (106, 1), (101, 13))
    for i in range(6):
        d.line([(110 + 3 * i, 24 - 2 * i), (110 + 3 * i, 42 - 2 * i)], N, width=2)
    bevel(pic, 23, 12, 81, 59, V, W, K)
    bevel(pic, 29, 17, 69, 44, N, D, W)
    d.rounded_rectangle((33, 19, 94, 58), radius=8, fill=K)
    for sy in range(23, 57, 3):
        box(pic, 36, sy, 56, 1, N)
    poly(G, (46, 47), (46, 28), (55, 35), (71, 35), (80, 28), (80, 47), (75, 52), (51, 52))
    for ex in (54, 69):
        box(pic, ex, 39, 3, 6, K)
        box(pic, ex, 39, 2, 2, W)
    for x in (41, 80):
        box(pic, x, 44, 6, 1, G)
        box(pic, x + 1, 47, 4, 1, G)
    box(pic, 62, 46, 3, 2, K)
    box(pic, 91, 64, 5, 3, G)
    box(pic, 31, 65, 16, 2, P)
    poly(D, (4, 124), (26, 105), (115, 105), (115, 111), (94, 131), (4, 131))
    poly(W, (4, 124), (25, 104), (115, 104), (93, 125))
    for row in range(4):
        for col in range(13):
            box(pic, 27 + col * 6 - row * 5, 106 + row * 5, 5, 4, D if col != 12 else B)
    box(pic, 32, 121, 37, 4, P)
    poly(V, (121, 121), (120, 115), (130, 106), (140, 106), (144, 110), (142, 115), (133, 124), (125, 124))
    d.line([(126, 111), (140, 111)], K, width=2)
    d.line([(132, 111), (137, 106)], K, width=1)
    assert left + pic.width <= 181, "CRT overlaps the buttons"
    im.alpha_composite(pic, (left, top))


def identity():
    for narrow, name, width, height in [(False, "identity", 600, 204), (True, "identity-narrow", 386, 210)]:
        im = Image.new("RGBA", (width, height))
        window(im, "gatsu000.txt")
        computer(im, 13, 60)
        if narrow:
            bevel(im, 179, 53, 195, 149, N, D, W)
        else:
            bevel(im, 180, 75, 410, 95, N, D, W)
        panel = im.convert("RGB").resize((width * 2, height * 2), NN)
        buttons(panel, narrow)
        panel.save(OUT / (name + ".png"), optimize=True)


def navigation(theme, face, ink, accent):
    for title in ("Engine", "Repos", "Stars"):
        im = Image.new("RGB", (160, 54))
        bevel(im, 0, 0, 160, 54, face, P, K)
        bevel(im, 2, 2, 156, 50, face, ink, D)
        d = ImageDraw.Draw(im)
        if title == "Engine":
            for x in (13, 21, 29):
                box(im, x, 11, 4, 32, accent)
                box(im, 7, x + 3, 32, 4, accent)
            box(im, 11, 15, 24, 24, accent)
            box(im, 14, 18, 18, 18, face)
            box(im, 18, 22, 10, 10, accent)
        elif title == "Repos":
            box(im, 10, 15, 13, 6, accent)
            box(im, 10, 20, 28, 18, accent)
            box(im, 13, 22, 22, 3, face)
        else:
            d.polygon(
                [
                    (23, 10),
                    (28, 21),
                    (39, 21),
                    (31, 29),
                    (34, 41),
                    (23, 34),
                    (12, 41),
                    (15, 29),
                    (7, 21),
                    (18, 21),
                ],
                accent,
            )
        label(im, 98, 16, title.upper(), ink, 3, "center")
        # Leave room for tapping without widening the row on small phones.
        target = Image.new("RGBA", (160, 80))
        target.paste(im, (0, 13))
        save(target, f"{title.lower()}-{theme}")


def status(theme, face, ink, accent):
    fields = [
        ("Status", "Online", 146),
        ("Focus", "AI engineering", 258),
        ("Learning", "CS · Python", 211),
        ("Base", "Linux", 109),
        ("Since", "2023.09", 145),
    ]
    for mode, rows, width in [
        ("wide", [fields], 869),
        ("narrow", [[fields[0], fields[3], fields[4]], fields[1:3]], 469),
    ]:
        im = Image.new("RGB", (width, 74 * len(rows)))
        bevel(im, 0, 0, *im.size, face, P, K)
        for j, row in enumerate(rows):
            y = 74 * j
            if j:
                box(im, 10, y, width - 20, 2, D)
            x = 0
            extra = (width - sum(item[2] for item in row)) // len(row)
            for i, (key, value, w) in enumerate(row):
                w += extra
                if i:
                    box(im, x, y + 12, 2, 50, D)
                center = x + w // 2
                label(im, center, y + 12, key.upper(), accent, (2, 2.5), "center")
                if key == "Status":
                    box(im, center - 58, y + 41, 12, 12, G)
                    center += 9
                label(im, center, y + 36, value, ink, 3, "center")
                x += w
        save(im, f"status-{mode}-{theme}")


def signoff():
    im = Image.new("RGB", (412, 54))
    bevel(im, 0, 0, *im.size, N, P, K)
    label(im, 223, 14, "Thanks for visiting", W, 3, "center")
    draw = ImageDraw.Draw(im)
    draw.polygon([(16, 13), (25, 21), (41, 21), (50, 13), (50, 34), (45, 40), (21, 40), (16, 34)], G)
    for x in (22, 38):
        box(im, x, 28, 7, 2, N)
    box(im, 31, 34, 4, 2, N)
    spark(im, 394, 25, 8, G)
    save(im, "signoff")


def activity():
    snapshot = json.loads((ROOT / "data/github.json").read_text())
    counts = snapshot["counts"]
    start = date.fromisoformat(snapshot["start"])
    total = sum(counts)
    assert total == snapshot["total"] and 365 <= len(counts) <= 367
    offset = (start.weekday() + 1) % 7
    columns = (offset + len(counts) + 6) // 7
    im = Image.new("RGB", (600, 153))
    bevel(im, 0, 0, *im.size, V, W, K)
    bevel(im, 6, 6, 588, 141, K, D, W)
    origin = 301 - columns * 5
    box(im, origin, 125, 10 * columns - 2, 2, D)
    last_label = -8
    for i, n in enumerate(counts):
        week, weekday = divmod(i + offset, 7)
        day = start + timedelta(days=i)
        x = origin + week * 10
        if day.day == 1:
            box(im, x, 121, 4, 10, P)
            if week - last_label >= 8 and x < 539:
                label(im, x, 17, day.strftime("%b"), V, 2.5)
                last_label = week
        color = N if not n else "#275C1F" if n < 4 else "#398C21" if n < 10 else G if n < 24 else "#B4FA7E"
        box(im, x, 46 + weekday * 10, 8, 8, color)

    save(im, "activity")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="?", choices=["static", "activity", "all"], default="all")
    part = parser.parse_args().part
    OUT.mkdir(exist_ok=True)
    if part in ("static", "all"):
        header()
        identity()
        for scheme in [("dark", N, W, G), ("light", "#EBEFFC", N, B)]:
            navigation(*scheme)
            status(*scheme)
        signoff()
    if part in ("activity", "all"):
        activity()
    assert all(p.stat().st_size < 1_500_000 for p in OUT.iterdir())
