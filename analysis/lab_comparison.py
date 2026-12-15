"""Pair the 12 December lab spectra and OpenJuice captures by preparation ID."""
import csv

from matplotlib import colormaps
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression

from .dashboard_workbench import KNOWN, ROOT, SPECTRUM_BANDS, clean_file, label_info


FILES = {
    "blackcurrant": "blackcurrent-1212.csv",
    "orange": "openjuice_20261212_184934.csv",
    "pineapple": "openjuice_20261212_190521.csv",
}
LAB_ROOT = ROOT.parent / "reference-spectrophotometer_data"
KEY = ["juice", "pct", "preparation"]
# 3 A corresponds to 0.1% transmittance. Use as a conservative diagnostic
# cutoff for transfer fitting. The lab instrument's photometric limit is unknown.
LAB_FIT_LIMIT = 3.0


def read_lab(path):
    """Read the concatenated sample-name, timestamp and absorbance blocks."""
    records = []
    label = None
    sample = None
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for fields in csv.reader(stream):
            if not fields or not fields[0].strip():
                continue
            first = fields[0].strip()
            if len(fields) == 1 or not fields[1].strip():
                if first[0].isalpha():
                    label = first.lower()
                    sample = None
                continue
            if first.startswith("Wavelength"):
                if label is None:
                    raise ValueError(f"Missing sample name in {path.name}")
                match_label = label.replace("too-", "20-")
                fruit, pct, prep, _ = label_info(match_label, path.name)
                if not fruit or prep not in ("a", "b"):
                    raise ValueError(f"Unrecognised sample {label} in {path.name}")
                sample = (fruit, pct, prep, label)
                continue
            if sample is None:
                raise ValueError(f"Missing spectrum header in {path.name}")
            records.append((*sample, float(first), float(fields[1])))
    result = pd.DataFrame(records, columns=[*KEY, "lab_label", "nm", "lab_A"])
    if result.empty or result.duplicated([*KEY, "nm"]).any():
        raise ValueError(f"No spectra or duplicate wavelengths for a sample in {path.name}")
    return result


def load_comparison():
    lab = pd.concat([read_lab(LAB_ROOT / f"{fruit}.csv") for fruit in FILES], ignore_index=True)
    device = []
    audit = []
    for fruit, name in FILES.items():
        rows, captures = clean_file(ROOT / name, *KNOWN[name])
        if any(row["juice"] != fruit or row["preparation"] not in ("a", "b") for row in rows):
            raise ValueError(f"Unexpected sample labels in {name}")
        audit.extend(captures)
        device.extend(rows)
    device = pd.DataFrame(device)
    expected = pd.MultiIndex.from_product([list(FILES), range(10, 101, 10), ("a", "b")],
                                          names=KEY).to_frame(index=False)
    lab_labels = lab[[*KEY, "lab_label"]].drop_duplicates()
    pairs = expected.merge(lab_labels, on=KEY, how="outer", validate="one_to_one")
    pairs = pairs.merge(device, on=KEY, how="outer", validate="one_to_one")
    pairs["status"] = np.select([pairs.lab_label.isna(), pairs.label.isna()],
                                ["Missing lab spectrum", "No usable OpenJuice capture"],
                                default="Paired")
    long = pairs.melt(id_vars=[*KEY, "lab_label", "label", "recording", "status"],
                      value_vars=SPECTRUM_BANDS, var_name="band", value_name="device_A")
    long["nm"] = long.band.str.split("_").str[-1].astype(int)
    long = long.merge(lab[[*KEY, "nm", "lab_A"]], on=[*KEY, "nm"], how="left",
                      validate="many_to_one")
    long["band_status"] = np.select(
        [long.status.ne("Paired"), ~long.nm.between(lab.nm.min(), lab.nm.max()),
         ~np.isfinite(long.lab_A), ~np.isfinite(long.device_A), long.lab_A.ge(LAB_FIT_LIMIT)],
        [long.status, "Outside lab wavelength range", "Missing or nonfinite lab band",
         "Weak device or blank signal", "Lab absorbance ≥3 A"], default="Eligible")
    long["fit_eligible"] = long.band_status.eq("Eligible")
    long["held_out_A"] = np.nan
    for _, group in long[long.fit_eligible].groupby(["juice", "band"]):
        # Put both preparations of a concentration in the same test fold.
        for pct, test in group.groupby("pct"):
            train = group[group.pct != pct]
            if train.pct.nunique() >= 3 and train.device_A.nunique() >= 2:
                slope, offset = np.polyfit(train.device_A, train.lab_A, 1)
                long.loc[test.index, "held_out_A"] = slope * test.device_A + offset
    long["held_out_pct"] = np.nan
    available = long.status.eq("Paired") & np.isfinite(long.device_A)
    for _, group in long[available].groupby(["juice", "band"]):
        for pct, test in group.groupby("pct"):
            train = group[group.pct != pct]
            if train.pct.nunique() >= 3 and train.device_A.nunique() >= 2:
                model = IsotonicRegression(out_of_bounds="clip").fit(train.device_A, train.pct)
                long.loc[test.index, "held_out_pct"] = model.predict(test.device_A)
    return lab, pairs, long, pd.DataFrame(audit)


