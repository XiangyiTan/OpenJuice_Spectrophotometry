"""Run from the project root with python -m analysis.validation."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.isotonic import IsotonicRegression

from . import dashboard_workbench as wb
from .juice_model import BANDS, NAMES, transform, linear
from .lab_comparison import read_lab, LAB_ROOT, KEY, LAB_FIT_LIMIT

OUT = Path(__file__).parent / 'validation_results'
CLASS = ['White shape','White slopes','White hybrid','RGBW hybrid','Reference','Blue']
REG = ['White ridge','White quadratic','RGBW quadratic','Monotone']
CHECK = ['White absolute','Multiclass','Shrinkage','Teacher','Teacher +70a','Blue without flags']
META = ['id','material','recording','label','juice','pct','scans','review']
LEVELS = list(range(10,101,10))


def prepare():
    tables = []
    for robust in (False,True):
        rows,audit = wb.known_data(robust)
        d = pd.DataFrame(rows)
        d = d[d.juice.ne('') & d.recording.ne('test_data.csv')].reset_index(drop=True)
        d['id'] = d.recording + '/' + d.label
        d['review'] = np.select([d.label.eq('pinapple70a'),d.recording.eq('pineapple_sample1.csv'),
                                 d.label.eq('blackcurrent90b'),d.label.eq('pineapple60') & d.material.eq('Dec 8')],
                                ['Lab outlier','Ambiguous series','Missing lab','Preparation uncertain'],default='')
        assert d.id.is_unique and d.pct.isin(LEVELS).all() and len(d)==138
        tables.append(d)
    audit = pd.DataFrame(audit)
    audit['role'] = np.select([audit.kind.eq('blank'),audit.source.eq('test_data.csv'),
                               audit.material.eq('Controls') | audit.label.str.lower().eq('water')],
                              ['Blank','Bench, uncertain identity','Control'],default='Study')
    lab = pd.concat([read_lab(LAB_ROOT/(f+'.csv')) for f in NAMES])
    wide = lab.pivot(index=KEY,columns='nm',values='lab_A')
    bands = [450,475,515,555,600,640,690]
    wide = wide[bands].rename(columns=lambda n: f'lab_{int(n)}')
    d = tables[1].merge(wide,on=KEY,how='left',validate='many_to_one')
    assert d.id.equals(tables[0].id) and d.lab_515.count()==58
    return tables[0],d,audit


def inputs(d, name):
    x = d[BANDS].to_numpy()
    w = x[:,-4:]
    shape = w/np.linalg.norm(w,axis=1,keepdims=True).clip(.01)
    if name=='White absolute':
        return w
    if name in ('White shape','Multiclass','Shrinkage'):
        return shape
    if name=='White slopes':
        return np.diff(w)
    if name=='RGBW hybrid':
        return np.c_[shape,np.diff(w),transform(x,'RGBW','shape')]
    if name=='Reference':
        return np.c_[shape,np.diff(w),d.W_640-d.W_690,d.W_450-d.W_640,d.W_450.isna()*1.]
    if name=='Blue without flags':
        return np.c_[shape,np.diff(w),d.W_450-d.W_515,d.W_475-d.W_515]
    if name=='Blue':
        return np.c_[shape,np.diff(w),d.W_450-d.W_515,d.W_475-d.W_515,
                     d.W_450.isna()*1.,d.W_475.isna()*1.]
    return np.c_[shape,np.diff(w)]


def classify(a,b,name):
    # Threshold is learned exclusively on training preparations.
    gate = name!='Multiclass'
    y = a.juice.map(NAMES.index).to_numpy()
    mask = y>0 if gate else np.ones(len(y),bool)
    u,v = inputs(a,name),inputs(b,name)
    if name.startswith('Teacher'):
        # Linear prediction of a lab contrast. No test lab or test label accessed.
        labs = a[['lab_515','lab_640']].to_numpy()
        ok = (labs<LAB_FIT_LIMIT).all(1)
        if name=='Teacher':
            ok &= a.review.ne('Lab outlier').to_numpy()
        if ok.sum()>=10:
            x = a[BANDS].to_numpy()
            mu,sd = x[ok].mean(0),x[ok].std(0).clip(.01)
            teacher = Ridge(alpha=5).fit((x[ok]-mu)/sd,labs[ok,0]-labs[ok,1])
            u = np.c_[u,teacher.predict((x-mu)/sd)]
            v = np.c_[v,teacher.predict((b[BANDS].to_numpy()-mu)/sd)]
    fill = np.nanmedian(u[mask],axis=0)
    u,v = [np.where(np.isfinite(t),t,fill) for t in (u,v)]
    mu,sd = u[mask].mean(0),u[mask].std(0).clip(.01)
    clf = (LinearDiscriminantAnalysis(solver='lsqr',shrinkage='auto') if name=='Shrinkage'
           else LogisticRegression(C=1,class_weight='balanced',max_iter=500))
    clf.fit((u[mask]-mu)/sd,y[mask])
    probs = clf.predict_proba((v-mu)/sd)
    threshold = None
    if gate:
        stump = wb.DecisionTreeClassifier(max_depth=1,min_samples_leaf=2,random_state=0)
        stump.fit(inputs(a,'White shape')[:,3:4],y==0)
        threshold = float(stump.tree_.threshold[0])
        black = inputs(b,'White shape')[:,3]<=threshold
        probs = np.c_[black,probs*(~black[:,None])]
    beta = clf.coef_[0]/sd
    return probs,dict(weights=beta.tolist(),intercept=float(clf.intercept_[0]-mu@beta),
                      threshold=threshold,features=name,fill=fill.tolist())


def regress(a,b,name):
    light = 'RGBW' if name.startswith('RGBW') else 'W'
    method = 'local_quad' if name.endswith('quadratic') else 'local'
    x,z = [transform(t[BANDS].to_numpy(),light,method) for t in (a,b)]
    estimates,layers = [],[]
    for i,f in enumerate(NAMES):
        at = a.juice.eq(f) if name!='Pooled' else np.ones(len(a),bool)
        t,y = x[at],a.pct[at]
        if name=='Monotone':
            j = 0 if i==0 else 3
            iso = IsotonicRegression(out_of_bounds='clip').fit(t[:,j],y)
            estimates.append(iso.predict(z[:,j]))
            layers.append(dict(index=j,x=iso.X_thresholds_.tolist(),y=iso.y_thresholds_.tolist()))
        else:
            mu,sd = t.mean(0),t.std(0).clip(.01)
            reg = Ridge(alpha=1).fit((t-mu)/sd,y)
            beta = reg.coef_/sd
            layers.append(dict(weights=beta.tolist(),intercept=float(reg.intercept_-mu@beta)))
            estimates.append(linear(z,layers[-1]))
    return np.column_stack(estimates).clip(10,100),layers


def select(a,field):
    inner = a.material if field=='material' else (a.pct//10)%3
    scores = []
    for group in inner.unique():
        tr,va = a[inner!=group],a[inner==group]
        y = va.juice.map(NAMES.index).to_numpy()
        ps = {n:classify(tr,va,n)[0] for n in CLASS}
        rs = {n:regress(tr,va,n)[0] for n in REG}
        for c,p in ps.items():
            k = p.argmax(1)
            bal = np.mean([(k[y==j]==j).mean() for j in range(3)])
            for r,v in rs.items():
                for mode,est in [('hard',v[np.arange(len(k)),k]),('soft',(v*p).sum(1))]:
                    scores.append([group,c,r,mode,bal,abs(est-va.pct).mean()])
    scores = pd.DataFrame(scores,columns=['inner_test','classifier','regression','routing','balanced','mae'])
    return choose(scores),scores


def choose(scores):
    avg = scores.groupby(['classifier','regression','routing'],sort=False)[['balanced','mae']].mean()
    return avg.sort_values(['balanced','mae'],ascending=[False,True],kind='stable').index[0]


def result(b,prob,v,soft=False):
    out = b[META].copy()
    k = prob.argmax(1)
    y = b.juice.map(NAMES.index).to_numpy()
    out['predicted'] = np.asarray(NAMES)[k]
    out['estimate'] = (v*prob).sum(1) if soft else v[np.arange(len(k)),k]
    out['known'] = v[np.arange(len(k)),y]
    out['level'] = (10*np.floor(out.estimate/10+.5)).astype(int)
    out['correct'] = k==y
    out['error'] = abs(out.estimate-b.pct)
    out['exact'] = out.level==b.pct
    out['within'] = out.error<=10
    out['joint'] = out.correct & out.within
    return out


def metrics(p):
    return dict(n=len(p),balanced=p.groupby('juice').correct.mean().mean()*100,
                accuracy=p.correct.mean()*100,mae=p.error.mean(),exact=p.exact.mean()*100,
                within=p.within.mean()*100,joint=p.joint.mean()*100,known_mae=abs(p.known-p.pct).mean())


def matrices(p):
    parts=[]
    for target,pred,classes in [('juice','predicted',NAMES),('pct','level',LEVELS)]:
        m=pd.crosstab(p[target],p[pred]).reindex(index=classes,columns=classes,fill_value=0)
        support=m.sum(axis=1)
        fmt=m.astype(str)+' ('+m.div(support.replace(0,np.nan),axis=0).mul(100).round(1).fillna(0).astype(str)+'%)'
        fmt.insert(0,'Support',support)
        fmt.insert(0,'Actual',classes)
        parts.append(fmt.reset_index(drop=True))
    return parts



def compare(mean,d,field):
    predictions,log=[],[]
    for fold in d[field].unique():
        a,b=d[d[field]!=fold],d[d[field]==fold]
        old_tr,old_te=mean.loc[a.index],mean.loc[b.index]
        def add(name,p,detail=''):
            predictions.append(p.assign(model=name,fold=str(fold),choice=detail))
        for choice in [*wb.FEATURES,'Auto tune']:
            model,p,detail=wb.train_and_validate(old_tr.to_dict('records'),old_te.to_dict('records'),choice)
            v=np.column_stack([linear(old_te[BANDS].to_numpy()[:,-4:],r) for r in model['reg']]).clip(10,100)
            out=result(b,np.eye(3)[p.predicted.map(NAMES.index)],v)
            np.testing.assert_allclose(out.estimate,p.estimate)
            add(choice,out,detail)
        (c,r,mode),scores=select(a,field)
        log.append(scores.assign(outer_test=str(fold)))
        ps={k:classify(a,b,k)[0] for k in CLASS+CHECK}
        rs={k:regress(a,b,k)[0] for k in REG+['Pooled']}
        for k,p in ps.items():
            add(k,result(b,p,rs['White ridge']))
        for k,v in rs.items():
            add('Reg '+k,result(b,ps['White hybrid'],v))
        add('Weighted hybrid',result(b,ps['White hybrid'],rs['White ridge'],True))
        add('Weighted blue',result(b,ps['Blue'],rs['White ridge'],True))
        add('Mean blue',result(b,classify(old_tr,old_te,'Blue')[0],
                               regress(old_tr,old_te,'White ridge')[0]))
        add('Mean hybrid',result(b,classify(old_tr,old_te,'White hybrid')[0],
                                 regress(old_tr,old_te,'White ridge')[0]))
        add('Nested',result(b,ps[c],rs[r],mode=='soft'),f'{c} / {r} / {mode}')
        cc,rr,mm=choose(scores[~scores.classifier.isin(['Reference','Blue'])])
        add('Core nested',result(b,ps[cc],rs[rr],mm=='soft'),f'{cc} / {rr} / {mm}')
        for reg in REG+['Pooled']:
            add('Blue + '+reg,result(b,ps['Blue'],rs[reg]))
    return pd.concat(predictions),pd.concat(log)


def contrasts(d):
    rows=[]
    for left,right in [(450,515),(475,515),(450,640),(515,555),(515,640),(555,600),(600,640),(640,690)]:
        for source in ['lab','W']:
            x=d[(d.material=='Dec 12') & (d.juice!='blackcurrant') & d.lab_515.notna()].copy()
            u,v=x[f'{source}_{left}'],x[f'{source}_{right}']
            x['contrast']=u-v
            if source=='lab':
                x.loc[(u>=LAB_FIT_LIMIT)|(v>=LAB_FIT_LIMIT),'contrast']=np.nan
            for flag in [True,False]:
                z=x if flag else x[x.review!='Lab outlier']
                g=z.groupby(['pct','juice']).contrast.mean().unstack()
                diff=(g.orange-g.pineapple).dropna()
                rows.append(dict(source=source,bands=f'{left}-{right}',include70a=flag,
                                 usable=z.contrast.count(),levels=len(diff),orange_higher=(diff>0).sum(),
                                 median_gap=diff.median()))
    return pd.DataFrame(rows)


def run():
    OUT.mkdir(exist_ok=True)
    mean,d,audit=prepare()
    tables={'audit':audit,'preparations':d,'contrasts':contrasts(d)}
    preds,logs=[],[]

    for protocol,data,field in [('Day',d,'material'),('Dec12',d[d.material=='Dec 12'],'pct')]:
        p,l=compare(mean,data,field)
        from .lab_concentration import compare_lab
        preds.extend([p.assign(protocol=protocol),compare_lab(data,p,protocol,field)])
        logs.append(l.assign(protocol=protocol))
    (c,r,mode),scores=select(d,'material')
    logs.append(scores.assign(protocol='Refit',outer_test='none'))
    prob,cls=classify(d,d,c)
    vals,layers=regress(d,d,r)
    model=dict(version=5,classes=NAMES,bands=BANDS,range_pct=[10,100],
               stage=cls,regression=r,reg=layers,routing=mode)
    from .juice_model import predict
    k,v=predict(d[BANDS].to_numpy(),model,d[['W_450','W_475','W_690']].to_numpy())
    np.testing.assert_array_equal(k,prob.argmax(1))
    np.testing.assert_allclose(v,result(d,prob,vals,mode=='soft').estimate,atol=1e-9)
    tables['predictions']=p=pd.concat(preds,ignore_index=True)
    tables['inner']=pd.concat(logs)
    rows=[]
    for (protocol,name),g in p.groupby(['protocol','model'],sort=False):
        assert g.id.is_unique and len(g)==(138 if protocol=='Day' else 59)
        for subset,t in [('All',g),*g.groupby('juice'),*g.groupby('fold'),
                         ('80-100%',g[g.pct>=80]),('10-70%',g[g.pct<80]),
                         ('Unflagged series',g[g.recording!='pineapple_sample1.csv'])]:
            rows.append(dict(protocol=protocol,model=name,subset=subset,**metrics(t)))
    tables['summary']=pd.DataFrame(rows)
    main=p[(p.protocol=='Day')&(p.model=='Nested')]
    tables['type'],tables['concentration']=matrices(main)
    for name,t in tables.items():
        t.to_csv(OUT/(name+'.csv'),index=False,float_format='%.12g')
    (OUT/'candidate.json').write_text(json.dumps(model,indent=2,allow_nan=False))
    return tables


if __name__=='__main__':
    print(run()['summary'].query("subset=='All'").round(2).to_string(index=False))

