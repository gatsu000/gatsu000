# Gatsu’s homepage artwork

The chrome wordmark, bitmap font, CRT and cat, window controls, eight 88×31 buttons, navigation icons, status strip, floppy disk, calendar and sign-off are original pixel artwork. The lettering is defined in `scripts/build.py`. No external font files or font licenses are required.

The banner uses a cropped, blue and black Bayer dither of [Yakitori alley, Shinjuku-ku, Japan](https://commons.wikimedia.org/wiki/File:Yakitori_alley,_Shinjuku-ku,_Japan_(Unsplash).jpg), released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Only the derived GIF and reduced-motion PNG are distributed.

## Rebuilding

Use Python 3.14 and install the packages with `python -m pip install -r requirements.txt`.

- Save the 1280×853 Commons image as `research/img/alley.jpg`. Run `python scripts/build.py static` to draw the banner, controls, status, identity window and sign-off. Narrow layouts switch at 680 CSS pixels.
- Set `GITHUB_TOKEN` in the environment and run `python scripts/fetch.py` for a fresh calendar. The snapshot in `data/github.json` contains the start date, daily counts in date order and total contributions.
- Run `python scripts/build.py activity` to draw the calendar from that snapshot. Each column begins on Sunday. The small ticks mark the start of each month. Dark blue means no contributions. Green intensities begin at 1, 4, 10 and 24 contributions per day.
- Run `python scripts/build.py` to rebuild both static artwork and the calendar.
- Run `python scripts/projects.py` with an authenticated GitHub CLI. It lists public non-fork repositories, draws one linked card per repository and removes obsolete cards from `assets/projects/`. It also refreshes the activity totals. Keep both pairs of `lab` and `signal` markers in the README.

The daily workflow needs no photograph. It commits changes to the snapshot, calendar, project cards and README together. GitHub can return different totals to the account owner and workflow token because private activity visibility varies.
