"""Independent checks of the exported count tables and summary from disk."""
from collections import Counter
import hashlib
from math import floor
from pathlib import Path

import numpy as np
import pandas as pd

from .data import OUT, META, NAMES, wb
from .predict import score


def check_table(path,actual,predicted,labels):
    table=pd.read_csv(path,index_col=0)
    assert table.index.astype(str).tolist()==list(map(str,labels))
    assert table.columns.tolist()==[*map(str,labels),'n']
    counts=Counter(zip(actual,predicted))
    wanted=np.array([[counts[r,c] for c in labels] for r in labels])
    np.testing.assert_array_equal(wanted,table.iloc[:,:-1].values)
    np.testing.assert_array_equal(wanted.sum(1),table.n)
    assert table.n.sum()==len(actual)


def verify():
    summary=pd.read_csv(OUT/'scores.csv').set_index(['method','subset'])
    ids=pd.read_csv(OUT/'spectra.csv')[META[:-1]]
    for r in pd.read_csv(OUT/'sources.csv').itertuples():
        assert hashlib.sha256((wb.ROOT/r.file).read_bytes()).hexdigest()==r.sha256
    for name in ['previous','day_nested','day_selected','local_nested','local_selected','dec12',
                 'replay_selected','replay_nested']:
        single=name.startswith('replay') or name=='dec12'
        path=OUT/(name+('_predictions' if name=='dec12' else '')+'.csv') if single else OUT/name/'predictions.csv'
        d=pd.read_csv(path)
        if not single:
            pd.testing.assert_frame_equal(d[ids.columns],ids)
        if name=='dec12':
            pd.testing.assert_frame_equal(d[ids.columns],ids.loc[ids.material=='Dec 12'].reset_index(drop=True))
        assert d.id.is_unique and d.estimate.between(10,100).all()
        levels=[10*floor((v+5)/10) for v in d.estimate]
        np.testing.assert_array_equal(levels,d.level)
        correct=d.juice.eq(d.predicted)
        hit=d.pct.eq(d.level)
        delta=d.estimate-d.pct
        near=delta.abs()<=10
        # CSV text always preserves the two stored fields, but a last-bit
        # change on reading the estimate must not change any decision.
        np.testing.assert_array_equal(near,d.within)
        s=summary.loc[('local_selected','Dec 12') if name=='dec12' else (name,'All')]
        assert len(d)==s.n and correct.sum()==s.type_hits and hit.sum()==s.exact
        assert (correct&hit).sum()==s.joint_exact and (correct&near).sum()==s.joint_within10
        np.testing.assert_allclose([delta.abs().mean(),np.sqrt(np.mean(delta**2)),delta.mean()],
                                   [s.mae,s.rmse,s.bias],atol=1e-10)
        if name.startswith('replay') or name=='previous':
            continue
        out=OUT/name/'counts'
        assert len(list(out.glob('*.csv')))==15
        names=[n.title() for n in NAMES]
        full=list(range(10,101,10))
        check_table(out/'type.csv',d.juice.str.title(),d.predicted.str.title(),names)
        for n,h in d.groupby('juice'):
            check_table(out/('concentration_'+n+'.csv'),h.pct,h.level,full)
        for n,h in d.groupby('pct'):
            check_table(out/f'type_at_{n:03}.csv',h.juice.str.title(),h.predicted.str.title(),names)
        check_table(out/'joint.csv',[f'{r.juice.title()} {r.pct}%' for r in d.itertuples()],
                    [f'{r.predicted.title()} {r.level}%' for r in d.itertuples()],
                    [f'{n} {level}%' for n in names for level in full])
    # Compare scoring the same stored observations from counts and from the feature table.
    raw=score(wb.ROOT/'blackcurrent-1212.csv')
    prepared=score(OUT/'spectra.csv').set_index('id').loc['blackcurrent-1212.csv/'+raw['sample']]
    np.testing.assert_allclose(raw.estimate,prepared.estimate,atol=1e-10)
    np.testing.assert_array_equal(raw.predicted,prepared.predicted)
    print('Verified source hashes, stored scores, 75 count tables, and raw/prepared refit agreement.')


if __name__=='__main__':
    verify()
