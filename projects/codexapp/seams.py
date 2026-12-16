"""Solve both expressions at each discontinuous code branch on the same timeline
coordinate. Report residual changes in the static image. No frame sequence is written.
"""
from gate import *
import numpy as np
from PIL import ImageChops
from dataclasses import asdict
SEAMS=(62,79,178,183,206,260,330,333,356,360,394,529,548,554,635,638,641,
       649,660,662,700,734,820,906,1040,1091,1108,1154,1183,1185,1243,1300,1336,
       1385,1420,1436,1543,1603,1636,1658,1668,1684,1815,1846,1906,1981,1985,
       2005,2006,2113,2129,2154,2189,2244,2305,2322,2329,2373,2458,2503,2542,2543,2598)
def describe(a,b):
    d=np.abs(np.asarray(a).astype('i2')-np.asarray(b))
    maxc=d.max(axis=2)
    y,x=np.unravel_index(maxc.argmax(),maxc.shape)
    m=float(d.mean())
    t=maxc>4
    s=maxc>37
    box=None
    if t.any():
        iy,ix=np.where(t)
        box=[int(k)for k in (ix.min(),iy.min(),ix.max()+1,iy.max()+1)]
    return dict(mean=round(m,5),low=int(t.sum()),hi=int(s.sum()),box=box,
                max=int(maxc.max()),at=[int(x),int(y)])
def run(target,key,points):
    lens=Camera(FORMATS[target])
    table={}
    notable=[]
    for f in points:
        room()
        minus=lens.picture(f-.0002,1,0.)
        plus=lens.picture(f+.0002,1,0.)
        m=describe(minus,plus)
        table[f]=m
        if m['mean']>.049 or m['hi']>79:
            notable.append([f,m['mean'],m['hi']])
    save(SEE/(key+'.json'),dict(spec=asdict(lens.spec),residuals=table))
    print('branch residuals',notable,flush=True)
    lens.finish()
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--target',default='preview')
    args.add_argument('--key',default='seams')
    args.add_argument('--points',type=int,nargs='+')
    opts=args.parse_args()
    run(opts.target,opts.key,opts.points or SEAMS)
