"""Sky, bloom and palette dither for the rendered frames."""

import sys

import numpy as np
from PIL import Image, ImageColor, ImageFilter

# Avatar palette, extended with the in-between tones a night scene needs.
TONES = [
    "#000006", "#03031c", "#07083a", "#0a0b5e", "#0b0c86", "#0D0EB0", "#1f27b8", "#323FBC",
    "#4a59bb", "#6170b6", "#7885B1", "#9aa4c4", "#C8C8D8", "#e2e5f0", "#F5F7FF",
    "#04200c", "#0f4a14", "#2b8a1c", "#55C22A", "#a4f07a",
    "#2a0820", "#6a1230", "#a01f2c", "#C8302C", "#f0806a",
]  # fmt: skip
PALETTE = np.array([ImageColor.getrgb(c) for c in TONES], dtype=np.float32)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16 - 0.47


def value_noise(shape, cells, rng, wrap_x=False):
    """Smooth noise. With wrap_x it tiles horizontally."""
    h, w = shape
    gy, gx = cells
    grid = rng.random((gy + 1, gx + 1))
    if wrap_x:
        grid[:, -1] = grid[:, 0]
    y, x = np.linspace(0, gy, h, endpoint=False), np.linspace(0, gx, w, endpoint=False)
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = grid[yi][:, xi], grid[yi][:, xi + 1]
    c, d = grid[yi + 1][:, xi], grid[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fractal(shape, cells, rng, octaves=5, wrap_x=False):
    total, weight = 0, 0
    for k in range(octaves):
        total = total + value_noise(shape, (cells[0] * 2**k, cells[1] * 2**k), rng, wrap_x) / 2**k
        weight += 1 / 2**k
    return total / weight


def ramp(values, stops):
    xs = [s[0] for s in stops]
    cols = np.array([ImageColor.getrgb(s[1]) for s in stops], dtype=np.float32)
    return np.stack([np.interp(values, xs, cols[:, i]) for i in range(3)], -1)


class Sky:
    def __init__(self, w, h, moon=(318, 186, 146), horizon=400):
        rng = np.random.default_rng(4)
        self.w, self.h = w, h
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.base = ramp(
            yy / horizon,
            [(0, "#020216"), (0.35, "#06073a"), (0.7, "#0b0c80"), (0.92, "#1a20b4"), (1, "#2a35bb"), (1.3, "#0a0b50")],
        )
        cx, cy, r = moon
        d = np.hypot(xx - cx, yy - cy)
        self.disc = np.clip(r - d + 0.5, 0, 1)
        nx, ny = (xx - cx) / r, (yy - cy) / r
        nz = np.sqrt(np.clip(1 - nx**2 - ny**2, 0, 1))
        maria = fractal((h, w), (5, 6), rng)
        fine = fractal((h, w), (26, 30), rng, 3)
        tone = (
            0.80 + 0.16 * nz - 1.35 * np.clip(maria - 0.50, 0, 0.3) + 0.22 * (fine - 0.5) - 0.10 * nx + 0.10 * ny * -1
        )
        for _ in range(26):
            a, q = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(0, 0.9))
            px, py, size = cx + q * r * np.cos(a), cy + q * r * np.sin(a), rng.uniform(2, 9) * (1 - 0.4 * q)
            ring = np.hypot(xx - px, yy - py) / size
            tone += 0.05 * np.exp(-((ring - 1) ** 2) * 14) * (0.6 - (yy - py) / size) - 0.06 * (ring < 0.85)
        self.moon = ramp(
            tone, [(0.25, "#4a59bb"), (0.5, "#7885B1"), (0.7, "#a8b0cc"), (0.85, "#dcdfec"), (1, "#F5F7FF")]
        )
        self.halo = np.exp(-np.clip(d - r, 0, None) / 52) * (d >= r - 1)
        count = 230
        self.stars = np.stack([rng.integers(0, w, count), (rng.random(count) ** 1.3 * horizon * 0.85).astype(int)], 1)
        self.phase = rng.random(count)
        self.power = rng.random(count) ** 2.5
        self.clouds = []
        for cells, lo, height, span, speed in (((7, 7), 0.47, 262, 60, 1), ((9, 10), 0.44, 322, 52, -1)):
            field = fractal((h, w * 2), cells, rng, 5, wrap_x=True)
            band = np.exp(-(((yy[:, :1] - height) / span) ** 2))
            self.clouds.append((field, lo, band, speed))

    def frame(self, t):
        im = self.base.copy()
        halo = self.halo[..., None]
        im = im * (1 - 0.62 * halo) + np.array([72, 88, 205]) * 0.62 * halo
        for (x, y), phase, power in zip(self.stars, self.phase, self.power):
            if self.disc[y, x] == 0:
                glow = power * (0.62 + 0.38 * np.sin(2 * np.pi * (t * (1 + int(phase * 3)) + phase)))
                im[y, x] += np.array([200, 210, 235]) * np.clip(glow + 0.12, 0, 1)
        disc = self.disc[..., None]
        im = im * (1 - disc) + self.moon * disc
        for field, lo, band, speed in self.clouds:
            # Two drifting copies trade places so the loop has no jump.
            cover = 0
            for part in (t, (t + 0.5) % 1):
                moved = np.roll(field, int(round(part * 46 * speed + 300 * (part is not t))), 1)[:, : self.w]
                seen = np.clip((moved - lo + 0.10 * (band - 1)) * 5.5, 0, 1) * band
                cover = cover + seen * np.sin(np.pi * part) ** 2
            lit = np.clip(0.18 + 0.75 * self.halo + 0.6 * self.disc, 0, 1)[..., None]
            shade = np.array([14, 15, 92]) * (1 - lit) + np.array([70, 84, 184]) * lit
            im = im * (1 - 0.88 * cover[..., None]) + shade * 0.88 * cover[..., None]
        return im


