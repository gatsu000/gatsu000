"""Gatsu at moonrise. One cycle lasts six seconds."""

from math import pi, sin
from random import Random

from PIL import Image, ImageDraw

from .sky import WIDTH, sky, star

FRAMES = 48
INK = "#06091c"
RIM = "#899aff"
WHITE = "#f3faff"


def wordmark(draw: ImageDraw.ImageDraw) -> None:
    # Letter outlines on an 8 x 10 grid, sheared one pixel per four rows.
    glyphs = [
        [
            (8, 0),
            (8, 2),
            (2, 2),
            (2, 8),
            (6, 8),
            (6, 6),
            (4, 6),
            (4, 4),
            (8, 4),
            (8, 10),
            (1, 10),
            (0, 9),
            (0, 2),
            (2, 0),
        ],
        [(0, 10), (0, 2), (2, 0), (8, 0), (8, 10), (6, 10), (6, 7), (2, 7), (2, 10)],
        [(0, 0), (8, 0), (8, 2), (5, 2), (5, 10), (3, 10), (3, 2), (0, 2)],
        [
            (8, 0),
            (8, 2),
            (2, 2),
            (2, 4),
            (8, 4),
            (8, 8),
            (6, 10),
            (0, 10),
            (0, 8),
            (6, 8),
            (6, 6),
            (0, 6),
            (0, 2),
            (2, 0),
        ],
        [(0, 0), (2, 0), (2, 8), (6, 8), (6, 0), (8, 0), (8, 8), (6, 10), (0, 10)],
    ]
    for i, outline in enumerate(glyphs):
        left = 43 + i * 49
        for depth, color in [(5, "#0c1445"), (3, "#7087ff"), (0, WHITE)]:
            points = [
                (left + 5 * x + (10 - y) * 3 // 2, 64 + y * 6 + depth)
                for x, y in outline
            ]
            draw.polygon(points, color)
        if i == 1:
            draw.polygon(
                [(left + 22, 76), (left + 41, 76), (left + 37, 93), (left + 18, 93)],
                "#2439a7",
            )
    draw.polygon(
        [
            (300, 107),
            (306, 118),
            (317, 122),
            (305, 126),
            (298, 137),
            (294, 126),
            (283, 122),
            (295, 118),
        ],
        "#b5ff87",
    )


def clouds(draw: ImageDraw.ImageDraw) -> None:
    rng = Random(19)
    for x, y, length, color in [
        (274, 51, 85, "#5463d8"),
        (460, 55, 126, "#7285f6"),
        (310, 107, 167, "#91acff"),
        (228, 138, 200, "#6377ec"),
        (-30, 131, 117, "#515edd"),
        (421, 121, 160, "#d5dfff"),
    ]:
        for _ in range(50):
            u = rng.random()
            v = int(rng.random() * sin(u * pi) * 12)
            a = x + int(length * u)
            draw.line((a, y - v, a + rng.randrange(6, 36), y - v), color)
        draw.line((x + 21, y + 3, x + length - 22, y + 3), color)


def skyline(draw: ImageDraw.ImageDraw) -> None:
    rng = Random(81)
    for level, (base, front, side, glass) in enumerate(
        [
            (161, "#687bee", "#525fcc", "#bbceff"),
            (182, "#374ec5", "#2639a5", "#91b6ff"),
            (206, "#142578", "#111c57", "#6395f6"),
            (224, "#0c133c", INK, "#4b61c7"),
        ]
    ):
        x = -8
        while x < WIDTH:
            w = rng.randrange(7, 19) + level * 3
            y = base - rng.randint(4, 27 + level * 5)
            if 320 < x < 385 or x > 480:
                y -= rng.randrange(10, 38)
            draw.rectangle((x, y, x + w, 224), front)
            draw.rectangle((x, y, x + w // 3, 224), side)
            draw.line((x, y, x + w, y), glass)
            draw.rectangle((x + 3, y - 3, x + 7, y - 1), side)
            if rng.random() < 0.45:
                top = y - rng.randint(8, 24)
                draw.line((x + 4, y, x + 4, top), side)
                draw.point((x + 4, top), "#ff6275")
            for row in range(y + 3, 224, 4):
                for col in range(x + w // 3 + 2, x + w - 1, 4):
                    if rng.random() < 0.43:
                        draw.line(
                            (col, row, col + 1, row),
                            rng.choice([glass, glass, "#cbddff", "#ffd4a3"]),
                        )
            x += w + rng.randrange(0, 4)


def mast(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    for dx in (-1, 1):
        draw.line((x, y, x + dx * 14, y + 106), INK, 2)
        for offset in (15, 30, 45):
            tip = x + dx * (8 + offset // 4)
            draw.line((x, y + offset - 6, tip, y + offset, x, y + offset), INK)
            draw.line((tip, y + offset, tip, y + offset + 3), INK)
    for i in range(1, 8):
        draw.line((x - i * 2, y + i * 12, x + (i + 1) * 2, y + (i + 1) * 12), INK)
        draw.line((x + i * 2, y + i * 12, x - (i + 1) * 2, y + (i + 1) * 12), INK)
    draw.rectangle((x - 1, y - 2, x + 1, y), "#ff6269")


def cables(draw: ImageDraw.ImageDraw) -> None:
    draw.rectangle((5, 134, 42, 224), "#10183b")
    draw.rectangle((9, 138, 36, 224), "#18245f")
    for y in range(141, 224, 6):
        draw.line((11, y, 33, y), "#354c9d")
        draw.line((11, y, 15, y), RIM)
    draw.line((5, 134, 42, 134), RIM)
    mast(draw, 23, 31)
    mast(draw, 538, 18)
    for y, reach in [(46, 11), (61, 15), (76, 19)]:
        draw.line((0, y - 8, 23 - reach, y + 3), INK)
        draw.line(
            (
                23 + reach,
                y + 3,
                23 + reach + 7,
                y + 8,
                23 + reach + 27,
                y + 12,
                77,
                y + 20,
            ),
            INK,
        )
    # The cables on the right disappear behind the cat.
    for y, reach in [(33, 11), (48, 15), (63, 19)]:
        length = 538 - reach - 414
        draw.line(
            [
                (
                    414 + x,
                    round(y + 3 + 80 * (1 - x / length) + sin(pi * x / length) * 11),
                )
                for x in range(length + 1)
            ],
            INK,
        )
        draw.line((538 + reach, y + 3, 560, y), INK)


def roof(draw: ImageDraw.ImageDraw) -> None:
    draw.rectangle((347, 173, 560, 224), INK)
    draw.rectangle((340, 170, 560, 175), "#11173e")
    draw.line((340, 170, 560, 170), RIM)
    draw.line((342, 171, 464, 171), WHITE)
    draw.rectangle((353, 180, 530, 223), "#141e4c")
    for x in (355, 407, 459, 511):
        draw.rectangle((x, 181, x + 48, 223), "#0c1232")
        draw.line((x, 181, x + 48, 181), "#344584")
        for y in range(190, 219, 4):
            draw.rectangle((x + 7, y, x + 41, y + 2), INK)
            draw.line((x + 7, y + 2, x + 41, y + 2), "#202b59")
    for x, y in [(492, 145), (525, 118)]:
        draw.rectangle((x, y, 560, 169), INK)
        draw.line((x, y, 560, y), RIM)
        draw.line((x, y, x, 169), "#394d9f")
        for v in range(y + 6, y + 16, 3):
            draw.line((x + 5, v, x + 20, v), "#242e62")


def cat(draw: ImageDraw.ImageDraw, phase: float) -> None:
    # A seated silhouette with a curled tail hanging over the ledge.
    draw.line(
        [
            (441, 164),
            (453, 165),
            (460, 171),
            (461, 190),
            (456, 198),
            (449, 198),
            (446, 195),
        ],
        INK,
        7,
    )
    draw.line([(445, 196), (450, 200), (457, 200), (464, 190), (464, 177)], "#30366b")
    draw.ellipse((414, 128, 452, 169), INK)
    draw.polygon(
        [
            (404, 169),
            (407, 166),
            (411, 165),
            (410, 121),
            (404, 118),
            (398, 111),
            (399, 87),
            (411, 95),
            (424, 94),
            (438, 85),
            (436, 109),
            (434, 113),
            (438, 111),
            (432, 118),
            (435, 117),
            (432, 123),
            (447, 144),
            (450, 168),
        ],
        INK,
    )
    draw.line([(398, 105), (399, 87), (411, 95), (424, 94), (438, 85)], "#6069ac")
    draw.polygon([(427, 97), (436, 89), (433, 100)], "#272454")
    draw.line((400, 92, 404, 98), "#272454", 2)
    draw.line((391, 113, 404, 115), INK)
    draw.line((423, 115, 442, 111), INK)
    draw.line((425, 115, 440, 117), INK)
    draw.polygon([(400, 105), (407, 108), (405, 113), (401, 110)], "#baff85")
    draw.polygon([(415, 109), (426, 105), (423, 112), (416, 113)], "#baff85")
    draw.line((404, 107, 404, 111), INK)
    draw.line((420, 108, 420, 111), INK)
    draw.line(
        [(409, 129), (406, 139), (409, 137), (407, 144), (409, 142), (408, 161)], RIM
    )
    draw.line(
        [(433, 141), (428, 147), (427, 157), (431, 162), (425, 162), (422, 166)],
        "#202756",
    )
    draw.line((405, 168, 412, 168), "#525b94")
    draw.point((408, 168), INK)
    draw.polygon([(418, 152), (419, 167), (425, 167), (420, 165)], "#212858")
    draw.polygon([(407, 121), (434, 119), (437, 125), (409, 128)], "#ed354e")
    draw.line((408, 121, 433, 119), "#ff9d82")
    ribbon = [
        (433 + x, round(120 - x / 5 + 4 * sin(x / 10 - phase))) for x in range(72)
    ]
    draw.polygon(
        ribbon + [(x, y + int((506 - x) / 12) + 2) for x, y in reversed(ribbon)],
        "#ef394f",
    )
    draw.line(ribbon, "#ff887c")


def background() -> Image.Image:
    image = sky(
        165,
        [
            "080c2c",
            "0d1446",
            "141e66",
            "1a2a8b",
            "253bba",
            "344ad4",
            "435ce2",
            "5673ed",
            "7491fb",
            "93b0ff",
            "c0d5ff",
        ],
        (418, 82, 58),
    )
    image = image.crop((0, 0, WIDTH, 224))
    # Extend the last band behind the gaps in the distant skyline.
    image.paste("#93b0ff", (0, 165, WIDTH, 224))
    draw = ImageDraw.Draw(image)
    clouds(draw)
    skyline(draw)
    cables(draw)
    roof(draw)
    wordmark(draw)
    return image


def animate(scene: Image.Image, frame: int) -> Image.Image:
    image = scene.copy()
    draw = ImageDraw.Draw(image)
    phase = frame * 2 * pi / FRAMES
    for i, (x, y) in enumerate(
        [(122, 33), (202, 49), (259, 22), (331, 76), (478, 27), (64, 57), (303, 33)]
    ):
        star(draw, x, y, round(2 + 1.6 * sin(phase + i)), WHITE)
    if frame < 13:
        x, y = 335 - 6 * frame, 6 + 2 * frame
        for i in range(min(12, frame * 3, 36 - frame * 3)):
            draw.line(
                (x + i * 3, y - i, x + i * 3 + 2, y - i),
                [WHITE, "#bccfff", "#8091ff", "#455aca"][i // 3],
            )
    cat(draw, phase)
    return image
