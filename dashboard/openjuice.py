"""OpenJuice bench dashboard. Run with Python 3 after installing requirements."""
import csv
import math
import time
from datetime import datetime, timezone
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    serial = None
    list_ports = None
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

# Native AS7343 18-channel order, sorted by the optical peak wavelength.
BANDS = [(405, "F1", 12), (425, "F2", 6), (450, "FZ", 0),
         (475, "F3", 7), (515, "F4", 8), (550, "F5", 15),
         (555, "FY", 1), (600, "FXL", 2), (640, "F6", 9),
         (690, "F7", 13), (745, "F8", 14), (855, "NIR", 3)]
WAVELENGTH_LIMITS = (385, 880)
# Approximate screen colours for human-visible wavelengths. NIR is neutral.
VISIBLE_LIMITS = (380, 780)
SPECTRAL_COLORS = LinearSegmentedColormap.from_list(
    "visible_wavelength",
    [((nm - 380) / 400, color) for nm, color in [
        (380, "#481477"), (420, "#6531b4"), (460, "#2458e8"),
        (490, "#00a9d4"), (510, "#19b85a"), (550, "#a3d830"),
        (580, "#f1cf19"), (610, "#f08219"), (650, "#e12e30"),
        (700, "#a91e22"), (780, "#541014"),
    ]],
)


def wavelength_color(nm):
    if VISIBLE_LIMITS[0] <= nm <= VISIBLE_LIMITS[1]:
        return SPECTRAL_COLORS((nm - 380) / 400)
    return "#747d8c"
SOURCES = {"White": ("W",), "Red": ("R",), "Green": ("G",), "Blue": ("B",),
           "Sequential RGB": ("R", "G", "B")}
SOURCE_NAMES = {"W": "White", "R": "Red", "G": "Green", "B": "Blue"}
SOURCE_COLORS = {"W": "#007f86", "R": "#c52c38", "G": "#269044", "B": "#2458e8"}
HEADER = ["timestamp_utc", "capture_id", "sample", "kind", "illumination", "gain_code", "full_scale",
          "integration_ms", "blank_id"] + [
    f"{phase}_{i}" for phase in ("dark", "light") for i in range(18)
]


def parse_frame(line):
    parts = line.split(",")
    if len(parts) != 40 or parts[0] not in ("DATA", "PREVIEW") or parts[1] not in SOURCE_NAMES:
        raise ValueError("Unexpected frame")
    numbers = list(map(int, parts[2:]))
    gain, full = numbers[:2]
    if not 1 <= gain <= 8 or full != 10000:
        raise ValueError("Unexpected acquisition configuration")
    counts = numbers[2:]
    if any(not 0 <= value <= 65535 for value in counts):
        raise ValueError("Invalid ADC count")
    return parts[1], (gain, full, counts[:18], counts[18:])


def corrected(frame, idx):
    _, full, dark, light = frame
    if max(dark[idx], light[idx]) >= 0.98 * full:
        return math.nan
    return light[idx] - dark[idx]


