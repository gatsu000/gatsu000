# Gatsu's homepage artwork

Every picture is original and generated from the scripts in this repository. No photographs, stock models, font files or image generators are used. The cartridge labels are redrawn pixel versions of each project's symbol, and those marks belong to their owners.

| Picture | Source |
|---|---|
| `hero`, `link-repos`, `link-stars`, `link-source` | `art/hero.py`, one scene cut into four tiles |
| `desk`, `desk-narrow` | `art/desk.py`, with labels from `art/labels.py`. The narrow layout is used up to 680 CSS pixels |
| `making` | `art/making.py`, the first hero frame as wireframe, clay, render and palette |
| `projects/blank` | `art/floppy.py` |
| `city` | `scripts/city.py`, refreshed daily |

The `.webp` files are animated. The matching `.png` files are shown to visitors who prefer reduced motion.

## How it works

- `art/kit.py` holds the shared Blender parts. `art/tubes.py` draws what the monitors show, using the bitmap font in `scripts/pixel.py`.
- Scenes render at 600 pixels wide. `art/grade.py` adds the sky, the moon and the glow, then applies an ordered dither to a 25-color palette based on the profile picture. `art/pack.py` writes the final files at double size.
- `scripts/fetch.py` stores daily contribution totals in `data/github.json`. `scripts/city.py` turns each active day into a building with one window per contribution. Weeks run left to right. Sunday is the back row and Saturday stands on the quay.
- `scripts/projects.py` draws a card for each public repository other than this one, and rewrites the README between the `lab` and `signal` markers.

## Rebuilding

Use Python 3.14 and run `python -m pip install -r requirements.txt`.

- City: `python scripts/city.py`. Set `GITHUB_TOKEN` and run `python scripts/fetch.py` first for fresh totals.
- 3D scenes: `art/build.sh`. This needs Blender 5.2 and an NVIDIA GPU with OptiX.

GitHub can report different totals to the account owner and to the workflow token, because the visibility of private activity varies.