def bloom(rgb, amount=0.55, cut=150):
    bright = np.clip(rgb - cut, 0, None) * (255 / (255 - cut))
    im = Image.fromarray(np.clip(bright, 0, 255).astype("uint8"))
    glow = sum(
        np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) * k
        for r, k in ((2, 0.35), (7, 0.4), (18, 0.45))
    )
    return 255 - (255 - rgb) * (1 - np.clip(glow * amount, 0, 255) / 255)


def dither(rgb, spread=26):
    """Ordered dither to the palette, weighted for perceived difference."""
    h, w, _ = rgb.shape
    pattern = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * spread
    x = np.clip(rgb + pattern, 0, 255).reshape(-1, 3)
    weight = np.array([0.55, 0.80, 0.42], dtype=np.float32)
    best, score = np.zeros(len(x), np.uint8), np.full(len(x), np.inf, np.float32)
    flat = rgb.reshape(-1, 3)
    # Keep neutral shadows from borrowing the green and red accents.
    cast = {"green": flat[:, 1] < flat[:, 2] * 1.05 + 4, "red": flat[:, 0] < flat[:, 2] * 1.05 + 4}
    for i, color in enumerate(PALETTE):
        dist = (((x - color) * weight) ** 2).sum(1)
        if i >= 15:
            dist = np.where(cast["green" if i < 20 else "red"], np.inf, dist)
        nearer = dist < score
        best[nearer], score[nearer] = i, dist[nearer]
    return best.reshape(h, w)


def to_image(index):
    im = Image.fromarray(index)
    im.putpalette(PALETTE.astype("uint8").ravel().tolist())
    return im


def composite(path, sky=None, t=0.0, amount=0.55):
    src = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)
    alpha = src[..., 3:] / 255
    rgb = bloom(src[..., :3] * alpha, amount)
    if sky is not None:
        # Screen the scene glow over the sky so the moon never washes the steel.
        back = sky.frame(t)
        rgb = rgb * alpha + (255 - (255 - back) * (1 - rgb / 255)) * (1 - alpha)
    return rgb


if __name__ == "__main__":
    # Flat pictures keep their own backdrop and their native size.
    to_image(dither(composite(sys.argv[1]))).save(sys.argv[2], optimize=True)
