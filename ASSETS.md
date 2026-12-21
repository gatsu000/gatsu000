# Gatsu’s homepage artwork

The chrome wordmark, bitmap font, CRT and cat, window controls, eight 88×31 buttons, calendar and date counter are original pixel artwork. The lettering is defined in `scripts/build.py`. No external font files or font licenses are required.

The banner uses a cropped, blue and black Bayer dither of [Yakitori alley, Shinjuku-ku, Japan](https://commons.wikimedia.org/wiki/File:Yakitori_alley,_Shinjuku-ku,_Japan_(Unsplash).jpg), released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Only the derived GIF and reduced-motion PNG are distributed.

## Rebuilding

Use Python 3.14 and install the pinned packages with `python -m pip install -r requirements.txt`.

- For the static artwork, save the 1280×853 Commons image as `research/img/alley.jpg`. Run `python scripts/build.py static` to draw the two banners and identity window.
- For fresh counts, set `GITHUB_TOKEN` in the environment and run `python scripts/fetch.py`. The local snapshot in `data/github.json` contains the start date, daily counts in date order and total contributions.
- Run `python scripts/build.py activity` to draw the activity panel from that snapshot. This step needs no photograph.
- Run `python scripts/build.py` to rebuild all artwork.

## Activity

Each column begins on Sunday. Dark blue means no contributions. Green intensities begin at 1, 4, 10 and 24 contributions per day. The counter shows the year Gatsu joined GitHub.

The daily workflow publishes only a changed activity image. The checked-in snapshot remains a reference for local builds. GitHub can return different totals to the account owner and to the workflow token because private activity visibility varies.
