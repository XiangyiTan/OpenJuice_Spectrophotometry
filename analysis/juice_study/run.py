"""From the project root: python -m analysis.juice_study.run"""
import os
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
import json
import platform

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn

from .data import DAYS, META, NAMES, OUT, PRIOR, prepare
from .figures import render
from .models import GATES, TYPES, REGS
from .replay import events
from .selection import assess, crossfit, details, infer, metrics, nested, output, rank, refit, top


def save(frame,name):
    frame.to_csv(OUT/(name+'.csv'),index=False)


def baseline(d):
    previous = pd.read_csv(PRIOR/'predictions.csv')
    old = previous.query("protocol=='Day' and model=='Nested'").set_index('id').loc[d.id]
    pd.testing.assert_frame_equal(old[['pct','juice']].reset_index(drop=True),
                                  d[['pct','juice']].reset_index(drop=True),check_dtype=False)
    old.index = d.index
    q = assess(d,old)
    assert q.correct.sum()==124 and q.exact.sum()==56
    return q


def local(d,inner=False):
    # One calibration per day, each fit restricted to that day. Pool out-of-fold
    # scores to choose one common specification. All samples of a level stay together.
    specs = (GATES, [s for s in TYPES if s[1] not in ('mlp','forest')],
             [s for s in REGS if s[1]!='forest'])
    days = list(d.groupby('material',sort=False))
    data = [crossfit(h,(h.pct//10)%3 if inner else h.pct,*specs) for _,h in days]
    idx = d.index.get_indexer(np.concatenate([h.index for _,h in days])).argsort()
    return [{s:np.concatenate([m[i][s] for m in data])[idx] for s in part}
            for i,part in enumerate(specs)]


def same_day(d):
    values = local(d)
    order,scores = rank(d,values)
    choice = top(order)
    save(scores,'local_search')
    picked = assess(d,output(d,values,choice))
    # In a separate estimate, select the specification after removing the whole
    # outer level (all days, all juices). The inner tests group the other nine levels.
    choices,parts = [],[]
    for pct in sorted(d.pct.unique()):
        mask = d.pct.eq(pct)
        tr = d.loc[~mask]
        ranked,_ = rank(tr,local(tr,inner=True))
        chosen = top(ranked)
        choices.append(dict(held_out=pct,**details(chosen)))
        parts.append(output(d,values,chosen).loc[mask])
    save(pd.DataFrame(choices),'local_inner_choices')
    return choice,picked,assess(d,pd.concat(parts))


def subsets(q,method):
    rows = []
    for col in [None,'juice','material','pct']:
        for key,u in ([('All',q)] if col is None else q.groupby(col,sort=False)):
            rows.append(dict(method=method,subset=key,**metrics(u)))
    for (juice,pct),u in q.groupby(['juice','pct']):
        rows.append(dict(method=method,subset=f'{juice} {pct}%',**metrics(u)))
    return rows


def check_refits(d,q,choice,field):
    # Refit each selected model and make a second pass with all metadata removed.
    for group in d[field].unique():
        mask = d[field]==group
        train,test = d[~mask],d[mask].drop(columns=META).sample(frac=1,random_state=71)
        predicted = infer(test,refit(train,choice))
        pd.testing.assert_frame_equal(predicted,q.loc[test.index,['predicted','estimate']],
                                      atol=1e-10,rtol=1e-10)


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    d,audit,sources = prepare()
    save(d,'spectra')
    save(audit,'audit')
    save(sources,'sources')
    print('Prepared',len(d),'groups',flush=True)
    outer = crossfit(d,d.material)
    order,compare = rank(d,outer)
    save(compare,'day_search')
    best = top(order)
    picked = assess(d,output(d,outer,best))
    results,choices,search = nested(d,outer)
    save(choices,'day_inner_choices')
    save(search,'day_inner_search')
    check_refits(d,picked,best,'material')
    for day in DAYS:
        o = choices[(choices.held_out==day) & (choices.top_n==1)].iloc[0]
        chosen = (tuple(o.gate.split(' / ')),tuple(o.classifier.split(' / ')),
                  [[tuple(o[n].split(' / '))] for n in NAMES])
        a,b = d[d.material!=day],d[d.material==day]
        pp = infer(b.drop(columns=META),refit(a,chosen))
        pd.testing.assert_frame_equal(pp,results[1].loc[b.index,['predicted','estimate']],atol=1e-10,rtol=1e-10)
    print('Checked cross-day fits',details(best),flush=True)
    local_choice,local_best,local_nested = same_day(d)
    for day,u in d.groupby('material'):
        check_refits(u,local_best,local_choice,'pct')
    print('Checked local fits',details(local_choice),flush=True)
    # Approved primary cohort stays intact. Check the provisional 10-count
    # floor by changing only the type model, then by using the old full pipeline.
    strict = (('red gate','tree'),('strict','log1'),best[2])
    strict_pred = assess(d,output(d,outer,strict))
    events_df = events()
    first = choices[(choices.held_out==DAYS[0]) & (choices.top_n==1)].iloc[0]
    event_rule = (tuple(first.gate.split(' / ')),tuple(first.classifier.split(' / ')),
                  [[tuple(first[n].split(' / '))] for n in NAMES])
    event_fits = {}
    for title,choice in [('replay_selected',best),('replay_nested',event_rule)]:
        trained = refit(d[d.material!=DAYS[0]],choice)
        event_fits[title] = assess(events_df,infer(events_df.drop(columns=META),trained))
        save(event_fits[title],title)
    predictions = dict(previous=baseline(d),day_nested=results[1],day_selected=picked,
                       local_nested=local_nested,local_selected=local_best)
    rows=[]
    captions = {'day_selected':'Best observed across days','day_nested':'Nested selection across days',
                'local_selected':'Best observed within days','local_nested':'Nested selection within days'}
    for key,q in predictions.items():
        folder = OUT/key
        folder.mkdir(exist_ok=True)
        save(q,key+'/predictions')
        rows.extend(subsets(q,key))
        if key in captions:
            suffix = 'held-out days' if key.startswith('day') else 'held-out levels'
            render(q,folder,f'{captions[key]}    /    {suffix}    /    {len(q)} sample groups')
    # The previously inspected within-session experiment used 12 December only.
    last = local_best[local_best.material==DAYS[-1]]
    save(last,'dec12_predictions')
    render(last,OUT/'dec12','12 December only    /    Same local specification    /    59 sample groups')
    analyses = dict(strict_type=strict_pred,day_average3=results[3],day_average5=results[5],
                    day_selected3=assess(d,output(d,outer,top(order,3))),
                    day_selected5=assess(d,output(d,outer,top(order,5))),**event_fits)
    for key,q in analyses.items():
        rows.extend(subsets(q,key))
    summary = pd.DataFrame(rows)
    save(summary,'scores')
    print(summary[summary.subset=='All'].round(3).to_string(index=False))
    checks = []
    for key,q in predictions.items():
        for subset,u in [('All',q),('Omit ambiguous pineapple series from scoring',
                           q[q.recording!='pineapple_sample1.csv']),
                         ('Omit all flagged rows from scoring',q[q.review==''])]:
            checks.append(dict(method=key,subset=subset,**metrics(u)))
        means = q.groupby(['material','juice','pct'])[['correct','error','exact','within',
                                                     'joint_exact','joint_within']].mean()
        assert len(means)==90
        checks.append(dict(method=key,subset='Equally weighted day x juice x dilution cells',
                           n=len(means),type_pct=100*means.correct.mean(),mae=means.error.mean(),
                           exact_pct=100*means.exact.mean(),joint_exact_pct=100*means.joint_exact.mean(),
                           joint_within_pct=100*means.joint_within.mean()))
    save(pd.DataFrame(checks),'sensitivity')
    # A standalone refit for use on stored sample spectra. Not a source of the scores.
    model = refit(d,best)
    joblib.dump(model,OUT/'all_days.joblib',compress=3)
    replica = joblib.load(OUT/'all_days.joblib')
    pd.testing.assert_frame_equal(infer(d,replica),infer(d.drop(columns=META),model))
    for day,h in d.groupby('material'):
        joblib.dump(refit(h,local_choice),OUT/('local_'+day.replace(' ','')+'.joblib'),compress=3)
    info = dict(day_selected=details(best),local_selected=details(local_choice),
                gate_refit_threshold=float(model['states']['gate',best[0]][3].tree_.threshold[0]*
                     model['states']['gate',best[0]][2][0]+model['states']['gate',best[0]][1][0]),
                python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,
                scipy=scipy.__version__,sklearn=sklearn.__version__,joblib=joblib.__version__,
                gates=len(GATES),classifiers=len(TYPES),regressions=len(REGS))
    (OUT/'models.json').write_text(json.dumps(info,indent=2),encoding='utf-8')


if __name__=='__main__':
    run()
