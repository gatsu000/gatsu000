"""Build the complete set of local README images."""

from pathlib import Path

from PIL import Image

from . import moonrise, rooftop


def enlarge(image: Image.Image) -> Image.Image:
    return image.resize((image.width * 2, image.height * 2), Image.Resampling.NEAREST)


def build(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    scene = rooftop.background()
    frames = [enlarge(rooftop.animate(scene, i)) for i in range(rooftop.FRAMES)]
    frames[0].save(output / "rooftop.png", optimize=True)
    frames[0].save(
        output / "rooftop.webp",
        save_all=True,
        append_images=frames[1:],
        lossless=True,
        duration=125,
        loop=0,
        method=6,
    )
    enlarge(moonrise.render()).save(output / "moonrise.png", optimize=True)
