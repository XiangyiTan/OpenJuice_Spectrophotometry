"""Interactive dataset selection, calibration, and held-out scoring."""
import json
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

COLORS = {"blackcurrant":"#724499","orange":"#c96913","pineapple":"#008177","":"#687681"}


class AnalysisTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.rows, self.audit, self.splits = [], [], {}
        self.result = None
        self.busy = False
        self.imported = set()
        self.api = None
        self.loaded = False
        self.status = tk.StringVar(value="Open Analysis to load the recorded datasets.")
        self.choice = tk.StringVar(value="Auto tune")
        self.filter = tk.StringVar()
        self.preset = tk.StringVar(value="Hold out Dec 12")
        self.view = tk.StringVar(value="Absorbance")
        self.figure = Figure(figsize=(7,5), layout="constrained")

        self.comparison = None
        self.pages = ttk.Notebook(self)
        self.pages.pack(fill="both", expand=True)
        workbench = ttk.Frame(self.pages, padding=8)
        self.lab_page = ttk.Frame(self.pages, padding=8)
        self.pages.add(workbench, text="Model workbench")
        self.pages.add(self.lab_page, text="Lab comparison")
        if __package__:
            from .validation_page import ValidationPage
        else:
            from validation_page import ValidationPage
        self.validation = ValidationPage(self.pages, self)
        self.pages.add(self.validation, text="Grouped validation")
        self.setup_lab_page()
        self.pages.bind("<<NotebookTabChanged>>", self.open_lab_page)
        top = ttk.Frame(workbench)
        top.pack(fill="x", pady=(0,8))
        ttk.Button(top, text="Reload recordings", command=self.load).pack(side="left")
        ttk.Button(top, text="Import raw CSV", command=self.add).pack(side="left", padx=5)
        ttk.Button(top, text="Capture audit", command=self.show_audit).pack(side="left")
        ttk.Combobox(top,textvariable=self.preset,state="readonly",width=22,
                     values=["Hold out Dec 12","Hold out Dec 11","Hold out Dec 8",
                             "Hold out 30%, 60%, 90%","Clear assignments"]).pack(side="left",padx=(14,4))
        ttk.Button(top,text="Apply split",command=self.apply_split).pack(side="left")
        ttk.Combobox(top,textvariable=self.choice,state="readonly",width=18,
                     values=["Auto tune","Two-stage white","White ridge","RGBW ridge"]).pack(side="left",padx=(14,4))
        ttk.Button(top,text="Train and validate",command=self.train).pack(side="left")
        ttk.Label(workbench,textvariable=self.status,wraplength=1140).pack(fill="x", pady=(0,8))

        pane = ttk.Panedwindow(workbench, orient="horizontal")
        pane.pack(fill="both", expand=True)
        table = ttk.Frame(pane, padding=(0,0,6,0))
        plot = ttk.Frame(pane, padding=(6,0,0,0))
        pane.add(table,weight=4)
        pane.add(plot,weight=5)
        filter_bar = ttk.Frame(table)
        filter_bar.pack(fill="x", pady=(0,5))
        ttk.Label(filter_bar,text="Filter").pack(side="left",padx=(0,5))
        ttk.Entry(filter_bar,textvariable=self.filter).pack(side="left",fill="x",expand=True)
        for text,value in [("Training","Train"),("Validation","Validation"),("Ignore","")]:
            ttk.Button(filter_bar,text=text,command=lambda val=value: self.assign(val)).pack(side="left",padx=(4,0))
        self.grid_view = self.tree(table,[("split","Split",69),("material","Material",60),("label","Sample",125),
                                         ("scans","Scans",45),("recording","Recording",190)])
        self.grid_view.bind("<<TreeviewSelect>>",lambda _: self.paint())
        self.filter.trace_add("write",lambda *_: self.populate())

        tools = ttk.Frame(plot)
        tools.pack(fill="x")
        selector = ttk.Combobox(tools,textvariable=self.view,state="readonly",width=21,
                                values=["Absorbance","Transmittance","Validation results"])
        selector.pack(side="left")
        selector.bind("<<ComboboxSelected>>",lambda _: self.paint())
        for title,command in [("Save plot",self.save_plot),("Save CSV",self.save_csv),("Save model",self.save_model)]:
            ttk.Button(tools,text=title,command=command).pack(side="left",padx=(5,0))
        self.canvas = FigureCanvasTkAgg(self.figure, master=plot)
        self.canvas.get_tk_widget().pack(fill="both",expand=True)

    @staticmethod
    def tree(parent, columns):
        frame = ttk.Frame(parent)
        frame.pack(fill="both",expand=True)
        keys = [col[0] for col in columns]
        tree = ttk.Treeview(frame, columns=keys, show="headings", selectmode="extended")
        for key, title, width in columns:
            tree.heading(key,text=title)
            tree.column(key,width=width,minwidth=40,stretch=key==keys[-1])
        scroll = ttk.Scrollbar(frame,orient="vertical",command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right",fill="y")
        tree.pack(fill="both",expand=True)
        return tree

    def background(self, message, work, finish, status=None):
        if self.busy:
            return
        if status is None:
            status = self.status
        self.busy = True
        status.set(message)
        results = Queue()

        def run():
            try:
                results.put((True,work()))
            except Exception as exc:
                results.put((False,exc))

        def check():
            try:
                ok, value = results.get_nowait()
            except Empty:
                self.after(80,check)
                return
            self.busy = False
            if ok:
                finish(value)
                if status is self.status:
                    self.open_lab_page()
            else:
                status.set(str(value))
                messagebox.showerror("Analysis", str(value), parent=self)

        Thread(target=run, daemon=True).start()
        self.after(80,check)

    def load(self):
        def work():
            from analysis import dashboard_workbench as api
            rows,audit=api.known_data()
            return api,rows,audit

        def finish(value):
            self.api,self.rows,self.audit = value
            self.result = None
            self.imported.clear()
            self.loaded = True
            self.apply_split()
            self.paint()

        self.background("Cleaning raw recordings and matching water blanks…", work, finish)

    def setup_lab_page(self):
        self.lab_status = tk.StringVar(value="Load the paired 12 December recordings.")
        self.lab_fruit = tk.StringVar(value="blackcurrant")
        self.lab_band = tk.StringVar(value="W_515")
        controls = ttk.Frame(self.lab_page)
        controls.pack(fill="x", pady=(0, 6))
        ttk.Label(controls, text="Juice").pack(side="left", padx=(0, 5))
        fruit = ttk.Combobox(controls, textvariable=self.lab_fruit,
                             values=("blackcurrant", "orange", "pineapple"),
                             state="readonly", width=14)
        fruit.pack(side="left", padx=(0, 12))
        ttk.Label(controls, text="LED / nominal band").pack(side="left", padx=(0, 5))
        self.band_picker = ttk.Combobox(controls, textvariable=self.lab_band,
                                        state="readonly", width=10)
        self.band_picker.pack(side="left", padx=(0, 12))
        for picker in (fruit, self.band_picker):
            picker.bind("<<ComboboxSelected>>", lambda _: self.paint_lab())
        ttk.Button(controls, text="Reload comparison", command=self.load_lab).pack(side="left")
        ttk.Button(controls, text="Save paired CSV", command=self.save_lab_csv).pack(side="left", padx=5)
        ttk.Button(controls, text="Save plot", command=lambda: self.save_figure(self.lab_figure)).pack(side="left")
        ttk.Label(self.lab_page, textvariable=self.lab_status, wraplength=1050).pack(fill="x", pady=(0, 4))
        ttk.Label(self.lab_page, text="Transfer fits hold out both preparations at one concentration. "
                  "Lab readings ≥3 A are shown but excluded from transfer fitting. Device bands are nominal.",
                  wraplength=1050).pack(fill="x", pady=(0, 4))
        self.lab_figure = Figure(figsize=(9, 6), layout="constrained")
        self.lab_canvas = FigureCanvasTkAgg(self.lab_figure, master=self.lab_page)
        self.lab_canvas.get_tk_widget().pack(fill="both", expand=True)

    def open_lab_page(self, _=None):
        if self.pages.select() == str(self.lab_page) and self.comparison is None:
            self.load_lab()

    def load_lab(self):
        def work():
            from analysis import lab_comparison
            return lab_comparison.load_comparison()

        def finish(result):
            self.comparison = result
            self.band_picker["values"] = tuple(result[2].band.unique())
            self.paint_lab()

        self.background("Matching lab spectra and dark/water-corrected OpenJuice captures.",
                        work, finish, status=self.lab_status)

    def paint_lab(self):
        if self.comparison is None:
            return
        from analysis import lab_comparison

        lab, pairs, long, _ = self.comparison
        fruit, band = self.lab_fruit.get(), self.lab_band.get()
        current = pairs[pairs.juice == fruit]
        paired = current.status.eq("Paired")
        missing = ", ".join(f"{row.pct}{row.preparation} ({row.status.lower()})"
                            for row in current[~paired].itertuples())
        lines = [f"{paired.sum()}/{len(current)} paired preparations" + (f"  |  {missing}" if missing else "")]
        rows = long[(long.juice == fruit) & (long.band == band)]
        metrics = lab_comparison.band_metrics(rows)
        if metrics.scored_n:
            lines.append(f"{int(metrics.scored_n)} scored pairs  |  Spearman lab/device {metrics.pair_rho:.2f}"
                         f"  |  MAE raw {metrics.raw_mae:.3f} A / transfer {metrics.transfer_mae:.3f} A")
        elif not lab.nm.min() <= rows.nm.iloc[0] <= lab.nm.max():
            lines.append("Selected sensor band is outside the lab wavelength range.")
        else:
            lines.append(f"{int(metrics.n)} eligible band pairs  |  insufficient for held-out transfer scoring")
        if metrics.concentration_n:
            lines.append(f"Known-juice concentration MAE {metrics.concentration_mae:.1f} percentage points "
                         f"({int(metrics.concentration_n)} held-out preparations)")
        self.lab_status.set("\n".join(lines))
        lab_comparison.plot_comparison(self.lab_figure, lab, rows, fruit, band)
        self.lab_canvas.draw_idle()

    def save_lab_csv(self):
        if self.comparison is not None:
            self.write_csv(self.comparison[2])

    def add(self):
        if self.busy or self.api is None:
            return
        filename = filedialog.askopenfilename(parent=self,filetypes=[("Acquisition CSV","*.csv")])
        if not filename:
            return
        path = Path(filename).resolve()
        known_paths = [(self.api.ROOT/name).resolve() for name in self.api.KNOWN]
        if path in self.imported or path in known_paths or any(r["recording"]==path.name for r in self.rows):
            self.status.set("This recording is already loaded.")
            return
        material = simpledialog.askstring("Material group",
            "Enter the same group for recordings made from the same material.",
            initialvalue=path.stem,parent=self)
        if not material or not material.strip():
            return

        def finish(value):
            rows,audit=value
            captures = {x.get("capture") for x in self.audit} - {None}
            if captures.intersection(x.get("capture") for x in audit):
                messagebox.showerror("Import raw CSV","This file contains capture IDs already loaded.",parent=self)
                self.update_status()
                return
            self.imported.add(path)
            self.rows.extend(rows)
            self.audit.extend(audit)
            self.populate()
            self.paint()
            self.update_status()

        self.background("Checking the selected CSV…",
                        lambda: self.api.clean_file(path,material.strip()),finish)

    def update_status(self):
        count = {name:sum(self.splits.get(self.api.group_key(r))==name for r in self.rows if r["juice"])
                 for name in ("Train","Validation")}
        rejected=sum(r.get("status")!="Accepted" for r in self.audit)
        self.status.set(f"{len(self.rows)} prepared spectra  |  {count['Train']} training  |  "
                        f"{count['Validation']} validation  |  {rejected} excluded scans or file errors")

    def populate(self):
        selected = set(self.grid_view.selection())
        self.grid_view.delete(*self.grid_view.get_children())
        query = self.filter.get().lower()
        for i,row in enumerate(self.rows):
            split = self.splits.get(self.api.group_key(row),"") if row["juice"] else "Control"
            values = (split,row["material"],row["label"],row["scans"],row["recording"])
            if query in " ".join(map(str,values)).lower():
                self.grid_view.insert("","end",iid=str(i),values=values)
        visible = [i for i in selected if self.grid_view.exists(i)]
        if visible:
            self.grid_view.selection_set(visible)

    def apply_split(self):
        if self.busy or self.api is None:
            return
        self.splits.clear()
        preset = self.preset.get()
        for row in self.rows:
            if row["juice"] and preset!="Clear assignments":
                val = (row["pct"] in (30,60,90) if preset.startswith("Hold out 30")
                       else row["material"]==preset.removeprefix("Hold out "))
                self.splits[self.api.group_key(row)] = "Validation" if val else "Train"
        self.populate()
        self.update_status()

    def assign(self, split):
        if self.busy or self.api is None:
            return
        for i in self.grid_view.selection():
            row = self.rows[int(i)]
            if row["juice"]:
                self.splits[self.api.group_key(row)] = split
        self.populate()
        self.update_status()

    def show_audit(self):
        if self.api is None:
            return
        window = tk.Toplevel(self)
        window.title("Raw capture audit")
        window.geometry("950x490")
        tree = self.tree(window,[("source","Recording",205),("material","Material",70),("label","Sample",105),
                                 ("kind","Frame role",85),("capture","Capture",280),("status","Status",240)])
        for row in self.audit:
            tree.insert("","end",values=[row.get(k,"") for k in tree["columns"]])
        ttk.Button(window,text="Save audit CSV",command=lambda: self.write_csv(self.api.pd.DataFrame(self.audit))).pack(pady=6)

    def train(self):
        if self.busy or self.api is None:
            return
        train,validation = [],[]
        for row in self.rows:
            if row["juice"]:
                assignment = self.splits.get(self.api.group_key(row))
                if assignment == "Train":
                    train.append(row)
                elif assignment == "Validation":
                    validation.append(row)
        choice = self.choice.get()

        def finish(result):
            self.result = result
            self.view.set("Validation results")
            self.paint()
            m = self.api.metrics(result[1]).mean()
            self.status.set(f"{result[2]}  |  {len(result[1])} validation rows  |  "
                            f"Balanced type {m.correct:.1%}  |  MAE {m.absolute_error:.2f} pp  |  "
                            f"Exact level {m.exact:.1%}  |  Correct type and within 10 pp {m.joint:.1%}")

        self.background("Fitting on Training and scoring Validation…",
                        lambda: self.api.train_and_validate(train,validation,choice),finish)

    def paint(self):
        self.figure.clear()
        if self.api is None or not self.rows:
            self.canvas.draw_idle()
            return
        if self.view.get()=="Validation results":
            if self.result:
                self.plot_results()
        else:
            self.plot_spectra()
        self.canvas.draw_idle()

    def plot_spectra(self):
        picked = self.grid_view.selection()
        rows = [self.rows[int(i)] for i in (picked or self.grid_view.get_children())]
        view = self.view.get()
        for led,ax in zip("RGBW",self.figure.subplots(2,2).flat):
            bands = [b for b in self.api.SPECTRUM_BANDS if b[0]==led]
            for row in rows:
                a = np.array([row[b] for b in bands])
                values = 100*10**-a if view=="Transmittance" else a
                ax.plot([int(b[2:]) for b in bands],values,color=COLORS[row["juice"]],
                        marker=".",lw=1,alpha=.8 if picked else .35)
            ax.set(title={"R":"Red LED","G":"Green LED","B":"Blue LED","W":"White LED"}[led],
                   xlabel="Wavelength (nm)",ylabel="Transmittance (%)" if view=="Transmittance" else "Absorbance")
            ax.grid(alpha=.2)
            if len(rows)>1 and led=="W":
                for fruit in dict.fromkeys(row["juice"] for row in rows):
                    ax.plot([],[],color=COLORS[fruit],label=fruit.title() or "Control")
                ax.legend(fontsize=7,loc="best")
        title = f"{rows[0]['label']}  ·  {rows[0]['recording']}" if len(rows)==1 else f"{len(rows)} preparation spectra"
        self.figure.suptitle(title)

    def plot_results(self):
        _,d,_ = self.result
        axs = self.figure.subplots(2,2)
        levels = list(range(10,101,10))
        for ax, actual, predicted, names, title in [
                (axs[0,0],"juice","predicted",self.api.NAMES,"Juice type"),
                (axs[0,1],"pct","rounded",levels,"Concentration at nearest 10%")]:
            cm = self.api.pd.crosstab(d[actual],d[predicted]).reindex(index=names,columns=names,fill_value=0)
            ax.imshow(cm,cmap="Blues",vmin=0)
            ax.set(xticks=range(len(names)),yticks=range(len(names)),xticklabels=names,yticklabels=names,
                   title=title,xlabel="Predicted",ylabel="Prepared")
            ax.tick_params(labelsize=8)
            for (i,j),value in np.ndenumerate(cm.to_numpy()):
                ax.text(j,i,value,ha="center",va="center",fontsize=7,
                        color="white" if value and value>cm.to_numpy().max()*.55 else "#253844")
        ax = axs[1,0]
        ax.plot([10,100],[10,100],"--",color="#82919b", lw=1)
        for fruit,g in d.groupby("juice"):
            ax.scatter(g.pct,g.estimate,color=COLORS[fruit],alpha=.8,s=22)
        ax.set(xlabel="Prepared concentration (%)",ylabel="Estimated concentration (%)",title="Continuous estimates")
        ax = axs[1,1]
        ax.axis("off")
        lines = ["Juice                 Recall         MAE"]
        for name,m in self.api.metrics(d).iterrows():
            lines.append(f"{name.title():17} {m.correct:6.1%}   {m.absolute_error:6.2f} pp")
        ax.text(.03,.8,"\n".join(lines),va="top",family="monospace",fontsize=9,
                linespacing=1.55,transform=ax.transAxes)

    def write_csv(self, data):
        path = filedialog.asksaveasfilename(parent=self,defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if path:
            try:
                data.to_csv(path,index=False)
            except OSError as exc:
                messagebox.showerror("Save CSV",str(exc),parent=self)

    def save_csv(self):
        if self.api is None:
            return
        if self.view.get()=="Validation results" and self.result:
            self.write_csv(self.result[1])
        else:
            self.write_csv(self.api.pd.DataFrame([
                dict(r,split=self.splits.get(self.api.group_key(r),"")) for r in self.rows]))

    def save_plot(self):
        self.save_figure(self.figure)

    def save_figure(self, figure):
        if not figure.axes:
            return
        path = filedialog.asksaveasfilename(parent=self,defaultextension=".png",
                                            filetypes=[("PNG","*.png"),("PDF","*.pdf")])
        if path:
            try:
                figure.savefig(path,dpi=220)
            except (ValueError,OSError) as exc:
                messagebox.showerror("Save plot",str(exc),parent=self)

    def save_model(self):
        if self.result is None:
            self.status.set("Train a model before exporting it.")
            return
        path = filedialog.asksaveasfilename(parent=self,defaultextension=".json",filetypes=[("OpenJuice model","*.json")])
        if path:
            try:
                Path(path).write_text(json.dumps(self.result[0],indent=2,allow_nan=False),encoding="utf-8")
            except (ValueError,OSError) as exc:
                messagebox.showerror("Save model",str(exc),parent=self)
