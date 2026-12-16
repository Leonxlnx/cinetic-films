"""Numerical tests for the five passes under the lettering.

These sample transformed Bézier contours only, not pictures. A small negative
margin means the pointer's ivory keyline touches a boundary. A large negative
margin would hide ink. Event timing uses the untransformed interaction boxes.
"""
from common import *
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
from sign import *
import focus

MESH=focus.around(MOUSE,2.1)[0]
@memo(None)
def wordmat(sh,size,i):
    g=sh.words[i]
    pts=focus.around(g.path,size)
    a=np.asarray([pt for loop in pts for pt in loop],dtype='f8')
    return a*size+np.asarray(sh.locate(size))
def poly(p):
    z=radians(p.angle)
    mat=np.array([[cos(z),sin(z)],[-sin(z),cos(z)]])*p.scale
    return np.asarray(np.asarray(MESH)@mat+p.pair(),dtype=np.float32)
def gap(pts,p,stop=48.):
    # Cull clearly separate spans. Measure adjacent sample points
    # directly against the true tip and the angled pointer contour.
    q=poly(p)
    low=q.min(axis=0)-stop
    high=q.max(axis=0)+stop
    near=pts[(pts[:,0]>=low[0])&(pts[:,0]<=high[0])&(pts[:,1]>=low[1])&(pts[:,1]<=high[1])]
    if not len(near):return stop
    return min(-cv.pointPolygonTest(q,(float(x),float(y)),True) for x,y in near)-3.25*p.scale
def first_preview(f):
    ptr=arm(f)
    for i,w in enumerate(D.words):
        points=wordmat(D,SIZE,i)
        yield D.text[w.start:w.end],gap(points,ptr)
def in_run(f):
    ptr=route(f,FIRST_PASS)
    for i,w in enumerate(D.words):
        points=wordmat(D,SIZE,i)+(0.,vertical(f-BASIC[i])*DOM)
        yield D.text[w.start:w.end],gap(points,ptr)
def in_repeat(f):
    ptr=route(f,HIGH_TRACK)
    for i,w in enumerate(D.words):
        points=wordmat(D,SIZE,i)
        if i==3:points=points+(0.,vertical(f-SECOND,'taller')*DOM)
        yield D.text[w.start:w.end],gap(points,ptr)
def on_roll(f):
    ptr=watch(f)
    xs,ys,contours,letters=focus.outline(EYE,EYE_SIZE)
    q=np.clip((f-focus.pulse_time(xs))/15.85,0.,1.)
    k=q*q*q*(10.+q*(-15.+6.*q))
    y=Y+121.*np.sin(np.arcsin((ys-Y)/121.)+(1.-k)*1.255)
    x=X+(xs-X)*(1.-.025*np.sin(k*pi)**2)
    a=np.zeros_like(x)
    for cx,ranges in letters:
        t=1.-quint(f,focus.pulse_time(cx),focus.pulse_time(cx)+15.85)
        for i,j in ranges:a[i:j]=1.-smooth(t,.39,.994)
    yield 'incoming line',gap(np.column_stack((x,y))[a>.01],ptr)

def spacing():
    from source import code,HEAD,XCODE,SH
    ranges=[]
    for phase,a,b in (('prompt',307,336),('source',681,706),('question',918,933)):
        low=float('inf')
        positions=[]
        for f in np.arange(a,b+.01,.1):
            pairs=[]
            if phase=='question':
                take=ease(f,902.,927.,(.48,.015,.27,1.))
                sx,sy=center_of(D,D.words[3],SIZE,(ORIGIN,BASE))
                x,y=curve((sx,sy),(sx+81.,sy-146.),(TX-46.,TY-133.),(TX,TY),take)
                size=lerp(SIZE,ASKSZ,take)
                for i,q in enumerate(WANT.words[:3]):
                    t=918.5+(2-i)*1.24
                    u=ease(f,t,t+12.,(.32,.08,.23,1.))
                    if u<=.002:continue
                    dx=-(1.-u)*(65.+11.*(2-i))
                    pairs.append((LABELPOS[0]+q.ink[0]*ASKSZ+dx,LABELPOS[0]+q.ink[2]*ASKSZ+dx))
                pairs.append((x-.5*LAND.w*size,x+.5*LAND.w*size))
            else:
                for i,q in enumerate(D.words):
                    if i==3:
                        if phase=='source':
                            main=code(HEAD).part(15,19)
                            rise=ease(f,667.,691.,(.45,.01,.22,1.))
                            x=lerp(XCODE+main.cx*SH,ORIGIN+q.cx*SIZE,rise)
                            width=lerp(main.w*SH,q.w*SIZE,rise)
                            pairs.append((x-width*.5,x+width*.5))
                            continue
                        dx=0.
                    elif phase=='source':
                        t=678.+abs(i-3)*3.+(1.75 if i>3 else 0.)
                        u=ease(f,t,t+18.,(.38,.01,.20,1.))
                        if u<=.02:continue
                        dx=pair_shift(i,u,True)[0]
                    else:
                        t=(312.,310.,307.,299.3,309.,313.,316.)[i]
                        u=ease(f,t,t+17.,(.39,.025,.22,1.))
                        if u<=.04:continue
                        dx=pair_shift(i,u)[0]
                    pairs.append((ORIGIN+q.ink[0]*SIZE+dx,ORIGIN+q.ink[2]*SIZE+dx))
            for q,r in zip(pairs,pairs[1:]):
                low=min(low,r[0]-q[1])
            if abs(f-round(f))<.001:positions.append([round(f),[(round(l,2),round(r,2)) for l,r in pairs]])
        ranges.append(dict(sequence=phase,smallest_gap_in_pixels=round(low,3),native_spans=positions))
        assert low>=20.,ranges[-1]['smallest_gap_in_pixels']
    return ranges

