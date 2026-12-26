#!/usr/bin/env python3
"""
Miró Bézier Doodle Generator
============================

A seeded generative-art program inspired by the mechanism described in
"Computer Emulation of Joan Miró 1": random numbers, cubic Bézier geometry,
a restricted high-contrast palette, and animated parameter variation.

Modes
-----
Interactive:
    python miro_doodle.py --interactive

Static PNG:
    python miro_doodle.py --mode static --seed 17 --output miro.png --width 3840 --height 2160

MP4 animation:
    python miro_doodle.py --mode animate --seed 17 --output miro.mp4 --seconds 10 --fps 30

Controls in the interactive window:
    New seed | Regenerate | Save PNG | Save MP4
    sliders for complexity, curve count, shape count, line width, and motion
"""

from __future__ import annotations

import argparse
import colorsys
import math
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Iterable, Sequence

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, FFMpegWriter, PillowWriter
from matplotlib.patches import Circle, Ellipse, PathPatch, Polygon
from matplotlib.path import Path as MplPath
from matplotlib.widgets import Button, Slider, TextBox


# A compact Miró-like palette: strong primaries, black, and warm paper.
PALETTE = {
    "paper": "#E8DFC8",
    "black": "#111111",
    "red": "#E53420",
    "blue": "#1E57B7",
    "yellow": "#F2C40E",
    "green": "#719B32",
    "white": "#F5F0E4",
    "orange": "#E97816",
}


@dataclass(frozen=True)
class Parameters:
    seed: int = 17
    complexity: float = 0.62
    curve_count: int = 13
    shape_count: int = 10
    line_width: float = 3.0
    motion: float = 0.55
    background: str = PALETTE["paper"]


@dataclass
class WavyCurve:
    points: np.ndarray          # shape (4, 2), cubic Bézier control points
    wobble: np.ndarray          # shape (4, 2)
    phase: np.ndarray           # shape (4, 2)
    linewidth: float
    color: str
    alpha: float = 1.0


@dataclass
class Blob:
    vertices: np.ndarray        # Bézier path vertices
    codes: np.ndarray
    wobble: np.ndarray
    phase: np.ndarray
    facecolor: str
    edgecolor: str
    linewidth: float
    alpha: float = 1.0


@dataclass
class Dot:
    center: np.ndarray
    radius: float
    wobble: np.ndarray
    phase: np.ndarray
    facecolor: str
    edgecolor: str
    linewidth: float


@dataclass
class Star:
    center: np.ndarray
    rays: np.ndarray
    phase: float
    linewidth: float


@dataclass
class Eye:
    center: np.ndarray
    angle: float
    width: float
    height: float
    wobble: np.ndarray
    phase: np.ndarray
    iris_color: str


@dataclass
class Composition:
    params: Parameters
    curves: list[WavyCurve]
    blobs: list[Blob]
    dots: list[Dot]
    stars: list[Star]
    eyes: list[Eye]
    accents: list[tuple[np.ndarray, np.ndarray, str]]


def cubic_bezier(control: np.ndarray, samples: int = 100) -> np.ndarray:
    """Evaluate a cubic Bézier curve from four 2D control points."""
    t = np.linspace(0.0, 1.0, samples)[:, None]
    omt = 1.0 - t
    return (
        omt**3 * control[0]
        + 3.0 * omt**2 * t * control[1]
        + 3.0 * omt * t**2 * control[2]
        + t**3 * control[3]
    )


