"""Rebuild the established groups and align additional raw channels without using lab data."""
from pathlib import Path
import hashlib

import numpy as np
import pandas as pd

from .. import dashboard_workbench as wb
from ..juice_model import BANDS, NAMES
from ..predict_juice import COLS

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'validation_results'
OUT = HERE / 'results'
DAYS = ['Dec 8', 'Dec 11', 'Dec 12']
META = ['id','material','recording','label','juice','pct','scans','review']
# Two groups of three auxiliary sensor registers per illumination, kept distinct
# from the nominal wavelength channels. Average each triplet in count space.
CHANNELS = list(wb.SENSOR_REGISTERS) + ['x','y']
RAW = [f'{led}{b}' for led in 'RGBW' for b in CHANNELS]
CORE = [RAW.index(col.replace('_','')) for col in BANDS]


def registers(values):
    v = np.asarray(values, float).reshape(-1, 4, 18)
    return np.concatenate([v[:,:,list(wb.SENSOR_REGISTERS.values())],
                           v[:,:,[4,10,16]].mean(2,keepdims=True),
                           v[:,:,[5,11,17]].mean(2,keepdims=True)],axis=2).reshape(len(v),-1)


def aggregate(net, blank):
    """Reference each capture before aggregation. Auxiliary optically weak channels
    use a fixed half-count correction for feature experiments only."""
    b = np.asarray(blank)
    s = np.asarray(net)
    if not np.isfinite([s,b]).all() or min(s.min(),b.min()) < 0:
        raise ValueError('Invalid counts')
    if np.minimum(s[:,CORE], b[:,CORE]).min() < 10:
        raise ValueError('Weak core channel')
    good = (s>=10) & (b>=10)
    a = -np.log10((s+.5)/(b+.5))
    good_any = good.any(0)
    strict = np.full(len(RAW),np.nan)
    strict[good_any] = np.nanmedian(-np.log10(np.divide(s,b,out=np.full(s.shape,np.nan),
                                            where=good))[:,good_any],axis=0)
    return {**dict(zip(RAW,np.median(a,0))),
            **dict(zip(['A'+k for k in RAW],strict))}


def prepare():
    audit, groups, sources = [], [], []
    for path,(day,policy) in wb.KNOWN.items():
        if day not in DAYS or path == 'test_data.csv' or path.endswith('/water.csv'):
            continue
        f = wb.ROOT / path
        rows,checked = wb.clean_file(f,day,policy,robust=True)
        sources.append(dict(file=path,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),policy=policy))
        checked = pd.DataFrame(checked)
        checked['role'] = np.select([checked.kind.eq('blank'),checked.label.str.lower().eq('water')],
                                    ['blank','water control'],default='study')
        audit.append(checked)
        raw = pd.read_csv(f,keep_default_na=False)
        ok = checked.loc[checked.status=='Accepted']
        x = raw[raw.capture_id.isin(ok.capture) & raw.frame_type.ne('PREVIEW')]
        assert len(x)==8*len(ok) and np.array_equal(x.capture_id,np.repeat(ok.capture.values,8))
        values = x[COLS].to_numpy(float)
        measured = pd.DataFrame(registers(values[1::2]-values[::2]),index=ok.capture,columns=RAW)
        blanks = ok[ok.kind=='blank']
        ref = measured.loc[blanks.capture].groupby(blanks.blank_id.values).mean()
        for row in rows:
            if not row['juice']:
                continue
            chosen = ok[(ok.kind=='sample') & (ok.juice==row['juice']) & (ok.pct==row['pct'])
                        & (ok.preparation==row['preparation'])]
            assert len(chosen)==row['scans']
            spec = aggregate(measured.loc[chosen.capture].values,ref.loc[chosen.blank_id].values)
            np.testing.assert_allclose([spec['A'+k.replace('_','')] for k in BANDS],
                                       [row[k] for k in BANDS],atol=1e-12)
            groups.append(dict(id=f.name+'/'+row['label'],**{k:row[k] for k in META[1:-1]},**spec))
    p = pd.DataFrame(groups)
    prior = pd.read_csv(PRIOR/'preparations.csv',keep_default_na=False)
    pd.testing.assert_frame_equal(p[META[:-1]], prior[META[:-1]],check_dtype=False)
    p['review'] = prior.review
    assert len(p)==138 and p.id.is_unique and p.scans.sum()==1688
    assert len(p.groupby(['material','juice','pct']))==90
    assert p.juice.isin(NAMES).all()
    return p[META+list(p.columns.difference(META))],pd.concat(audit),pd.DataFrame(sources)


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    table, audit, inventory = prepare()
    table.to_csv(OUT/'spectra.csv',index=False)
    audit.to_csv(OUT/'audit.csv',index=False)
    inventory.to_csv(OUT/'sources.csv',index=False)
    print(table.groupby(['material','juice']).size())
    print(audit.groupby(['kind','status']).size())
