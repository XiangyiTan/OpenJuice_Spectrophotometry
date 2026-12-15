import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import tkinter as tk
from tkinter import ttk

from openjuice import Dashboard, average_blank
from auto_detect import Detector, DEFAULT_MODEL
from test_auto_detect import captures
import prediction_review as review


class TestReview(unittest.TestCase):
    def setUp(self):
        bench = captures("test_data.csv")
        blanks = {s: (average_blank([c[s] for c in bench["bench-test"]]), "id") for s in "RGBW"}
        self.det = Detector(blanks)
        self.det.feed("W", captures("no_sample.csv")["no_sample_lid_on"][0]["W"])
        for source in "WW" + "RGBW"*3:
            self.det.feed(source, bench["black40"][0][source])
        self.record = review.snapshot(self.det, "id", 5, DEFAULT_MODEL)

    def test_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.csv"
            for invalid in ("", "nan", "101", "-1", "abc"):
                with self.assertRaises(ValueError):
                    review.labelled(self.record,"Orange",invalid)
            for name in ("blackcurrent","Orange","Orange"):
                review.store(path,review.labelled(self.record,name,"40.5%"))
            counts, errors = review.summary(path)
            self.assertEqual(counts["orange", self.record["predicted_type"]],2)
            self.assertEqual(len(errors),3)
            self.assertNotEqual(review.result_path(self.det.model),
                                review.result_path(dict(self.det.model,version=2)))

    def test_oled_and_pause(self):
        d = Dashboard.__new__(Dashboard)
        d.detector = self.det
        d.status_command = Mock()
        d.update_screen(self.det)
        d.status_command.assert_not_called()
        d.protocol_version = 5
        d.update_screen(self.det)
        packet = d.status_command.call_args.args[0]
        self.assertTrue(packet.startswith("!Blackcurrant|"))
        self.assertIn("%|Review on PC\n",packet)
        d.root, d.auto_hint, d.auto_result, d.status = Mock(), Mock(), Mock(), Mock()
        d.blanks, d.blank_size, d.model_path = {"W": (None,"id")}, 5, DEFAULT_MODEL
        d.pending, d.auto_due, d.send = None, 0, Mock()
        d.review_result(self.det)
        d.monitor()
        d.send.assert_not_called()
        with patch.object(review,"ask_review") as ask:
            d.root.after_idle.call_args.args[0]()
            ask.call_args.args[-1](False)
        d.monitor()
        d.send.assert_called_once_with("1tW","detect")
        self.assertFalse(d.detector.armed)

    def test_dialog(self):
        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest("Tk display unavailable")
        self.addCleanup(root.destroy)
        root.withdraw()
        done = Mock()
        with tempfile.TemporaryDirectory() as tmp, patch.object(review,"RESULTS",Path(tmp)):
            path = review.result_path(self.det.model)
            for save in (False,True):
                review.ask_review(root,self.det,self.record,done)
                win = root.winfo_children()[-1]
                widgets = win.winfo_children()[0].winfo_children()
                combos = [w for w in widgets if isinstance(w,ttk.Combobox)]
                self.assertEqual([w.get() for w in combos],["",""])
                combos[0].set("Orange")
                combos[1].set("42.5")
                action = "Store result" if save else "Discard"
                next(w for w in widgets if isinstance(w,ttk.Button) and w.cget("text")==action).invoke()
                done.assert_called_with(save)
                self.assertEqual(path.exists(),save)
            self.assertEqual(review.summary(path)[0]["orange",self.det.predicted_type],1)
            review.show_results(root,self.det.model)
            root.update_idletasks()

