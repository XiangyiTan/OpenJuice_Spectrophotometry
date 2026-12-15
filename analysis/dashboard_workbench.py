"""Raw capture preparation and group-aware training for the Analysis tab."""
from pathlib import Path
import re

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge, RidgeClassifier
from sklearn.tree import DecisionTreeClassifier

from .juice_model import BANDS, NAMES, predict, transform
from .predict_juice import COLS, vector

ROOT = Path(__file__).resolve().parents[1] / "openjuice_data"
KNOWN = {
    **{f"useful_raw_data/{name}.csv": ("Dec 8", "mean") for name in
       ("blackcurrent", "black_continue", "orange", "pineapple", "water")},
    **{name + ".csv": ("Dec 11", "first") for name in
       ("sample1_blackcurrent", "orange_sample1", "pineapple_sample1")},
    "blackcurrent_more_samples.csv": ("Dec 11", "mean"),
    "openjuice_20261212_184934.csv": ("Dec 12", "last"),
    "openjuice_20261212_190521.csv": ("Dec 12", "first"),
    "blackcurrent-1212.csv": ("Dec 12", "first"),
    "test_data.csv": ("Dec 8", "first"),
    **{name + ".csv": ("Controls", "mean") for name in ("no_sample", "detect1208", "detect2_128")},
}
EXCLUDE = {
    "2026-12-08T14:44:37.163133+00:00_adde74b82a39": "extra orange 30% scan after the planned 50",
    "2026-12-08T15:31:31.706571+00:00_c5f0a34f194b": "pineapple 70% lid-off scan",
}
SENSOR_REGISTERS = {405:12, 425:6, 450:0, 475:7, 515:8, 550:15,
                    555:1, 600:2, 640:9, 690:13, 745:14, 855:3}
SPECTRUM_BANDS = [f"{led}_{nm}" for led in "RGBW" for nm in SENSOR_REGISTERS]
LABEL = re.compile(r"^(blackcurrant|blackcurrent|black|orange|pineapple|pinapple)[ _-]*(\d{1,3})%?(?:[ _-]*([a-z][a-z0-9_-]*))?$")
FEATURES = {
    "Two-stage white": ("W", "shape", True),
    "White ridge": ("W", "shape", False),
    "RGBW ridge": ("RGBW", "shape", False),
}


def label_info(label, filename):
    if (label == "pineapple" and filename == "test_data.csv"):
        return "pineapple", 100, "bench", label
    match = LABEL.fullmatch(label.strip().lower())
    if match and 10 <= int(match[2]) <= 100:
        fruit, pct, prep = match.groups()
        fruit = {"black": "blackcurrant", "blackcurrent": "blackcurrant", "pinapple": "pineapple"}.get(fruit, fruit)
        if filename == "openjuice_20261212_190521.csv" and label == "pinapple30aa":
            prep = "a"
        return fruit, int(pct), prep or "", label
    return "", None, "", label


