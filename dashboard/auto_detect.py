"""Optical holder monitoring and three-scan inference for the OpenJuice dashboard."""
import importlib.util
import json
from pathlib import Path

import numpy as np

ANALYSIS = Path(__file__).resolve().parents[1] / "analysis"
DEFAULT_MODEL = ANALYSIS / "model_v1" / "model.json"
GAINS = dict(R=4, G=4, B=4, W=1)
REG = {450: 0, 475: 7, 515: 8, 550: 15, 555: 1, 600: 2, 640: 9}
SETTLE_SECONDS = 3.0
SCAN_COUNT = 3
WHITE = [8, 1, 2, 9]
# W at 1x, 55.6 ms. Three empty-holder observations in no_sample.csv.
EMPTY = np.array([292., 433., 343., 197.])


def net(frame):
    return np.asarray(frame[3], float) - frame[2]


def valid(frame, source):
    values = np.asarray(frame[2:], float)
    return (frame[:2] == (GAINS[source], 20000) and values.shape == (2, 18)
            and np.isfinite(values).all() and values.min() >= 0 and values.max() < 19600)


def load_model(path):
    # Load only the trusted project inference code. Selected files are JSON data.
    spec = importlib.util.spec_from_file_location("juice_model", ANALYSIS / "juice_model.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    model = Path(path).read_text(encoding="utf-8-sig")
    data = json.loads(model)
    try:
        if (data["version"] not in (1, 2, 3, 4, 5) or data["classes"] != module.NAMES
                or data["bands"] != module.BANDS or data["range_pct"] != [10, 100]):
            raise ValueError
        if data["version"] == 5:
            stage = data['stage']
            n = {'White shape':4,'White slopes':3,'White hybrid':7,'RGBW hybrid':21,
                 'Blue':11,'Reference':10}[stage['features']]
            if np.shape(stage['fill'])!=(n,) or not np.isfinite(stage['fill']).all():
                raise ValueError
            def check_layer(layer, size):
                if (np.shape(layer['weights']) != (size,) or np.ndim(layer['intercept'])
                        or not np.isfinite([*layer['weights'], layer['intercept']]).all()):
                    raise ValueError
            check_layer(stage,n)
            if (data['routing'] not in ('hard','soft') or len(data['reg'])!=3
                    or not -1 <= stage['threshold'] <= 1):
                raise ValueError
            for layer in data['reg']:
                if data['regression']=='Monotone':
                    if (layer['index'] not in range(4) or not len(layer['x'])
                            or not np.isfinite([layer['x'],layer['y']]).all()
                            or not (np.diff(layer['x'])>0).all()):
                        raise ValueError
                else:
                    check_layer(layer,{'White ridge':4,'White quadratic':8,'RGBW quadratic':28}[data['regression']])
            module.predict(np.ones((1,len(module.BANDS))),data,np.full((1,3),np.nan))
            return module,data
        if data["version"] == 2:
            if len(data["templates"]) != 3:
                raise ValueError
            for group in data["templates"]:
                arr = np.asarray(group, float)
                if arr.ndim != 2 or arr.shape[0] < 3 or arr.shape[1] != len(module.BANDS) or not np.isfinite(arr).all():
                    raise ValueError
        if data["version"] == 4:
            n = len(module.BANDS)
            arrays = [(data["mean"], (n,)), (data["scale"], (n,)),
                      (data["hidden"]["weights"], (n, 4)), (data["hidden"]["intercept"], (4,)),
                      (data["output"]["weights"], (4, 3)), (data["output"]["intercept"], (3,))]
            if any(np.shape(a) != dims or not np.isfinite(a).all() for a, dims in arrays) or min(data["scale"]) <= 0:
                raise ValueError
        if data["version"] == 3:
            tree = data["tree"]
            def check_node(i, depth):
                node = tree[i]
                if "class" in node:
                    return node["class"] in range(3)
                return (depth < 2 and node["band"] in range(len(module.BANDS))
                        and np.isfinite(node["threshold"])
                        and all(i < node[k] < len(tree) and check_node(node[k], depth+1)
                                for k in ("left", "right")))
            if not check_node(0, 0):
                raise ValueError
        for field, methods in [("classifier", ("shape", "contrast", "raw")),
                               ("regressor", ("local", "local_quad", "pooled"))]:
            if data["version"] in (2, 3, 4) and field == "classifier":
                continue
            source, method = ("RGBW/local_quad" if data["version"] in (2, 3, 4) else data[field]).split("/")
            if source not in ("RGBW", "RGB", "W") or method not in methods:
                raise ValueError
            size = sum(b[0] in source for b in module.BANDS) * (2 if method == "local_quad" else 1)
            cls = field == "classifier"
            layers = [data["cls"]] if cls else data["reg"]
            if len(layers) != (1 if cls or method == "pooled" else len(module.NAMES)):
                raise ValueError
            for layer in layers:
                for key, shape in [("weights", (size,)), ("intercept", ())]:
                    arr = np.asarray(layer[key])
                    if (arr.shape != shape + ((len(module.NAMES),) if cls else ())
                            or not np.isfinite(arr).all()):
                        raise ValueError
        if "blackcurrant_threshold" in data and (
                data["version"] != 1 or not np.isfinite(float(data["blackcurrant_threshold"]))
                or data["classifier"] not in ("W/shape", "W/raw")
                or data["regressor"] != "W/local"):
            raise ValueError
        module.predict(np.ones((1, len(module.BANDS))), data)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, OverflowError) as exc:
        raise ValueError("Incompatible OpenJuice model. Select a supported training export.") from exc
    return module, data


