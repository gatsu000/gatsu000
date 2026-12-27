"""Shared pixel primitives for the two night scenes."""

from math import hypot
from random import Random

from PIL import Image, ImageDraw

WIDTH = 560


def sky(height: int, colors: list[str], moon: tuple[int, int, int]) -> Image.Image:
    """Paint concentric bands of moonlight with ordered dithering at the edges."""
    cx, cy, radius = moon
    image = Image.new("RGB", (WIDTH, height))
    draw = ImageDraw.Draw(image)
    pixels = image.load()
    assert pixels is not None
    palette = [tuple(bytes.fromhex(color)) for color in colors]
    threshold = ((0.65, 0.93), (0.82, 0.54))
    for y in range(height):
        for x in range(WIDTH):
            distance = hypot(x - cx, y - cy)
            glow = max(0, 1 - distance / (radius * 3.6))
            light = max(y / height, glow**1.5)
            step = light * (len(colors) - 1)
            tone = int(step)
            if step % 1 > threshold[x % 2][y % 2]:
                tone += 1
            pixels[x, y] = palette[tone]
    rng = Random(21)
    for _ in range(height * 2):
        point = rng.randrange(WIDTH), rng.randrange(height)
        draw.point(point, rng.choice(("#6771b7", "#959de2", "#d6dfff")))
    draw.ellipse(
        (cx - radius - 2, cy - radius - 2, cx + radius + 2, cy + radius + 2), "#a6caff"
    )
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), "#fafcff")
    # Keep clusters of low-contrast lunar maria inside the rim.
    for _ in range(46):
        x, y = rng.randint(-radius, radius), rng.randint(-radius, radius)
        scale = rng.randint(2, max(3, radius // 5))
        for _ in range(21):
            dx, dy = x + rng.randint(-scale, scale), y + rng.randint(-scale, scale)
            r = rng.randint(1, max(2, scale // 2))
            if hypot(dx, dy) + r < radius - 1 and dx - dy < radius // 3:
                draw.ellipse(
                    (cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), "#e2edff"
                )
    return image


def star(
    draw: ImageDraw.ImageDraw, x: int, y: int, radius: int, color: int | str
) -> None:
    draw.line((x - radius, y, x + radius, y), color)
    draw.line((x, y - radius, x, y + radius), color)
    if radius >= 3:
        draw.rectangle((x - 1, y - 1, x + 1, y + 1), color)
