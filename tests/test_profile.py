"""Check the published artwork against a fresh offline render."""

import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageSequence

from art import build

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


class ArtworkTests(unittest.TestCase):
    def assert_pixels_equal(self, actual: Image.Image, expected: Image.Image) -> None:
        self.assertEqual(actual.size, expected.size)
        self.assertEqual(actual.mode, expected.mode)
        self.assertTrue(
            actual.tobytes() == expected.tobytes(), "Rebuild with python -m art"
        )

    def test_render_matches_published_frames(self) -> None:
        with TemporaryDirectory() as directory:
            rebuilt = Path(directory)
            build(rebuilt)
            self.assertEqual(
                {p.name for p in ASSETS.iterdir()}, {p.name for p in rebuilt.iterdir()}
            )
            for path in sorted(ASSETS.iterdir()):
                with (
                    Image.open(path) as published,
                    Image.open(rebuilt / path.name) as fresh,
                ):
                    pairs = zip(
                        ImageSequence.Iterator(published),
                        ImageSequence.Iterator(fresh),
                        strict=True,
                    )
                    for index, (actual, expected) in enumerate(pairs):
                        with self.subTest(asset=path.name, frame=index):
                            self.assert_pixels_equal(actual, expected)
                            self.assertFalse(
                                published.info.keys()
                                - {"loop", "background", "duration", "timestamp"}
                            )

    def test_motion_and_still_agree(self) -> None:
        with (
            Image.open(ASSETS / "rooftop.webp") as loop,
            Image.open(ASSETS / "rooftop.png") as still,
        ):
            self.assertEqual(loop.info["loop"], 0)
            self.assert_pixels_equal(loop.convert("RGB"), still)
            durations = []
            for frame in ImageSequence.Iterator(loop):
                frame.load()
                durations.append(frame.info["duration"])
            self.assertEqual(durations, [125] * 48)

    def test_readme_uses_only_local_artwork(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        sources = re.findall(r"""(?:src|srcset)\s*=\s*["']?([^"'>\s]+)""", readme)
        self.assertCountEqual(sources, [f"assets/{p.name}" for p in ASSETS.iterdir()])
        self.assertIn(
            'media="(prefers-reduced-motion: reduce)" srcset="assets/rooftop.png"',
            readme,
        )
        for tag in re.findall(r"<img\b[^>]*>", readme):
            self.assertRegex(tag, r'alt="[^"]+"')
        self.assertNotIn("![", readme, "Use local img elements with alternative text")


if __name__ == "__main__":
    unittest.main()