def rank_correlation(x, y):
    x_rank, y_rank = x.rank(), y.rank()
    if x_rank.nunique() < 2 or y_rank.nunique() < 2:
        return np.nan
    return x_rank.corr(y_rank)


def band_metrics(rows):
    score = rows[np.isfinite(rows.held_out_A)]
    matched = rows[rows.fit_eligible]
    return pd.Series({
        "n": len(matched),
        "scored_n": len(score),
        "pair_rho": rank_correlation(matched.lab_A, matched.device_A),
        "lab_rho": rank_correlation(matched.pct, matched.lab_A),
        "device_rho": rank_correlation(matched.pct, matched.device_A),
        "bias": (score.device_A - score.lab_A).mean(),
        "raw_mae": (score.device_A - score.lab_A).abs().mean(),
        "transfer_mae": (score.held_out_A - score.lab_A).abs().mean(),
        "concentration_n": rows.held_out_pct.count(),
        "concentration_mae": (rows.held_out_pct - rows.pct).abs().mean(),
    })


def plot_comparison(figure, lab, rows, fruit, band):
    figure.clear()
    spectrum, trend, agreement, residual = figure.subplots(2, 2).flat
    nm = int(band.split("_")[1])
    color = colormaps["viridis"]
    for (pct, prep), scan in lab[lab.juice == fruit].groupby(["pct", "preparation"]):
        spectrum.plot(scan.nm, scan.lab_A, color=color((pct-10)/90),
                      lw=1, linestyle="-" if prep == "a" else "--",
                      label=f"{pct}%" if prep == "a" else None)
    if lab.nm.min() <= nm <= lab.nm.max():
        spectrum.axvline(nm, color="#546270", linestyle=":", lw=1.2)
    spectrum.axhline(LAB_FIT_LIMIT, color="#a75b16", linestyle=":", lw=1)
    spectrum.set(title="Lab spectra, A solid / B dashed", xlabel="Wavelength (nm)",
                 ylabel="Lab apparent absorbance (A)")
    spectrum.legend(ncol=5, fontsize=7, loc="upper right")
    for column, title, shade in [("lab_A", "Lab", "#2c5388"), ("device_A", "OpenJuice", "#a45028")]:
        means = rows.groupby("pct")[column].mean()
        trend.plot(means.index, means, color=shade, lw=1, label=title)
        for prep, marker in [("a", "o"), ("b", "x")]:
            points = rows[rows.preparation == prep]
            trend.scatter(points.pct, points[column], marker=marker, color=shade, s=20)
    trend.set(title=f"{band.replace('_', ' ')} nm, A circles / B crosses",
              xlabel="Prepared concentration (%)", ylabel="Apparent absorbance (A)")
    trend.legend(fontsize=8)
    scored = rows[rows.held_out_A.notna()]
    if scored.empty:
        for ax in (agreement, residual):
            ax.text(.5, .5, "Insufficient eligible pairs", ha="center", va="center",
                    transform=ax.transAxes)
    else:
        values = scored[["lab_A", "device_A", "held_out_A"]].to_numpy()
        lo, hi = values.min(), values.max()
        agreement.plot([lo, hi], [lo, hi], "--", color="#7a858d", lw=1)
        residual.axhline(0, linestyle="--", color="#7a858d", lw=1)
        for column, title, marker, shade in [
                ("device_A", "Raw", "o", "#a45028"),
                ("held_out_A", "Transfer", "x", "#386b59")]:
            agreement.scatter(scored.lab_A, scored[column], label=title, marker=marker,
                              color=shade, s=22, alpha=.8)
            residual.scatter(scored.pct, scored[column]-scored.lab_A, marker=marker,
                             color=shade, s=22, alpha=.8)
        agreement.legend(fontsize=8)
    agreement.set(title="Agreement on the same scored pairs", xlabel="Lab (A)",
                  ylabel="OpenJuice or transfer estimate (A)")
    residual.set(title="Error by held-out concentration", xlabel="Prepared concentration (%)",
                 ylabel="Estimate − lab (A)")
    for ax in figure.axes:
        ax.grid(alpha=.18)
