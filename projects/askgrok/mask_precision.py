"""Exposure and geometry around the oversized moving type.

Do not base the exposure on the far corner of an offscreen glyph. Its actual edge
in the frame travels more slowly. Compare the projected edge and an independently
sampled reference over native-size strips of the white band.
"""
from invocation import *

def visible_motion(a,b,width=1920.,height=1080.,pad=2.):
    def axis(p,q,r,s,side):
        wa=max(.00001,r-p)
        wb=max(.00001,s-q)
        begin=max(0.,min((-p-pad)/wa,(-q-pad)/wb))
        end=min(1.,max((side+pad-p)/wa,(side+pad-q)/wb))
        if begin>=end:return 0.
        return max(abs(q-p+(wb-wa)*begin),abs(q-p+(wb-wa)*end))
    x=axis(a[0],b[0],a[2],b[2],width)
    y=axis(a[1],b[1],a[3],b[3],height)
    return math.hypot(x,y)

def both(t):
    at=type_window
    dist=.29
    a,b=at(t-.5*dist),at(t+.5*dist)
    uncut=points_dist(a.ink,b.ink)
    bounded=visible_motion(a.ink,b.ink)
    old=dist*min(1.,54./max(.0001,uncut))
    new=dist*min(1.,54./max(.0001,bounded))
    return uncut,bounded,old,new

def coordinates(q,y):
    # Winding at a series of independent horizontal points, no frame drawing.
    inside=q.path.contains(-.25,y)
    result=[]
    prev=-.25
    for x in np.arange(5.,1920.,5.):
        a=q.path.contains(float(x),float(y))
        if a!=inside:
            l,r=prev,x
            for _ in range(10):
                mid=.5*(l+r)
                if q.path.contains(float(mid),float(y))==inside:l=mid
                else:r=mid
            result.append(.5*(l+r))
        prev=x
        inside=a
    return result

def report():
    for t in (406.,410.,413.,415.,418.,420.,421.,423.,427.,431.,435.,442.,
              449.,457.,466.,470.,474.,477.,493.,503.):
        a,b,c,d=both(t)
        q=type_window(t)
        print('%4d'%t,'full,visible %.1f,%.1f'% (a,b),'length %.3f,%.3f'%(c,d),
              'upper',np.rint(coordinates(q,2.)).astype('int32'),
              'center',np.rint(coordinates(q,540.)).astype('int32'))

def strip(t,clock,samples,left,top,w=116,h=27,reduced=False):
    plate,data=store_alpha(w,h)
    c=plate.getCanvas()
    c.translate(-left,-top)
    style=sk.Paint(AntiAlias=True,Color=0xffffffff)
    if reduced:style.setBlendMode(sk.BlendMode.kPlus)
    result=np.zeros((h,w),'float32')
    for tau,k in taps(samples):
        if not reduced:c.clear(0)
        else:style.setAlpha(k)
        q=type_window(t+tau*clock)
        c.drawPath(q.path,style)
        if not reduced:
            plate.flushAndSubmit()
            result+=data
    plate.flushAndSubmit()
    if reduced:return data.astype('float32')
    return result/samples

def accuracy():
    params=[(419.,5.),(423.,540.),(426.,277.),(433.,540.),(453.,540.),
            (465.,355.),(471.,540.),(476.,540.),(492.,540.)]
    for t,y in params:
        coords=coordinates(type_window(t),y)
        if not coords:continue
        pos=coords[-1]
        a,b,c,d=both(t)
        old_n=shutter_width(t,type_window,1.,.29,54.,.82)[1]
        new_n=max(1,int(math.ceil(min(b,54.)/.82)))
        dest=(round(pos)-58,round(y)-13)
        ref=strip(t,d,120,*dest)
        old=strip(t,c,old_n,*dest,reduced=True)
        new=strip(t,d,new_n,*dest,reduced=True)
        idx=(ref>.2)&(ref<254.8)
        def error(q):
            a=np.abs(q[idx]-ref[idx])
            return '%.2f/%.1f'%(float(a.mean()),float(a.max()))
        print('%4d'%t,'taps %d -> %d'%(old_n,new_n),'mean/peak old',error(old),
              'visible',error(new),'subpixel edge',round(pos,2))

if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()
