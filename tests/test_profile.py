"""Offline checks for the animated README and its daily refresh."""

import re
import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image, ImageSequence

from scripts import city, fetch, projects

ROOT = Path(__file__).resolve().parents[1]

ASSETS = ROOT / "assets"
README = (ROOT / "README.md").read_text(encoding="utf-8")


class AnimationTests(unittest.TestCase):
    def test_loops_and_stills(self):
        # WebP may merge adjacent identical frames, so compare total playback time.
        durations = {
            "hero": 4980,
            "link-repos": 4980,
            "link-stars": 4980,
            "link-source": 4980,
            "desk": 4000,
            "desk-narrow": 4000,
            "city": 5280,
        }
        for name, expected in durations.items():
            with (
                self.subTest(name=name),
                Image.open(ASSETS / f"{name}.webp") as loop,
                Image.open(ASSETS / f"{name}.png") as still,
            ):
                self.assertEqual(loop.size, still.size)
                self.assertEqual(loop.info["loop"], 0)
                elapsed = 0
                for frame in ImageSequence.Iterator(loop):
                    frame.load()
                    if not elapsed:
                        self.assertTrue(frame.convert("RGB").tobytes() == still.convert("RGB").tobytes())
                    elapsed += frame.info["duration"]
                self.assertEqual(elapsed, expected)

    def test_local_assets_and_metadata(self):
        refs = re.findall(r'(?:src|srcset)="([^"]+)"|!\[[^\]]*\]\(([^)]+)\)', README)
        paths = {html or markdown for html, markdown in refs}
        files = {path.relative_to(ROOT).as_posix() for path in ASSETS.rglob("*") if path.is_file()}
        self.assertEqual(paths, files - {"assets/projects/blank.png"})
        for path in files:
            with Image.open(ROOT / path) as image:
                self.assertFalse({"exif", "xmp", "icc_profile"} & image.info.keys())

    def test_navigation_and_motion_preferences(self):
        for tab in ("repositories", "stars"):
            self.assertIn(f'href="https://github.com/gatsu000?tab={tab}"', README)
        self.assertIn('href="https://github.com/gatsu000/gatsu000"><picture>', README)
        self.assertIn('(max-width: 680px)" srcset="assets/desk-narrow.webp"', README)
        self.assertEqual(README.count("(prefers-reduced-motion: reduce)"), 7)


class RefreshTests(unittest.TestCase):
    def setUp(self):
        start = date(2024, 1, 1)
        self.days = [{"date": (start + timedelta(days=i)).isoformat(), "contributionCount": i % 5} for i in range(366)]
        self.calendar = {
            "weeks": [{"contributionDays": self.days}],
        }

    def test_windows_match_contributions(self):
        snapshot = fetch.validate(self.calendar)
        _, windows, _, _ = city.draw(snapshot["counts"], date.fromisoformat(snapshot["start"]), 224)
        self.assertEqual(len(windows), snapshot["total"])

    def test_invalid_calendars_fail(self):
        for key, bad in [("date", self.days[0]["date"]), ("contributionCount", True), ("contributionCount", -1)]:
            with self.subTest(key=key), patch.dict(self.days[1], {key: bad}), self.assertRaises(ValueError):
                fetch.validate(self.calendar)
        with (
            patch.dict(self.calendar, {"weeks": [{"contributionDays": self.days[:364]}]}),
            self.assertRaises(ValueError),
        ):
            fetch.validate(self.calendar)

    def test_city_total_uses_only_the_displayed_days(self):
        # The API summary and the displayed daily counts can disagree.
        calendar = {**self.calendar, "totalContributions": sum(i % 5 for i in range(366)) + 2}
        snapshot = fetch.validate(calendar)
        self.assertEqual(snapshot["total"], sum(snapshot["counts"]))

    def test_missing_duplicate_and_reversed_markers_fail(self):
        start, end = "<!-- lab:start -->", "<!-- lab:end -->"
        for text in ("", end + start, start + start + end, start + end + end):
            with self.assertRaises(ValueError):
                projects.section(text, "lab", "")

    def test_cards_follow_public_projects(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            cards = root / "assets/projects"
            cards.mkdir(parents=True)
            (cards / "blank.png").write_bytes((ASSETS / "projects/blank.png").read_bytes())
            readme = root / "README.md"
            readme.write_text(README, encoding="utf-8")
            with patch.multiple(projects, ROOT=root, OUT=root / "assets", CARDS=cards):
                snapshot = fetch.validate(self.calendar)
                projects.refresh(snapshot, ["Sample"])
                self.assertTrue((cards / "repo-Sample.png").is_file())
                self.assertIn("gatsu000/Sample", readme.read_text(encoding="utf-8"))
                projects.refresh(snapshot, [])
                self.assertFalse((cards / "repo-Sample.png").exists())
                self.assertNotIn("gatsu000/Sample", readme.read_text(encoding="utf-8"))
                self.assertTrue((cards / "blank.png").is_file())
