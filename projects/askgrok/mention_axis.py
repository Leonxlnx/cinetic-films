"""Study registration of the moving @ and its exact native shape."""
from invocation_test_base import *

INNER=fixed(NAME,81.,0.,0.,'name')

def hbox(t):
    if t<CUT:return inner_name(t).box(INNER.ink)
    return named_target(t).box(LABEL_RUN.ink)

def counter(face):
    run=words('@',1000.,0.,0.,face)
    return run.opening(aspect=4.8,resolution=550)

def row_bounds(t,i):
    a=ring_entries(t,i)
    return a.box(workspace(HISTORY[i]).combined_box)

def figures():
    for face in ('reader','name','message','sender'):
        print(face,counter(face))
        print('  ink',np.round(big_at(1000.,0.,0.,face).ink,1))
    print('time, shape bounds, label bounds, gap after edge, exposure, temporal samples')
    for t in (410.,423.,438.,449.,454.,463.,467.,470.,473.,476.,
              477.,479.,485.,493.,503.,507.,511.,516.,518.):
        pos=type_window if t<CUT else native_sign
        bounds=pos(t).ink
        box=hbox(t)
        dt,n=shutter_width(t,pos,1.,.29,54. if t<CUT else 43.,.82)
        print('%4d'%t,np.rint(bounds).astype('int32'),np.rint(box).astype('int32'),
              '%6.1f %.3f %2d'%(box[0]-bounds[2],dt,n))
    for t in (405.,417.,433.,449.,459.,471.,477.,491.,506.):
        print('%4d'%t,' '.join('(%4d,%4d)–(%4d,%4d)'%tuple(row_bounds(t,i)) for i in range(4)))

def solve_pos(place,at):
    shape=place(at)
    l,u,r,d=shape.ink
    return (l+r)*.5,(u+d)*.5,r-l,d-u

def medial(u):
    return type_window(u) if u<CUT else native_sign(u)

def knots():
    for t in [439.,450.,458.,465.,470.,474.,476.,477.,480.,486.,493.,505.,513.,519.]:
        fn=type_window if t<CUT else native_sign
        edge=solve_pos(fn,t)
        name=hbox(t)
        dx=np.subtract(solve_pos(fn,t+.25),solve_pos(fn,t-.25))*2.
        if t<CUT:
            n1=inner_name(t-.25).box(INNER.ink)
            n2=inner_name(t+.25).box(INNER.ink)
        else:
            n1=named_target(t-.25).box(LABEL_RUN.ink)
            n2=named_target(t+.25).box(LABEL_RUN.ink)
        print('%4d'%t,'center and size',np.round(edge,1),'velocity',np.round(dx,1),
               'name left,right',np.round(name[::2],1),'velocity',np.round((np.subtract(n2,n1)*2.)[::2],1))

def inside_stats(shape,run,pose):
    q=shape.path
    edge=pose.box(run.ink)
    x,y,r,d=np.floor(edge).astype(int)
    width=int(r-x+2)
    height=int(d-y+2)
    bg=Page(width,height)
    fg=Page(width,height)
    with bg.group(-x,-y):bg.path(q)
    with fg.group(pose.x-x,pose.y-y,pose.k):fg.text(run)
    a=bg.ready()[:,:,3].astype('float32')/255.
    b=fg.ready()[:,:,3].astype('float32')/255.
    return float((a*b).sum()/b.sum())

def contrast():
    """Only ink geometry. Check whether a line ever crosses the name."""
    score=[]
    for t in np.arange(437.,509.,.25):
        a=hbox(t)
        for i in range(4):
            x,y,r,d=row_bounds(t,i)
            gap=max(x-a[2],a[0]-r,y-a[3],a[1]-d)
            score.append((gap,t,i))
    print('nearest moving text to name',min(score))
    print('over white band by ink area')
    for t in [457.,462.,465.,467.,469.,471.,473.,475.,476.]:
        print('%4d'%t,round(100.*inside_stats(type_window(t),INNER,inner_name(t)),2))
    print('counter-to-tag transition')
    for name,q1,q2 in (
            ('corner',type_window(476.).ink,native_sign(477.).ink),
            ('name',hbox(476.),hbox(477.))):
        print(name,np.round(np.subtract(q2,q1),1))

if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()
