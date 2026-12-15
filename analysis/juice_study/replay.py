"""Replay saved Dec 8 detection events separately from the calibration groups."""
import json

import numpy as np
import pandas as pd

from ..predict_juice import COLS, vector
from .data import META, NAMES, aggregate, registers, wb

LOG = wb.ROOT / 'detection_results' / 'results_be1c0d93ac482404.csv'
BLANKS = [wb.ROOT / name for name in ('detect1208.csv', 'detect2_128.csv')]


def events():
    """One row per event. Preparation identity is uncertain across events."""
    refs = {}
    for path in BLANKS:
        raw = pd.read_csv(path)
        raw = raw[raw.frame_type != 'PREVIEW']
        if not raw.kind.eq('blank').all() or raw.blank_id.nunique() != 1:
            raise ValueError(f'Unexpected blank series in {path.name}')
        scans = []
        for _, frames in raw.groupby('capture_id'):
            vector(frames)  # Same gain, timing, frame, dark and saturation checks as the study.
            x = frames[COLS].to_numpy(float)
            scans.append(x[1::2] - x[::2])
        refs[raw.blank_id.iloc[0]] = (len(scans), np.mean(scans, axis=0))

    rows = []
    for e in pd.read_csv(LOG, keep_default_na=False).itertuples():
        count, blank = refs[e.blank_id]
        if count < 5 or e.blank_scans != count or e.integration_ms != 55.6:
            raise ValueError(f'Unexpected acquisition settings for {e.event_id}')
        logged = json.loads(e.water_net)
        np.testing.assert_allclose([logged[k] for k in 'RGBW'], blank, rtol=0, atol=1e-9)
        scans = json.loads(e.rgbw_frames)
        if isinstance(scans, dict):
            scans = [scans]
        if any(s[k][:2] != [1 if k == 'W' else 4, 20000] for s in scans for k in 'RGBW'):
            raise ValueError(f'Unexpected detector settings for {e.event_id}')
        raw = np.asarray([[s[k][2:] for k in 'RGBW'] for s in scans], float)
        if (raw.shape != (len(scans), 4, 2, 18) or not len(scans) or not np.isfinite(raw).all()
                or raw.min() < 0 or raw.max() >= 19600 or raw[:,:,0].any()):
            raise ValueError(f'Invalid RGBW counts for {e.event_id}')
        net = registers(raw[:,:,1] - raw[:,:,0])
        spec = aggregate(net, np.broadcast_to(registers(blank), net.shape))
        rows.append(dict(id=LOG.name+'/'+e.event_id, material='Dec 8', recording=LOG.name,
                         label=e.event_id, juice=e.actual_type, pct=e.actual_pct, scans=len(scans),
                         review='Bench event, preparation identity uncertain', **spec))
    d = pd.DataFrame(rows)
    assert len(d) == 29 and d.id.is_unique and d.scans.sum() == 79
    assert d.juice.isin(NAMES).all() and d.pct.isin(range(10,101,10)).all()
    d['pct'] = d.pct.astype(int)
    return d[META + list(d.columns.difference(META))]
