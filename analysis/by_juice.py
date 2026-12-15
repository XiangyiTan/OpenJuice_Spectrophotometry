"""Compare automatic and known-juice routing on identical held-out rows."""
import numpy as np
import pandas as pd
from .validation import LEVELS, NAMES, OUT, matrices


def evaluate(rows, fruit, known):
    part = rows.loc[rows.juice.eq(fruit)].copy()
    if part.empty or not part.id.is_unique:
        raise ValueError("Select one model and validation protocol.")
    est = part.known if known else part.estimate
    error = abs(est-part.pct)
    level = (10*np.floor(est/10+.5)).astype(int)
    matrix = matrices(part.assign(level=level))[1]
    stats = dict(juice=fruit, mode='Known' if known else 'Auto', n=len(part),
                 mae=error.mean(), exact=100*level.eq(part.pct).mean(),
                 within=100*error.le(10).mean())
    return matrix,stats


def plot(p):
    from matplotlib.figure import Figure
    fig=Figure(figsize=(16,10),dpi=145,facecolor='white')
    axes=fig.subplots(2,3)
    fig.subplots_adjust(top=.77,bottom=.10,left=.06,right=.98,wspace=.23,hspace=.54)
    fig.text(.045,.94,'OpenJuice   /   Concentration by juice',fontsize=23,weight='bold',color='#173451')
    fig.text(.045,.897,'Held-out recording days   •   138 preparations   •   Rows show actual concentration, columns show predicted concentration (%)',fontsize=13)
    fig.text(.045,.855,'Numbers are counts. Darker cells represent a larger share of each row. The right column gives row support.',fontsize=11,color='#36586c')
    for i,known in enumerate([False,True]):
        for j,fruit in enumerate(NAMES):
            ax=axes[i,j]
            m,s=evaluate(p,fruit,known)
            counts=np.array([[int(str(c).split()[0]) for c in row] for row in m[LEVELS].values])
            support=counts.sum(axis=1)
            frac=counts/support[:,None]
            ax.imshow(frac,vmin=0,vmax=1,cmap='BuGn',aspect='auto')
            ax.set_xlim(-.5,10.6)
            ax.set_xticks(range(11),[*LEVELS,'n'])
            ax.set_yticks(range(10),LEVELS)
            ax.tick_params(length=0,pad=5,labelsize=10)
            for edge in ax.spines.values():
                edge.set_visible(False)
            for y,x in np.ndindex(counts.shape):
                if counts[y,x]:
                    ax.text(x,y,str(counts[y,x]),ha='center',va='center',
                            color='white' if frac[y,x]>=.6 else '#102d40',weight='bold')
            for y,n in enumerate(support):
                ax.text(10,y,str(n),ha='center',va='center',color='#506276')
            label='Known juice' if known else 'Automatic'
            ax.set_title(f"{fruit.title()}  /  {label}",loc='left',weight='bold',fontsize=14,pad=32,color='#173451')
            ax.text(0,1.04,f"MAE {s['mae']:.2f} pp    Exact {s['exact']:.1f}%    Within 10 pp {s['within']:.1f}%",transform=ax.transAxes,fontsize=10.5)
    fig.text(.045,.025,'Same fitted models and samples in both rows. Known juice uses the true juice to choose the regressor. Errors use unrounded estimates.',fontsize=11,color='#36586c')
    fig.savefig(OUT/'OpenJuice-by-juice.png')


if __name__=='__main__':
    p=pd.read_csv(OUT/'predictions.csv').query("model=='Nested' and protocol=='Day'")
    plot(p)
    tables=[]
    for f in NAMES:
        for k in [False,True]:
            m,s=evaluate(p,f,k)
            print(s)
            tables.append(m.assign(juice=f,mode=s['mode']))
    pd.concat(tables)[['juice','mode','Actual','Support',*LEVELS]].to_csv(OUT/'Juice-matrices.csv',index=False)

