"""Inference for OpenJuice v1. Model weights are plain JSON."""
import numpy as np
NAMES=['blackcurrant','orange','pineapple']
BANDS='B_450 B_475 G_450 G_475 G_515 G_550 G_555 R_555 R_600 R_640 W_515 W_555 W_600 W_640'.split()

def transform(x,source,method):
    z=x[:,[b[0] in source for b in BANDS]]
    if method=='shape':
        return z/np.linalg.norm(z,axis=1,keepdims=True).clip(.01)
    if method=='contrast':
        return z-z.mean(axis=1,keepdims=True)
    if method=='local_quad':
        return np.c_[z,z*z]
    return z

def linear(x,f):
    return x@np.array(f['weights'])+f['intercept']

def optional_white(sample,blank):
    """White net counts in native register order. Mask below-floor channels."""
    s,b = (np.asarray(t)[[0,7,13]] for t in (sample,blank))
    good = (s>=10)&(b>=10)
    return -np.log10(np.divide(s,b,out=np.full(3,np.nan),where=good))


def median_scan(scans):
    x = np.asarray(scans)
    valid = np.isfinite(x).any(0)
    out = np.full((1,x.shape[1]),np.nan)
    out[0,valid] = np.nanmedian(x[:,valid],axis=0)
    return out


def predict(x,model,extra=None):
    if model.get('version') == 5:
        stage = model['stage']
        w = x[:, -4:]
        shape = transform(x, 'W', 'shape')
        slopes = np.diff(w, axis=1)
        features = {'White shape': shape, 'White slopes': slopes,
                    'White hybrid': np.c_[shape, slopes],
                    'RGBW hybrid': np.c_[shape, slopes, transform(x,'RGBW','shape')]}
        if stage['features'] in ('Reference','Blue'):
            if extra is None or np.shape(extra)!=(len(x),3):
                raise ValueError('This model needs W450, W475 and W690 with weak signals masked.')
            blue,cyan,red = np.asarray(extra).T
            features['Blue'] = np.c_[shape,slopes,blue-w[:,0],cyan-w[:,0],np.isnan(blue),np.isnan(cyan)]
            features['Reference'] = np.c_[shape,slopes,w[:,3]-red,blue-w[:,3],np.isnan(blue)]
        u = features[stage['features']]
        s = linear(np.where(np.isfinite(u),u,stage['fill']),stage)
        p = 1/(1+np.exp(-np.clip(s,-500,500)))
        black = shape[:,3] <= stage['threshold']
        probs = np.c_[black, (~black)*(1-p), (~black)*p]
        k = probs.argmax(1)
        method = model['regression']
        if method == 'Monotone':
            vals = np.column_stack([np.interp(w[:,r['index']],r['x'],r['y']) for r in model['reg']])
        else:
            z = transform(x, 'RGBW' if method.startswith('RGBW') else 'W',
                          'local_quad' if method.endswith('quadratic') else 'raw')
            vals = np.column_stack([linear(z,r) for r in model['reg']]).clip(10,100)
        return k, ((vals*probs).sum(1) if model['routing']=='soft' else vals[np.arange(len(k)),k])
    if model.get("version") in (2, 3, 4):
        shape = transform(x, "RGBW", "shape")
        if model["version"] == 2:
            distances = [np.linalg.norm(shape[:, None, :] - np.asarray(group), axis=-1)
                         for group in model["templates"]]
            y = np.column_stack([np.sort(d, axis=1)[:, :3].mean(1) for d in distances]).argmin(1)
        elif model["version"] == 4:
            z = (shape - np.asarray(model["mean"])) / model["scale"]
            hidden = np.tanh(linear(z, model["hidden"]))
            y = linear(hidden, model["output"]).argmax(1)
        else:
            tree = model["tree"]
            nodes = np.zeros(len(x), dtype=int)
            for _ in range(2):
                current = nodes.copy()
                for node in np.unique(current):
                    branch = tree[node]
                    if "class" not in branch:
                        mask = current == node
                        nodes[mask] = np.where(shape[mask, branch["band"]] <= branch["threshold"],
                                               branch["left"], branch["right"])
            y = np.array([tree[node]["class"] for node in nodes], dtype=int)
        z = transform(x, "RGBW", "local_quad")
        vals = np.column_stack([linear(z, r) for r in model["reg"]])
        return y, vals[np.arange(len(x)), y]
    scores = linear(transform(x, *model["classifier"].split("/")), model["cls"])
    y = scores.argmax(1)
    if "blackcurrant_threshold" in model:
        shape = transform(x, "W", "shape")
        y = np.where(shape[:, 3] <= model["blackcurrant_threshold"], 0, 1 + scores[:, 1:].argmax(1))
    z=transform(x,*model['regressor'].split('/'))
    vals=np.column_stack([linear(z,r) for r in model['reg']])
    return y,vals[np.arange(len(x)),y if vals.shape[1]>1 else 0]

