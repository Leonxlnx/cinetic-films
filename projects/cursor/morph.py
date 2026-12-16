"""Contour correspondence between a genuine monospaced face and the headline face.
All instances remain represented by vector outlines, including during handoff.
"""
from point import *
import numpy as np
import letters
from itertools import permutations
WORD='plain English.'
A=shape(WORD,MONO,400,-.022,14.)
B=shape(WORD,DISPLAY,460,TRACK,28.)
START=128.
END=158.
ORDER=220
def curves(path,pen,n=ORDER):
    s=sk.Path()
    s.addPath(path,sk.Matrix.Scale(2048.,2048.))
    m=sk.PathMeasure(s,True,2.4)
    loops=[]
    while m.getLength()>.01:
        d=m.getLength()/n
        src=np.array([tuple(m.getPosTan(d*i)[0]) for i in range(n)],dtype=np.float64)
        points=src/2048.-np.array([pen,0.])
        w=np.roll(points,-1,axis=0)
        area=.5*float(np.sum(points[:,0]*w[:,1]-points[:,1]*w[:,0]))
        loops.append((abs(area),points if area>=0. else points[::-1]))
        if not m.nextContour():break
    return [v for a,v in sorted(loops,key=lambda t:-t[0])]
def center(loop):return .5*(loop.min(axis=0)+loop.max(axis=0))
def relative(loop):return (loop-center(loop))/np.maximum(np.ptp(loop,axis=0),.05)
def choose(src,tar):
    if not src or not tar:return []
    # The outer contour corresponds to the outer contour. Additional holes
    # are matched by size and location. A disappearing enclosed terminal
    # (the lower bowl of the source g) draws shut at the nearest stroke.
    output=[(src[0],tar[0])]
    if len(src)>1 or len(tar)>1:
        s=src[1:]
        t=tar[1:]
        if len(t)>len(s):raise ValueError('Unexpected new counter')
        cg=center(src[0])
        ch=center(tar[0])
        def cost(i,j):
            x=s[i];y=t[j]
            return np.linalg.norm((center(x)-cg)-(center(y)-ch))+.26*np.linalg.norm(np.ptp(x,axis=0)-np.ptp(y,axis=0))
        pair=min(permutations(range(len(s)),len(t)),key=lambda p:sum(cost(i,j) for j,i in enumerate(p)))
        output.extend((s[i],t[j]) for j,i in enumerate(pair))
        for i,k in enumerate(s):
            if i in pair:continue
            q=center(k)-cg+ch
            z=tar[0]
            idx=np.linalg.norm(z-q,axis=1).argmin()
            output.append((k,np.broadcast_to(z[idx],k.shape)))
    return output
@memo(None)
def matches(i):
    a,b=A.glyph[i],B.glyph[i]
    out=[]
    for src,end in choose(curves(a.path,a.x),curves(b.path,b.x)):
        # Minimize displacement and tangent error in each loop. Keep uniform arc
        # length so no self-crossing shortcut can run through the countours.
        v=relative(src);w=relative(end)
        def tangent(g):
            h=np.roll(g,-3,axis=0)-np.roll(g,3,axis=0)
            return h/np.maximum(np.linalg.norm(h,axis=1)[:,None],.0001)
        def align(m,n):return np.sum(np.fft.irfft(np.conjugate(np.fft.rfft(m,axis=0))*np.fft.rfft(n,axis=0),len(m),axis=0),axis=1)
        shift=int(np.argmax(align(v,w)+.046*align(tangent(v),tangent(w))))
        s=src*START
        e=np.roll(end,-shift,axis=0)*END
        out.append((s,e))
    return out
def painter(c,t,xy=(X,656.),a=1.,src_color=0x94C8E8,dst_color=LITE,bold=1.,align=0.):
    if a<.002:return
    if t<0.:
        A.stamp(c,A.locate(START,*xy),START,src_color,a)
        return
    if t>=1.:
        B.stamp(c,B.locate(END,*xy),END,dst_color,a)
        return
    weights=[ease(t,.47*(i/(len(WORD)-1)),.53+.47*(i/(len(WORD)-1)),(.43,.025,.31,1.)) for i in range(len(WORD))]
    pen=[0.]
    for i,w in enumerate(weights):
        aa=A.glyph[i]
        bb=B.glyph[i]
        if i+1<len(A.glyph):
            adv=lerp((A.glyph[i+1].x-aa.x)*START,(B.glyph[i+1].x-bb.x)*END,w)
            pen.append(pen[-1]+adv)
    def edge_at(i,k):
        return lerp((A.glyph[i].ink[k]-A.glyph[i].x)*START,(B.glyph[i].ink[k]-B.glyph[i].x)*END,weights[i])
    offset=xy[0]-(edge_at(0,0)+pen[-1]+edge_at(-1,2))*.5
    baseline=xy[1]-lerp(A.cy*START,B.cy*END,sum(weights)/len(weights))
    for i,w in enumerate(weights):
        if WORD[i]==' ':continue
        origin=offset+pen[i]
        x=origin
        y=baseline-9.*sin(w*pi)
        col=combine(src_color,dst_color,smooth(w,.07,.87))
        if w<=.0:
            z=A.glyph[i]
            A.stamp(c,(x-z.x*START,y),START,col,a,z)
            continue
        if w>=1.:
            z=B.glyph[i]
            B.stamp(c,(x-z.x*END,y),END,col,a,z)
            continue
        if WORD[i]=='g':
            letters.open_bowl(c,w,x,y,col,a,START,END)
            continue
        if WORD[i] in ('i','l'):
            letters.shoulders(c,WORD[i],A.glyph[i],B.glyph[i],w,x,y,col,a,START,END)
            continue
        p=sk.Path()
        p.setFillType(sk.PathFillType.kEvenOdd)
        for start,end in matches(i):
            q=start+(end-start)*w
            p.addPoly(list(map(tuple,q.tolist())),True)
        paint(c,p,x,y,col,a)
if __name__=="__main__":
    b=Board(1080,ratio=1.)
    b.c.clear(color(0x171710))
    for i in range(8):
        painter(b.c,i/7.,(960,173.+214.*i))
    b.save('proofs/typing.jpg')
    print(A.width*START,B.width*END)
