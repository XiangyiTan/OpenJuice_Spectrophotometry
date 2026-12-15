"""OpenJuice bench dashboard. Run with Python 3 after installing requirements."""
import csv
import math
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import winsound
except ImportError:
    winsound = None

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

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

if __package__:
    from .analysis_tab import AnalysisTab
    from . import prediction_review as review
    from .auto_detect import DEFAULT_MODEL, Detector, load_model, SETTLE_SECONDS, SCAN_COUNT
else:
    from analysis_tab import AnalysisTab
    import prediction_review as review
    from auto_detect import DEFAULT_MODEL, Detector, load_model, SETTLE_SECONDS, SCAN_COUNT

# Native AS7343 18-channel order, sorted by the optical peak wavelength.
BANDS = [(405, "F1", 12), (425, "F2", 6), (450, "FZ", 0),
         (475, "F3", 7), (515, "F4", 8), (550, "F5", 15),
         (555, "FY", 1), (600, "FXL", 2), (640, "F6", 9),
         (690, "F7", 13), (745, "F8", 14), (855, "NIR", 3)]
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
           "Sequential RGB": ("R", "G", "B"), "Sequential RGBW": ("R", "G", "B", "W")}
EXPOSURES = {"27.8 ms": (10000, "q"), "55.6 ms": (20000, "t"), "111.2 ms": (40000, "y")}
EXPOSURE_COMMAND = {full: command for full, command in EXPOSURES.values()}
SOURCE_NAMES = {"W": "White", "R": "Red", "G": "Green", "B": "Blue"}
SOURCE_COLORS = {"W": "#007f86", "R": "#c52c38", "G": "#269044", "B": "#2458e8"}
DEFAULT_GAIN_PROFILE = "RGB 8x / W 1x"
PROFILE_GAIN_CODES = {"R": 4, "G": 4, "B": 4, "W": 1}
HEADER = ["timestamp_utc", "capture_id", "sample", "kind", "illumination", "gain_code", "full_scale",
          "integration_ms", "blank_id", "light_state", "frame_type", "device_ms", "phase_elapsed_ms"] + [
    f"count_{i}" for i in range(18)
]
WATER_MODES = ("Sample + water", "Sample - water", "Transmittance (%)", "Absorbance")
REPEAT_OPTIONS = (10, 50)
SCAN_SOURCES = SOURCES["Sequential RGBW"]
SCAN_HEADER = ["capture_id", "sample", "scan_index"] + [
    f"{source}_{field}" for source in SCAN_SOURCES
    for field in ("gain_x", "integration_ms", "blank_id",
                  *(f"{nm}_net_counts" for nm, _, _ in BANDS),
                  *(f"{nm}_transmittance_pct" for nm, _, _ in BANDS))
]


def parse_frame(line):
    parts = line.split(",")
    if len(parts) != 24 or parts[0] not in ("DARK", "DATA", "PREVIEW") or parts[1] not in SOURCE_NAMES:
        raise ValueError("Unexpected frame")
    numbers = list(map(int, parts[2:]))
    gain, full = numbers[:2]
    if not 1 <= gain <= 8 or full not in EXPOSURE_COMMAND:
        raise ValueError("Unexpected acquisition configuration")
    tick, elapsed = numbers[2:4]
    counts = numbers[4:]
    if any(not 0 <= value <= 65535 for value in counts):
        raise ValueError("Invalid ADC count")
    return parts[0], parts[1], gain, full, tick, elapsed, counts


def corrected(frame, idx):
    _, full, dark, light = frame
    if max(dark[idx], light[idx]) >= 0.98 * full:
        return math.nan
    return light[idx] - dark[idx]


def average_blank(frames):
    gain, full = frames[0][:2]
    if any(frame[:2] != (gain, full) for frame in frames):
        raise ValueError("Water repeats must use the same gain and integration")
    counts = np.asarray([frame[2:] for frame in frames], dtype=float)
    average = counts.mean(axis=0)
    average[:, (counts >= 0.98 * full).any(axis=(0, 1))] = np.nan
    return gain, full, *average.tolist()


def band_value(mode, frame, blank, idx):
    if mode == "Raw counts":
        return frame[3][idx]
    sample = corrected(frame, idx)
    if mode in ("Dark corrected", "Sample + water"):
        return sample
    water = corrected(blank, idx) if blank is not None else math.nan
    if mode == "Sample - water":
        return sample - water
    if water < 10 or sample < 10 or not math.isfinite(water) or not math.isfinite(sample):
        return math.nan
    ratio = sample / water
    return 100 * ratio if mode == "Transmittance (%)" else -math.log10(ratio)


