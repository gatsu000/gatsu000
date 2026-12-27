"""Slice one hero frame into its stages: mesh, clay, render and palette."""

import sys
from pathlib import Path

import numpy as np
from grade import Sky, composite, dither, to_image
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "assets"


def main(folder, box=(0, 150, 600, 420)):
    folder = Path(folder)
    size = Image.open(folder / "final.png").size
    big = (size[0] * 2, size[1] * 2)
    final = to_image(dither(composite(folder / "final.png", Sky(*size)))).convert("RGB")
    ground = {"wire": "#02031a", "clay": "#8d90a0", "raw": "#0b0c4a"}
    stages = []
    for name, color in ground.items():
        im = Image.open(folder / f"{name}.png").convert("RGBA").resize(big, Image.Resampling.LANCZOS)
        back = Image.new("RGBA", big, color)
        back.alpha_composite(im)
        stages.append(back.convert("RGB"))
    stages.append(final.resize(big, Image.Resampling.NEAREST))
    x0, y0, x1, y1 = (2 * v for v in box)
    w, h = x1 - x0, y1 - y0
    result = stages[0].crop((x0, y0, x1, y1))
    lean = 70
    for i, stage in enumerate(stages[1:], 1):
        mask = Image.new("L", (w, h))
        edge = [340, 560, 790][i - 1]
        ImageDraw.Draw(mask).polygon([(edge + lean, 0), (w, 0), (w, h), (edge - lean, h)], 255)
        result.paste(stage.crop((x0, y0, x1, y1)), (0, 0), mask)
        ImageDraw.Draw(result).line([(edge + lean, 0), (edge - lean, h)], "#F5F7FF", 5)
    result.save(OUT / "making.webp", quality=88, method=6)
    return np.asarray(result).shape


if __name__ == "__main__":
    print(main(sys.argv[1]))
