"""Refresh the public repository cards and both generated README sections."""

import json
import re
import subprocess
from textwrap import wrap

from build import OUT, ROOT, B, C, D, G, K, N, P, V, W, bevel, box, label, save, spark
from PIL import Image, ImageDraw

OWNER = "gatsu000"
CARDS = OUT / "projects"


def repositories():
    result = subprocess.run(
        [
            "gh",
            "api",
            "--paginate",
            f"users/{OWNER}/repos?type=owner&per_page=100",
            "--jq",
            f'.[] | select(.visibility == "public" and .private == false and .fork == false and .owner.login == "{OWNER}") | .name',
        ],
        text=True,
        check=True,
        stdout=subprocess.PIPE,
    )
    names = set(result.stdout.splitlines())
    if OWNER not in names or not all(re.fullmatch(r"[A-Za-z0-9._-]{1,100}", name) for name in names):
        raise ValueError("Unexpected public repository list")
    return sorted(names, key=lambda name: (name != OWNER, name.lower()))


def card(name):
    lines = wrap(f"{OWNER}/{name}", width=22, break_on_hyphens=False)
    im = Image.new("RGB", (600, 128 + 32 * (len(lines) - 1)))
    bevel(im, 0, 0, *im.size, V, W, K)
    bevel(im, 6, 6, 588, im.height - 12, N, D, W)
    # Perspective grid behind a labeled floppy disk.
    grid = Image.new("RGB", (584, 25), N)
    draw = ImageDraw.Draw(grid)
    for x in range(-120, 840, 40):
        draw.line((x, 24, 292 + (x - 292) // 2, 0), C)
    for y in (0, 4, 11, 21):
        box(grid, 0, y, 584, 1, C)
    im.paste(grid, (8, im.height - 33))
    draw = ImageDraw.Draw(im)
    draw.polygon([(26, 20), (98, 20), (112, 34), (112, 107), (26, 107)], fill=B, outline=P, width=2)
    box(im, 40, 22, 52, 30, V)
    box(im, 72, 23, 13, 24, N)
    bevel(im, 35, 61, 68, 44, W, P, K)
    box(im, 37, 63, 64, 8, G)
    for y in (78, 86, 94):
        box(im, 43, y, 51, 3, P)
    spark(im, 112, 30, 8, W)
    title = "Profile engine" if name == OWNER else "Public repository"
    label(im, 137, 23, title, W, 4)
    for i, line in enumerate(lines):
        label(im, 137, 63 + i * 32, line, G, 3)
    bevel(im, 534, 24, 41, 41, V, W, K)
    draw.line((545, 53, 562, 36), N, width=4)
    box(im, 547, 34, 18, 4, N)
    box(im, 561, 34, 4, 18, N)
    save(im, f"projects/repo-{name}")
    return (
        f"[![{title} · {OWNER}/{name}](assets/projects/repo-{name}.png)](https://github.com/{OWNER}/{name})"
    )


def section(text, name, content):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(end) < text.index(start):
        raise ValueError(f"Expected one ordered pair of {name} markers")
    return text.split(start)[0] + start + "\n\n" + content + "\n\n" + end + text.split(end)[1]


def refresh():
    names = repositories()
    snapshot = json.loads((ROOT / "data/github.json").read_text())
    counts = snapshot["counts"]
    assert sum(counts) == snapshot["total"] and 365 <= len(counts) <= 367
    active = sum(n > 0 for n in counts)
    signal = f"<sub><strong>{snapshot['total']:,}</strong> contributions · <strong>{active}</strong> active days</sub>"
    readme = ROOT / "README.md"
    text = section(readme.read_text(), "signal", signal)
    CARDS.mkdir(exist_ok=True)
    text = section(text, "lab", "\n\n".join(card(name) for name in names))
    readme.write_text(text)
    for path in CARDS.glob("repo-*.png"):
        if path.stem.removeprefix("repo-") not in names:
            path.unlink()


if __name__ == "__main__":
    refresh()
