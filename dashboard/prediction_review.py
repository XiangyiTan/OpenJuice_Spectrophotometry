"""Independent, append-only prediction review records and per-model statistics."""
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from uuid import uuid4

RESULTS = Path(__file__).resolve().parents[1] / "openjuice_data" / "detection_results"


def fingerprint(model):
    return hashlib.sha256(json.dumps(model, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def result_path(model):
    return RESULTS / ("results_" + fingerprint(model)[:16] + ".csv")


def snapshot(det, blank_id, blank_count, model_path):
    return dict(event_id=uuid4().hex, timestamp_utc=datetime.now(timezone.utc).isoformat(),
                model_sha256=fingerprint(det.model), model_file=Path(model_path).name,
                predicted_type=det.predicted_type, predicted_pct=round(det.predicted_pct, 1),
                unbounded_pct=det.raw_pct, blank_id=blank_id, blank_scans=blank_count,
                integration_ms=55.6, rgbw_frames=json.dumps(det.completed_scans, separators=(",", ":")),
                water_net=json.dumps({k:v.tolist() for k,v in det.reference.items()}, separators=(",", ":")))


def labelled(record, juice, concentration, sample_id=""):
    juice = " ".join(juice.lower().split())
    juice = {"blackcurrent":"blackcurrant", "black currant":"blackcurrant",
             "black":"blackcurrant", "pinapple":"pineapple"}.get(juice, juice)
    if not juice or not juice[0].isalpha():
        raise ValueError("Select or enter the actual juice type.")
    try:
        pct = float(concentration.strip().removesuffix("%"))
    except ValueError:
        raise ValueError("Enter the actual percentage, for example 42.5.") from None
    if not math.isfinite(pct) or not 0 <= pct <= 100:
        raise ValueError("The actual percentage must be between 0 and 100.")
    sample_id = sample_id.strip()
    if sample_id.startswith(("=", "+", "-", "@")):
        raise ValueError("Start the sample ID with a letter or number.")
    error = round(record["predicted_pct"] - pct, 6)
    return dict(**record, sample_id=sample_id, actual_type=juice, actual_pct=pct,
                correct=int(juice == record["predicted_type"]), error_pp=error,
                absolute_error_pp=abs(error))


def store(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+", encoding="utf-8", newline="") as f:
        f.seek(0)
        header = next(csv.reader(f), None)
        if header is not None and header != list(row):
            raise ValueError("Results file has a different header. Check " + str(path))
        f.seek(0, 2)
        writer = csv.DictWriter(f, fieldnames=list(row))
        if header is None:
            writer.writeheader()
        writer.writerow(row)


def summary(path):
    counts = Counter()
    errors = []
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                counts[row["actual_type"], row["predicted_type"]] += 1
                errors.append(abs(float(row["predicted_pct"])-float(row["actual_pct"])))
    return counts, errors


def show_results(parent, model):
    path = result_path(model)
    try:
        counts, errors = summary(path)
    except (OSError, KeyError, TypeError, ValueError, csv.Error) as exc:
        messagebox.showerror("Results", str(exc), parent=parent)
        return
    win = tk.Toplevel(parent)
    win.title("OpenJuice | Stored results")
    win.transient(parent)
    box = ttk.Frame(win, padding=18)
    box.pack(fill="both", expand=True)
    n = len(errors)
    hits = sum(v for (a,b), v in counts.items() if a == b)
    title = (f"{hits}/{n} correct  ({hits/n:.1%})     Mean absolute error  {sum(errors)/n:.1f} pp"
             if n else "No saved tests for this model yet")
    ttk.Label(box, text=title, font=("Segoe UI", 14, "bold")).pack(anchor="w")
    ttk.Label(box, text="Rows show actual type. Columns show predicted type. Each stored prediction counts once.").pack(pady=8)
    names = model["classes"]
    actual = list(names) + sorted({a for a,_ in counts} - set(names))
    grid = ttk.Treeview(box, columns=["actual", *names], show="headings", height=min(12,len(actual)))
    for name in ["actual", *names]:
        grid.heading(name, text=name.title())
        grid.column(name, width=134, anchor="center")
    for name in actual:
        grid.insert("", "end", values=[name.title(), *[counts[name,b] for b in names]])
    grid.pack(fill="both", expand=True)
    entry = ttk.Entry(box)
    entry.insert(0, str(path))
    entry.configure(state="readonly")
    entry.pack(fill="x", pady=(12,0))
    ttk.Button(box, text="Close", command=win.destroy).pack(anchor="e", pady=(10,0))


def ask_review(parent, det, record, done):
    win = tk.Toplevel(parent)
    win.title("OpenJuice | Review prediction")
    win.transient(parent)
    box = ttk.Frame(win, padding=20)
    box.pack()
    ttk.Label(box, text="Model estimate", foreground="#486075").grid(row=0,column=0,columnspan=2,sticky="w")
    ttk.Label(box, text=det.result, font=("Segoe UI",18,"bold"), foreground="#00736d").grid(
        row=1,column=0,columnspan=2,sticky="w",pady=(0,14))
    juice = ttk.Combobox(box, values=[n.title() for n in det.model["classes"]], width=24)
    pct = ttk.Combobox(box, values=list(range(10,101,10)), width=24)
    sample = ttk.Entry(box, width=26)
    for i,(label,widget) in enumerate([("Actual juice",juice),("Actual concentration (%)",pct),
                                        ("Sample ID (optional)",sample)],2):
        ttk.Label(box,text=label).grid(row=i,column=0,sticky="w",padx=(0,18))
        widget.grid(row=i,column=1,sticky="ew",pady=4)
    def finish(save):
        if save:
            try:
                store(result_path(det.model), labelled(record,juice.get(),pct.get(),sample.get()))
            except (OSError,ValueError,csv.Error) as exc:
                messagebox.showerror("Could not store result",str(exc),parent=win)
                return
        win.grab_release()
        win.destroy()
        done(save)
    ttk.Button(box,text="Discard",command=lambda:finish(False)).grid(row=5,column=0,sticky="w",pady=(18,0))
    ttk.Button(box,text="Store result",command=lambda:finish(True)).grid(row=5,column=1,sticky="e",pady=(18,0))
    def close():
        if messagebox.askyesno("Discard result?", "Discard this prediction without saving?", parent=win):
            finish(False)
    win.protocol("WM_DELETE_WINDOW",close)
    win.grab_set()
    juice.focus_set()

