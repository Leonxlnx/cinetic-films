"""Independent measurements in native-pixel coordinates, without a render.

Read the typeset outlines after curved projection, full camera transforms of
the cursor tip, positions in the audio-synchronized typing gesture, and the
radius of every dot used while placing the last sentence. These tests run
without rasterizing a frame or importing the encoder.
"""
from pathlib import Path
import math
import sys
import json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
import gesture as gs
import reflow as intro
import proofword as later
import nextsteps as ns
import whatprint as wp
import screenprint as sp
import shutter
from inkturn import project
from studio import W,CX,CY,out,mix,swing,ease,ink_bounds

def numeric(v):
    return round(float(v),5)

def start():
    # Bound the small skew by its full height, including the lowest descender.
    gap={k:[] for k in ('Start','a','Slack')}
    for t in np.arange(128.8,151.,1/64.):
        prev=None
        for g,at,yy,f,color in intro.start_words(t):
            if f<.001:continue
            if f>.998:
                left=at-.5*g.w
                right=at+.5*g.w
            else:
                z=.63+.37*f
                skew=.035*(1.-f)
                right=at+z*(.5*g.w+skew*g.h)
                left=at-z*.5*g.w
            if prev:
                name,edge=prev
                gap[name].append((left-edge,t))
            prev=(g.text,right)
    result={name:numeric(min(samples)[0]) for name,samples in gap.items()}
    assert min(result.values())>22.
    return result

def caret():
    text=intro.plan()[0]
    parts=text.parts('Talk','where','you','type.')
    g=parts[-1]
    plates=[v.path.computeTightBounds() for v in g.marks]
    steps=[]
    distances=[]
    for i,(down,up) in enumerate(intro.KEYS):
        end=intro.KEYS[i+1][0] if i+1<len(intro.KEYS) else 60.
        gaps=[]
        for t in np.arange(up,end,.01):
            edge=intro.type_head(t)-intro.advance(text,parts,intro.first_motion(t))
            gaps.append(edge-plates[i].right())
            if i+1<len(plates):gaps.append(plates[i+1].left()-edge)
        steps.append(dict(stop=up,pixel=numeric(intro.type_head(up)+5),clearance=numeric(min(gaps))))
    def head(t):
        if t>=41.8:return intro.type_head(t)+5.
        motion=intro.advance(text,parts,intro.first_motion(t))
        loc=2*CX-motion-parts[0].l
        tail=1.-ease(t,28.,45.)
        z=min(1.,(W-loc-34)/600)*tail**.32
        dest=mix(motion+g.l+5,intro.type_head(41.8)+5,ease(t,40.5,41.8))
        snap=swing(t,35.,40.8,.47,1.97,1.82)
        return mix(loc+28*z,dest,snap)
    for f in range(35,54):
        spots=[head(t) for t,w in shutter.exposure(f) if t>=35.]
        distances.extend(np.abs(np.diff(spots)))
    delta=np.diff([head(t) for t in np.arange(41.8,53.,1/64.)])
    end=CX-text.cx+text.width+text.size*.076+5
    assert min(s['clearance'] for s in steps)>.7
    assert delta.min()>=0 and max(distances)<1.32
    assert abs(end-head(53.))<1e-4
    return dict(stops=steps,largest_subsample_step=numeric(max(distances)),blade_x=numeric(end))

def lifts():
    # Bound the outside edges entirely in ink coordinates. The dark titlebar
    # moves up as the window opens, so its screen position is time dependent.
    margins=[]
    gaps=[]
    speeds=[]
    for t in np.arange(1341.3,1369.,.025):
        upper=gs.callend.exit_aperture(t,gs.CALL_CAMERA)[1]
        previous=None
        for g,x,y,s,z in gs.callend.words_above_window(t,gs.CALL_CAMERA):
            margins.append(upper-y-z*g.h*.5)
            if previous is not None:gaps.append(x-g.w*.5*s-previous)
            previous=x+g.w*.5*s
    for f in range(1341,1368):
        pts={}
        for t,w in shutter.exposure(f):
            for g,x,y,s,z in gs.callend.words_above_window(t,gs.CALL_CAMERA):
                pts.setdefault(g.text,[]).append((x-g.w*.5*s,y-g.h*.5*z))
        for corners in pts.values():
            if len(corners)>1:speeds.extend(np.linalg.norm(np.diff(corners,axis=0),axis=-1))
    assert min(margins)>13. and min(gaps)>28.
    return dict(word_gap=numeric(min(gaps)),window_gap=numeric(min(margins)),
                max_corner_step=numeric(max(speeds)))

