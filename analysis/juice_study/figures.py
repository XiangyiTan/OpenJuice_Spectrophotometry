"""Confusion matrices for one set of sample-level, held-out predictions.

Call render(predictions, output_directory, subtitle) once per protocol.
All concentration panels keep *every* prediction for the actual juice.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib import rc_context
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle


JUICES = ("blackcurrant", "orange", "pineapple")
NAMES = [s.title() for s in JUICES]
LEVELS = list(range(10, 101, 10))
NAVY, INK, MUTED = "#102D44", "#26455D", "#486175"
TEAL, ORANGE = "#00695F", "#B44110"
EMPTY, LINE = "#F0F4F7", "#CCD9E1"


def _table(actual, predicted, labels):
    idx = pd.Index(labels)
    row, col = idx.get_indexer(actual), idx.get_indexer(predicted)
    if (row < 0).any() or (col < 0).any():
        raise ValueError("Unexpected label in prediction table")
    arr = np.zeros((len(idx), len(idx)), dtype=int)
    np.add.at(arr, (row, col), 1)
    return arr


def _save_counts(out, name, mat, labels):
    df = pd.DataFrame(mat, index=labels, columns=labels)
    df.index.name = "Actual"
    df["n"] = mat.sum(axis=1)
    df.to_csv(out / f"{name}.csv")


def _accuracy(mat):
    return f"{mat.trace():d}/{mat.sum():d} correct    ·    {mat.trace()/mat.sum():.1%}"


def _colour(hit, fraction):
    if fraction == 0:
        return EMPTY, INK
    base = np.array(to_rgb(TEAL if hit else ORANGE))
    mix = .18 + .82 * fraction
    rgb = 1 - mix * (1 - base)
    # Pick a foreground from the actual relative luminance of the tint.
    linear = np.where(rgb <= .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4)
    return rgb, ("white" if linear @ [.2126, .7152, .0722] < .21 else "#081F31")


class _Page:
    """Lay out all panels in typographic points with a shared visual scale."""

    width = 920

    def __init__(self, height, title, subtitle, note):
        self.fig = Figure(figsize=(self.width/72, height/72), facecolor="white")
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set(xlim=(0, self.width), ylim=(height, 0))
        self.ax.set_axis_off()
        self.text(32, 30, "OPENJUICE", 11, TEAL, True)
        self.text(126, 30, subtitle, 12, MUTED)
        self.text(31, 66, title, 25, NAVY, True)
        self.text(32, 103, note, 12.5, INK)
        for x, col, label in [(641, TEAL, "Correct"), (741, ORANGE, "Error"), (824, EMPTY, "Zero")]:
            self.box(x, 58, 15, 15, col)
            self.text(x+22, 66, label, 12, INK)

    def text(self, x, y, value, size=12, colour=INK, bold=False, align="left", rotation=0):
        self.ax.text(x, y, str(value), fontsize=size, color=colour,
                     fontweight="bold" if bold else "normal",
                     ha=align, va="center", rotation=rotation)

    def box(self, x, y, w, h, colour):
        self.ax.add_patch(Rectangle((x,y), w,h, edgecolor="none", facecolor=colour))

    def grid(self, mat, labels, x, y, w, h, *, font=12, count=14, support=26, percentages=False):
        """Draw nonzero counts, row-relative shading and a separate support column."""
        n = len(labels)
        edge = x + n*w
        self.text(edge+support, y-15, "n", font, MUTED, True, "center")
        for i, (label, total) in enumerate(zip(labels, mat.sum(axis=1))):
            cy = y + (i+.5)*h
            self.text(x+(i+.5)*w, y-15, label, font, INK, False, "center")
            self.text(x-9, cy, label, font, INK, False, "right")
            self.text(edge+support, cy, total, font, MUTED, False, "center")
            for j, value in enumerate(mat[i]):
                cx = x + (j+.5)*w
                ratio = value/total if total else 0.
                bg, fg = _colour(i == j, ratio)
                self.box(x+j*w+.65, y+i*h+.65, w-1.3, h-1.3, bg)
                if value:
                    self.text(cx, cy-(8 if percentages else 0), value, count, fg, True, "center")
                    if percentages:
                        self.text(cx, cy+12, f"{ratio:.1%}", 11.5, fg, False, "center")

    def save(self, out, stem):
        self.fig.savefig(out / f"{stem}.png", dpi=192)
        self.fig.savefig(out / f"{stem}.svg", metadata={"Date": None})
        self.fig.clear()


def _overview(p, types, concentrations, subtitle, out):
    page = _Page(975, "Juice type and concentration", subtitle,
                 "Rows show actual values and columns show predictions. Each cell counts samples. Darker colours indicate larger row shares.")
    for index, heading in enumerate(["Juice type", *NAMES]):
        x, y = 32 + 444*(index % 2), 132 + 389*(index // 2)
        page.box(x, y, 412, 1, LINE)
        page.text(x, y+23, heading, 18, NAVY, True)
        if index == 0:
            page.text(x, y+48, _accuracy(types), 13, TEAL, True)
            page.grid(types, NAMES, x+94, y+90, 93, 58, percentages=True, count=18, support=23)
            ok = p.juice == p.predicted
            exact = ok & (p.pct == p.level)
            near = ok & (abs(p.pct - p.estimate) <= 10)
            for k, (label, hit) in enumerate([("Right type and exact level", exact),
                                              ("Right type and within 10 pp", near)]):
                top = y + 282 + 39*k
                page.box(x, top, 412, .7, LINE)
                page.text(x, top+20, label, 12.5, INK)
                page.text(x+407, top+20, f"{hit.sum()}/{len(p)}   ({hit.mean():.1%})",
                          12.5, NAVY, True, "right")
        else:
            juice = JUICES[index-1]
            mat = concentrations[juice]
            err = (p.estimate - p.pct).abs()[p.juice == juice]
            page.text(x+410, y+23, "Concentration (% v/v)", 12.5, MUTED, False, "right")
            page.text(x, y+48, f"{mat.trace()}/{mat.sum()} exact    ·    MAE {err.mean():.2f} pp",
                      13, TEAL, True)
            page.grid(mat, LEVELS, x+44, y+90, 33.5, 27, support=23)
    page.box(32, 907, 856, 1, LINE)
    page.text(32, 928, "Each juice panel includes all its samples, even when the type was wrong. Estimates round to the nearest 10% level.", 12)
    page.text(32, 951, "MAE is the mean absolute error before rounding, in percentage points (pp). The n column gives the row total.", 12)
    page.save(out, "overview")


def _by_level(by_level, subtitle, out):
    page = _Page(1090, "Juice type at each concentration", subtitle,
                 "Rows show actual juices and columns show predictions. Values are sample counts. The n column gives the row total.")
    for index, (level, mat) in enumerate(by_level.items()):
        x, y = 32 + 444*(index % 2), 132 + 183*(index // 2)
        page.box(x, y, 412, 1, LINE)
        page.text(x, y+25, f"{level}% v/v", 17, NAVY, True)
        page.text(x+410, y+25, _accuracy(mat), 12.5, TEAL, True, "right")
        page.grid(mat, NAMES, x+94, y+71, 93, 31, support=23, count=15)
    page.box(32, 1050, 856, 1, LINE)
    page.text(32, 1070, "Darker colours indicate larger shares of the row. Each panel groups predictions by the actual juice fraction in water.", 12)
    page.save(out, "by_level")


def _joint(joint, subtitle, out):
    page = _Page(1010, "Juice and concentration together", subtitle,
                 "Rows show actual juice and level. Columns show the predicted pair. A hit requires both to be correct.")
    page.box(32, 129, 856, 1, LINE)
    page.text(32, 151, "Predicted juice and concentration (% v/v)", 13, INK, True)
    page.text(888, 151, _accuracy(joint), 13, TEAL, True, "right")
    x, y, step = 100, 222, 25
    page.grid(joint, LEVELS*3, x, y, step, step, font=11, count=13)
    for i, name in enumerate(NAMES):
        mid = (i+.5)*10*step
        page.text(x+mid, y-40, name, 14, NAVY, True, "center")
        page.text(44, y+mid, name, 14, NAVY, True, "center", rotation=90)
        if i:
            page.box(x+10*i*step-1, y-48, 2, step*30+48, "#97ADBD")
            page.box(33, y+10*i*step-1, x+30*step, 2, "#97ADBD")
    page.text(32, 991, "Numbers count samples at the nearest 10% level. Darker colours show larger shares of the row. The n column gives the total.", 12)
    page.save(out, "joint")


def render(p, out, subtitle):
    """Write PNGs, SVGs and count CSVs for a single held-out evaluation."""
    out = Path(out)
    counts = out / "counts"
    counts.mkdir(parents=True, exist_ok=True)
    if "id" in p and not p.id.is_unique:
        raise ValueError("Pass one held-out prediction per sample group")
    if not np.isfinite(p[["pct", "level", "estimate"]].to_numpy(float)).all():
        raise ValueError("Missing or invalid concentration")
    if not np.array_equal(p.level, 10*np.floor(p.estimate/10+.5)):
        raise ValueError("Rounded level differs from supplied prediction")
    types = _table(p.juice, p.predicted, JUICES)
    _save_counts(counts, "type", types, NAMES)
    concentrations, by_level = {}, {}
    for name in JUICES:
        group = p.loc[p.juice == name]
        mat = concentrations[name] = _table(group.pct, group.level, LEVELS)
        _save_counts(counts, f"concentration_{name}", mat, LEVELS)
    for pct in LEVELS:
        group = p.loc[p.pct == pct]
        mat = by_level[pct] = _table(group.juice, group.predicted, JUICES)
        _save_counts(counts, f"type_at_{pct:03d}", mat, NAMES)
    joint_labels = [f"{name} {pct}%" for name in NAMES for pct in LEVELS]
    actual = p.juice.str.title() + " " + p.pct.astype(int).astype(str) + "%"
    predicted = p.predicted.str.title() + " " + p.level.astype(int).astype(str) + "%"
    joint = _table(actual, predicted, joint_labels)
    _save_counts(counts, "joint", joint, joint_labels)
    # Marginalising over concentration must recover the type counts. Summing
    # over predicted type alone must recover each actual juice's full panel.
    blocks = joint.reshape(3, 10, 3, 10)
    np.testing.assert_array_equal(blocks.sum(axis=(1, 3)), types)
    np.testing.assert_array_equal(blocks.sum(axis=2), list(concentrations.values()))
    np.testing.assert_array_equal(blocks.sum(axis=3).transpose(1, 0, 2), list(by_level.values()))
    with rc_context({"font.family": "DejaVu Sans", "svg.hashsalt": "openjuice",
                     "savefig.bbox": None}):
        _overview(p, types, concentrations, subtitle, out)
        _by_level(by_level, subtitle, out)
        _joint(joint, subtitle, out)