def clean_file(path, material, policy="mean", robust=False):
    data = pd.read_csv(path, keep_default_na=False)
    required = {"sample", "kind", "capture_id", "blank_id", "frame_type", "light_state",
                "gain_code", "full_scale", "integration_ms", "illumination", *COLS}
    if not required.issubset(data):
        raise ValueError("Choose the raw acquisition CSV containing DARK and DATA frames.")
    if data.empty:
        raise ValueError("The acquisition CSV is empty.")
    data = data[data.frame_type != "PREVIEW"]
    groups = []
    references = {}
    audit = []
    for cap, frames in data.groupby("capture_id", sort=False):
        first = frames.iloc[0]
        row = dict(capture=cap, label=first["sample"], source=path.name,
                   material=material, kind=first.kind, blank_id=first.blank_id, status="Accepted")
        audit.append(row)
        row.update(gains="/".join(map(str,frames.gain_code.unique())),
                   integration="/".join(map(str,frames.integration_ms.unique())),
                   peak=frames[COLS].max().max(),
                   dark_peak=frames.loc[frames.frame_type.eq("DARK"),COLS].max().max())
        try:
            if (not cap or not first.blank_id or first.kind not in ("sample", "blank")
                    or frames[["sample","kind","blank_id"]].nunique().max() != 1):
                raise ValueError("Missing or inconsistent capture metadata")
            if cap in EXCLUDE:
                raise ValueError(EXCLUDE[cap])
            vector(frames)
            raw = frames[COLS].to_numpy(float)
            net = (raw[1::2]-raw[::2])[:,list(SENSOR_REGISTERS.values())].ravel()
            row['empty_like'] = bool(np.max(abs(net[[-8,-6,-5,-4]]/[292,433,343,197]-1))<=.055)
        except (TypeError, ValueError) as exc:
            row["status"] = str(exc)
            continue
        if first.kind == "blank":
            references.setdefault(first.blank_id, []).append(net)
        else:
            groups.append((row, net))
    valid = []
    for row, net in groups:
        ref = references.get(row["blank_id"], [])
        if len(ref) < 5:
            row["status"] = "Fewer than five matched water-blank scans"
            continue
        blank = np.mean(ref, axis=0)
        model_channels = [SPECTRUM_BANDS.index(b) for b in BANDS]
        if min(net[model_channels].min(), blank[model_channels].min()) < 10:
            row["status"] = "Weak sample or water-reference signal"
            continue
        good = (net >= 10) & (blank >= 10)
        row.update(weak_bands=" ".join(np.asarray(SPECTRUM_BANDS)[~good]),
                   min_core=net[model_channels].min(),water_scans=len(ref))
        absorbance = np.full(net.shape, np.nan)
        absorbance[good] = -np.log10(net[good]/blank[good])
        fruit, pct, prep, label = label_info(row["label"], path.name)
        row.update(juice=fruit,pct=pct,preparation=prep,
                   water_distance=np.linalg.norm(absorbance[model_channels]))
        if material == "Controls":
            fruit, pct = "", None
        if fruit and np.linalg.norm(absorbance[model_channels]) < .1:
            row["status"] = "Near-water reading on a labelled juice"
            continue
        valid.append((row, fruit, pct, prep, label, absorbance))

    buckets = {}
    for entry in valid:
        row, fruit, pct, prep, label, _ = entry
        key = (fruit, pct, prep, label if not fruit else "")
        buckets.setdefault(key, []).append(entry)
    prepared = []
    for entries in buckets.values():
        chosen = entries
        if policy != "mean":
            chosen = entries[:1] if policy == "first" else entries[-1:]
            included = chosen[0][0]["capture"]
            for entry in entries:
                if entry[0]["capture"] != included:
                    entry[0]["status"] = "Repeated capture of the same preparation"
        info, fruit, pct, prep, label, _ = chosen[0]
        spectra = np.array([entry[-1] for entry in chosen])
        counts = np.isfinite(spectra).sum(0)
        matrix = np.divide(np.nansum(spectra, axis=0),counts,
                           out=np.full(spectra.shape[1],np.nan),where=counts>0)
        if robust:
            nonempty = counts > 0
            matrix[nonempty] = np.nanmedian(spectra[:,nonempty],axis=0)
        prepared.append(dict(material=material, recording=path.name, label=label, juice=fruit, pct=pct,
                             preparation=prep, scans=len(chosen),
                             **dict(zip(SPECTRUM_BANDS, matrix))))
    return prepared, audit


def known_data(robust=False):
    rows, audit = [], []
    for name,(material, policy) in KNOWN.items():
        path = ROOT / name
        if not path.is_file():
            continue
        try:
            prepared, captures = clean_file(path, material, policy, robust)
            rows.extend(prepared)
            audit.extend(captures)
        except (OSError, ValueError) as exc:
            audit.append(dict(source=path.name, material=material, status=str(exc)))
    return rows, audit


def group_key(row):
    # Keep concentrations of the same juice and material together across files.
    return (row["material"], row["juice"], row["pct"])


