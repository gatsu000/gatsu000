"""Grade rendered frames and write the shipped animations and stills."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from grade import Sky, composite, dither, to_image
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "assets"
CUT = 482  # The hero ends here. The link monitors sit below.


def shade(job):
    path, t, sky = job
    im = Image.open(path)
    return composite(path, Sky(*im.size) if sky else None, t)


def settle(frames, limit=9):
    """Hold a pixel until it really changes, so render noise does not shimmer."""
    held = frames[0].copy()
    result = [held.copy()]
    for frame in frames[1:]:
        moved = np.abs(frame - held).max(-1) > limit
        held[moved] = frame[moved]
        result.append(held.copy())
    return result


def write(name, frames, still, hold):
    big = [
        to_image(f).convert("RGB").resize((f.shape[1] * 2, f.shape[0] * 2), Image.Resampling.NEAREST) for f in frames
    ]
    big[still].quantize(64, dither=Image.Dither.NONE).save(OUT / f"{name}.png", optimize=True)
    big[0].save(
        OUT / f"{name}.webp",
        save_all=True,
        append_images=big[1:],
        duration=hold,
        loop=0,
        lossless=True,
        quality=90,
        method=4,
    )
    print(
        name,
        big[0].size,
        (OUT / f"{name}.webp").stat().st_size // 1024,
        "KB",
        (OUT / f"{name}.png").stat().st_size // 1024,
        "KB",
    )


def save(job):
    write(*job)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scene", choices=["hero", "desk", "desk-narrow"])
    parser.add_argument("frames")
    args = parser.parse_args()
    paths = sorted(Path(args.frames).glob("[0-9]*.png"))
    with ProcessPoolExecutor(6) as pool:
        colors = list(pool.map(shade, [(p, i / len(paths), args.scene == "hero") for i, p in enumerate(paths)]))
        index = list(pool.map(dither, settle(colors)))
        if args.scene != "hero":
            write(args.scene, index, 0, 100)
            return
        jobs = [("hero", [f[:CUT] for f in index], 0, 83)]
        for i, name in enumerate(("repos", "stars", "source")):
            jobs.append((f"link-{name}", [f[CUT:, i * 200 : (i + 1) * 200] for f in index], 0, 83))
        list(pool.map(save, jobs))


if __name__ == "__main__":
    main()
