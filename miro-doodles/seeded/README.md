# Miró Bézier Doodle · Seeded Python edition

This earlier edition recreates the drawing method in Douglas C. Youvan’s
Mathematica video [Computer Emulation of Joan Miró 1](https://www.youtube.com/watch?v=UAfjVtFcBls).
It uses a nonnegative integer seed to place cubic Bézier strokes, colored forms,
starbursts, dots and eyes. Keep the seed and settings to reproduce a composition.
The default seed is 17.

## Open the interactive window

Use Python 3.11 or newer. The window needs a desktop and a Matplotlib GUI
backend such as TkAgg. The command-line exports below also work without a display.

### Windows

Double-click `RUN_WINDOWS.bat` in this folder. It uses the Python launcher
(`py -3`) to create a local environment, upgrades pip, installs the dependencies
and starts the generator.

To run commands yourself, open Command Prompt in this folder and enter the
following commands.

```bat
py -3 -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python miro_doodle.py --interactive
```

### macOS or Linux

Open a terminal in this folder.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python miro_doodle.py --interactive
```

Enter a seed and press **Enter**, or choose **New seed**. Use the sliders to
change complexity, curve and shape counts, line width and motion. **Regenerate**
restarts the composition with the current settings.

**Save PNG** writes a 3840 × 2160 still. **Save MP4** writes a ten-second
1920 × 1080 video at 30 fps. Both buttons save in the working directory and
reuse the same filename for a given seed. Rename an export to keep it before
saving a variation.

## Export from the command line

With the environment activated, run any of these commands in this folder.
For a headless session, skip the interactive command during setup.

Create a still image.

```sh
python miro_doodle.py --mode static --seed 17 --width 1920 --height 1080 --output miro_17.png
```

Create a short looping GIF. Matplotlib installs Pillow for GIF export.

```sh
python miro_doodle.py --mode animate --seed 17 --width 640 --height 360 --seconds 1 --fps 8 --output miro_17.gif
```

For MP4, install FFmpeg with the `libx264` encoder and make sure `ffmpeg` is
on your `PATH`. Use even pixel dimensions for H.264 output.

```sh
python miro_doodle.py --mode animate --seed 17 --width 640 --height 360 --seconds 1 --fps 8 --output miro_17.mp4
```

Run `python miro_doodle.py --help` for the full list of settings.

## How the loop works

Each stroke follows a cubic Bézier curve with four control points.

$$
B(t) = (1-t)^3 P_0 + 3(1-t)^2 t P_1 + 3(1-t)t^2 P_2 + t^3 P_3,
\qquad 0 \leq t \leq 1.
$$

The program joins segments to make closed colored forms. During animation
it moves control points with periodic sine waves. The final frame stops one
step short of a full cycle so the first frame completes the loop on replay.

## License

Copyright (c) 2026 Douglas C. Youvan. See the [MIT license](LICENSE).