def fit(train, feature, alpha):
    light, representation, two_stage = FEATURES[feature]
    # Technical scans were already averaged. Give each material/juice/level one vote.
    train = train.groupby(["material","juice","pct"], as_index=False)[BANDS].mean()
    x = train[BANDS].to_numpy()
    classifier_rows = train.juice.ne(NAMES[0]).to_numpy() if two_stage else np.ones(len(x), dtype=bool)
    inputs = transform(x[classifier_rows], light, representation)
    labels = train.juice[classifier_rows]
    mean, scale = inputs.mean(0), inputs.std(0).clip(.01)
    classifier = RidgeClassifier(alpha=alpha, class_weight="balanced")
    classifier.fit((inputs-mean)/scale, labels)
    if two_stage:
        beta = classifier.coef_[0]/scale
        offset = float(classifier.intercept_[0] - mean@beta)
        weights = np.column_stack([0*beta,-beta,beta])
        intercept = [0., -offset, offset]
    else:
        weights = classifier.coef_.T/scale[:,None]
        intercept = (classifier.intercept_ - mean@weights).tolist()
    model = dict(version=1, bands=BANDS, classes=NAMES, range_pct=[10,100],
                 classifier=f"{light}/{representation}", cls=dict(weights=weights.tolist(), intercept=intercept),
                 regressor="W/local",reg=[])
    if two_stage:
        shape = transform(x,"W","shape")
        stump = DecisionTreeClassifier(max_depth=1,min_samples_leaf=2,random_state=0)
        stump.fit(shape[:,[3]], train.juice.eq(NAMES[0]))
        if not stump.predict([[-1.]])[0] or stump.predict([[1.]])[0]:
            raise ValueError("This training split does not support a lower-640-nm blackcurrant threshold.")
        model["blackcurrant_threshold"] = float(stump.tree_.threshold[0])
    for fruit in NAMES:
        rows = train[train.juice==fruit]
        a = transform(rows[BANDS].to_numpy(),"W","raw")
        mu, sd = a.mean(0), a.std(0).clip(.01)
        reg = Ridge(alpha=alpha).fit((a-mu)/sd, rows.pct)
        beta = reg.coef_/sd
        model["reg"].append(dict(weights=beta.tolist(),intercept=float(reg.intercept_-mu@beta)))
    return model


def score(model, rows):
    k, value = predict(rows[BANDS].to_numpy(), model)
    out = rows[["material","recording","label","juice","pct","scans"]].copy()
    out["predicted"] = np.asarray(NAMES)[k]
    out["estimate"] = value.clip(10,100)
    out["rounded"] = 10*np.floor(out.estimate/10+.5).astype(int)
    out["correct"] = out.juice.eq(out.predicted)
    out["absolute_error"] = abs(out.estimate-out.pct)
    out["exact"] = out.rounded.eq(out.pct)
    out["joint"] = out.correct & out.absolute_error.le(10)
    return out


def metrics(predictions):
    columns = ["correct","absolute_error","exact","joint"]
    return predictions.groupby(["material","juice","pct"])[columns].mean().groupby("juice").mean()


def sufficient(rows):
    return all(rows.loc[rows.juice==fruit,"pct"].nunique() >= 2 for fruit in NAMES)


def train_and_validate(train_rows, validation_rows, choice):
    train, validation = pd.DataFrame(train_rows), pd.DataFrame(validation_rows)
    if train.empty or validation.empty:
        raise ValueError("Assign labelled preparations to both Training and Validation.")
    if {group_key(r) for r in train_rows} & {group_key(r) for r in validation_rows}:
        raise ValueError("A material, juice and dilution appears in both splits.")
    if not sufficient(train):
        raise ValueError("Training needs at least two distinct concentrations of each juice.")
    method, alpha = choice, 1.
    detail = "Fixed regularisation"
    if choice == "Auto tune":
        folds = split_folds(train, "material")
        detail = "Material held out during tuning"
        if len(folds) < 2:
            folds = split_folds(train, "pct")
            detail = "Dilution held out during tuning"
        ranked = []
        for candidate in FEATURES:
            for strength in (.1,1.,10.):
                try:
                    fit(train, candidate, strength)
                    checks = [score(fit(a,candidate,strength),b) for a,b in folds]
                except ValueError:
                    continue
                if checks:
                    m = metrics(pd.concat(checks)).mean()
                    objective = m.correct - m.absolute_error/100
                    ranked.append((objective,candidate,strength))
        if ranked:
            _,method,alpha = max(ranked, key=lambda row: row[0])
        else:
            method = "White ridge"
            detail = "Fixed regularisation (too few eligible training folds)"
    model = fit(train,method,alpha)
    return model, score(model,validation), f"{method}  |  α {alpha:g}  |  {detail}"


def split_folds(train, column):
    folds = []
    for value in train[column].unique():
        at = train[column].eq(value)
        if sufficient(train[~at]):
            folds.append((train[~at],train[at]))
    return folds