class Dashboard:
    protocol_version = 4
    review_pending = False
    last_screen = None
    detector = None
    blank_size = 0

    def __init__(self, root):
        self.root = root
        root.title("OpenJuice | Acquisition dashboard")
        root.geometry("1230x740")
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
        self.batch_rows = []
        self.blank_repeats = []
        self.blank_rows = []
        self.sample_indices = {}
        self.sample_index = None
        self.repeat_remaining = 0
        self.repeat_target = 0
        self.auto_profile = None
        self.scan_file = None
        self.scan_log = None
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
        self.gain = tk.StringVar(value=DEFAULT_GAIN_PROFILE)
        self.exposure = tk.StringVar(value="55.6 ms")
        self.illumination = tk.StringVar(value="Sequential RGBW")
        self.mode = tk.StringVar(value="Raw counts")
        self.water_scans = tk.StringVar(value="5")
        self.path = tk.StringVar(value="No CSV session")
        self.port_name = tk.StringVar()
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)
        top = ttk.Frame(root, padding=12)
        top.grid(row=0, column=0, sticky="ew")
        ttk.Label(top, text="OPENJUICE", font=("Segoe UI", 22, "bold")).pack(side="left")
        ttk.Label(top, text="  /  Spectrophotometer", font=("Segoe UI", 13)).pack(side="left")
        ttk.Label(top, textvariable=self.status).pack(side="right")
        tabs = ttk.Notebook(root)
        tabs.grid(row=1, column=0, sticky="nsew")
        acquisition = ttk.Frame(tabs)
        acquisition.columnconfigure(0, weight=1)
        acquisition.rowconfigure(3, weight=1)
        analysis = AnalysisTab(tabs)
        tabs.add(acquisition, text="Acquisition")
        tabs.add(analysis, text="Analysis")

        def load_analysis(_):
            if tabs.select() == str(analysis) and not analysis.loaded:
                analysis.load()

        tabs.bind("<<NotebookTabChanged>>", load_analysis)

        connection = ttk.Frame(acquisition, padding=(12, 0, 12, 8))
        connection.grid(row=0, column=0, sticky="ew")
        ttk.Label(connection, text="Serial port").pack(side="left")
        self.ports = ttk.Combobox(connection, textvariable=self.port_name, width=16, state="readonly")
        self.ports.pack(side="left", padx=5)
        ttk.Button(connection, text="Refresh", command=self.refresh).pack(side="left")
        ttk.Button(connection, text="Connect", command=self.connect).pack(side="left", padx=5)
        ttk.Button(connection, text="Disconnect", command=self.disconnect).pack(side="left")
        ttk.Button(connection, text="Demo", command=self.start_demo).pack(side="left", padx=5)
        ttk.Label(connection, text="Gain").pack(side="left", padx=(18, 3))
        ttk.Combobox(connection, textvariable=self.gain,
                     values=[DEFAULT_GAIN_PROFILE, "Auto"] + [f"{2**i}x" for i in range(8)],
                     width=17, state="readonly").pack(side="left")
        ttk.Label(connection, text="Integration").pack(side="left", padx=(8, 3))
        ttk.Combobox(connection, textvariable=self.exposure, values=list(EXPOSURES),
                     width=9, state="readonly").pack(side="left")
        ttk.Button(connection, text="Apply", command=self.change_gain).pack(side="left", padx=5)
        ttk.Label(connection, text="Light").pack(side="left", padx=(10, 3))
        self.source_menu = ttk.Combobox(connection, textvariable=self.illumination,
                                        values=list(SOURCES), width=17, state="readonly")
        self.source_menu.pack(side="left")
        self.source_menu.bind("<<ComboboxSelected>>", self.source_changed)

        actions = ttk.Frame(acquisition, padding=(12, 0, 12, 8))
        actions.grid(row=1, column=0, sticky="ew")
        ttk.Label(actions, text="Sample ID").pack(side="left")
        ttk.Entry(actions, textvariable=self.sample, width=19).pack(side="left", padx=5)
        ttk.Button(actions, text="New CSV", command=self.open_log).pack(side="left", padx=3)
        ttk.Button(actions, text="Capture", command=lambda: self.request("sample")).pack(side="left", padx=3)
        for repeats in REPEAT_OPTIONS:
            ttk.Button(actions, text=f"Repeat {repeats}",
                       command=lambda n=repeats: self.request("sample", n)).pack(side="left", padx=3)
        ttk.Button(actions, text="Set water blank", command=lambda: self.request("blank")).pack(side="left", padx=3)
        ttk.Label(actions, text="Water scans").pack(side="left", padx=(5, 2))
        ttk.Spinbox(actions, from_=1, to=10, textvariable=self.water_scans, width=3,
                    state="readonly").pack(side="left", padx=(0, 5))
        ttk.Button(actions, text="Live", command=self.start_live).pack(side="left", padx=3)
        ttk.Button(actions, text="Stop", command=self.stop_acquisition).pack(side="left", padx=3)
        ttk.Button(actions, text="Save figure", command=self.save_figure).pack(side="left", padx=3)
        mode = ttk.Combobox(actions, textvariable=self.mode, state="readonly", width=21,
                            values=("Raw counts", "Dark corrected", *WATER_MODES))
        mode.pack(side="right")
        mode.bind("<<ComboboxSelected>>", lambda event: self.draw())

        self.model_path = DEFAULT_MODEL
        self.auto_hint = tk.StringVar(value="Set a 5-scan RGBW water blank, then start detection.")
        self.auto_result = tk.StringVar()
        auto = ttk.Frame(acquisition, padding=(12, 0, 12, 4))
        auto.grid(row=2, column=0, sticky="ew")
        self.auto_button = ttk.Button(auto, text="Auto detect", command=self.toggle_detector)
        self.auto_button.pack(side="left")
        choose = ttk.Button(auto, text="Choose model", command=self.choose_model)
        choose.pack(side="left", padx=5)
        ttk.Button(auto, text="Results", command=self.results_window).pack(side="left")
        ttk.Label(auto, textvariable=self.auto_result, foreground="#00736d",
                  font=("Segoe UI", 15, "bold")).pack(side="left", padx=10)
        ttk.Label(auto, textvariable=self.auto_hint).pack(side="left", padx=6)
        self.auto_locked = [choose, *[w for w in connection.winfo_children()
                             if isinstance(w, ttk.Combobox) or w.cget("text") == "Apply"],
                            *[w for w in actions.winfo_children()
                             if isinstance(w, (ttk.Button, ttk.Spinbox, ttk.Entry))
                             and w != mode and (not isinstance(w, ttk.Button) or w.cget("text") != "Stop")]]

        body = ttk.Frame(acquisition, padding=12)
        body.grid(row=3, column=0, sticky="nsew")
        body.columnconfigure(0, weight=4)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self.fig = Figure(figsize=(9, 6), dpi=100, facecolor="white", layout="constrained")
        self.axes = self.fig.subplots(2, 2).flatten()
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
        bottom = ttk.Frame(acquisition, padding=(12, 0, 12, 12))
        bottom.grid(row=4, column=0, sticky="ew")
        ttk.Label(bottom, textvariable=self.path).pack(side="left")
        self.summary = ttk.Label(bottom, text="Blank: none | Captures: 0")
        self.summary.pack(side="right")
        self.refresh(auto_connect=True)
        self.draw()
        root.after(50, self.poll)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def results_window(self):
        try:
            model = self.detector.model if self.detector else load_model(self.model_path)[1]
        except (ImportError, OSError, ValueError) as exc:
            self.status.set(str(exc))
            return
        review.show_results(self.root, model)

    def oled(self, title="", value="", hint=""):
        if self.protocol_version != 5:
            return
        packet = "!" + ("|".join((title, value, hint)) if title else "") + "\n"
        if packet != self.last_screen:
            self.last_screen = packet
            self.status_command(packet)

    def update_screen(self, det):
        if det.completed:
            hint = "Limit - review on PC" if det.predicted_pct != det.raw_pct else "Review on PC"
            self.oled(det.predicted_type.title(), f"{det.predicted_pct:.1f}%", hint)
        elif not det.armed:
            self.oled("Change sample", "Remove", "Wait for empty slot")
        elif det.settling:
            self.oled("Seat cuvette", f"Wait {SETTLE_SECONDS:g}s", "Close lid")
        elif det.source != "W" or det.frames:
            self.oled("Detecting", f"Scan {len(det.scans)+1}/{SCAN_COUNT}", "Keep lid closed")
        elif det.message.startswith("Empty"):
            self.oled("Waiting for sample", "Insert", "Then close lid")
        elif "lid" in det.message.lower():
            self.oled("Light detected", "Close lid", "Keep sample still")
        elif "water" in det.message.lower():
            self.oled("Water or dilute", "Check", "Check sample")
        else:
            self.oled("Check sample", "Retrying", "Keep sample still")

    def review_result(self, det):
        self.review_pending = True
        record = review.snapshot(det, self.blanks["W"][1], self.blank_size, self.model_path)

        def finished(saved):
            self.review_pending = False
            if self.detector is det:
                self.status.set(("Result stored" if saved else "Result discarded") + " | CSV paused")
                self.auto_hint.set(det.message)
                self.auto_result.set("")
                det.result = ""
                det.completed = None
                self.oled("Stored" if saved else "Discarded", "Remove", "Wait for empty slot")
                self.auto_due = 0

        self.auto_hint.set("Review the estimate on the PC. Monitoring paused.")
        self.root.after_idle(lambda: review.ask_review(self.root, det, record, finished))

    def choose_model(self):
        if self.detector or self.pending or self.live:
            self.status.set("Stop acquisition before changing the model")
            return
        path = filedialog.askopenfilename(title="OpenJuice model", initialdir=self.model_path.parent,
                                          filetypes=[("OpenJuice JSON", "*.json")])
        if path:
            try:
                load_model(path)
            except (ImportError, OSError, ValueError) as exc:
                self.status.set(str(exc))
                return
            self.model_path = Path(path)
            self.auto_hint.set("Selected " + str(self.model_path.parent.name) + "/" + self.model_path.name)

    def toggle_detector(self):
        if self.detector:
            self.stop_acquisition()
            return
        if not self.connected or self.demo or not self.port:
            self.status.set("Connect the Arduino for automatic prediction")
            return
        if self.pending or self.queue or self.live:
            self.status.set("Stop acquisition and wait for completion first")
            return
        if (self.gain.get() != DEFAULT_GAIN_PROFILE or self.exposure.get() != "55.6 ms"
                or self.illumination.get() != "Sequential RGBW"):
            self.status.set("Select Sequential RGBW, RGB 8x / W 1x and 55.6 ms")
            return
        if self.blank_size < 5:
            self.status.set("Set a water blank with at least 5 scans first")
            return
        try:
            self.detector = Detector(self.blanks, self.model_path)
        except (ImportError, OSError, ValueError) as exc:
            self.status.set(str(exc))
            return
        self.last_screen = None
        self.auto_button.configure(text="Stop detection")
        self.auto_result.set("")
        self.auto_hint.set(self.detector.message)
        self.status.set("Auto detection | " + self.model_path.name + " | CSV paused")
        self.auto_due = 0
        for widget in self.auto_locked:
            widget.state(["disabled"])
        self.update_screen(self.detector)

    def end_detector(self):
        if not self.detector:
            return
        self.detector = None
        self.oled()
        for widget in self.auto_locked:
            widget.state(["!disabled"])
        self.auto_button.configure(text="Auto detect")
        self.auto_result.set("")
        self.auto_hint.set("Detection off. Manual collection available after the current exposure.")
        self.status.set("Finishing exposure" if self.pending == "detect" else "Detection stopped")

    def monitor(self):
        if self.detector and not self.review_pending and not self.pending and time.monotonic() >= self.auto_due:
            source = self.detector.source
            self.expected_source = source
            self.current_gain = PROFILE_GAIN_CODES[source]
            self.current_full = 20000
            self.dark_frame = None
            self.send(f"{self.current_gain}t{source}", "detect")

    def detector_frame(self, phase, source, gain, full, counts):
        # Drain the last response even if Stop was clicked during exposure.
        if phase == "DARK":
            self.dark_frame = (gain, full, counts)
        elif phase == "DATA":
            self.pending = None
            if not self.detector:
                self.status.set("Detection stopped")
                return
            if self.dark_frame is None:
                raise ValueError("Missing detector dark frame")
            det = self.detector
            det.feed(source, (gain, full, self.dark_frame[2], counts))
            delay = SETTLE_SECONDS if det.settling else (0.15 if det.source == "W" and not det.frames else 0)
            self.auto_due = time.monotonic() + delay
            self.auto_hint.set(det.message)
            self.auto_result.set(det.result)
            self.update_screen(det)
            if det.completed and self.detector is det:
                self.frames = det.completed
                self.preview.clear()
                self.capture_sample = f"Auto estimate | {SCAN_COUNT}-scan mean | " + det.result
                self.sample_index = None
                self.draw()
                self.play_completion_sound()
                self.review_result(det)

    def refresh(self, auto_connect=False):
        devices = list(list_ports.comports()) if list_ports else []
        ports = [p.device for p in devices]
        self.ports["values"] = ports
        if ports and self.port_name.get() not in ports:
            self.port_name.set(ports[0])
        if auto_connect:
            nanos = [p.device for p in devices if p.vid == 0x2341 and
                     p.pid in (0x005A, 0x805A, 0x015A, 0x025A)]
            if len(nanos) == 1:
                self.port_name.set(nanos[0])
                self.connect()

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
        self.end_detector()
        had_session = self.connected
        self.live = False
        self.stop_requested = False
        self.pending = None
        self.demo = False
        self.blank_size = 0
        self.blanks.clear()
        self.frames.clear()
        self.preview.clear()
        self.queue.clear()
        self.batch.clear()
        self.blank_repeats.clear()
        self.blank_rows.clear()
        self.repeat_remaining = 0
        self.repeat_target = 0
        self.auto_profile = None
        self.connected = False
        self.buffer.clear()
        if self.port:
            try:
                if had_session:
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
        if self.detector:
            return
        if self.pending:
            return
        self.stop_live()
        initial = datetime.now().strftime("openjuice_%Y%m%d_%H%M%S.csv")
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=initial,
                                           filetypes=[("CSV", "*.csv")])
        if not path:
            return
        scan_path = Path(path).with_suffix(".scans.csv")
        if scan_path.exists():
            messagebox.showerror("CSV", "A scan summary with this name already exists. Choose a new name.")
            return
        file = None
        try:
            # Avoid replacing earlier session data.
            file = open(path, "x", newline="", encoding="utf-8")
            scan_file = scan_path.open("x", newline="", encoding="utf-8")
        except OSError as exc:
            if file is not None:
                file.close()
            messagebox.showerror("CSV", str(exc))
            return
        if self.file:
            self.file.close()
        self.file = file
        self.log = csv.writer(file)
        self.log.writerow(HEADER)
        file.flush()
        if self.scan_file:
            self.scan_file.close()
        self.scan_file = scan_file
        self.scan_log = csv.writer(scan_file)
        self.scan_log.writerow(SCAN_HEADER)
        scan_file.flush()
        self.sample_indices.clear()
        self.sample_index = None
        self.auto_profile = None
        self.blank_size = 0
        self.blanks.clear()
        self.frames.clear()
        self.preview.clear()
        self.path.set(str(Path(path)))
        self.count = 0
        self.draw()

    def change_gain(self):
        if self.detector:
            return
        if self.pending:
            return
        self.stop_live()
        self.blank_size = 0
        self.blanks.clear()
        self.auto_profile = None
        self.frames.clear()
        self.preview.clear()
        self.draw()
        self.status.set("Exposure settings applied — capture a new water blank")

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

    def request(self, kind, repeats=1):
        if self.detector:
            return
        if self.pending or self.queue:
            return
        if not self.connected:
            self.status.set("Connect the Arduino or start Demo")
            return
        if not self.demo and not self.log:
            self.status.set("Select New CSV before recording measurements")
            self.stop_live()
            return
        gain = self.gain.get()
        full = EXPOSURES[self.exposure.get()][0]
        sources = SOURCES[self.illumination.get()]
        if kind == "sample" and gain == DEFAULT_GAIN_PROFILE and not self.demo:
            if any(s not in self.blanks or self.blanks[s][0][:2] != (PROFILE_GAIN_CODES[s], full)
                   for s in sources):
                self.stop_live()
                self.status.set("Set a water blank with RGB 8x / W 1x at the selected integration")
                return
        if kind == "sample" and gain == "Auto" and not self.demo:
            profiles = {self.blanks[s][0][:2] for s in sources if s in self.blanks}
            if any(s not in self.blanks for s in sources) or len(profiles) != 1 or next(iter(profiles))[1] != full:
                self.stop_live()
                self.status.set("Set a matching water blank to choose the shared gain, or select a manual gain")
                return
        if kind == "blank":
            self.stop_live()
            self.blank_target = int(self.water_scans.get())
            self.blank_repeats.clear()
            self.blank_rows.clear()
            reuse_profile = self.auto_profile is not None and self.auto_profile[:2] == (sources, full)
            self.blank_gain_search = gain == "Auto" and not self.demo and not reuse_profile
        elif repeats > 1:
            self.stop_live()
        self.repeat_remaining = repeats if kind == "sample" else 0
        self.repeat_target = repeats if kind == "sample" and repeats > 1 else 0
        self.capture_sample = self.sample.get().strip()
        self.capture_kind = kind
        self.capture_full = full
        self.capture_sources = sources
        self.capture_gain_mode = gain
        self.capture_auto = gain == "Auto"
        if gain == DEFAULT_GAIN_PROFILE:
            self.capture_gain_code = None
        elif gain != "Auto":
            self.capture_gain_code = int(math.log2(int(gain[:-1]))) + 1
        elif kind == "sample" and not self.demo:
            self.capture_gain_code = next(iter(profiles))[0]
        elif kind == "blank" and reuse_profile:
            self.capture_gain_code = self.auto_profile[2]
        else:
            self.capture_gain_code = 1
        self.begin_scan()

    def begin_scan(self):
        self.capture_id = f"{datetime.now(timezone.utc).isoformat()}_{uuid4().hex[:12]}"
        if self.capture_kind == "blank" and not self.blank_repeats:
            self.blank_group_id = self.capture_id
        self.sample_index = (self.sample_indices.get(self.capture_sample, 0) + 1
                             if self.capture_kind == "sample" else None)
        self.queue = list(self.capture_sources)
        self.batch = {}
        self.batch_rows = []
        self.preview.clear()
        self.frames.clear()
        self.next_source()

    def next_source(self):
        if not self.queue:
            return
        source = self.queue.pop(0)
        self.expected_source = source
        self.dark_frame = None
        self.current_gain = (PROFILE_GAIN_CODES[source] if self.capture_gain_mode == DEFAULT_GAIN_PROFILE
                             else self.capture_gain_code)
        self.current_full = self.capture_full
        self.acquire_source()

    def acquire_source(self):
        source, kind = self.expected_source, self.capture_kind
        self.dark_frame = None
        self.pending_rows = []
        if kind == "blank":
            prefix = (f"Shared gain trial {2**(self.current_gain - 1)}x | " if self.blank_gain_search else
                      f"Water {len(self.blank_repeats) + 1}/{self.blank_target} | ")
        else:
            prefix = f"Scan {self.sample_index} | "
        self.status.set(f"{prefix}Measuring {SOURCE_NAMES[source]}...")
        if self.demo:
            code = self.current_gain
            dark = [8] * 18
            light = [8] * 18
            factor = 1.0 if kind == "blank" else 0.6
            centre, width = {"W": (545, 100), "R": (635, 35),
                             "G": (525, 30), "B": (465, 25)}[source]
            for nm, _, i in BANDS:
                light[i] += round(factor * min(self.current_full - 8, (self.current_full / 2) * 2**(code-5) * math.exp(-((nm - centre) / width)**2)))
            self.pending = kind
            capture_id = self.capture_id

            def finish_demo_frame():
                if self.demo and self.pending == kind and self.capture_id == capture_id:
                    self.pending = None
                    self.accept(source, (code, self.current_full, dark, light), kind)

            self.root.after_idle(finish_demo_frame)
        elif self.port:
            self.send(str(self.current_gain) + EXPOSURE_COMMAND[self.current_full] +
                      (source.lower() if kind == "blank" else source), kind)

    def start_live(self):
        if self.detector:
            return
        if self.connected and not self.pending and not self.queue:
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

    def stop_acquisition(self):
        self.end_detector()
        self.stop_live()
        if self.repeat_remaining > 1:
            self.repeat_remaining = 1
            self.repeat_target = 0
            self.status.set("Finishing the current scan")

    def poll(self):
        if self.port:
            try:
                self.buffer.extend(self.port.read(self.port.in_waiting))
                while b"\n" in self.buffer:
                    raw, _, remainder = self.buffer.partition(b"\n")
                    self.buffer = bytearray(remainder)
                    line = raw.decode("ascii", errors="replace").strip()
                    kind = self.pending
                    if line.startswith("STATE,") and kind in ("sample", "blank"):
                        fields = line.split(",")
                        if fields == ["STATE", self.expected_source, "OFF"]:
                            self.status.set(f"LED OFF - dark for {SOURCE_NAMES[self.expected_source]}")
                        elif fields == ["STATE", self.expected_source, "ON"]:
                            self.status.set(f"{SOURCE_NAMES[self.expected_source]} LED ON")
                    elif line.startswith(("DARK,", "PREVIEW,", "DATA,")) and kind in ("sample", "blank", "detect"):
                        try:
                            self.receive_frame(line, kind)
                        except ValueError as exc:
                            self.disconnect()
                            self.status.set(str(exc))
                    elif line.startswith("ERR,"):
                        self.end_detector()
                        if kind == "hello":
                            self.disconnect()
                        self.pending = None
                        self.live = False
                        self.queue.clear()
                        self.batch.clear()
                        self.blank_repeats.clear()
                        self.blank_rows.clear()
                        self.repeat_remaining = 0
                        self.repeat_target = 0
                        self.preview.clear()
                        self.frames.clear()
                        self.draw()
                        self.status.set(line)
                    elif line.startswith("OPENJUICE,") or line == "OK":
                        if kind in ("sample", "blank", "detect") and line == "OK":
                            continue
                        self.pending = None
                        if kind == "hello":
                            if line not in ("OPENJUICE,4", "OPENJUICE,5"):
                                self.disconnect()
                                self.status.set("Upload OpenJuice firmware (protocol v4 or v5) first")
                                continue
                            self.protocol_version = int(line.split(",")[1])
                            self.connected = True
                            self.status.set("Connected" if self.protocol_version == 5 else "Connected | v4: PC results only")
                        elif kind == "gain":
                            self.status.set("Connected")
                if self.pending and time.monotonic() - self.started > 6:
                    self.disconnect()
                    self.status.set("Timeout - verify firmware and close Serial Monitor")
            except (serial.SerialException, OSError) as exc:
                self.disconnect()
                self.status.set(str(exc))
        self.monitor()
        if self.live and not self.pending and time.monotonic() - self.started > 0.9:
            self.started = time.monotonic()
            self.request("sample")
        self.root.after(50, self.poll)

    def receive_frame(self, line, kind):
        phase, source, gain, full, tick, elapsed, counts = parse_frame(line)
        if source != self.expected_source or (gain, full) != (self.current_gain, self.current_full):
            raise ValueError("Unexpected illumination in frame")
        if kind == "detect":
            self.detector_frame(phase, source, gain, full, counts)
            return
        if phase == "DARK":
            self.dark_frame = (gain, full, counts)
        elif self.dark_frame is None or self.dark_frame[:2] != (gain, full):
            raise ValueError("Missing matching LEDs-off frame")
        if self.log:
            reference = self.blanks.get(source)
            blank_id = reference[1] if reference and reference[0][:2] == (gain, full) else ""
            state = "OFF" if phase == "DARK" else SOURCE_NAMES[source].upper() + "_ON"
            self.pending_rows.append([datetime.now(timezone.utc).isoformat(), self.capture_id,
                               self.capture_sample, kind, source, gain, full, round(full * 0.00278, 3),
                               self.blank_group_id if kind == "blank" else blank_id,
                               state, phase, tick, elapsed, *counts])
        if phase == "DARK":
            return
        frame = (gain, full, self.dark_frame[2], counts)
        if phase == "PREVIEW":
            self.preview[source] = frame
            self.draw()
        else:
            self.pending = None
            if self.log:
                self.batch_rows.extend(self.pending_rows)
            self.accept(source, frame, kind)

    def accept(self, source, frame, kind):
        self.batch[source] = frame
        self.preview.pop(source, None)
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
        rows = self.batch_rows
        if kind == "blank":
            if self.blank_gain_search:
                # Decide from the brightest register across the entire RGBW scan.
                peak = max(max(max(frame[2]), max(frame[3])) / frame[1]
                           for frame in self.frames.values())
                if peak < 0.40 and self.capture_gain_code < 8:
                    self.capture_gain_code += 1
                    self.begin_scan()
                    return
                self.blank_gain_search = False
                if peak > 0.85 and self.capture_gain_code > 1:
                    self.capture_gain_code -= 1
                    self.begin_scan()
                    return
            self.blank_repeats.append(dict(self.frames))
            self.blank_rows.extend(rows)
            if len(self.blank_repeats) < self.blank_target:
                self.begin_scan()
                return
            rows = self.blank_rows
        if self.log and not self.demo:
            self.log.writerows(rows)
            self.file.flush()
            if kind == "sample" and self.scan_log:
                self.write_scan_summary()
        if kind == "blank":
            self.blank_size = len(self.blank_repeats)
            for source in self.capture_sources:
                mean = average_blank([scan[source] for scan in self.blank_repeats])
                self.blanks[source] = (mean, self.blank_group_id)
            if self.capture_auto:
                self.auto_profile = (self.capture_sources, self.capture_full, self.capture_gain_code)
            self.blank_repeats.clear()
            self.blank_rows.clear()
        else:
            self.sample_indices[self.capture_sample] = self.sample_index
            self.repeat_remaining -= 1
        self.count += 1
        if self.stop_requested:
            self.stop_requested = False
            self.status_command("S")
        quality_frames = (self.blanks[s][0] for s in self.capture_sources) if kind == "blank" else self.frames.values()
        saturated = sum(not math.isfinite(corrected(frame, i))
                        for frame in quality_frames for _, _, i in BANDS)
        if kind == "blank":
            peak = max(max(max(frame[2]), max(frame[3])) / frame[1] for frame in self.frames.values())
            label = (DEFAULT_GAIN_PROFILE if self.capture_gain_mode == DEFAULT_GAIN_PROFILE
                     else f"Shared gain {2**(self.capture_gain_code - 1)}x")
            status = f"Water baseline saved ({self.blank_target} scans) | {label}"
            if peak > 0.85:
                status += f" | Peak {peak:.0%} of full scale"
        else:
            status = f"{self.capture_sample} | Scan {self.sample_index} saved"
        batch_complete = kind == "sample" and self.repeat_remaining == 0 and self.repeat_target > 0
        if batch_complete:
            status = f"{self.capture_sample} | {self.repeat_target}-scan batch complete (scan {self.sample_index})"
            self.repeat_target = 0
        if self.demo:
            status = "DEMO | " + status.replace(" saved", " complete")
        self.status.set(status + (f" | {saturated} saturated bands" if saturated else ""))
        self.draw()
        if kind == "sample" and self.repeat_remaining > 0:
            self.begin_scan()
        elif batch_complete:
            self.play_completion_sound()

    def play_completion_sound(self):
        if winsound is not None:
            try:
                winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)
                return
            except RuntimeError:
                pass
        self.root.bell()

    def write_scan_summary(self):
        row = [self.capture_id, self.capture_sample, self.sample_index]
        for source in SCAN_SOURCES:
            frame = self.frames.get(source)
            if frame is None:
                row.extend([""] * (3 + 2 * len(BANDS)))
                continue
            gain, full = frame[:2]
            reference = self.blanks.get(source)
            blank, blank_id = reference if reference and reference[0][:2] == frame[:2] else (None, "")
            row.extend((2**(gain - 1), round(full * 0.00278, 3), blank_id))
            for mode in ("Dark corrected", "Transmittance (%)"):
                for _, _, idx in BANDS:
                    value = band_value(mode, frame, blank, idx)
                    row.append(value if math.isfinite(value) else "")
        self.scan_log.writerow(row)
        self.scan_file.flush()

    def draw(self):
        self.table.delete(*self.table.get_children())
        mode = self.mode.get()
        displayed = dict(self.frames)
        displayed.update(self.preview)
        selected = SOURCES[self.illumination.get()]
        wavelengths = [nm for nm, _, _ in BANDS]
        indices = [i for _, _, i in BANDS]
        positions = np.arange(len(BANDS))
        plotted_values = []
        scan_label = f" | Scan {self.sample_index:03d}" if self.sample_index is not None else ""
        self.fig.suptitle("OpenJuice | " + (self.capture_sample or "Spectral acquisition") + scan_label +
                          (" — acquiring" if self.pending or self.queue else "") +
                          (" (DEMO)" if self.demo else ""), fontsize=12, fontweight="bold")
        for source, ax in zip(("R", "G", "B", "W"), self.axes):
            ax.clear()
            ax.set_visible(source in selected)
            if source not in selected:
                continue
            ax.set_title(SOURCE_NAMES[source] + " illumination", color=SOURCE_COLORS[source], fontweight="bold")
            ax.set_ylabel(mode)
            ax.set_xlabel("Nominal band centre (nm)")
            ax.set_xlim(-0.6, len(BANDS) - 0.4)
            ax.set_xticks(positions, wavelengths, rotation=45, fontsize=8)
            ax.grid(axis="y", alpha=0.22)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)
            if source not in displayed:
                ax.text(0.5, 0.5, "Awaiting scan", transform=ax.transAxes, ha="center")
                continue
            frame = displayed[source]
            gain, full, dark, light = frame
            name = SOURCE_NAMES[source]
            ax.set_title(f"{name} | {2**(gain-1)}× · {full*0.00278:g} ms", color=SOURCE_COLORS[source], fontweight="bold")
            reference = self.blanks.get(source)
            blank = reference[0] if reference and reference[0][:2] == frame[:2] else None
            values = [band_value(mode, frame, blank, i) for i in indices]
            plotted_values.extend(values)
            # Adjacent 550/555 nm channels need separate thin bars; equal-width
            # wavelength bins would imply spectral integration that is not measured.
            # Place bars at categorical band centres and label the actual wavelengths.
            ax.bar(positions, values, width=0.72, color=[wavelength_color(nm) for nm in wavelengths],
                          edgecolor="#39434d", linewidth=0.45)
            if mode == "Raw counts":
                plotted_values.extend(dark[i] for i in indices)
                ax.scatter(positions, [dark[i] for i in indices], marker="_", color="#333333", s=45, label="Dark", zorder=4)
                ax.legend(loc="upper right", fontsize=7)
                for j, i in enumerate(indices):
                    if max(light[i], dark[i]) >= 0.98 * full:
                        ax.annotate("SAT", (j, light[i]), xytext=(0, 3), textcoords="offset points",
                                    ha="center", color="#b21f2d", fontsize=7)
            if mode == "Sample + water" and blank is not None:
                water = [corrected(blank, i) for i in indices]
                plotted_values.extend(water)
                ax.scatter(positions, water, marker="_", color="#333333", s=60, label="Water mean", zorder=4)
                ax.legend(loc="upper right", fontsize=7)
            if mode in WATER_MODES and blank is None:
                ax.text(0.5, 0.5, "Matching water blank required", transform=ax.transAxes, ha="center", fontsize=9)
            for nm, _, i in BANDS:
                flag = "SAT" if max(light[i], dark[i]) >= full * 0.98 else "LOW" if light[i] - dark[i] < 10 else "OK"
                self.table.insert("", "end", values=(name, nm, dark[i], light[i], flag))
        finite = [value for value in plotted_values if math.isfinite(value)]
        low, high = min([0, *finite]), max([0, *finite])
        padding = 0.12 * (high - low) if high > low else 1
        for ax in self.axes:
            if ax.get_visible():
                ax.set_ylim(low - padding if low < 0 else 0, high + padding)
        calibrated = sum(source in self.blanks for source in selected)
        self.summary.config(text=f"Blanks: {calibrated}/{len(selected)} | Captures: {self.count}")
        self.canvas.draw_idle()

    def save_figure(self):
        if self.pending or self.queue or self.live or set(self.frames) != set(SOURCES[self.illumination.get()]):
            messagebox.showinfo("Save figure", "Stop live acquisition and finish a scan first.")
            return
        label = re.sub(r"[^A-Za-z0-9_-]+", "_", self.capture_sample)[:60] or "sample"
        if self.sample_index is not None:
            label += f"_scan_{self.sample_index:03d}"
        mode = re.sub(r"[^A-Za-z0-9_-]+", "_", self.mode.get()).strip("_")
        name = datetime.now().strftime(f"{label}_{mode}_%Y%m%d_%H%M%S")
        path = filedialog.asksaveasfilename(initialfile=name + ".png", defaultextension=".png",
                                           filetypes=[("PNG (300 dpi)", "*.png"), ("PDF (vector)", "*.pdf"), ("SVG (vector)", "*.svg")])
        if path:
            try:
                self.fig.savefig(path, dpi=300, facecolor="white", bbox_inches="tight")
                self.status.set("Figure saved: " + Path(path).name)
            except OSError as exc:
                messagebox.showerror("Save figure", str(exc))

    def close(self):
        self.disconnect()
        if self.file:
            self.file.close()
        if self.scan_file:
            self.scan_file.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Dashboard(root)
    root.mainloop()
