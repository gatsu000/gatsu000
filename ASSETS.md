# Gatsu's homepage artwork

Every picture is original and generated from the scripts in this repository. No photographs, stock models, font files or image generators are used. The cartridge labels are redrawn pixel versions of each project's symbol, and those marks belong to their owners.

| Picture | Source |
|---|---|
| `hero`, `link-repos`, `link-stars`, `link-source` | `art/hero.py`, one scene cut into four tiles |
| `desk`, `desk-narrow` | `art/desk.py`, with labels from `art/labels.py`. The narrow layout is used up to 680 CSS pixels |
| `making` | `art/making.py`, the first hero frame as wireframe, clay, render and palette |
| `projects/blank` | `art/floppy.py` |
| `city` | `scripts/city.py`, refreshed daily |

All WebP files except the making-of still are animated. The matching `.png` files are shown to visitors who prefer reduced motion.

## How it works

- `art/kit.py` holds the shared Blender parts. `art/tubes.py` draws what the monitors show, using the bitmap font in `scripts/pixel.py`.
- Scenes render at 600 pixels wide. `art/grade.py` adds the sky, the moon and the glow, then applies an ordered dither to a 25-color palette shared by the scenes. `art/pack.py` writes the final files at double size.
- `scripts/fetch.py` validates consecutive dates and nonnegative counts in memory. The displayed total is the sum of the days drawn in the city. `scripts/city.py` turns each active day into a building with one window per contribution. Weeks run left to right. Sunday is the back row and Saturday stands on the quay.
- `scripts/projects.py` draws a card for each public repository other than this one, and rewrites the README between the `lab` and `signal` markers.

## Rebuilding

Use Python 3.14 and run `python -m pip install -r requirements.txt`.

- Daily update: the main branch workflow runs `python -m scripts.refresh` with the repository token in `GH_TOKEN`. It publishes only the README, city and public project cards. The calendar never lands on disk.
- 3D scenes: `art/build.sh`. This needs Blender 5.2 and an NVIDIA GPU with OptiX.

Run `python -m unittest discover -s tests -v` offline. The tests use synthetic calendar data. Only the scheduled or main branch refresh needs GitHub access.

The city shows daily counts visible to the workflow token. GitHub may include anonymized private activity if the account makes those counts public. Use the workflow to publish the city, since a personal token could see additional contributions.
