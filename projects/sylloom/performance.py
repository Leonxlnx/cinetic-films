"""Audit the moving contours, the strand handoff and exact beat contacts."""
from stage import P,guard,np,box,sk,paint,INK
from reprise import LIVE,VOID,N,packet,place_words,contour,points,show
from strand import pull,underline,endpoints
from build import emit
import cv2

def capture(q):
    groups=place_words(q)
    k=packet(q)[1]
    shapes=[contour(i,g,k) for i,g in enumerate(groups)]
    boxes=np.asarray([box(v)for v in shapes])
    top=np.min(boxes[:,:2],axis=0)
    bottom=np.max(boxes[:,2:],axis=0)
    strand=pull(q,groups)
    touch=0.
    if strand is not None:
        a,n,r,step,x,y,twist,lo,hi,t,frames=strand
        top=np.minimum(top,np.min(a-r[:,None],axis=0))
        bottom=np.maximum(bottom,np.max(a+r[:,None],axis=0))
        if q in (29.,86.):
            touch=float(np.linalg.norm(a[-1]-y))
            assert touch<1.e-6
    return boxes,np.r_[top,bottom],touch

def intersections():
    # Allow overlap only at the two intentional stem junctions.
    scale=.75
    data=np.zeros((810,1440,4),np.uint8)
    info=sk.ImageInfo.Make(1440,810,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,data,1440*4)
    c=surface.getCanvas();c.scale(scale,scale)
    count=0;bad=[]
    for q in range(N):
        letters=place_words(q)
        c.clear(sk.ColorTRANSPARENT)
        underline(c,q,letters)
        mask=cv2.extractChannel(data,3)>120
        if not mask.any():continue
        count+=1
        a,b,w,h=endpoints(letters,packet(q)[1])
        for (x,y),z in ((a,w),(b,h)):
            l,r=round((x-.51*z-4)*scale),round((x+.51*z+4)*scale)
            t,v=round((y-5)*scale),round((y+.62*z+4)*scale)
            mask[t:v,l:r]=False
        c.clear(sk.ColorTRANSPARENT)
        show(c,q,letters)
        pixels=int(np.count_nonzero(mask&(cv2.extractChannel(data,3)>120)))
        if pixels:bad.append([q,pixels])
    return dict(test_scale=scale,positions_with_strand=count,unexpected_contacts=bad)

def inspect():
    guard.budget(P,10)
    q=np.arange(0.,N,.125)
    sections=[capture(t) for t in q]
    front=np.asarray([v[0]for v in sections])
    shape=np.asarray([v[1]for v in sections])
    def tightest(x):
        k=np.argmin(x)
        return dict(offset_in_bar=round(float(q[k]),4),px=round(float(x[k]),3))
    gaps=[]
    for i,name in enumerate(('Pl to ay','ay to it','it to loud','loud to er')):
        gaps.append(dict(name=name,ink=tightest(front[:,i+1,0]-front[:,i,2])))
    window=np.array([0,0,1920,1080])
    guardband=np.array([shape[:,0].min(),shape[:,1].min(),shape[:,2].max(),shape[:,3].max()])
    margin=(guardband-window)*np.array([1.,1.,-1.,-1.])
    # Maximum vertical drop, tightest gap and peak rise before the hold.
    kick=front[:,2,3]
    clap=front[:,0,2]-front[:,1,0]
    pickup=-front[:,3,1]
    hold=front[:,4,3]
    moments=[]
    for v,ref,name in ((kick,0,'it'),(clap,29,'Play'),(pickup,43,'loud'),
                       (hold,58,'er'),(kick,58,'it'),(clap,86,'Play')):
        dist=(q-ref+N/2)%N-N/2
        k=np.argmax(np.where(abs(dist)<=4,v,-np.inf))
        hand=round(ref*8)
        moments.append(dict(label=name,guide=ref,first=VOID+ref,second=LIVE+ref,
            peak_offset_frames=float(dist[k]),delta_px=round(float(v[k]-v[hand]),4)))
    series=np.stack([kick,clap,pickup,hold],axis=1)
    vel=np.diff(np.r_[series,series[:1]],axis=0)*8
    seams=np.abs(series[0]-series[-1])
    wire=intersections()
    wire['target_error_px']=[sections[t*8][2] for t in (29,86)]
    report=dict(method='Contours at eighth-frame spacing. Compare the lower edge of it, the gap '
        'between halves of Play, the upper edge of loud and the lower edge of er.',
        critical_moments=moments,spacing=gaps,strand=wire,
        camera_clearance=np.round(margin,2).tolist(),maximum_speed_px_per_frame=np.round(abs(vel).max(0),3).tolist(),
        wrap_change_px=np.round(seams,3).tolist())
    emit(P/'proof'/'performance.json',report)
    for k in ('critical_moments','spacing','strand','camera_clearance','wrap_change_px'):print(k,report[k])
    assert np.min(margin)>100 and not wire['unexpected_contacts']
    assert all(abs(q['peak_offset_frames'])<.5 for q in moments)
    assert min(q['ink']['px']for q in gaps)>10
    return report

if __name__=='__main__':inspect()
