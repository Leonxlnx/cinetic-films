"""A numerical rehearsal of the attachment edit. Never creates a surface."""
from machine import *
import numpy as np
from contextlib import nullcontext
import opening
from opening import A,TX,C,TITLE,T_WT,ASK_S,ASK_WT,ASK,Z,Q_X,T_LS,curve,mix,letter_x,ink_bounds
def old(f):
    v=curve(f,134,173,(.53,.022,.18,1.))
    off=curve(f,136,172,(.42,.012,.22,1.))
    size=mix(TITLE,ASK_S*Z,v)
    wght=int(round(mix(T_WT,ASK_WT,v)))
    spacing=mix(T_LS,0.,v)
    left=mix(A,TX,off)
    actual=left+letter_x(ASK,'go dark?',size,wght,spacing)
    full=mix(C,Q_X[3],off)
    return max(full,actual) if f>=145 else full
def position(f):
    recorded={}
    def write(c,word,x,y,size,shade,wt,align,alpha,ls):
        a,b,d,e=ink_bounds(word,size,wt,ls)
        recorded[word]=dict(left=x+a, right=x+d, y=y, value=alpha, x=x)
    previous=opening.txt,opening.crop
    opening.txt=write
    opening.crop=lambda *args: nullcontext()
    try:
        center=opening.shell_props(f)['center'][0]
        opening.phrase(None,f,None,center)
    finally:
        opening.txt,opening.crop=previous
    return recorded
def spacing(rec,next_word,word):
    return rec[next_word]['left']-rec[word]['right']
def track():
    print('right phrase jump before',old(145.000001)-old(144.999999),
          'after',position(145.000001)['go dark?']['x']-position(144.999999)['go dark?']['x'])
    seq=[]
    for f in np.arange(133.,173.01,.125):
        letters=position(f)
        end=letters['go dark?']
        seq.append((float(f),float(end['x']),float(end['y'])))
    a=np.asarray(seq)
    dx=np.diff(a[:,1],axis=0)*8
    print('peak instantaneous velocity',min(dx),'at',a[np.argmin(dx),0])
    print('net reverse travel',dx[dx>0].sum()/8)
    for f in (143,144,145.,145.5,146,147,148,149,150,151,154,158,162,165,169,172,173):
        r=position(f)
        right=r['go dark?']
        a=spacing(r,'does','Why')
        g=spacing(r,'this bubble','does') if 'this bubble' in r else np.nan
        b=spacing(r,'go dark?','this bubble') if 'this bubble' in r else np.nan
        print('%6.2f gaps %5.2f %5.2f %5.2f x %7.2f y %6.2f'%(f,a,g,b,right['x'],right['y']))
    print('Residual at 173',[(word,position(173.)[word]['x']-xx) for word,xx in zip(opening.QPARTS,Q_X)])
if __name__=="__main__":
    track()
