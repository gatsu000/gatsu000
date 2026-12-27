# Drawing the two scenes

Run these commands from the repository root with Python 3.14 and an active virtual environment.

```sh
python -m pip install -r requirements.txt
python -m art
python -m unittest discover -s tests -v
```

After installation the renderer runs offline. The only inputs are the drawing instructions and fixed random seeds in this directory. It reads no account data, dates, environment variables or local fonts.

- [sky.py](sky.py) draws the dithered sky and the moon shared by both illustrations.
- [rooftop.py](rooftop.py) draws the skyline and lettering once. Each frame gets a fresh copy of that background for the scarf, stars and meteor.
- [moonrise.py](moonrise.py) mirrors the distant mountains across the shoreline, then displaces short strips of the reflection to suggest ripples.
- [The image exporter](__init__.py) doubles the pixel grid without smoothing. The 48 lossless WebP frames loop every six seconds. The reduced-motion PNG is the first frame.

Commit changed artwork alongside its source. The tests rebuild into a temporary directory and compare decoded pixels and frame timing, so compression differences between platforms are harmless. CI has read-only repository access.
