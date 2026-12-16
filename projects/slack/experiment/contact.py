"""Place both colors of ink on the same submitted pen path."""
from inscribe import *
from inscribe import edit as plain_mark

def subpath(c,loc,norms,radius,color):
    if not len(radius):return
    if len(radius)>1:
        vec=norms*radius[:,None]
        shape=path(np.vstack((loc+vec,(loc-vec)[::-1])).tolist(),True)
        mark(c,shape,color)
    for k in (0,-1):disc(c,*loc[k],float(radius[k]),color)

def split(c,data,amount,tip,root):
    loc,norms,radius,seq=data
    if amount<=.001:return subpath(c,loc,norms,radius,tip)
    if amount>=.999:return subpath(c,loc,norms,radius,root)
    # Both colors meet at a single advancing point on the submitted line.
    f=mix(seq[0],seq[-1],amount)
    j=int(np.clip(np.searchsorted(seq,f),1,len(seq)-1))
    q=u(f,seq[j-1],seq[j])
    p=mix(loc[j-1],loc[j],q)
    n=mix(norms[j-1],norms[j],q)
    r=mix(radius[j-1],radius[j],q)
    subpath(c,np.vstack((p,loc[j:])),np.vstack((n,norms[j:])),np.r_[r,radius[j:]],tip)
    subpath(c,np.vstack((loc[:j],p)),np.vstack((norms[:j],n)),np.r_[radius[:j],r+.4],root)

def paint(c,t,style=4):
    if t<2268.:return brush(c,t)
    data=pressure(t)
    if data is not None:
        if style==4:
            split(c,data,swing(t,2270.,2292.6,.41,1.73,1.92),INK,TONE)
        elif style==5:
            split(c,data,swing(t,2296.,2275.,.53,1.38,1.61),TONE,INK)
        elif style==6:
            split(c,data,swing(t,2286.,2295.,.37,1.1,1.51),INK,TONE)
    if 2294.1<t<2303.:
        dx,dy=DOT
        hit=swing(t,2294.1,2296.9,.51,1.52,1.81)*ease(t,2303.,2296.9)
        rise=max(0.,hit*10.54-1.6)
        chosen=blend(UI,TONE,ease(t,2295.,2314.))
        col=blend(TONE,chosen,ease(t,2298.,2303.))
        disc(c,dx,dy-rise,4.76+10.54*hit,col,ease(t,2294.1,2295.)*ease(t,2303.,2302.))

def design(c,t,style=4):
    if style<4:return compare(c,t,style)
    if t<=2268.:return plain_mark(c,t)
    if t>=2303.:return approved(c,t)
    if t<2292.:
        impression(c,t,2)
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            article(c,t,3)
        sentence(c,t)
    else:
        approved(c,t)
    with paper(c,t):
        change_ink(c,t)
        paint(c,t,style)