def on_eye(f):
    p=watch(f)
    xs,ys,contours,letters=focus.outline(EYE,EYE_SIZE)
    amount=smooth(f,1347.,1366.)*(1.-smooth(f,1401.,1426.))
    xx,yy,_=focus.bow(xs,ys,p.x,amount,spread=198.,maximum=.593)
    yield 'optical focus',gap(np.column_stack((xx,yy)),p)
def on_question(f):
    ptr=route(f,QUERY_TRACK)
    for i,w in enumerate(WANT.words):
        points=wordmat(WANT,ASKSZ,i)
        if i==2:
            chunks=[]
            for j,g in enumerate(g for g in WANT.glyph if w.start<=g.start<w.end):
                theta=progress(f,952.-j*2.7,982.-j*2.7)
                dy=-88.*(sin(theta*pi)**1.92)
                raw=focus.around(g.path,ASKSZ)
                xy=np.asarray([pt for group in raw for pt in group])*ASKSZ+np.asarray(LABELPOS)
                chunks.append(xy+(0.,dy))
            points=np.concatenate(chunks)
        yield WANT.text[w.start:w.end],gap(points,ptr)
def in_paint(f):
    t=f-IMPACT
    ptr=pressure_arrow(t)
    ratio=lerp(SIZE,HEIGHT,ease(f,1999.,2032.,(.46,.005,.24,1.)))/HEIGHT
    xy=(wordmat(HERO,HEIGHT,0)-(X,Y))*ratio+(X,Y+vertical(t+35,'last')*DOM)
    yield 'jump',gap(xy,ptr)
def at_end(f):
    ptr=route(f,SHUTTLE)
    for i,w in enumerate(WRITE.words):
        pace=(.93,.98,1.15,.96,.85)[i]
        dy=vertical((f-CLEAR[i])*pace,'first')*(.58+.135*i)
        pts=wordmat(WRITE,FIN_SIZE,i)+(0.,dy)
        yield WRITE.text[w.start:w.end],gap(pts,ptr)
def trajectory(track,start,end,expected):
    # Evaluate every entry and exit, including a one-sample hover before the
    # intended trigger or a second hover during another word's falling phase.
    top,bottom=Y-.73*SIZE,Y+.73*SIZE
    bounds=[(ORIGIN+(w.x-.095)*SIZE,ORIGIN+(w.x+w.adv+TRACK+.095)*SIZE) for w in D.words]
    stride=.01
    times=[]
    trace=[]
    old=None
    for j in range(round((end-start)/stride)+1):
        f=start+j*stride
        ptr=route(f,track)
        current=None
        if top<=ptr.y<=bottom:
            current=next((i for i,(l,r) in enumerate(bounds) if l<=ptr.x<=r),None)
        if current==old:continue
        old=current
        trace.append(dict(f=round(f,3),target=current,x=round(ptr.x,4),y=round(ptr.y,4)))
        if current is None:continue
        q=D.words[current]
        times.append((current,D.text[q.start:q.end],round(f,3),round(f-expected.get(current,-1.),3)))
    return dict(transitions=trace,entries=times)
def audit():
    log={}
    for fn,a,b in ((first_preview,336.,378.),(in_run,723.,885.),(in_repeat,1260.,1310.),(on_question,933.,1003.),
                   (on_roll,1310.,1336.),(on_eye,1335.,1425.),(in_paint,1999.,2076.),(at_end,2419.,2505.)):
        rows=[]
        for f in np.arange(a,b,.5):
            for word,d in fn(f):
                rows.append(dict(f=float(f),word=word,d=round(float(d),2)))
        tight=[r for r in rows if r['d']<2.]
        log[fn.__name__]=dict(least=min(rows,key=lambda x:x['d']),under_2=tight)
        print(fn.__name__,len(tight),log[fn.__name__]['least'])
    print('Jump boxes left bounds',ORIGIN+(D.words[3].x-.095)*SIZE,X-(HERO.cx+.095)*SIZE)
    log['first_pass']=trajectory(FIRST_PASS,716.,902.,dict(enumerate(BASIC)))
    log['high_pass']=trajectory(HIGH_TRACK,1260.,1310.,{3:SECOND})
    print(log['first_pass']['entries'],log['high_pass']['entries'])
    log['type']={'sequences':spacing()}
    save('proofs/clearance.json',log)
    assert [a[0] for a in log['first_pass']['entries']]==list(range(len(D.words)))
    assert [a[0] for a in log['high_pass']['entries']]==[3]
    assert all(abs(q[3])<=.011 for k in ('first_pass','high_pass') for q in log[k]['entries'])
    assert all(not d.get('under_2') for d in log.values())
if __name__=="__main__":audit()