class Dashboard:
    def __init__(self, root):
        self.root = root
        root.title("OpenJuice | Spectral instrument")
        root.geometry("1120x740")
        self.port = None
        self.pending = None
        self.started = 0
        self.buffer = bytearray()
        self.live = False
        self.stop_requested = False
        self.blanks = {}
        self.frames = {}
        self.preview = {}
        self.queue = []
        self.batch = {}
        self.capture_id = ""
        self.capture_sample = ""
        self.capture_kind = ""
        self.expected_source = None
        self.connected = False
        self.log = None
        self.file = None
        self.count = 0
        self.demo = False
        self.status = tk.StringVar(value="Disconnected")
        self.sample = tk.StringVar(value="bench-test")
        self.gain = tk.StringVar(value="16x")
        self.illumination = tk.StringVar(value="Sequential RGB")
        self.mode = tk.StringVar(value="Raw counts")
        self.path = tk.StringVar(value="No CSV session")
        self.port_name = tk.StringVar()
        root.columnconfigure(0, weight=1)
        root.rowconfigure(3, weight=1)
        top = ttk.Frame(root, padding=12)
        top.grid(row=0, column=0, sticky="ew")
        ttk.Label(top, text="OPENJUICE", font=("Segoe UI", 22, "bold")).pack(side="left")
        ttk.Label(top, text="  /  Spectral instrument", font=("Segoe UI", 13)).pack(side="left")
        ttk.Label(top, textvariable=self.status).pack(side="right")
        connection = ttk.Frame(root, padding=(12, 0, 12, 8))
        connection.grid(row=1, column=0, sticky="ew")
        ttk.Label(connection, text="Serial port").pack(side="left")
        self.ports = ttk.Combobox(connection, textvariable=self.port_name, width=16, state="readonly")
        self.ports.pack(side="left", padx=5)
        ttk.Button(connection, text="Refresh", command=self.refresh).pack(side="left")
        ttk.Button(connection, text="Connect", command=self.connect).pack(side="left", padx=5)
        ttk.Button(connection, text="Disconnect", command=self.disconnect).pack(side="left")
        ttk.Button(connection, text="Demo", command=self.start_demo).pack(side="left", padx=5)
        ttk.Label(connection, text="Gain").pack(side="left", padx=(18, 3))
        ttk.Combobox(connection, textvariable=self.gain, values=[f"{2**i}x" for i in range(8)],
                     width=7, state="readonly").pack(side="left")
        ttk.Button(connection, text="Apply", command=self.change_gain).pack(side="left", padx=5)
        ttk.Label(connection, text="Light").pack(side="left", padx=(10, 3))
        self.source_menu = ttk.Combobox(connection, textvariable=self.illumination,
                                        values=list(SOURCES), width=15, state="readonly")
        self.source_menu.pack(side="left")
        self.source_menu.bind("<<ComboboxSelected>>", self.source_changed)

        actions = ttk.Frame(root, padding=(12, 0, 12, 8))
        actions.grid(row=2, column=0, sticky="ew")
        ttk.Label(actions, text="Sample ID").pack(side="left")
        ttk.Entry(actions, textvariable=self.sample, width=19).pack(side="left", padx=5)
        ttk.Button(actions, text="New CSV", command=self.open_log).pack(side="left", padx=3)
        ttk.Button(actions, text="Capture", command=lambda: self.request("sample")).pack(side="left", padx=3)
        ttk.Button(actions, text="Set water blank", command=lambda: self.request("blank")).pack(side="left", padx=3)
        ttk.Button(actions, text="Live", command=self.start_live).pack(side="left", padx=3)
        ttk.Button(actions, text="Stop", command=self.stop_live).pack(side="left", padx=3)
        mode = ttk.Combobox(actions, textvariable=self.mode, state="readonly", width=21,
                            values=["Raw counts", "Dark corrected", "Transmittance (%)", "Absorbance"])
        mode.pack(side="right")
        mode.bind("<<ComboboxSelected>>", lambda event: self.draw())

        body = ttk.Frame(root, padding=12)
        body.grid(row=3, column=0, sticky="nsew")
        body.columnconfigure(0, weight=4)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self.fig = Figure(figsize=(7, 5), dpi=100, facecolor="#f7f9fb", layout="constrained")
        layout = self.fig.add_gridspec(2, 1, height_ratios=[24, 1], hspace=0.03)
        self.ax = self.fig.add_subplot(layout[0])
        self.color_ax = self.fig.add_subplot(layout[1], sharex=self.ax)
        self.canvas = FigureCanvasTkAgg(self.fig, master=body)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
        self.table = ttk.Treeview(body, columns=("source", "nm", "dark", "on", "state"), show="headings", height=18)
        for name, title, width in [("source", "Light", 50), ("nm", "nm", 45), ("dark", "Dark", 55),
                                   ("on", "On", 60), ("state", "Quality", 85)]:
            self.table.heading(name, text=title)
            self.table.column(name, width=width, anchor="center")
        self.table.grid(row=0, column=1, sticky="n", padx=(10, 0))
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=2, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)
        bottom = ttk.Frame(root, padding=(12, 0, 12, 12))
        bottom.grid(row=4, column=0, sticky="ew")
        ttk.Label(bottom, textvariable=self.path).pack(side="left")
        self.summary = ttk.Label(bottom, text="Blank: none | Captures: 0")
        self.summary.pack(side="right")
        self.refresh()
        self.draw()
        root.after(50, self.poll)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def refresh(self):
        ports = [p.device for p in list_ports.comports()] if list_ports else []
        self.ports["values"] = ports
        if ports and self.port_name.get() not in ports:
            self.port_name.set(ports[0])

    def connect(self):
        self.disconnect()
        if serial is None:
            self.status.set("Install pyserial: python -m pip install pyserial")
            return
        try:
            self.port = serial.Serial(self.port_name.get(), 115200, timeout=0, write_timeout=1)
            self.port.reset_input_buffer()
            self.status.set("Port open - testing")
            self.pending = "hello"
            self.started = time.monotonic()
            self.root.after(900, self.handshake)
        except (serial.SerialException, ValueError) as exc:
            self.status.set(str(exc))

    def handshake(self):
        if self.port and self.pending == "hello":
            try:
                self.port.write(b"?")
            except serial.SerialException:
                self.disconnect()

    def disconnect(self):
        self.live = False
        self.stop_requested = False
        self.pending = None
        self.demo = False
        self.blanks.clear()
        self.frames.clear()
        self.preview.clear()
        self.queue.clear()
        self.batch.clear()
        self.connected = False
        self.buffer.clear()
        if self.port:
            try:
                self.port.write(b"U")
            except (serial.SerialException, OSError):
                pass
            self.port.close()
        self.port = None
        self.status.set("Disconnected")
        self.draw()

    def start_demo(self):
        self.disconnect()
        self.demo = True
        self.connected = True
        self.status.set("DEMO - synthetic data")

    def open_log(self):
        if self.pending:
            return
        self.stop_live()
        initial = datetime.now().strftime("openjuice_%Y%m%d_%H%M%S.csv")
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=initial,
                                           filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            # Avoid replacing earlier session data.
            file = open(path, "x", newline="", encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("CSV", str(exc))
            return
        if self.file:
            self.file.close()
        self.file = file
        self.log = csv.writer(file)
        self.log.writerow(HEADER)
        file.flush()
        self.blanks.clear()
        self.path.set(str(Path(path)))
        self.count = 0
        self.draw()

    def change_gain(self):
        if self.pending:
            return
        self.stop_live()
        self.blanks.clear()
        self.frames.clear()
        self.preview.clear()
        self.draw()
        if self.demo:
            return
        if self.port and self.connected:
            code = int(math.log2(int(self.gain.get()[:-1]))) + 1
            self.send(str(code), "gain")

    def source_changed(self, event=None):
        self.stop_live()
        # A capture already in flight retains its original source sequence.
        self.draw()

    def status_command(self, command):
        if self.port and self.connected:
            try:
                self.port.write(command.encode("ascii"))
            except (serial.SerialException, OSError):
                self.disconnect()

    def send(self, command, kind):
        try:
            self.port.write(command.encode("ascii"))
            self.pending = kind
            self.started = time.monotonic()
        except serial.SerialException:
            self.disconnect()

    def request(self, kind):
        if self.pending or self.queue:
            return
        if not self.connected:
            self.status.set("Connect the Arduino or start Demo")
            return
        if kind == "blank":
            self.stop_live()
        self.capture_id = datetime.now(timezone.utc).isoformat()
        self.capture_sample = self.sample.get()
        self.capture_kind = kind
        self.queue = list(SOURCES[self.illumination.get()])
        self.batch = {}
        self.preview.clear()
        self.next_source()

    def next_source(self):
        if not self.queue:
            return
        source = self.queue.pop(0)
        self.expected_source = source
        kind = self.capture_kind
        self.status.set(f"Measuring {SOURCE_NAMES[source]}...")
        if self.demo:
            code = int(math.log2(int(self.gain.get()[:-1]))) + 1
            dark = [8] * 18
            light = [8] * 18
            factor = 1.0 if kind == "blank" else 0.6
            centre, width = {"W": (545, 100), "R": (635, 35),
                             "G": (525, 30), "B": (465, 25)}[source]
            for nm, _, i in BANDS:
                light[i] += round(factor * min(9800, 30 + 5000 * math.exp(-((nm - centre) / width)**2)))
            self.accept(source, (code, 10000, dark, light), kind)
        elif self.port:
            self.send(source.lower() if kind == "blank" else source, kind)

    def start_live(self):
        if self.connected:
            self.stop_requested = False
            self.live = True
            self.status_command("V")
            self.request("sample")

    def stop_live(self):
        was_live = self.live
        self.live = False
        if was_live:
            if self.pending in ("sample", "blank") or self.queue:
                self.stop_requested = True
            else:
                self.status_command("S")

    def poll(self):
        if self.port:
            try:
                self.buffer.extend(self.port.read(self.port.in_waiting))
                while b"\n" in self.buffer:
                    raw, _, remainder = self.buffer.partition(b"\n")
                    self.buffer = bytearray(remainder)
                    line = raw.decode("ascii", errors="replace").strip()
                    kind = self.pending
                    if line.startswith("PREVIEW,") and kind == "sample":
                        try:
                            source, frame = parse_frame(line)
                            if source == self.expected_source and self.live:
                                self.preview[source] = frame
                                self.draw()
                        except ValueError:
                            # The final DATA frame remains authoritative.
                            pass
                    if line.startswith("DATA,") and kind in ("sample", "blank"):
                        self.pending = None
                        try:
                            source, frame = parse_frame(line)
                            if source != self.expected_source:
                                raise ValueError("Unexpected illumination in frame")
                            self.accept(source, frame, kind)
                        except ValueError as exc:
                            self.status.set(str(exc))
                            self.live = False
                            self.queue.clear()
                            self.batch.clear()
                            self.preview.clear()
                    elif line.startswith("ERR,"):
                        self.pending = None
                        self.live = False
                        self.queue.clear()
                        self.batch.clear()
                        self.preview.clear()
                        self.status.set(line)
                    elif line.startswith("OPENJUICE,") or line == "OK":
                        self.pending = None
                        if kind == "hello":
                            if line != "OPENJUICE,2":
                                self.disconnect()
                                self.status.set("Upload RGB firmware (protocol v2) first")
                                continue
                            self.connected = True
                            self.send("5", "gain")
                        elif kind == "gain":
                            self.status.set("Connected")
                if self.pending and time.monotonic() - self.started > 6:
                    self.disconnect()
                    self.status.set("Timeout - verify firmware and close Serial Monitor")
            except (serial.SerialException, OSError) as exc:
                self.disconnect()
                self.status.set(str(exc))
        if self.live and not self.pending and time.monotonic() - self.started > 0.9:
            self.started = time.monotonic()
            self.request("sample")
        self.root.after(50, self.poll)

    def accept(self, source, frame, kind):
        self.batch[source] = frame
        self.preview.pop(source, None)
        gain, full, dark, light = frame
        stamp = datetime.now(timezone.utc).isoformat()
        self.gain.set(f"{2**(gain-1)}x")
        reference = self.blanks.get(source)
        blank_id = reference[1] if reference and reference[0][:2] == frame[:2] else ""
        if kind == "blank":
            blank_id = self.capture_id
        if self.log and not self.demo:
            self.log.writerow([stamp, self.capture_id, self.capture_sample, kind, source,
                               gain, full, 27.8, blank_id,
                               *dark, *light])
            self.file.flush()
        if self.queue:
            # Update immediately; during live acquisition, retain the latest
            # completed trace for other colours until their turn comes.
            if not self.live:
                self.frames = dict(self.batch)
            else:
                self.frames[source] = frame
            self.draw()
            self.next_source()
            return
        self.frames = dict(self.batch)
        if kind == "blank":
            for light_source, data in self.frames.items():
                self.blanks[light_source] = (data, self.capture_id)
        self.count += 1
        if self.stop_requested:
            self.stop_requested = False
            self.status_command("S")
        self.status.set("DEMO - synthetic data" if self.demo else
                        "Water blank saved" if kind == "blank" else "Capture complete")
        self.draw()

    def draw(self):
        self.ax.clear()
        self.color_ax.clear()
        self.ax.tick_params(axis="x", labelbottom=False)
        self.ax.set_ylabel(self.mode.get())
        self.ax.set_xlim(*WAVELENGTH_LIMITS)
        self.ax.grid(alpha=0.2)
        title = "AS7343 spectral bands"
        if self.live:
            title = "Live preview — latest trace per light (sequential)"
        elif self.queue or self.pending in ("sample", "blank"):
            title = "Acquiring spectrum"
        self.ax.set_title(title)
        self.ax.set_facecolor("white")
        self.color_ax.imshow(
            np.linspace(0, 1, 800)[None, :], aspect="auto",
            extent=(380, 780, 0, 1), cmap=SPECTRAL_COLORS,
            interpolation="bilinear", vmin=0, vmax=1,
        )
        self.color_ax.axvspan(780, WAVELENGTH_LIMITS[1], color="#747d8c")
        self.color_ax.text(830, 0.5, "NIR", ha="center", va="center",
                           color="white", fontsize=9, fontweight="bold")
        self.color_ax.set_xlim(*WAVELENGTH_LIMITS)
        self.color_ax.set_yticks([])
        self.color_ax.set_xticks([400, 450, 500, 550, 600, 650, 700, 750, 800, 850])
        self.color_ax.set_xlabel("Nominal wavelength (nm) — approximate visible colours")
        self.color_ax.tick_params(axis="x", length=3, labelbottom=True)
        self.table.delete(*self.table.get_children())
        mode = self.mode.get()
        displayed = dict(self.frames)
        if self.live:
            displayed.update(self.preview)
        for source in SOURCES[self.illumination.get()]:
            if source not in displayed:
                continue
            frame = displayed[source]
            _, full, dark, light = frame
            x = [nm for nm, _, _ in BANDS]
            ids = [i for _, _, i in BANDS]
            name = SOURCE_NAMES[source]
            color = SOURCE_COLORS[source]
            reference = self.blanks.get(source)
            blank = reference[0] if reference and reference[0][:2] == frame[:2] else None
            if mode == "Raw counts":
                self.ax.plot(x, [light[i] for i in ids], "-", label=name, color=color)
                self.ax.plot(x, [dark[i] for i in ids], ":", color=color, alpha=0.45)
                self.ax.scatter(x, [light[i] for i in ids],
                                c=[wavelength_color(nm) for nm in x],
                                edgecolors="#263238", linewidths=0.6, s=40, zorder=3)
                self.ax.set_ylim(bottom=0)
            else:
                values = []
                for i in ids:
                    v = corrected(frame, i)
                    if mode != "Dark corrected":
                        b = corrected(blank, i) if blank else math.nan
                        v = v / b if b >= 10 and v >= 10 else math.nan
                        v = v * 100 if mode == "Transmittance (%)" else -math.log10(v) if v > 0 else math.nan
                    values.append(v)
                self.ax.plot(x, values, "-", color=color, label=name)
                self.ax.scatter(x, values, c=[wavelength_color(nm) for nm in x],
                                edgecolors="#263238", linewidths=0.6, s=40, zorder=3)
            for nm, _, i in BANDS:
                flag = "SAT" if max(light[i], dark[i]) >= full * 0.98 else "LOW" if light[i] - dark[i] < 10 else "OK"
                self.table.insert("", "end", values=(name, nm, dark[i], light[i], flag))
        selected = SOURCES[self.illumination.get()]
        if displayed and mode == "Raw counts":
            self.ax.axhline(10000, color="#c94b45", ls="--", label="ADC ceiling")
        if self.ax.lines:
            self.ax.legend(loc="upper right")
        if mode in ("Transmittance (%)", "Absorbance") and any(
                source not in self.blanks for source in selected):
            self.ax.text(0.5, 0.5, "Water blank required for each light",
                         transform=self.ax.transAxes, ha="center")
        calibrated = sum(source in self.blanks for source in selected)
        self.summary.config(text=f"Blanks: {calibrated}/{len(selected)} | Captures: {self.count}")
        self.canvas.draw_idle()

    def close(self):
        self.disconnect()
        if self.file:
            self.file.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Dashboard(root)
    root.mainloop()
