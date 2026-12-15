"""Training-only estimators for OpenJuice. No file, time, reference instrument or target inputs."""
import numpy as np
from scipy.special import expit
from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier
from sklearn.neural_network import MLPClassifier
from .data import NAMES, RAW, CORE


def shape(x):
    return x / np.linalg.norm(x,axis=1,keepdims=True).clip(.01)


def features(d):
    # Every transformation here is per row. Fitted transformations are in fit().
    w = d['AW515 AW555 AW600 AW640'.split()].to_numpy()
    rgbw = d[['A'+RAW[i] for i in CORE]].to_numpy()
    main = d['W450 W475 W515 W555 W600 W640 W690'.split()].to_numpy()
    v = d['W425 W450 W475 W515 W550 W555 W600 W640 W690 Wx Wy'.split()].to_numpy()
    b,c,g,h,r,z,l = main.T
    aux = d['Rx Ry Gx Gy Bx By Wx Wy'.split()].to_numpy()
    x,y = aux[:,-2:].T
    strict = d[['AW450','AW475']].to_numpy()
    blue = np.c_[shape(w),np.diff(w),strict-w[:,[0]],np.isnan(strict)]
    ratio = main / g[:,None].clip(.03)
    hybrid = np.c_[shape(w),np.diff(w)]
    mid = np.c_[c-g,g-h,h-r,r-z]
    detail = np.c_[c-g, c-b, g-h, h-r, x-h, z-l]
    t = 10**(-w)
    full = v[:,1:]
    smooth = np.c_[w,x,y]
    shift = np.c_[c-g,x-v[:,4]]
    slope = np.c_[shift,x-h,g-h,h-r]
    div = g[:,None].clip(.03)
    f = {
      'blue gate':(b-g)[:,None],
      'dual':shift,
      'dual shape':shift/div,
      'dual strength':np.c_[shift,shift/div,g],
      'dual slope':np.c_[slope,slope/div],
      'dual colour':np.c_[shift,shift/div,shape(main)],
      'dual profile':np.c_[shift,shift/div,shape(full)],
      'dual white':np.c_[shift,x-h,g-h,g],
      'dual green':np.c_[shift,shift/div,b-g,g-h,h-r],
      'dual RGBW':np.c_[shift,shift/div,shape(rgbw)],
      'red gate': shape(w)[:,[3]],
      'colour gate': shape(np.c_[b,c,g,h,r,z]),
      'green gate': np.c_[b/g.clip(.03), z/g.clip(.03), h/g.clip(.03)],
      'strict': blue, 'core shape':shape(w),'hybrid':hybrid,
      '475 ratio':ratio[:,[1]],
      'cyan':shape(np.c_[c,g,h,r]),
      'short':shape(np.c_[b,c,g,h,r]),
      'green':np.c_[c/g.clip(.03), h/g.clip(.03), r/g.clip(.03)],
      'profile':shape(main),
      'extended':shape(full),
      'violet':shape(v),
      'slopes':np.c_[shape(main),np.diff(main)],
      'contrast':np.c_[mid,mid/g[:,None].clip(.03)],
      'curvature':np.c_[detail,detail/g[:,None].clip(.03)],
      'colour':np.c_[shape(main),mid,x-h,c-b,c-g],
      'augmented':np.c_[blue,shape(main),mid],
      'RGBW':np.c_[shape(rgbw),shape(main),mid],
      'white':w, '555':h[:,None],'515':g[:,None],
      '600':r[:,None],'640':z[:,None],'690':l[:,None],'wideband':y[:,None],
      'red':w[:,2:], 'green-red':w[:,:3], 'aux':smooth,
      'visible':main,'wide':v,'core':rgbw,
      'quadratic':np.c_[w,w*w], 'cubic':np.c_[w,w*w,w**3],
      'transmission':np.c_[w,t], 'strength':np.c_[w,w*w,t],
      'wide quad':np.c_[full,full*full],
      'white slopes':np.c_[w,w*w,np.diff(w)],
      'white hybrid':np.c_[w,w*w,shape(w)],
      'mixed':np.c_[main,main*main,shape(main),np.diff(main)],
      'all':np.c_[v,aux,rgbw]
    }
    return f


