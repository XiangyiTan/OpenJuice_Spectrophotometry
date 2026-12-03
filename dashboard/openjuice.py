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
HEADER = ["timestamp_utc", "sample", "kind", "gain_code", "full_scale",
          "integration_ms", "blank_id"] + [
    f"{phase}_{i}" for phase in ("dark", "light") for i in range(18)
]


def parse_frame(line):
    parts = line.split(",")
    if len(parts) != 39 or parts[0] != "DATA":
        raise ValueError("Unexpected frame")
    numbers = list(map(int, parts[1:]))
    gain, full = numbers[:2]
    if not 1 <= gain <= 8 or full != 10000:
        raise ValueError("Unexpected acquisition configuration")
    counts = numbers[2:]
    if any(not 0 <= value <= 65535 for value in counts):
        raise ValueError("Invalid ADC count")
    return gain, full, counts[:18], counts[18:]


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
        self.blank = None
        self.blank_id = ""
        self.frame = None
        self.log = None
        self.file = None
        self.count = 0
        self.demo = False
        self.status = tk.StringVar(value="Disconnected")
        self.sample = tk.StringVar(value="bench-test")
        self.gain = tk.StringVar(value="16x")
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
        self.table = ttk.Treeview(body, columns=("nm", "dark", "on", "state"), show="headings", height=12)
        for name, title, width in [("nm", "nm", 55), ("dark", "Dark", 60),
                                   ("on", "On", 60), ("state", "Quality", 85)]:
            self.table.heading(name, text=title)
            self.table.column(name, width=width, anchor="center")
        self.table.grid(row=0, column=1, sticky="n", padx=(10, 0))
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
        self.pending = None
        self.demo = False
        self.blank = None
        self.blank_id = ""
        self.frame = None
        self.buffer.clear()
        if self.port:
            self.port.close()
        self.port = None
        self.status.set("Disconnected")
        self.draw()

    def start_demo(self):
        self.disconnect()
        self.demo = True
        self.status.set("DEMO - synthetic data")

    def open_log(self):
        if self.pending:
            return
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
        self.blank = None
        self.blank_id = ""
        self.path.set(str(Path(path)))
        self.count = 0
        self.draw()

    def change_gain(self):
        if self.pending:
            return
        self.stop_live()
        self.blank = None
        self.blank_id = ""
        self.draw()
        if self.demo:
            return
        if self.port:
            code = int(math.log2(int(self.gain.get()[:-1]))) + 1
            self.send(str(code), "gain")

    def send(self, command, kind):
        try:
            self.port.write(command.encode("ascii"))
            self.pending = kind
            self.started = time.monotonic()
        except serial.SerialException:
            self.disconnect()

    def request(self, kind):
        if self.pending:
            return
        if kind == "blank":
            self.stop_live()
        if self.demo:
            code = int(math.log2(int(self.gain.get()[:-1]))) + 1
            dark = [8] * 18
            light = [8] * 18
            factor = 1.0 if kind == "blank" else 0.6
            for nm, _, i in BANDS:
                light[i] += round(factor * min(9800, 500 + 5000 * math.exp(-((nm - 545) / 100)**2)))
            self.accept((code, 10000, dark, light), kind)
        elif self.port:
            self.send("M", kind)
        else:
            self.status.set("Connect the Arduino or start Demo")

    def start_live(self):
        if self.demo or self.port:
            self.live = True
            self.request("sample")

    def stop_live(self):
        self.live = False

    def poll(self):
        if self.port:
            try:
                self.buffer.extend(self.port.read(self.port.in_waiting))
                while b"\n" in self.buffer:
                    raw, _, remainder = self.buffer.partition(b"\n")
                    self.buffer = bytearray(remainder)
                    line = raw.decode("ascii", errors="replace").strip()
                    kind = self.pending
                    if line.startswith("DATA,") and kind in ("sample", "blank"):
                        self.pending = None
                        try:
                            self.accept(parse_frame(line), kind)
                        except ValueError as exc:
                            self.status.set(str(exc))
                            self.live = False
                    elif line.startswith("ERR,"):
                        self.pending = None
                        self.live = False
                        self.status.set(line)
                    elif line.startswith("OPENJUICE,") or line == "OK":
                        self.pending = None
                        self.status.set("Connected")
                        if kind == "hello":
                            self.send("5", "gain")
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

    def accept(self, frame, kind):
        self.frame = frame
        gain, full, dark, light = frame
        stamp = datetime.now(timezone.utc).isoformat()
        self.gain.set(f"{2**(gain-1)}x")
        if kind == "blank":
            self.blank, self.blank_id = frame, stamp
        if self.blank and self.blank[:2] != frame[:2]:
            self.blank = None
            self.blank_id = ""
        if self.log and not self.demo:
            self.log.writerow([stamp, self.sample.get(), kind, gain, full, 27.8, self.blank_id,
                               *dark, *light])
            self.file.flush()
        self.count += 1
        self.status.set("DEMO - synthetic data" if self.demo else "Capture complete")
        self.draw()

    def draw(self):
        self.ax.clear()
        self.color_ax.clear()
        self.ax.tick_params(axis="x", labelbottom=False)
        self.ax.set_ylabel(self.mode.get())
        self.ax.set_xlim(*WAVELENGTH_LIMITS)
        self.ax.grid(alpha=0.2)
        self.ax.set_title("AS7343 spectral bands")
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
        if self.frame:
            _, full, dark, light = self.frame
            x = [nm for nm, _, _ in BANDS]
            ids = [i for _, _, i in BANDS]
            mode = self.mode.get()
            if mode == "Raw counts":
                for values, label, color in [(light, "LED on", "#007f86"), (dark, "LED off", "#78869a")]:
                    self.ax.plot(x, [values[i] for i in ids], "-",
                                 marker="o" if label == "LED off" else None,
                                 label=label, color=color)
                self.ax.scatter(x, [light[i] for i in ids],
                                c=[wavelength_color(nm) for nm in x],
                                edgecolors="#263238", linewidths=0.6, s=40, zorder=3)
                self.ax.axhline(full, color="#c94b45", ls="--", label="ADC ceiling")
                self.ax.legend(loc="upper right")
                self.ax.set_ylim(bottom=0)
            else:
                values = []
                for i in ids:
                    v = corrected(self.frame, i)
                    if mode != "Dark corrected":
                        b = corrected(self.blank, i) if self.blank else math.nan
                        v = v / b if b > 0 and v > 0 else math.nan
                        v = v * 100 if mode == "Transmittance (%)" else -math.log10(v) if v > 0 else math.nan
                    values.append(v)
                self.ax.plot(x, values, "-", color="#007f86")
                self.ax.scatter(x, values, c=[wavelength_color(nm) for nm in x],
                                edgecolors="#263238", linewidths=0.6, s=40, zorder=3)
                if mode != "Dark corrected" and not self.blank:
                    self.ax.text(0.5, 0.5, "Water blank required", transform=self.ax.transAxes, ha="center")
            for nm, _, i in BANDS:
                flag = "SAT" if max(light[i], dark[i]) >= full * 0.98 else "LOW" if light[i] - dark[i] < 10 else "OK"
                self.table.insert("", "end", values=(nm, dark[i], light[i], flag))
        self.summary.config(text=f"Blank: {'set' if self.blank else 'none'} | Captures: {self.count}")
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
