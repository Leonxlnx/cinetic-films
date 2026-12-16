"""Choose a subpixel shutter pattern for the drifting edges of the code."""
from shutter import *
import itertools
def pattern(n):
    assert n in (6,8)
    # Opposite sample pairs, stratified along both axes.
    if n==6:
        seeds=[(1,3),(-3,5),(5,-1)]
    else:
        seeds=[(1,3),(-3,7),(5,-1),(-7,-5)]
    points=np.array(seeds+[(-x,-y) for x,y in seeds],dtype='f4')
    points*=.229/np.sqrt((points**2).mean())
    seq=np.array(list(itertools.permutations(range(n))),dtype='i4')
    raw=points[seq]
    t=np.linspace(-1.+1./n,1.-1./n,n,dtype='f4')
    w=(1.-.315*t**4)
    w/=w.sum()
    def cost(weight):return ((raw.transpose(0,2,1)@weight)**2).sum(axis=1)
    objective=8.*cost(w)+2.*cost(w*t)+cost(w*t*t)+.06*cost(w*np.cos(pi*t*2.))
    # Avoid high-frequency horizontal and vertical alignment of adjacent pairs.
    smooth=np.abs(raw[:,1:,:]-raw[:,:-1,:])
    objective+=.00095*(smooth<.164).sum(axis=(1,2))
    loc=int(objective.argmin())
    return points[seq[loc]]
def images(camera,f):
    n,a=setting(f)
    count=n*camera.spec.base
    turn=f<730
    dim=16 if turn else 8
    angle=118 if turn else 170
    hand=[(count,a,0),(dim,angle,0),(dim,angle,1),(24 if not turn else 44,angle,0)]
    samples=[]
    for taps,angle,custom in hand:
        events=list(schedule(f,camera.spec,taps,angle))
        if custom:
            p=PATTERNS[8]
            if taps==16:p=np.concatenate([p,p[::-1]])
            events=[(t,w,(float(x),float(y)))for (t,w,_),(x,y)in zip(events,p)]
        frame=Image.frombytes('RGB',camera.size,camera.integrate(events))
        samples.append(frame)
    return samples
def drift(frames):
    lens=Camera(FORMATS['final'])
    result=[]
    tw,th=304,140
    panel=Image.new('RGB',(tw*4,(th+19)*len(frames)),'#1c1e26')
    pen=ImageDraw.Draw(panel)
    for i,f in enumerate(frames):
        room()
        seq=images(lens,f)
        delta=[ImageChops.difference(s,seq[-1])for s in seq[:-1]]
        area=rects(delta[1],q=4,w=tw,h=th)
        if f==716:area=(875,58,875+tw,58+th)
        numbers=[stats(d.crop(area))for d in delta]
        print(f,area,[round(v[0],3)for v in numbers],flush=True)
        result.append(dict(f=f,worst=area,data=numbers))
        for j,(im,txt) in enumerate(zip(seq,['A Current','B Held','C Stratified','Reference'])):
            x=j*tw;y=i*(th+19)
            panel.paste(im.crop(area),(x,y))
            pen.text((x+5,y+th+2),f'F{f}   {txt}',font=font(11))
    lens.finish()
    save(SEE/'edge-shutter.json',dict(trajectory={k:v.tolist()for k,v in PATTERNS.items()},data=result))
    panel.save(V/'edge-shutter.png')
if __name__=='__main__':
    PATTERNS={n:pattern(n)for n in (6,8)}
    drift([713,716,720,744,765,781])