def _closed_blob_path(
    rng: np.random.Generator,
    center: np.ndarray,
    radius: float,
    lobes: int,
    eccentricity: float,
    rotation: float,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Build a closed organic shape as chained cubic Bézier segments.
    Each knot gets tangent handles derived from neighboring knots.
    """
    angles = np.linspace(0.0, 2.0 * np.pi, lobes, endpoint=False) + rotation
    local_r = radius * rng.uniform(0.60, 1.28, size=lobes)
    x = local_r * np.cos(angles)
    y = local_r * eccentricity * np.sin(angles)
    knots = np.column_stack([x, y]) + center

    verts: list[np.ndarray] = [knots[0]]
    codes: list[int] = [MplPath.MOVETO]

    tension = rng.uniform(0.18, 0.34)
    for i in range(lobes):
        p_prev = knots[(i - 1) % lobes]
        p0 = knots[i]
        p1 = knots[(i + 1) % lobes]
        p_next = knots[(i + 2) % lobes]

        c1 = p0 + tension * (p1 - p_prev)
        c2 = p1 - tension * (p_next - p0)
        verts.extend([c1, c2, p1])
        codes.extend([MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4])

    verts.append(knots[0])
    codes.append(MplPath.CLOSEPOLY)
    return np.asarray(verts), np.asarray(codes, dtype=np.uint8)


def _biased_position(rng: np.random.Generator) -> np.ndarray:
    """Favor the central field while still allowing asymmetrical edge activity."""
    return np.array([
        0.08 + 0.84 * rng.beta(1.35, 1.35),
        0.08 + 0.84 * rng.beta(1.35, 1.35),
    ])


def build_composition(params: Parameters) -> Composition:
    rng = np.random.default_rng(params.seed)
    complexity = float(np.clip(params.complexity, 0.0, 1.0))

    curves: list[WavyCurve] = []
    for i in range(max(1, int(params.curve_count))):
        p0 = _biased_position(rng)
        p3 = _biased_position(rng)
        direction = p3 - p0
        normal = np.array([-direction[1], direction[0]])
        normal /= np.linalg.norm(normal) + 1e-9

        bend = rng.normal(0.0, 0.18 + 0.22 * complexity)
        c1 = p0 + rng.uniform(0.15, 0.42) * direction + normal * bend
        c2 = p0 + rng.uniform(0.58, 0.88) * direction - normal * bend * rng.uniform(0.45, 1.2)
        pts = np.vstack([p0, c1, c2, p3])
        wobble = rng.normal(size=(4, 2))
        wobble[[0, 3]] *= 0.45
        phase = rng.uniform(0.0, 2.0 * np.pi, size=(4, 2))
        curves.append(
            WavyCurve(
                points=pts,
                wobble=wobble,
                phase=phase,
                linewidth=params.line_width * rng.uniform(0.36, 0.86),
                color=PALETTE["black"],
                alpha=rng.uniform(0.75, 1.0),
            )
        )

    fill_colors = [
        PALETTE["black"],
        PALETTE["blue"],
        PALETTE["red"],
        PALETTE["yellow"],
        PALETTE["green"],
        PALETTE["white"],
        PALETTE["orange"],
    ]
    weights = np.array([0.24, 0.17, 0.17, 0.17, 0.08, 0.10, 0.07], dtype=float)
    weights /= weights.sum()

    blobs: list[Blob] = []
    for i in range(max(2, int(params.shape_count))):
        center = _biased_position(rng)
        radius = rng.uniform(0.035, 0.095 + 0.05 * complexity)
        if i == 0:
            # One larger black anchor gives the composition visual gravity.
            center = np.array([rng.uniform(0.25, 0.55), rng.uniform(0.26, 0.58)])
            radius = rng.uniform(0.12, 0.20)
            face = PALETTE["black"]
        else:
            face = rng.choice(fill_colors, p=weights)

        verts, codes = _closed_blob_path(
            rng=rng,
            center=center,
            radius=radius,
            lobes=int(rng.integers(4, 8)),
            eccentricity=rng.uniform(0.55, 1.45),
            rotation=rng.uniform(0.0, 2.0 * np.pi),
        )
        wobble = rng.normal(size=verts.shape)
        phase = rng.uniform(0.0, 2.0 * np.pi, size=verts.shape)
        blobs.append(
            Blob(
                vertices=verts,
                codes=codes,
                wobble=wobble,
                phase=phase,
                facecolor=str(face),
                edgecolor=PALETTE["black"],
                linewidth=params.line_width * rng.uniform(0.55, 1.18),
                alpha=rng.uniform(0.92, 1.0),
            )
        )

    dots: list[Dot] = []
    for _ in range(max(4, int(4 + 7 * complexity))):
        face = rng.choice(
            [PALETTE["black"], PALETTE["red"], PALETTE["yellow"], PALETTE["blue"]],
            p=[0.48, 0.18, 0.19, 0.15],
        )
        dots.append(
            Dot(
                center=_biased_position(rng),
                radius=rng.uniform(0.009, 0.029),
                wobble=rng.normal(size=2),
                phase=rng.uniform(0.0, 2.0 * np.pi, size=2),
                facecolor=str(face),
                edgecolor=PALETTE["black"],
                linewidth=params.line_width * rng.uniform(0.35, 0.70),
            )
        )

    stars: list[Star] = []
    for _ in range(max(2, int(2 + 4 * complexity))):
        ray_count = int(rng.integers(5, 10))
        base_angles = np.linspace(0.0, 2.0 * np.pi, ray_count, endpoint=False)
        base_angles += rng.uniform(0.0, 2.0 * np.pi)
        lengths = rng.uniform(0.025, 0.075, size=ray_count)
        rays = np.column_stack([np.cos(base_angles), np.sin(base_angles)]) * lengths[:, None]
        stars.append(
            Star(
                center=_biased_position(rng),
                rays=rays,
                phase=rng.uniform(0.0, 2.0 * np.pi),
                linewidth=params.line_width * rng.uniform(0.45, 0.85),
            )
        )

    eyes: list[Eye] = []
    for _ in range(max(1, int(1 + 3 * complexity))):
        eyes.append(
            Eye(
                center=_biased_position(rng),
                angle=rng.uniform(-35.0, 35.0),
                width=rng.uniform(0.055, 0.105),
                height=rng.uniform(0.025, 0.055),
                wobble=rng.normal(size=2),
                phase=rng.uniform(0.0, 2.0 * np.pi, size=2),
                iris_color=str(rng.choice([PALETTE["blue"], PALETTE["green"], PALETTE["black"]])),
            )
        )

    accents: list[tuple[np.ndarray, np.ndarray, str]] = []
    for _ in range(max(2, int(3 + 5 * complexity))):
        center = _biased_position(rng)
        theta = rng.uniform(0.0, 2.0 * np.pi)
        scale = rng.uniform(0.022, 0.055)
        tri = np.array([
            center + scale * np.array([math.cos(theta), math.sin(theta)]),
            center + scale * np.array([math.cos(theta + 2.25), math.sin(theta + 2.25)]),
            center + scale * np.array([math.cos(theta - 2.25), math.sin(theta - 2.25)]),
        ])
        wobble = rng.normal(size=tri.shape)
        color = str(rng.choice([PALETTE["red"], PALETTE["yellow"], PALETTE["blue"]]))
        accents.append((tri, wobble, color))

    return Composition(
        params=params,
        curves=curves,
        blobs=blobs,
        dots=dots,
        stars=stars,
        eyes=eyes,
        accents=accents,
    )


def _animated(base: np.ndarray, wobble: np.ndarray, phase: np.ndarray, t: float, amount: float) -> np.ndarray:
    return base + amount * wobble * np.sin(2.0 * np.pi * t + phase)


def _draw_curve(ax: plt.Axes, curve: WavyCurve, t: float, motion: float) -> None:
    ctrl = _animated(curve.points, curve.wobble, curve.phase, t, 0.014 * motion)
    path = cubic_bezier(ctrl, 150)
    ax.plot(
        path[:, 0],
        path[:, 1],
        color=curve.color,
        linewidth=curve.linewidth,
        alpha=curve.alpha,
        solid_capstyle="round",
        zorder=2,
    )


def _draw_blob(ax: plt.Axes, blob: Blob, t: float, motion: float) -> None:
    vertices = _animated(blob.vertices, blob.wobble, blob.phase, t, 0.0055 * motion)
    path = MplPath(vertices, blob.codes)
    patch = PathPatch(
        path,
        facecolor=blob.facecolor,
        edgecolor=blob.edgecolor,
        linewidth=blob.linewidth,
        alpha=blob.alpha,
        joinstyle="round",
        capstyle="round",
        zorder=3,
    )
    ax.add_patch(patch)


def _draw_eye(ax: plt.Axes, eye: Eye, t: float, motion: float, lw: float) -> None:
    center = _animated(eye.center, eye.wobble, eye.phase, t, 0.010 * motion)
    outer = Ellipse(
        center,
        width=eye.width,
        height=eye.height,
        angle=eye.angle,
        facecolor=PALETTE["white"],
        edgecolor=PALETTE["black"],
        linewidth=lw * 0.75,
        zorder=6,
    )
    ax.add_patch(outer)

    theta = np.deg2rad(eye.angle)
    iris_offset = 0.11 * eye.width * np.array([math.cos(theta), math.sin(theta)])
    iris_center = center + iris_offset * math.sin(2.0 * np.pi * t + float(eye.phase[0]))
    iris = Circle(
        iris_center,
        radius=eye.height * 0.25,
        facecolor=eye.iris_color,
        edgecolor=PALETTE["black"],
        linewidth=lw * 0.45,
        zorder=7,
    )
    pupil = Circle(
        iris_center,
        radius=eye.height * 0.09,
        facecolor=PALETTE["black"],
        edgecolor="none",
        zorder=8,
    )
    ax.add_patch(iris)
    ax.add_patch(pupil)


def render_composition(
    ax: plt.Axes,
    composition: Composition,
    t: float = 0.0,
    title: bool = False,
) -> None:
    p = composition.params
    motion = float(np.clip(p.motion, 0.0, 2.0))
    ax.clear()
    ax.set_facecolor(p.background)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")

    # Curves form the fine linear skeleton.
    for curve in composition.curves:
        _draw_curve(ax, curve, t, motion)

    # Filled organic masses sit above the linear skeleton.
    for blob in composition.blobs:
        _draw_blob(ax, blob, t, motion)

    # Triangular accents.
    for idx, (tri, wobble, color) in enumerate(composition.accents):
        phase = 0.7 * idx
        deformed = tri + 0.0045 * motion * wobble * math.sin(2.0 * np.pi * t + phase)
        ax.add_patch(
            Polygon(
                deformed,
                closed=True,
                facecolor=color,
                edgecolor=PALETTE["black"],
                linewidth=p.line_width * 0.55,
                joinstyle="round",
                zorder=5,
            )
        )

    # Dot punctuation.
    for dot in composition.dots:
        center = _animated(dot.center, dot.wobble, dot.phase, t, 0.008 * motion)
        radius = dot.radius * (1.0 + 0.08 * motion * math.sin(2.0 * np.pi * t + float(dot.phase[0])))
        ax.add_patch(
            Circle(
                center,
                radius=max(0.002, radius),
                facecolor=dot.facecolor,
                edgecolor=dot.edgecolor,
                linewidth=dot.linewidth,
                zorder=5,
            )
        )

    # Starbursts.
    for star in composition.stars:
        pulse = 1.0 + 0.10 * motion * math.sin(2.0 * np.pi * t + star.phase)
        for ray in star.rays:
            endpoint = star.center + pulse * ray
            ax.plot(
                [star.center[0], endpoint[0]],
                [star.center[1], endpoint[1]],
                color=PALETTE["black"],
                linewidth=star.linewidth,
                solid_capstyle="round",
                zorder=6,
            )
        ax.add_patch(Circle(star.center, 0.004, facecolor=PALETTE["black"], zorder=7))

    for eye in composition.eyes:
        _draw_eye(ax, eye, t, motion, p.line_width)

    # A sparse frame-breaking flourish near one corner.
    flourish = np.array([
        [0.04, 0.90],
        [0.12, 0.97],
        [0.21, 0.82],
        [0.28, 0.91],
    ])
    ctrl = flourish.copy()
    ctrl[:, 1] += 0.008 * motion * np.sin(2.0 * np.pi * t + np.arange(4))
    fpath = cubic_bezier(ctrl, 100)
    ax.plot(
        fpath[:, 0],
        fpath[:, 1],
        color=PALETTE["black"],
        linewidth=p.line_width * 0.65,
        solid_capstyle="round",
        zorder=2,
    )

    if title:
        ax.text(
            0.02,
            0.018,
            f"Miró Bézier Doodle · seed {p.seed}",
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=10,
            color=PALETTE["black"],
            alpha=0.7,
            zorder=20,
        )


def save_static(
    composition: Composition,
    output: str | Path,
    width: int,
    height: int,
    dpi: int = 160,
) -> Path:
    output = Path(output)
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    render_composition(ax, composition, t=0.0)
    fig.savefig(output, dpi=dpi, facecolor=composition.params.background, bbox_inches=None, pad_inches=0)
    plt.close(fig)
    return output


def save_animation(
    composition: Composition,
    output: str | Path,
    width: int,
    height: int,
    seconds: float,
    fps: int,
    dpi: int = 120,
) -> Path:
    output = Path(output)
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    frame_count = max(2, int(round(seconds * fps)))

    def update(frame: int):
        # A closed loop: t never reaches 1.0, avoiding a duplicated endpoint frame.
        t = frame / frame_count
        render_composition(ax, composition, t=t)
        return []

    animation = FuncAnimation(fig, update, frames=frame_count, interval=1000 / fps, blit=False)
    suffix = output.suffix.lower()

    if suffix == ".gif":
        animation.save(output, writer=PillowWriter(fps=fps), dpi=dpi)
    else:
        try:
            writer = FFMpegWriter(
                fps=fps,
                codec="libx264",
                bitrate=-1,
                extra_args=[
                    "-pix_fmt", "yuv420p",
                    "-crf", "18",
                    "-preset", "medium",
                    "-movflags", "+faststart",
                ],
            )
            animation.save(output, writer=writer, dpi=dpi)
        except (FileNotFoundError, RuntimeError) as exc:
            plt.close(fig)
            raise RuntimeError(
                "MP4 export requires FFmpeg. Install FFmpeg or choose an output ending in .gif."
            ) from exc

    plt.close(fig)
    return output


class InteractiveApp:
    def __init__(self, params: Parameters):
        self.params = params
        self.composition = build_composition(params)
        self.fig = plt.figure(figsize=(13.8, 8.2))
        self.ax = self.fig.add_axes([0.03, 0.16, 0.72, 0.81])
        self.fig.patch.set_facecolor("#D7D2C7")

        render_composition(self.ax, self.composition, t=0.0, title=True)

        self._build_widgets()
        self.anim = FuncAnimation(self.fig, self._tick, interval=33, blit=False)
        self.frame = 0

    def _build_widgets(self) -> None:
        widget_bg = "#EEE8DB"
        active = "#D6CCB5"

        ax_seed = self.fig.add_axes([0.79, 0.895, 0.16, 0.045])
        self.seed_box = TextBox(ax_seed, "Seed ", initial=str(self.params.seed), color=widget_bg, hovercolor=active)
        self.seed_box.on_submit(self._seed_submitted)

        ax_new = self.fig.add_axes([0.79, 0.835, 0.075, 0.042])
        ax_regen = self.fig.add_axes([0.875, 0.835, 0.075, 0.042])
        self.new_button = Button(ax_new, "New seed", color=widget_bg, hovercolor=active)
        self.regen_button = Button(ax_regen, "Regenerate", color=widget_bg, hovercolor=active)
        self.new_button.on_clicked(self._new_seed)
        self.regen_button.on_clicked(self._regenerate)

        self.sliders: dict[str, Slider] = {}
        slider_specs = [
            ("complexity", "Complexity", 0.0, 1.0, self.params.complexity, 0.01),
            ("curve_count", "Curves", 3, 28, self.params.curve_count, 1),
            ("shape_count", "Shapes", 3, 22, self.params.shape_count, 1),
            ("line_width", "Line width", 0.8, 7.0, self.params.line_width, 0.1),
            ("motion", "Motion", 0.0, 1.5, self.params.motion, 0.01),
        ]
        y = 0.745
        for key, label, vmin, vmax, initial, step in slider_specs:
            axis = self.fig.add_axes([0.80, y, 0.15, 0.033], facecolor=widget_bg)
            slider = Slider(axis, label, vmin, vmax, valinit=initial, valstep=step, color="#676154")
            slider.on_changed(self._slider_changed)
            self.sliders[key] = slider
            y -= 0.075

        ax_png = self.fig.add_axes([0.79, 0.275, 0.075, 0.047])
        ax_mp4 = self.fig.add_axes([0.875, 0.275, 0.075, 0.047])
        self.png_button = Button(ax_png, "Save PNG", color=widget_bg, hovercolor=active)
        self.mp4_button = Button(ax_mp4, "Save MP4", color=widget_bg, hovercolor=active)
        self.png_button.on_clicked(self._save_png)
        self.mp4_button.on_clicked(self._save_mp4)

        self.status = self.fig.text(
            0.79,
            0.22,
            "The same seed reproduces the same composition.",
            ha="left",
            va="top",
            fontsize=9,
            color="#2D2B27",
            wrap=True,
        )

        self.fig.text(
            0.79,
            0.97,
            "MIRÓ BÉZIER\nDOODLE",
            ha="left",
            va="top",
            fontsize=17,
            weight="bold",
            color="#171614",
        )

    def _current_params(self) -> Parameters:
        return Parameters(
            seed=int(self.seed_box.text),
            complexity=float(self.sliders["complexity"].val),
            curve_count=int(self.sliders["curve_count"].val),
            shape_count=int(self.sliders["shape_count"].val),
            line_width=float(self.sliders["line_width"].val),
            motion=float(self.sliders["motion"].val),
            background=self.params.background,
        )

    def _seed_submitted(self, text: str) -> None:
        try:
            int(text.strip())
            self._regenerate(None)
        except ValueError:
            self.status.set_text("Seed must be an integer.")

    def _new_seed(self, _event) -> None:
        new_seed = int(np.random.default_rng().integers(0, 2_147_483_647))
        self.seed_box.set_val(str(new_seed))

    def _regenerate(self, _event) -> None:
        try:
            self.params = self._current_params()
        except ValueError:
            self.status.set_text("Seed must be an integer.")
            return
        self.composition = build_composition(self.params)
        self.frame = 0
        self.status.set_text(f"Regenerated seed {self.params.seed}.")
        self.fig.canvas.draw_idle()

    def _slider_changed(self, _value) -> None:
        # Motion can change live without rebuilding; structural controls rebuild.
        self._regenerate(None)

    def _tick(self, _frame) -> None:
        self.frame += 1
        t = (self.frame % 360) / 360.0
        live_params = replace(self.composition.params, motion=float(self.sliders["motion"].val))
        self.composition.params = live_params
        render_composition(self.ax, self.composition, t=t, title=True)

    def _save_png(self, _event) -> None:
        self._regenerate(None)
        output = Path(f"miro_seed_{self.params.seed}_4k.png")
        self.status.set_text("Rendering 4K PNG…")
        self.fig.canvas.draw_idle()
        save_static(self.composition, output, width=3840, height=2160, dpi=180)
        self.status.set_text(f"Saved {output.resolve()}")

    def _save_mp4(self, _event) -> None:
        self._regenerate(None)
        output = Path(f"miro_seed_{self.params.seed}_10s.mp4")
        self.status.set_text("Rendering 10-second MP4…")
        self.fig.canvas.draw_idle()
        try:
            save_animation(
                self.composition,
                output,
                width=1920,
                height=1080,
                seconds=10,
                fps=30,
                dpi=120,
            )
            self.status.set_text(f"Saved {output.resolve()}")
        except RuntimeError as exc:
            self.status.set_text(str(exc))

    def show(self) -> None:
        plt.show()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Seeded Miró-inspired generative art using cubic Bézier geometry."
    )
    parser.add_argument("--mode", choices=["static", "animate"], default="static")
    parser.add_argument("--interactive", action="store_true")
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--complexity", type=float, default=0.62)
    parser.add_argument("--curves", type=int, default=13)
    parser.add_argument("--shapes", type=int, default=10)
    parser.add_argument("--line-width", type=float, default=3.0)
    parser.add_argument("--motion", type=float, default=0.55)
    parser.add_argument("--output", default=None)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--seconds", type=float, default=8.0)
    parser.add_argument("--fps", type=int, default=30)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    params = Parameters(
        seed=args.seed,
        complexity=float(np.clip(args.complexity, 0.0, 1.0)),
        curve_count=max(1, args.curves),
        shape_count=max(2, args.shapes),
        line_width=max(0.2, args.line_width),
        motion=max(0.0, args.motion),
    )

    if args.interactive:
        InteractiveApp(params).show()
        return

    composition = build_composition(params)
    if args.mode == "static":
        output = args.output or f"miro_seed_{args.seed}.png"
        saved = save_static(composition, output, args.width, args.height)
    else:
        output = args.output or f"miro_seed_{args.seed}.mp4"
        saved = save_animation(
            composition,
            output,
            args.width,
            args.height,
            args.seconds,
            args.fps,
        )
    print(f"Saved: {saved.resolve()}")


if __name__ == "__main__":
    main()