def leave():
    first=later.EARLY[0]
    previous=later.EARLY[1]
    origin=CX-later.WHEN.cx
    article=later.LATE[0]
    gaps=[]
    for t in np.arange(1465.,1483.,1/64.):
        p=ease(t,1470.,1481.7)
        x,y,z=later.coordinates(t)
        if p<.996:
            old_right=origin+first.cx-74.*p+.5*first.w*(1.-.72*p)
            gaps.append(x+z*article.l-old_right)
        edge,cy,span,height=later.closing_line(t)
        gaps.append(edge-x-z*article.r)
    x,y,z=later.coordinates(1465.)
    defect=abs(x+z*article.l-(origin+previous.l))
    assert min(gaps)>25. and defect<1.e-3
    return dict(transfer_error=numeric(defect),least_word_gap=numeric(min(gaps)))

class Bounds:
    # Minimal canvas that records tight ink bounds after actual folded projection.
    def __init__(self):self.x=0;self.ink=[]
    def save(self):pass
    def restore(self):pass
    def translate(self,x,y):self.x+=x
    def drawPath(self,p,*args):
        l,t,r,b=ink_bounds(p)
        if r>l:self.ink.append([self.x+l,self.x+r])

def words():
    a=ns.REST[0]
    samples=[]
    for t in np.arange(1761.5,1774.,1/64.):
        f,xx,yy,zz,r,angle=ns.conjunction(t)
        bounds=Bounds()
        project(bounds,a,0.,0.,f,0xffffff,ns.TONE,r,angle)
        if not bounds.ink:continue
        x,y,size,p=ns.pose(t)
        left=ns.shifted(t)[4]-ns.new(4).w*size/ns.REPORT.size*.5
        right=xx+zz*max(v[1] for v in bounds.ink)
        samples.append(left-right)
    gap=ns.new(4).l-a.r
    assert min(samples)>42. and gap>36.
    return dict(samples=len(samples),min_entry=numeric(min(samples)),rest=numeric(gap),
                rest_at_390=numeric(gap*390/W))

def cross_stroke():
    # The e and x are diagonal neighbors. Their box gap can be tiny even
    # when their actual ink is comfortably separated. Compare curved outlines.
    from scipy.spatial import cKDTree
    from letterpress import glyphpath
    from inkturn import outline
    def cloud(path):return np.concatenate(outline(bytes(path.serialize())))
    square=cloud(ns.new(6).path)-[ns.new(6).cx,ns.new(6).cy]
    stem=cloud(ns.new(7).path)-[ns.new(7).cx,0]
    gaps=[]
    for t in np.arange(1753.016,1774.,1/16.):
        x,y,size,p=ns.pose(t)
        z=size/ns.REPORT.size
        known=ns.shifted(t)
        k=swing(t,1751.,1760.,.39,1.81,2.66)
        e_points=cloud(glyphpath(ns.old(20),ns.new(5),k,scale=size))+[known[5],y]
        t_points=stem*z+[known[7],y]
        for j,g,cx,cy,zx,zy,tilt in ns.inset_positions(t,y,size):
            if j!=6:continue
            pts=square.copy()
            pts[:,1]+=tilt*pts[:,0]
            tree=cKDTree(pts*[zx,zy]+[cx,cy])
            gaps.append((tree.query(e_points)[0].min(),tree.query(t_points)[0].min()))
    left,right=np.min(gaps,axis=0)
    assert left>12. and right>7.
    return dict(samples=len(gaps),ex=numeric(left),xt=numeric(right))

