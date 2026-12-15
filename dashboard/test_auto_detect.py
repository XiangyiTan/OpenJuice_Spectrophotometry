"""Replay v4 sensor messages without a physical serial connection."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import numpy as np

from openjuice import Dashboard, average_blank, DEFAULT_GAIN_PROFILE
from auto_detect import Detector, DEFAULT_MODEL, load_model

ROOT = Path(__file__).resolve().parents[1]


def captures(filename):
    scans = {}
    with (ROOT / "openjuice_data" / filename).open(newline="") as fh:
        for row in csv.DictReader(fh):
            if row["frame_type"] == "PREVIEW":
                continue
            label = row["sample"]
            frames = scans.setdefault(label, {}).setdefault(row["capture_id"], {})
            source = row["illumination"]
            counts = [int(row[f"count_{i}"]) for i in range(18)]
            if row["frame_type"] == "DARK":
                frames[source] = (int(row["gain_code"]), int(row["full_scale"]), counts)
            else:
                frames[source] += (counts,)
    return {label: list(groups.values()) for label, groups in scans.items()}


class TestDetection(unittest.TestCase):
    def setUp(self):
        self.bench = captures("test_data.csv")
        self.controls = captures("no_sample.csv")
        self.blank = {s: (average_blank([c[s] for c in self.bench["bench-test"]]), "id")
                      for s in "RGBW"}
        self.empty = self.controls["no_sample_lid_on"][0]
        self.juice = self.bench["black40"][0]

    def test_real_controls_and_lid(self):
        det = Detector(self.blank)
        det.feed("W", self.juice["W"])
        self.assertFalse(det.armed)
        for empty in [self.empty, *self.controls["no_sample_lid_off"]]:
            det.feed("W", empty["W"])
            self.assertTrue(det.armed)
            self.assertEqual(det.source, "W")
        det.feed("W", self.controls["just_water"][0]["W"])
        self.assertIn("Water", det.message)
        det.feed("W", self.juice["W"])
        det.feed("W", self.juice["W"])
        det.feed("R", self.controls["no_sample_lid_off"][0]["R"])
        self.assertEqual(det.source, "W")
        self.assertFalse(det.frames)
        self.assertFalse(det.result)
        for s in "WWRGB":
            det.feed(s, self.juice[s])
        det.feed("W", self.bench["black70"][0]["W"])
        self.assertIn("moved", det.message)
        self.assertFalse(det.completed)

    def test_grouped_candidate(self):
        path = ROOT / "analysis/validation_results/candidate.json"
        det = Detector(self.blank,path)
        det.feed("W", self.empty["W"])
        for s in "WWRGBWRGBWRGBW":
            det.feed(s,self.juice[s])
        self.assertTrue(det.completed)
        self.assertEqual(det.predicted_type,"blackcurrant")
        self.assertTrue(10 <= det.predicted_pct <= 100)

    def test_three_scan_mean_and_interruption(self):
        det = Detector(self.blank)
        det.feed("W", self.empty["W"])
        for s in "WWRGBWRGBW":
            det.feed(s, self.juice[s])
            self.assertIsNone(det.completed)
        self.assertEqual(len(det.scans), 2)
        det.feed("R", self.controls["no_sample_lid_off"][0]["R"])
        self.assertFalse(det.scans)
        self.assertFalse(det.settling)
        # Ignore a transient insertion reading. Recheck with the seated sample.
        det.feed("W", self.bench["black70"][0]["W"])
        self.assertTrue(det.settling)
        det.feed("W", self.juice["W"])
        expected = []
        with patch.object(det.module, "predict", wraps=det.module.predict) as predict:
            for offset in (0, 1, 3):
                scan = dict(self.juice)
                gain, full, dark, light = scan["W"]
                light = light.copy()
                light[8] += offset
                scan["W"] = (gain,full,dark,light)
                expected.append(-np.log10(det.vector({k:np.array(v[3])-v[2] for k,v in scan.items()})/det.blank))
                for s in "RGBW":
                    det.feed(s, scan[s])
                self.assertEqual(predict.call_count, int(offset == 3))
            np.testing.assert_allclose(predict.call_args.args[0][0], np.mean(expected, axis=0))
        self.assertEqual(len(det.completed_scans),3)

    def test_model_reload(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"model.json"
            data = json.loads(DEFAULT_MODEL.read_text())
            data["bands"].reverse()
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                load_model(path)
            path.write_bytes(DEFAULT_MODEL.read_bytes())
            self.assertEqual(Detector(self.blank, path).source, "W")

    def test_serial_cycle_and_manual_resume(self):
        d = Dashboard.__new__(Dashboard)
        d.connected, d.demo, d.live, d.stop_requested = True, False, False, False
        d.model_path, d.blanks, d.blank_size = DEFAULT_MODEL, self.blank, 5
        d.pending, d.queue, d.buffer = None, [], bytearray()
        d.count, d.sample_indices, d.preview, d.frames = 17, {"original": 7}, {}, {}
        d.repeat_remaining = d.repeat_target = 0
        d.auto_locked = []
        for key in ("root", "status", "port", "auto_button", "auto_result", "auto_hint",
                    "log", "scan_log", "file", "scan_file", "draw", "play_completion_sound"):
            setattr(d, key, Mock())
        for key, value in dict(sample="original", illumination="Sequential RGBW",
                               gain=DEFAULT_GAIN_PROFILE, exposure="55.6 ms").items():
            setattr(d, key, Mock())
            getattr(d, key).get.return_value = value
        d.port.read.return_value = b""
        def exposure(s, scan, stop=False):
            d.auto_due = 0
            d.monitor()
            gain, full, dark, light = scan[s]
            d.port.write.assert_called_with(f"{gain}t{s}".encode())
            if stop:
                d.stop_acquisition()
            lines = ["OK", "OK", f"STATE,{s},OFF"]
            for phase, counts in [("DARK", dark), ("PREVIEW", light), ("DATA", light)]:
                lines.append(f"{phase},{s},{gain},{full},100,500," + ",".join(map(str, counts)))
            d.port.read.return_value = ("\n".join(lines)+"\n").encode()
            d.poll()
            d.port.read.return_value = b""
        d.review_result = Mock()
        d.toggle_detector()
        for n, (label, expected) in enumerate([("black40","40.8%"), ("black70","68.3%")], 1):
            exposure("W", self.empty)
            with patch("openjuice.time.monotonic",return_value=100) as clock:
                exposure("W", self.bench[label][0])
                self.assertTrue(d.detector.settling)
                d.port.write.reset_mock()
                clock.return_value = 102.99
                d.monitor()
                d.port.write.assert_not_called()
                clock.return_value = 103
                d.monitor()
                d.port.write.assert_called_once_with(b"1tW")
            for s in "W" + "RGBW"*3:
                exposure(s, self.bench[label][0])
            self.assertIn(expected, d.detector.result)
            for _ in range(3):
                exposure("W", self.bench[label][0])
            self.assertEqual(d.play_completion_sound.call_count, n)
        exposure("W", self.empty, stop=True)
        self.assertIsNone(d.pending)
        self.assertIsNone(d.detector)
        self.assertEqual(d.count, 17)
        self.assertEqual(d.sample_indices, {"original": 7})
        d.log.writerows.assert_not_called()
        d.scan_log.writerow.assert_not_called()
        d.request("sample")
        for s in "RGBW":
            exposure(s, self.juice)
        self.assertEqual(d.sample_indices, {"original": 8})
        d.log.writerows.assert_called_once()
        d.scan_log.writerow.assert_called_once()


if __name__ == "__main__":
    unittest.main()

