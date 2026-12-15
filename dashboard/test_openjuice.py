import math
import unittest
from unittest.mock import Mock

from matplotlib.backends.backend_agg import FigureCanvasAgg
from openjuice import (Dashboard, Figure, SOURCES, SCAN_HEADER, DEFAULT_GAIN_PROFILE,
                       parse_frame, corrected, average_blank, band_value)


class AcquisitionTests(unittest.TestCase):
    def test_protocol(self):
        self.assertEqual(SOURCES['Sequential RGBW'], ('R', 'G', 'B', 'W'))
        for full in (10000, 20000, 40000):
            line = f'DATA,W,5,{full},123,800,' + ','.join(['100'] * 18)
            self.assertEqual(parse_frame(line)[3], full)
        with self.assertRaises(ValueError):
            parse_frame('DATA,W,5,1234,123,800,' + ','.join(['100'] * 18))

    def test_saturated_counts(self):
        self.assertEqual(corrected((5, 20000, [10], [100]), 0), 90)
        self.assertNotEqual(corrected((5, 20000, [10], [19999]), 0),
                            corrected((5, 20000, [10], [19999]), 0))

    def test_four_panel_render(self):
        d = Dashboard.__new__(Dashboard)
        d.fig = Figure(figsize=(9, 6), layout='constrained')
        d.axes = d.fig.subplots(2, 2).flatten()
        d.canvas = FigureCanvasAgg(d.fig)
        d.table = Mock()
        d.table.get_children.return_value = []
        d.summary = Mock()
        d.mode = Mock()
        d.illumination = Mock()
        d.illumination.get.return_value = 'Sequential RGBW'
        d.capture_sample = 'test'
        d.sample_index = 1
        d.pending, d.queue, d.live, d.demo = None, [], False, True
        d.count, d.preview = 1, {}
        d.frames = {s: (5, 20000, [10]*18, [5000]*18) for s in 'RGBW'}
        d.frames['W'] = (5, 20000, [10]*18, [9500]*18)
        d.blanks = {s: ((5, 20000, [10]*18, [10000]*18), 'blank') for s in 'RGBW'}
        for mode in ('Raw counts', 'Dark corrected', 'Sample + water', 'Sample - water',
                     'Transmittance (%)', 'Absorbance'):
            d.mode.get.return_value = mode
            d.draw()
            d.canvas.draw()
            self.assertTrue(all(len(a.patches) == 12 for a in d.axes))
            self.assertEqual(len({a.get_ylim() for a in d.axes}), 1)
            low, high = d.axes[0].get_ylim()
            self.assertLessEqual(low, min(bar.get_height() for ax in d.axes for bar in ax.patches))
            self.assertGreater(high, max(bar.get_height() for ax in d.axes for bar in ax.patches))

    def test_water_average_and_difference(self):
        blank = average_blank([(5, 20000, [20, 20], [120, 19999]),
                               (5, 20000, [30, 30], [230, 230])])
        sample = (5, 20000, [10, 10], [85, 85])
        self.assertEqual(corrected(blank, 0), 150)
        self.assertTrue(math.isnan(corrected(blank, 1)))
        self.assertEqual(band_value('Sample - water', sample, blank, 0), -75)
        self.assertEqual(band_value('Transmittance (%)', sample, blank, 0), 50)
        self.assertAlmostEqual(band_value('Absorbance', sample, blank, 0), math.log10(2))

    def test_shared_gain_and_numbered_batches(self):
        d = Dashboard.__new__(Dashboard)
        d.pending, d.queue, d.preview, d.frames, d.blanks = None, [], {}, {}, {}
        d.blank_repeats, d.blank_rows = [], []
        d.sample_indices = {}
        d.auto_profile = None
        d.connected, d.demo, d.live, d.stop_requested, d.count = True, False, False, False, 0
        d.log, d.file, d.port, d.send, d.draw, d.status = [Mock() for _ in range(6)]
        d.scan_log, d.scan_file = Mock(), Mock()
        d.play_completion_sound = Mock()
        written = []
        d.log.writerows.side_effect = lambda rows: written.append(list(rows))
        for attribute, value in {'sample': 'bench', 'gain': 'Auto', 'exposure': '55.6 ms',
                                 'illumination': 'Sequential RGBW', 'water_scans': '2'}.items():
            setattr(d, attribute, Mock())
            getattr(d, attribute).get.return_value = value

        def send_sensor_pair(source, kind, gain, count):
            self.assertEqual(d.current_gain, gain)
            d.receive_frame(f'DARK,{source},{gain},20000,100,500,' + ','.join(['10'] * 18), kind)
            d.receive_frame(f'DATA,{source},{gain},20000,101,800,' + ','.join([str(count)] * 18), kind)

        d.request('blank')
        for gain, count in ((1, 7000), (2, 19000), (1, 7000), (1, 7100)):
            for source in 'RGBW':
                send_sensor_pair(source, 'blank', gain, count if source == 'W' else 1000)
        blank_rows = written[-1]
        self.assertEqual(len({row[1] for row in blank_rows}), 2)
        self.assertEqual(len({row[8] for row in blank_rows}), 1)
        self.assertEqual(corrected(d.blanks['W'][0], 0), 7040)
        self.assertEqual({row[5] for row in blank_rows}, {1})

        for _ in range(2):
            d.request('sample', 10)
            for _ in range(10):
                for source in 'RGBW':
                    send_sensor_pair(source, 'sample', 1, 800)
        self.assertEqual(len(written), 21)
        summaries = [call.args[0] for call in d.scan_log.writerow.call_args_list]
        self.assertEqual([row[2] for row in summaries], list(range(1, 21)))
        self.assertEqual(len({row[0] for row in summaries}), 20)
        self.assertTrue(all(len(row) == len(SCAN_HEADER) for row in summaries))
        self.assertEqual({row[8] for row in written[-1]}, {blank_rows[0][8]})
        self.assertAlmostEqual(summaries[0][SCAN_HEADER.index('R_405_transmittance_pct')], 100 * 790 / 990)
        self.assertEqual(d.play_completion_sound.call_count, 2)

        d.sample.get.return_value = 'second sample'
        d.request('sample', 10)
        d.stop_acquisition()
        for source in 'RGBW':
            send_sensor_pair(source, 'sample', 1, 800)
        self.assertEqual(d.scan_log.writerow.call_count, 21)
        self.assertEqual(d.scan_log.writerow.call_args.args[0][1:3], ['second sample', 1])
        self.assertEqual(d.play_completion_sound.call_count, 2)

        d.request('blank')
        for _ in range(2):
            for source in 'RGBW':
                send_sensor_pair(source, 'blank', 1, 900)
        self.assertEqual({frame[0][0] for frame in d.blanks.values()}, {1})
        self.assertEqual(len(written), 23)

        d.gain.get.return_value = DEFAULT_GAIN_PROFILE
        d.send.reset_mock()
        d.request('sample')
        d.send.assert_not_called()  # Old shared 1x blank cannot reference the mixed profile.

        d.request('blank')
        for _ in range(2):
            for source, gain in zip('RGBW', (4, 4, 4, 1)):
                send_sensor_pair(source, 'blank', gain, 4000 if source != 'W' else 1000)
        profile_blank_rows = written[-1]
        d.request('sample', 50)
        for _ in range(50):
            self.assertEqual(d.play_completion_sound.call_count, 2)
            for source, gain in zip('RGBW', (4, 4, 4, 1)):
                send_sensor_pair(source, 'sample', gain, 2005 if source != 'W' else 505)
        self.assertEqual(d.scan_log.writerow.call_count, 71)
        self.assertEqual(d.play_completion_sound.call_count, 3)
        self.assertEqual([call.args[0][2] for call in d.scan_log.writerow.call_args_list[-50:]],
                         list(range(2, 52)))
        self.assertEqual({(row[4], row[5]) for row in written[-1]},
                         {('R', 4), ('G', 4), ('B', 4), ('W', 1)})
        self.assertEqual({row[8] for row in written[-1]}, {profile_blank_rows[0][8]})
        summary = dict(zip(SCAN_HEADER, d.scan_log.writerow.call_args.args[0]))
        self.assertEqual([summary[f'{s}_gain_x'] for s in 'RGBW'], [8, 8, 8, 1])
        self.assertEqual([summary[f'{s}_transmittance_pct'] for s in
                          ('R_405', 'G_405', 'B_405', 'W_405')], [50, 50, 50, 50])


if __name__ == '__main__':
    unittest.main()