def end_title():
    import signature as s
    previous,h,next_run=s.PARTS
    samples=[]
    for t in np.arange(s.STRIKE,s.STOP+.001,1/32.):
        x,y,z=s.location(t)
        p=out(t,s.STRIKE,s.STOP,2.43)
        wi=mix(s.LETTER.w*z,h.w,p)
        ratio=mix(z/(h.h/s.LETTER.h),1.,p)
        left=x+ratio*(previous.l-h.cx)
        gap_left=x-.5*wi-(x+ratio*(previous.r-h.cx))
        gap_right=x+ratio*(next_run.l-h.cx)-x-.5*wi
        right=x+ratio*(next_run.r-h.cx)
        samples.append((left,gap_left,gap_right,W-right))
    left,g1,g2,right=np.min(samples,axis=0)
    rest=samples[-1]
    assert min(left,right)>248. and g1>53. and g2>16.
    assert abs(rest[0]-rest[3])<.001
    return dict(stops_at=int(s.STOP),initial_gap=numeric(g1),final_gap=numeric(rest[1]),
                inside_gap=numeric(g2),side_margin=numeric(rest[0]))

def active(t):
    x,z=wp.available(t)
    right=None
    for (start,end),g in zip(sp.STATIONS,wp.TYPESET):
        if t<=start:continue
        q=out(t,start,end,1.85)
        if q>.999:
            right=g.r
            continue
        for ch,px,y,p in sp.run_data(wp.ENDING,g,sp.PITCH):
            force=np.clip((1.41*q-p)/.41,0.,1.)
            r=.776*sp.PITCH*np.sqrt(force*force*(3.-2.*force))
            if not np.any(r>.21):continue
            edge=min(ch.r,(px+r)[r>.21].max())
            right=max(right or 0.,edge)
    return (right-wp.ENDING.l)*z if right is not None else 0.

def last():
    samples=[]
    for t in np.arange(2335.,2362.,1/16.):
        span=active(t)
        if span==0.:continue
        x,z=wp.available(t)
        p,q,w=wp.keyword(t)
        gap=p-.5*w-x-span
        samples.append(gap)
    distance=[wp.distance(t) for t in np.arange(2334.,2362.,1/32.)]
    assert min(samples)>35. and min(np.diff(distance))>=0.
    return dict(samples=len(samples),least_ink_gap=numeric(min(samples)))

def mouse(t):
    if t<400:
        px,py=gs.channel.arrow_at(t);return px,py
    if t<560:
        return gs.room.window(t).p(*gs.room.point(t))
    if t<1199:
        return gs.sharing.zoom(t).p(*gs.sv.aim(t))
    if t<1500:
        return gs.callend.call_view(t,gs.CALL_CAMERA).p(*gs.callend.press_point(t))
    return gs.threadview.thread_view(t).p(*gs.threadview.cursor_pos(t))

def cursors():
    ranges=[(326,347),(417,451),(494,534),(980,1007),(1025,1072),(1086,1144),
            (1145,1175),(1420,1458),(1911,1941)]
    result=[]
    for start,end in ranges:
        distances=[]
        for t in range(start,end+1):
            points=np.asarray([mouse(u) for u,wt in shutter.exposure(t)])
            if len(points)<2:continue
            step=np.linalg.norm(np.diff(points,axis=0),axis=-1).max()
            distances.append((step,t))
        peak,frame=max(distances)
        assert peak<1.32,(start,end,frame,peak)
        result.append(dict(first=start,last=end,peak_px=numeric(peak),at=frame))
    return result

def main():
    guard.budget(D,10)
    shutter.summary()
    result={}
    for title,calc in [('start',start),('caret',caret),('pointer_intervals',cursors),
                       ('above_window',lifts),('leave',leave),('and_next',words),
                       ('next',cross_stroke),('to_print',last),('title',end_title)]:
        result[title]=calc()
        print(title,result[title],flush=True)
    (D/'reports'/'geometry.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
