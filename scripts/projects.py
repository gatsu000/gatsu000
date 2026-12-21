"""Refresh the public repository cards and both generated README sections."""

import json
import re
import subprocess
from textwrap import wrap

from PIL import Image
from pixel import NN, OUT, ROOT, K, W, label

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
    return sorted(names - {OWNER}, key=str.lower)


def card(name):
    """A floppy from the desk with the repository name beside it."""
    lines = wrap(name, width=20, break_on_hyphens=False)
    im = Image.open(OUT / "projects/blank.png").convert("RGB")
    top = im.height // 2 - 14 * len(lines)
    for i, line in enumerate(lines[:4]):
        label(im, 212, top + 2 + 30 * i, line, K, 3, bold=1)
        label(im, 210, top + 30 * i, line, W, 3, bold=1)
    path = f"projects/repo-{name}.png"
    im.resize((im.width * 2, im.height * 2), NN).save(OUT / path, optimize=True)
    return f"[![{name}](assets/{path})](https://github.com/{OWNER}/{name})"


def section(text, name, content):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(end) < text.index(start):
        raise ValueError(f"Expected one ordered pair of {name} markers")
    return text.split(start)[0] + start + "\n\n" + (content + "\n\n" if content else "") + end + text.split(end)[1]


def refresh():
    names = repositories()
    snapshot = json.loads((ROOT / "data/github.json").read_text())
    counts = snapshot["counts"]
    assert sum(counts) == snapshot["total"] and 365 <= len(counts) <= 367
    active = sum(n > 0 for n in counts)
    signal = (
        f"Every lit window is one contribution. Busier days grow taller towers, "
        f"and **{active}** days of the past year had the lights on."
    )
    readme = ROOT / "README.md"
    text = section(readme.read_text(), "signal", signal)
    text = section(text, "lab", "\n\n".join(card(name) for name in names))
    readme.write_text(text)
    for path in CARDS.glob("repo-*.png"):
        if path.stem.removeprefix("repo-") not in names:
            path.unlink()


if __name__ == "__main__":
    refresh()