class Detector:
    def __init__(self, blanks, path=DEFAULT_MODEL):
        if (set(blanks) != set(GAINS) or len({v[1] for v in blanks.values()}) != 1
                or any(not valid(f, s) or max(f[2]) > 0 for s, (f, _) in blanks.items())):
            raise ValueError("Set a fresh RGBW water blank with the lid closed.")
        self.module, self.model = load_model(path)
        self.fields = [(b[0], REG[int(b[2:])]) for b in self.module.BANDS]
        self.reference = {s: net(f) for s, (f, _) in blanks.items()}
        self.blank = self.vector(self.reference)
        if self.blank.min() < 10:
            raise ValueError("Weak water reference. Check illumination and reblank.")
        self.settling = False
        self.scans = []
        self.completed_scans = []
        self.armed = False
        self.source = "W"
        self.frames = {}
        self.message = "Remove the cuvette. Wait for Empty before inserting a sample."
        self.result = ""
        self.completed = None

    def vector(self, values):
        return np.array([values[s][i] for s, i in self.fields])

    def holder(self, white):
        # Empty overlaps dilute juice at 515 nm alone. Check four channels.
        if np.max(np.abs(white / EMPTY - 1)) <= .055:
            return "empty"
        ratio = white / self.reference["W"][WHITE]
        if np.all(np.abs(ratio - 1) <= .06):
            return "water"
        return "sample" if ratio[0] < .84 else "uncertain"

    def wait(self, message, armed=True):
        self.frames = {}
        self.settling = False
        self.scans = []
        self.armed = armed
        self.message = message
        self.source = "W"

    def feed(self, source, frame):
        """Consume one DARK/DATA pair. Only a completed sample emits a result."""
        self.completed = None
        self.completed_scans = []
        if source != self.source:
            raise ValueError("Unexpected detector sequence")
        if not valid(frame, source):
            self.wait("Invalid exposure. Check sensor and remove cuvette.", False)
            self.result = ""
            return
        if max(frame[2]) > 0 and source != "W":
            self.wait("Light detected. Close the lid and hold still.")
            return
        if source == "W":
            white = net(frame)[WHITE]
            state = self.holder(white)
            if state == "empty":
                self.result = ""
                self.wait("Empty detected. Insert sample and close the lid.")
                return
            if not self.armed:
                return
            if max(frame[2]) > 0:
                self.wait("Close the lid and hold still.")
                return
            if state != "sample":
                self.wait("Water or very dilute sample. Check cuvette." if state == "water"
                          else "Uncertain signal. Check cuvette or reblank.")
                return
            if not self.frames:
                # Discard the insertion reading. The dashboard schedules a fresh
                # white probe after the non-blocking settling interval.
                if not self.settling:
                    self.settling = True
                    self.message = f"Settling for {SETTLE_SECONDS:g} s. Seat the cuvette and close the lid."
                    return
                self.settling = False
                self.probe = white
                self.source = "R"
                self.message = f"Scan 1/{SCAN_COUNT} | Checking lid. Keep still."
                return
            if np.any(abs(white - self.probe) > np.maximum(3, .08 * self.probe)):
                self.wait("Sample moved. Retrying.")
                return
        self.frames[source] = frame
        if source != "W":
            self.source = {"R": "G", "G": "B", "B": "W"}[source]
            self.message = f"Scan {len(self.scans)+1}/{SCAN_COUNT} | Keep the lid closed."
            return
        x = self.vector({s: net(f) for s, f in self.frames.items()})
        if x.min() < 10:
            self.wait("Weak signal. Remove cuvette and check sample.", False)
            return
        a = -np.log10(x / self.blank)
        if np.linalg.norm(a) < .1:
            self.wait("Near water. Check sample.")
            return
        self.scans.append((self.frames, a))
        if len(self.scans) < SCAN_COUNT:
            self.frames = {}
            self.source = "R"
            self.message = f"Scan {len(self.scans)+1}/{SCAN_COUNT} | Keep the lid closed."
            return
        if self.model['version']==5:
            extra = [self.module.optional_white(net(f['W']),self.reference['W']) for f,_ in self.scans]
            k,v = self.module.predict(self.module.median_scan([a for _,a in self.scans]),
                                      self.model,self.module.median_scan(extra))
        else:
            mean_a = np.mean([features for _, features in self.scans], axis=0, keepdims=True)
            k, v = self.module.predict(mean_a, self.model)
        if not np.isfinite(v[0]):
            raise ValueError("Invalid model output")
        name = self.model["classes"][k[0]].title()
        pct = np.clip(v[0], *self.model["range_pct"])
        self.predicted_type = self.model["classes"][k[0]]
        self.predicted_pct = float(pct)
        self.raw_pct = float(v[0])
        self.result = f"{name}   {pct:.1f}%" + (" (range limit)" if pct != v[0] else "")
        self.completed_scans = [frames for frames, _ in self.scans]
        self.completed = {}
        for s in GAINS:
            dark, light = np.mean([scan[s][2:] for scan in self.completed_scans], axis=0)
            self.completed[s] = (GAINS[s], 20000, dark.tolist(), light.tolist())
        self.wait("Remove cuvette and wait for Empty before the next sample.", False)

