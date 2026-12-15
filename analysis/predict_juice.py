"""Score a fresh raw dashboard CSV. Omit path for the file picker."""
from pathlib import Path
import argparse,json
import numpy as np
import pandas as pd
if __package__:
    from .juice_model import predict,BANDS,NAMES,optional_white,median_scan
else:
    from juice_model import predict,BANDS,NAMES,optional_white,median_scan

HERE=Path(__file__).resolve().parent
MODEL=HERE/'model_v1/model.json'
REG={450:0,475:7,515:8,550:15,555:1,600:2,640:9}
COLS=['count_'+str(i) for i in range(18)]

def vector(frame):
    if frame.illumination.tolist()!=list("RRGGBBWW") or frame.frame_type.tolist()!=['DARK','DATA']*4:
        raise ValueError("incomplete or duplicate RGBW scan")
    if frame.gain_code.tolist()!=[4]*6+[1]*2 or not frame.integration_ms.eq(55.6).all() or not frame.full_scale.eq(20000).all():
        raise ValueError("wrong settings")
    if frame.light_state.tolist()!=['OFF','RED_ON','OFF','GREEN_ON','OFF','BLUE_ON','OFF','WHITE_ON']:
        raise ValueError("LED state mismatch")
    v=frame[COLS].to_numpy(float)
    if not np.isfinite(v).all() or v.min()<0 or v.max()>=19600:
        raise ValueError("missing, negative or saturated count")
    if v[::2].max()>0:
        raise ValueError("nonzero dark reading, check lid")
    s=v[1::2]-v[::2]
    return np.array([s['RGBW'.index(b[0]),REG[int(b[2:])]] for b in BANDS])

def score(path, model_path=MODEL):
    model=json.loads(model_path.read_text())
    if model['bands']!=BANDS or model['classes']!=NAMES or model['version'] not in (1,2,3,4,5):
        raise ValueError('Model and feature definitions differ')
    d=pd.read_csv(path,dtype={'sample':str},keep_default_na=False)
    if not {'frame_type','blank_id','sample','kind','capture_id','illumination',*COLS}.issubset(d):
        raise ValueError('Open the raw CSV, not the .scans.csv summary.')
    if not d.kind.isin(['blank','sample']).all() or not d.frame_type.isin(['DARK','DATA','PREVIEW']).all():
        raise ValueError('Unexpected frame or recording type')
    if d.capture_id.eq('').any() or d.blank_id.eq('').any() or d.groupby('capture_id')[['kind','blank_id','sample']].nunique().max().max()!=1:
        raise ValueError('Missing or inconsistent IDs. Record the water blank in the same CSV.')
    d=d[d.frame_type!='PREVIEW']
    refs={}
    whites={}
    def white(h):
        raw=h[COLS].to_numpy(float)
        return raw[-1]-raw[-2]
    for b,g in d[d.kind=='blank'].groupby('blank_id'):
        arr=np.array([vector(h) for _,h in g.groupby('capture_id')])
        if len(arr)<5 or arr.mean(0).min()<10:
            raise ValueError('Record at least 5 valid water scans with adequate signal.')
        refs[b]=arr.mean(0)
        whites[b]=np.mean([white(h) for _,h in g.groupby('capture_id')],axis=0)
    out=[]
    for (name,b),g in d[d.kind=='sample'].groupby(['sample','blank_id'],sort=False):
        if not name.strip() or b not in refs:
            raise ValueError('Each sample needs a unique label and matching water blank in this CSV.')
        usable=[]
        extra=[]
        issues=[]
        for cap,h in g.groupby('capture_id',sort=False):
            try:
                s=vector(h)
                if s.min()<10:
                    raise ValueError("weak signal")
                usable.append(-np.log10(s/refs[b]))
                extra.append(optional_white(white(h),whites[b]))
            except ValueError as exc:
                issues.append(cap+': '+str(exc))
        row=dict(sample=name,blank_id=b,valid=len(usable),rejected=len(issues),issues=' | '.join(issues),
                 predicted='RETEST',pct=None,unbounded_pct=None,status='Need 5 valid scans')
        if len(usable)>=5:
            x=np.array(usable)
            if np.linalg.norm(x.mean(0))<.1:
                row['status']='Near water, outside intended use'
            else:
                if model['version']==5:
                    k,v=predict(median_scan(x),model,median_scan(extra))
                    labels,_=predict(x,model,np.array(extra))
                else:
                    k,v=predict(x.mean(0,keepdims=True),model)
                    labels,_=predict(x,model)
                flags=[]
                if not 10<=v[0]<=100: flags.append('range limit applied')
                if np.mean(labels==k[0])<.8: flags.append('unstable type, repeat')
                if issues: flags.append('excluded scans, inspect issues')
                row.update(predicted=NAMES[k[0]],pct=round(float(v[0].clip(10,100)),1),
                           unbounded_pct=round(float(v[0]),2),status=', '.join(flags) or 'OK')
        out.append(row)
    if not out: raise ValueError('No sample scans found.')
    return pd.DataFrame(out)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv',nargs='?',type=Path)
    parser.add_argument('--model',type=Path,default=MODEL,help='Path to a trained model JSON')
    args=parser.parse_args()
    path=args.csv
    gui=path is None
    if gui:
        from tkinter import Tk,filedialog,messagebox
        root=Tk()
        root.withdraw()
        chosen=filedialog.askopenfilename(title='Select raw OpenJuice CSV with water blank',filetypes=[('CSV','*.csv')])
        if not chosen: return
        path=Path(chosen)
    try:
        df=score(path,args.model)
        dest=path.with_suffix('.predictions.csv')
        i=1
        while dest.exists():
            i+=1
            dest=path.with_suffix(f'.predictions_{i}.csv')
        df.to_csv(dest,index=False,mode='x')
        msg='\n'.join(f"{r.sample}  {r.predicted}  {r.pct if pd.notna(r.pct) else '—'}%  [{r.status}]" for r in df.itertuples())
        msg+='\n\n'+str(dest)
        if gui: messagebox.showinfo('OpenJuice | RGBW',msg)
        else: print(msg)
    except (ValueError,OSError,KeyError,TypeError) as exc:
        if gui: messagebox.showerror('Check recording',str(exc))
        else: parser.error(str(exc))

if __name__=='__main__': main()

