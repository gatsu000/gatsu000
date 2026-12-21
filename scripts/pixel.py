"""Bitmap font, palette and small drawing helpers shared by the artwork."""

from pathlib import Path

from PIL import Image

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


def spark(im, x, y, r, color):
    for i in range(-r, r + 1):
        half = max(0, r // 3 - abs(i))
        box(im, x - half, y + i, 2 * half + 1, 1, color)
        box(im, x + i, y - half, 1, 2 * half + 1, color)
