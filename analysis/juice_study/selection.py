"""Cross-fitting and end-to-end ranking. Use independent train/test indices at every fit."""
import numpy as np
import pandas as pd

from .data import NAMES, META
from .models import bank, targets, GATES, TYPES, REGS, features, apply


def crossfit(d,groups,gates=GATES,types=TYPES,regs=REGS):
    pred = [{spec:np.full((len(d),3) if i==2 else len(d),np.nan) for spec in specs}
            for i,specs in enumerate([gates,types,regs])]
    seen = np.zeros(len(d),int)
    for group in pd.unique(groups):
        at = np.asarray(groups==group)
        train,test = d.loc[~at],d.loc[at]
        assert set(train.id).isdisjoint(test.id)
        if np.array_equal(groups,d.material):
            assert set(train.material).isdisjoint(test.material)
        elif d.material.nunique()==1:
            assert set(train.pct).isdisjoint(test.pct)
        values = bank(train,test,gates,types,regs)
        for dest,src in zip(pred,values[:3]):
            for s in dest:
                dest[s][at] = src[s]
        seen[at]+=1
    assert (seen==1).all() and all(np.isfinite(v).all() for part in pred for v in part.values())
    return pred


def name(spec):
    return ' / '.join(spec)


def bal(hit,k):
    return np.mean([hit[k==i].mean() for i in np.unique(k)])


def rank(d,values):
    # Select the binary gate first, then rank the second-stage models on end-to-end type.
    k,y = targets(d)
    gs,ps,vs = values
    rows = []
    for s,v in gs.items():
        hit = (v>.5)==(k==0)
        rows.append(dict(stage='blackcurrant gate',model=name(s),correct=hit.sum(),
                         balanced_pct=100*bal(hit,k==0),n=len(d)))
    g = max(gs,key=lambda s:bal((gs[s]>.5)==(k==0),k==0))
    gate = gs[g]>.5
    for s,v in ps.items():
        j = np.where(gate,0,1+(v>.5))
        rows.append(dict(stage='type',model=name(s),correct=(j==k).sum(),
                         balanced_pct=100*bal(j==k,k),n=len(d)))
    c = max(ps,key=lambda s:bal(np.where(gate,0,1+(ps[s]>.5))==k,k))
    j = np.where(gate,0,1+(ps[c]>.5))
    # All rows routed to a calibration count in its validation MAE, including type errors.
    ordered = []
    for i,fruit in enumerate(NAMES):
        idx = j==i
        assert idx.any()
        errors = {s:abs(v[idx,i]-y[idx]) for s,v in vs.items()}
        order = sorted(vs,key=lambda s:errors[s].mean())
        ordered.append(order)
        for s in order:
            e = errors[s]
            rows.append(dict(stage='predicted '+fruit,model=name(s),mae=e.mean(),n=idx.sum(),
                             within10=(e<=10).sum(),exact=(round_level(vs[s][idx,i])==y[idx]).sum()))
    return (g,c,ordered),pd.DataFrame(rows)


def top(ranked,n=1):
    g,c,ordered = ranked
    return g,c,[li[:n] for li in ordered]


def round_level(estimate):
    return 10*np.floor(estimate/10+.5).astype(int)


def output(d,values,choice):
    g,c,by_type = choice
    gs,ps,vs = values
    j = np.where(gs[g]>.5,0,1+(ps[c]>.5))
    vals = np.column_stack([np.mean([vs[s][:,i] for s in specs],axis=0)
                            for i,specs in enumerate(by_type)])
    return pd.DataFrame(dict(predicted=np.array(NAMES)[j],estimate=vals[np.arange(len(j)),j]),
                        index=d.index)


def details(choice):
    g,c,reg = choice
    return dict(gate=name(g),classifier=name(c),**{n:' + '.join(map(name,r)) for n,r in zip(NAMES,reg)})


def assess(d,pr):
    q = d[META].join(pr[['predicted','estimate']])
    assert len(q)==len(d) and q.id.is_unique and q.estimate.between(10,100).all()
    q['level'] = round_level(q.estimate)
    q['signed_error'] = q.estimate-q.pct
    q['error'] = abs(q.signed_error)
    q['correct'] = q.juice==q.predicted
    q['exact'] = q.pct==q.level
    q['within'] = q.error<=10
    q['joint_exact'] = q.correct & q.exact
    q['joint_within'] = q.correct & q.within
    return q


def metrics(q):
    return dict(n=len(q),type_hits=q.correct.sum(),type_pct=100*q.correct.mean(),
                balanced_pct=100*q.groupby('juice').correct.mean().mean(),
                mae=q.error.mean(),rmse=np.sqrt((q.error**2).mean()),bias=q.signed_error.mean(),
                exact=q.exact.sum(),within10=q.within.sum(),joint_exact=q.joint_exact.sum(),
                joint_within10=q.joint_within.sum())


def nested(d,outer):
    choices,logs = [],[]
    results = {n:[] for n in [1,3,5]}
    for day in d.material.unique():
        at = d.material.eq(day)
        tr,te = d.loc[~at],d.loc[at]
        assert tr.material.nunique()==2
        ranked,log = rank(tr,crossfit(tr,tr.material))
        logs.append(log.assign(held_out=day))
        for n in results:
            choice = top(ranked,n)
            choices.append(dict(held_out=day,top_n=n,**details(choice)))
            # The corresponding outer bank was trained solely on tr above.
            results[n].append(output(d,outer,choice).loc[te.index])
    return {n:assess(d,pd.concat(parts)) for n,parts in results.items()},pd.DataFrame(choices),pd.concat(logs)


def refit(d,choice):
    g,c,regs = choice
    specs = list(dict.fromkeys(sum(regs,[])))
    *_,states = bank(d,d,[g],[c],specs,save=True)
    wanted = {('gate',g),('type',c)} | {(n,s) for n,r in zip(NAMES,regs) for s in r}
    return dict(choice=choice,states={k:v for k,v in states.items() if k in wanted})


def infer(d,model):
    f = features(d)
    g,c,regs = model['choice']
    def predict(key,s,isclass):
        return apply(model['states'][key,s],f[s[0]],isclass)
    vals = {s:np.zeros((len(d),3)) for s in sum(regs,[])}
    for i,li in enumerate(regs):
        for s in li:
            vals[s][:,i] = predict(NAMES[i],s,False)
    return output(d,({g:predict('gate',g,True)},{c:predict('type',c,True)},vals),model['choice'])
