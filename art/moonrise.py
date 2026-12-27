"""A miniature landscape for Mono Witch."""

from math import sin
from random import Random

from PIL import Image, ImageDraw

from .sky import WIDTH, sky, star

SHORE = 93
BLACK = 9


def pine(
    draw: ImageDraw.ImageDraw,
    x: int,
    bottom: int,
    height: int,
    color: int | str,
    rng: Random,
) -> None:
    draw.line((x, bottom - height, x, bottom), color)
    for k in range(2, height, 2):
        y = bottom - height + k
        for side in (-1, 1):
            w = int((1 + k * 0.21) * rng.uniform(0.5, 1.1))
            draw.polygon([(x, y - 2), (x + side * w, y + w // 2), (x, y + 2)], color)


def mountains(draw: ImageDraw.ImageDraw, rng: Random) -> None:
    for layer, (base, color) in enumerate([(63, 147), (73, 96), (84, 53)]):
        drift = 0
        for x in range(WIDTH):
            drift = drift * 0.91 + rng.uniform(-2, 2)
            ridge = 12 * sin(x / 40 + layer) + 5 * sin(x / 14 + layer)
            y = int(base + ridge + drift)
            draw.line((x, y, x, SHORE), color)
            if layer == 0:
                draw.line((x, y, x + 3, y + 3), 191)
            elif layer == 2 and rng.random() < 0.6:
                pine(draw, x, y + 1, rng.randint(3, 9), color, rng)


def lake(image: Image.Image, draw: ImageDraw.ImageDraw, rng: Random) -> None:
    # Grayscale stores one byte per pixel. Sample the original shoreline.
    pixels = image.tobytes()
    for y in range(SHORE, image.height):
        source_row = (2 * SHORE - y - 1) * WIDTH
        for x in range(0, WIDTH, 4):
            offset = max(0, min(WIDTH - 1, x + rng.randint(-4, 4)))
            reflected = pixels[source_row + offset]
            draw.line((x, y, x + 3, y), int(reflected * 0.67) + rng.randint(0, 12))
        for _ in range(5):
            x = round(rng.gauss(353, (y - SHORE) * 0.35 + 4))
            draw.line((x, y, x + rng.randrange(1, 13), y), rng.randrange(161, 255))


def hat(draw: ImageDraw.ImageDraw) -> None:
    draw.polygon(
        [
            (74, 96),
            (97, 84),
            (109, 57),
            (120, 40),
            (135, 32),
            (154, 35),
            (166, 49),
            (145, 44),
            (137, 49),
            (141, 66),
            (152, 81),
            (180, 83),
            (192, 88),
            (165, 93),
            (105, 100),
            (83, 100),
        ],
        BLACK,
    )
    draw.polygon([(105, 69), (125, 71), (144, 68), (147, 74), (123, 78), (102, 76)], 94)
    draw.rectangle((116, 70, 126, 78), 223)
    draw.rectangle((118, 72, 124, 76), BLACK)
    draw.line([(110, 60), (122, 42), (136, 34), (148, 36)], 150)
    draw.line([(90, 91), (130, 84), (169, 84)], 112)
    star(draw, 133, 55, 3, 242)


def render() -> Image.Image:
    rng = Random(13)
    image = sky(
        SHORE,
        [
            "101018",
            "191921",
            "292a35",
            "40404b",
            "62636c",
            "868992",
            "bfc1c9",
            "e5e6ef",
        ],
        (354, 41, 23),
    )
    image = image.convert("L").crop((0, 0, WIDTH, 134))
    draw = ImageDraw.Draw(image)
    for x, y in [(82, 32), (176, 52), (242, 17), (318, 39), (401, 12), (480, 27)]:
        star(draw, x, y, 2, 241)
    mountains(draw, rng)
    lake(image, draw, rng)
    for x in range(WIDTH):
        if x < 225 or x > 385:
            y = 95 + max(0, x - 137) * 0.53 if x < 225 else 134 - (x - 385) * 0.28
            y = min(133, round(y + 2 * sin(x / 8) + rng.uniform(-1, 1)))
            draw.line((x, y, x, 134), BLACK)
            if 100 < y < 130 and rng.random() < 0.15:
                draw.line((x, y + 2, x + 7, y + 3), 40)
    for x, height in [
        (3, 99),
        (25, 47),
        (45, 68),
        (65, 38),
        (79, 20),
        (421, 14),
        (436, 25),
        (452, 36),
        (469, 27),
        (489, 65),
        (513, 42),
        (528, 87),
        (545, 59),
        (555, 94),
    ]:
        pine(
            draw,
            x,
            98 if x < 225 else round(138 - (x - 385) * 0.28),
            height,
            BLACK,
            rng,
        )
    hat(draw)
    return image