def fit(x,y,method,classification):
    # One model and scaler fitted to its own training rows.
    if method.startswith(('power','inverse')):
        p = float(method.split('-')[1])
        u = x[:,0].clip(.0)**p
        gain = y@y/(u@y) if method.startswith('inverse') else u@y/(u@u)
        return p,gain
    fill = np.nanmedian(x,axis=0)
    x = np.where(np.isnan(x),fill,x)
    center,scale = x.mean(0),x.std(0).clip(.01)
    z = (x-center)/scale
    if classification:
        common = dict(class_weight='balanced',random_state=7)
        if method=='tree':
            model = DecisionTreeClassifier(max_depth=1,min_samples_leaf=2,**common)
        elif method=='forest':
            model = ExtraTreesClassifier(n_estimators=80,max_features='sqrt',**common)
        elif method=='mlp':
            model = MLPClassifier(hidden_layer_sizes=(6,),activation='tanh',alpha=1.,
                                  max_iter=800,solver='lbfgs',random_state=7)
        elif method.startswith('log'):
            model = LogisticRegression(C=float(method[3:]),max_iter=500,**common)
        else:
            model = SVC(kernel='linear' if method.startswith('lin') else 'rbf',
                        C=float(method[3:]),**common)
    elif method=='forest':
        model = ExtraTreesRegressor(n_estimators=80,random_state=7)
    elif method.startswith('svr'):
        model = SVR(C=float(method[3:]),epsilon=3.)
    else:
        model = Ridge(alpha=float(method))
    return (fill,center,scale,model.fit(z,y))


def apply(state,x,classification):
    if len(state)==2:
        p,gain = state
        return (gain*x[:,0].clip(.0)**p).clip(10,100)
    fill,center,scale,model = state
    z = (np.where(np.isnan(x),fill,x)-center)/scale
    if not classification:
        return model.predict(z).clip(10,100)
    if isinstance(model,SVC):
        return expit(2*model.decision_function(z))
    return model.predict_proba(z)[:,1]


def targets(d):
    return d.juice.map(NAMES.index).to_numpy(), d.pct.to_numpy(float)


GATES = [('blue gate','tree'), ('red gate','tree'), ('green gate','lin1'), ('colour gate','lin1')]
# Most interpretable specifications come first for exact training ties.
TYPES = [('475 ratio','tree'), ('strict','log1')]
TYPES += [(k,m) for k in ['cyan','short','green','profile','extended','violet',
                         'slopes','contrast','curvature','colour','augmented','RGBW']
          for m in ['log1','log10','rbf1','rbf10']]
TYPES += [(k,m) for k in ['profile','extended','colour','augmented'] for m in ['forest','mlp']]
TYPES += [(k,m) for k in ['dual','dual shape','dual strength','dual slope','dual colour',
                          'dual profile','dual white','dual green','dual RGBW']
          for m in ['lin1','log1','log10','rbf1','rbf10','mlp']]
REGS = [(k,m) for k in ['555','515','white','red','green-red','aux','visible','wide',
                        'core','quadratic','cubic','transmission','strength','wide quad',
                        'white slopes','white hybrid','mixed','all']
        for m in ['1','0.05']]
REGS += [(k,m) for k in ['white','visible','aux','wide','core'] for m in ['forest','svr100']]
REGS += [(k,m) for k in ['515','555','600','640','690','wideband']
         for m in ['power-1','power-1.5','power-2','inverse-2']]


def bank(train, test, gates=GATES, types=TYPES, regs=REGS, save=False):
    a,b = features(train),features(test)
    k,y = targets(train)
    trained = {}
    def predict(spec,idx,target,cls,series):
        key,method = spec
        state = fit(a[key][idx],target[idx],method,cls)
        if save:
            trained[(series,spec)] = state
        return apply(state,b[key],cls)
    gs = {s:predict(s,k>=0,k==0,True,'gate') for s in gates}
    ps = {s:predict(s,k!=0,k==2,True,'type') for s in types}
    vals = {s:np.stack([predict(s,k==i,y,False,name) for i,name in enumerate(NAMES)],1) for s in regs}
    return gs,ps,vals,trained
