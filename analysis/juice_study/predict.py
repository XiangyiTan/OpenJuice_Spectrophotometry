"""Apply the separate study refit to a prepared spectra table or archived raw scan file."""
import argparse
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from ..predict_juice import vector, COLS
from .data import OUT, RAW, CORE, registers, aggregate
from .selection import infer, round_level


def prepared(path):
    d = pd.read_csv(path,keep_default_na=False)
    if set(RAW).issubset(d):
        names = RAW+['A'+k for k in RAW]
        x = d[names].mask(d[names].eq('')).astype(float)
        if not np.isfinite(x[RAW+['A'+RAW[i] for i in CORE]]).all().all():
            raise ValueError('Invalid required channel in prepared data')
        return d[['id']] if 'id' in d else pd.DataFrame({'row':np.arange(len(d))}), x
    if not {'sample','kind','blank_id','capture_id','frame_type',*COLS}.issubset(d):
        raise ValueError('Choose the raw RGBW CSV or the study spectra table')
    d = d[d.frame_type!='PREVIEW']
    def net(group):
        rows=[]
        for _,frames in group.groupby('capture_id',sort=False):
            vector(frames)
            x=frames[COLS].to_numpy(float)
            rows.append(x[1::2]-x[::2])
        return registers(np.stack(rows))
    ref = {}
    for key,group in d[d.kind=='blank'].groupby('blank_id'):
        reads=net(group)
        if not key or len(reads)<5:
            raise ValueError('Need five valid scans per stored water reference')
        ref[key]=reads.mean(0)
    specs,meta=[],[]
    for (label,key),group in d[d.kind=='sample'].groupby(['sample','blank_id'],sort=False):
        if not str(label).strip() or key not in ref:
            raise ValueError('Missing sample ID or water reference')
        a=net(group)
        spec=aggregate(a,np.broadcast_to(ref[key],a.shape))
        if np.linalg.norm([spec['A'+RAW[i]] for i in CORE])<.1:
            raise ValueError('Near-water signal is outside this three-juice model')
        specs.append(spec)
        meta.append(dict(sample=label,blank_id=key,scans=len(a)))
    if not meta:
        raise ValueError('No sample groups in this file')
    return pd.DataFrame(meta),pd.DataFrame(specs)


def score(path,model_name='all_days'):
    ids,x=prepared(path)
    model=joblib.load(OUT/(model_name+'.joblib'))
    prediction=infer(x,model)
    prediction['level']=round_level(prediction.estimate)
    return ids.join(prediction)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('csv',type=Path)
    cli.add_argument('--model',choices=['all_days','local_Dec8','local_Dec11','local_Dec12'],default='all_days')
    args=cli.parse_args()
    print(score(args.csv,args.model).round(3).to_csv(index=False),end='')
