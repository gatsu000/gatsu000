"""Build a night city from the contribution calendar. Every lit window is one contribution."""

import math
import random
from datetime import date, timedelta

import numpy as np
from PIL import Image, ImageColor

from scripts.pixel import NN, OUT, B, C, G, K, P, R, V, W, box, label

WIDTH, WATER, HORIZON = 600, 68, 56
LOT, DX, DY = 10, 4, 9  # Week pitch and the oblique step of one weekday.
PITCH = 3  # Rows per floor.
FRAMES, HOLD = 48, 110
LIME, MINT = "#a4f07a", "#2b8a1c"
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def rgb(color):
    return np.array(ImageColor.getrgb(color), dtype=np.uint8)


def rise(count):
    return math.ceil(count / 4) * PITCH + 3


def sky(quay):
    """Dithered dusk with a few fixed stars."""
    tones = np.array([rgb(c) for c in ("#020216", "#07083a", "#0b0c86", B, "#1f27b8", C)])
    height, ground = quay + WATER, quay - HORIZON
    y = np.interp(np.arange(height) / ground, [0, 0.36, 0.71, 0.98, 1.2], [0, 0.9, 2.0, 3.6, 5])[:, None]
    index = np.floor(y + np.tile(BAYER, (height // 4 + 1, WIDTH // 4 + 1))[:height, :WIDTH])
    image = Image.fromarray(tones[np.clip(index, 0, 5).astype(int)])
    rand = random.Random(3)
    for _ in range(120):
        box(image, rand.randrange(WIDTH), int(0.77 * ground * rand.random() ** 1.4), 1, 1, rand.choice([C, P, V, W]))
    x = -6
    while x < WIDTH:
        # A hazy district far behind the calendar.
        w, h = rand.randrange(9, 26), rand.randrange(14, 58)
        box(image, x, ground - h, w, h + 8, "#1a20b4")
        box(image, x, ground - h, 1, h + 8, "#2a33bb")
        for _ in range(h // 9):
            box(image, x + rand.randrange(2, w - 2), ground - rand.randrange(3, h), 1, 1, P)
        x += w + rand.randrange(-3, 5)
    return image


def buildings(counts, first):
    """Yield (week, weekday, count, day) from the back row to the front."""
    offset = (first.weekday() + 1) % 7
    days = [((i + offset) // 7, (i + offset) % 7, n, i) for i, n in enumerate(counts)]
    return sorted(days, key=lambda d: (d[1], d[0]))


def draw(counts, first, quay):
    """Return the still city and the pixels of every lit window."""
    image = sky(quay)
    box(image, 0, quay - HORIZON, WIDTH, HORIZON, "#0a0b5e")
    weeks = max(d[0] for d in buildings(counts, first)) + 1
    left = (WIDTH - weeks * LOT - 6 * DX) // 2
    windows = []
    peak = max(range(len(counts)), key=counts.__getitem__)
    rand = random.Random(9)
    fronts = ["#0a0b5e", "#090a50", "#080944", "#07083a", "#060730", "#050628", "#040520"]
    sides = ["#1f27b8", "#1a21a4", "#151a90", "#11157c", "#0e1168", "#0b0d56", "#090a48"]
    roofs = ["#4a59bb", "#4552b8", "#3c49b4", "#323FBC", "#2c38b0", "#2731a4", "#222b98"]
    tips = []
    for week, row, count, day in buildings(counts, first):
        x = left + week * LOT + (6 - row) * DX
        y = quay - 4 - (6 - row) * DY
        if not count:
            box(image, x, y - 2, 8, 2, "#1216a0" if row < 4 else "#0d0f84")
            continue
        floors = math.ceil(count / 4)
        h = rise(count)
        box(image, x, y - h, 9, h, fronts[row])
        for step in range(3):
            box(image, x + 9 + step, y - h - step, 1, h, sides[row])
            box(image, x + step, y - h - step - 1, 9, 1, roofs[row])
        cells = [(x + 1 + 2 * (k % 4), y - 4 - PITCH * (k // 4)) for k in range(floors * 4)]
        if count < len(cells):
            # The top floor is the one that is only partly lit.
            top = rand.sample(cells[-4:], count - 4 * (floors - 1))
            cells = cells[:-4] + top
        assert len(cells) == count
        windows += [(cx, cy, week, row, y - h) for cx, cy in cells]
        if h > 50 or day == len(counts) - 1:
            box(image, x + 5, y - h - 11, 1, 9, roofs[row])
            tips.append((x + 5, y - h - 12, day in (peak, len(counts) - 1)))
    return image, windows, tips, left


def render(snapshot):
    counts, first = snapshot["counts"], date.fromisoformat(snapshot["start"])
    assert sum(counts) == snapshot["total"]
    quay = max(224, max(rise(n) for n in counts) + HORIZON + 24)
    base = sky(quay)
    # The total sits in the sky, so towers rise in front of it.
    title = f"{snapshot['total']:,}"
    city, windows, tips, left = draw(counts, first, quay)
    plain = np.array(base)
    label(base, 24, 21, title, K, 6, bold=1)
    label(base, 22, 18, title, W, 6, bold=1)
    label(base, 24, 73, "contributions in the past year", V, 2)
    titled, scene = np.array(base), np.array(city)
    untouched = (scene == plain).all(2)
    untouched[quay - HORIZON :] = False
    scene[untouched] = titled[untouched]

    # A window belongs to the scene only where no nearer wall covers it.
    lit = []
    walls = np.full(scene.shape[:2], -1)
    for week, row, count, _ in buildings(counts, first):
        if count:
            x, y = left + week * LOT + (6 - row) * DX, quay - 4 - (6 - row) * DY
            h = rise(count)
            walls[y - h - 3 : y, x : x + 12] = row * 100 + week
    for x, y, week, row, _ in windows:
        if walls[y, x] == row * 100 + week:
            lit.append((x, y, week))

    # Quay wall and the month names along the water.
    scene[quay - 4 : quay - 3] = rgb(C)
    scene[quay - 3 : quay] = rgb("#07083a")
    rand = random.Random(6)
    shades = [G, G, G, LIME, LIME, W]
    lamps = [(x, y, week, rgb(rand.choice(shades)), rand.random(), rand.random() < 0.05) for x, y, week in lit]
    weeks = max(d[0] for d in buildings(counts, first)) + 1

    months = Image.new("RGB", (WIDTH, 22), K)
    shown = -99
    for i in range(len(counts)):
        day = first + timedelta(days=i)
        x = left + (i + (first.weekday() + 1) % 7) // 7 * LOT
        if day.day == 1 and x - shown > 36 and x + 34 < WIDTH:
            label(months, x, 2, f"{day:%b}", W, 2)
            shown = x
    months = np.array(months)

    frames = []
    for f in range(FRAMES):
        t = f / FRAMES
        a = scene.copy()
        sweep = t * (weeks + 16) - 8
        for x, y, week, color, phase, flickers in lamps:
            near = abs(week - sweep)
            if near < 1.6:
                a[y : y + 2, x] = rgb(W)
            elif flickers and (t + phase) % 1 < 0.22:
                a[y : y + 2, x] = rgb(MINT)
            else:
                a[y : y + 2, x] = color
        for x, y, key in tips:
            on = (t * 2 + (0 if key else 0.5)) % 1 < 0.5
            if on:
                a[y - 1 : y + 1, x - 1 + (not key) : x + 1] = rgb(R if not key else "#f0806a")
        # Water: the city upside down, broken by slow ripples.
        depth = WATER
        for k in range(depth):
            wave = math.sin(k * 0.9 + 2 * math.pi * t) + math.sin(k * 0.37 - 2 * math.pi * t)
            source = a[max(0, quay - 1 - int(k * 1.9 + wave))]
            row = np.roll(source, round(wave * (0.4 + k / 26)), 0).astype(float)
            fade = 0.62 * (1 - k / depth) + 0.10
            mixed = row * fade + np.array([3, 4, 40]) * (1 - fade)
            a[quay + k] = mixed if (k + 1) % 4 else mixed * 0.7
        strip = a[quay + 22 : quay + 44]
        ink = months.any(2)
        shadow = np.roll(ink, (1, 1), (0, 1))
        strip[shadow] = 0
        strip[ink] = months[ink]
        frames.append(a)
    return frames


def quantize(frames):
    """Keep every scene tone exact and share a few tones across the water."""
    split = len(frames[0]) - WATER
    tones = np.unique(np.concatenate([a[:split].reshape(-1, 3) for a in frames[::8]]), axis=0)
    water = Image.fromarray(np.concatenate([a[split:] for a in frames[::8]])).quantize(28, dither=Image.Dither.NONE)
    water_palette = water.getpalette()
    if water_palette is None:
        raise ValueError("Missing water palette")
    extra = np.array(water_palette[: 28 * 3], dtype=np.uint8).reshape(-1, 3)
    colors = np.concatenate([tones, extra])
    assert len(colors) <= 256, len(colors)
    palette = Image.new("P", (1, 1))
    palette.putpalette(colors.ravel().tolist())
    return [Image.fromarray(a).quantize(palette=palette, dither=Image.Dither.NONE).convert("RGB") for a in frames]


def save(snapshot):
    frames = [im.resize((im.width * 2, im.height * 2), NN) for im in quantize(render(snapshot))]
    frames[0].save(OUT / "city.png", optimize=True)
    frames[0].save(
        OUT / "city.webp",
        save_all=True,
        append_images=frames[1:],
        duration=HOLD,
        loop=0,
        lossless=True,
        quality=80,
        method=4,
    )
