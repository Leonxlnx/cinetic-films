"""Private geometry audit, independent of image resolution and video.
Test actual contours, the slots on the sample clock, simultaneous spacing,
and the two changing arrangements of the nine connected ink intervals.
"""
from finishline import *
from voice import hold_pose
from reprise import place_words,packet,contour
from readout import orbit,destination
from splice import pulled,ending,layout
from weave import standing,cross_section
from build import emit
from camera import motion_spec
import pressure

def least(values):
    value,at=min(values)
    return dict(pixels=round(float(value),3),frame=round(float(at),3))

def text_changes():
    gaps=[[],[],[]]
    overlap=[]
    for t in np.arange(1941.,1982.501,.125):
        r,e,d=orbit(t)
        for k,(a,b)in enumerate(((r,e),(e,d),(d,r))):
            i,j,x,y=a.bounds
            m,n,z,q=b.bounds
            margin=max(i-z,m-x,j-q,n-y)
            gaps[k].append((margin,t))
            if margin<.5 and not meet(a.whole(),b.whole()).isEmpty():overlap.append([t,k])
        if t>=1979:
            path,tgt=destination(2)
            v=land(t,1977,1986,2.4)
            height=tgt.height()
            rise=.63*height*(1-v)-.025*height*beat(t,1985,4,10)
            ax=tgt.centerX();ay=tgt.centerY()+rise
            sx=1-.045*beat(t,1985,4,7)
            sy=1-.31*(1-v)+.045*beat(t,1986,4,8)
            m=tx(place(path),ax,ay,sx,sy)
            for x1 in (e,d):
                if not meet(x1.whole(),m).isEmpty():overlap.append([t,'a'])
    return dict(tightest=[least(a)for a in gaps],intersections=overlap)

def seams():
    # Tightest inter-group bearing on the two claps in the silk version.
    v=[];peaks=[]
    for hit in (29,86):
        for d in np.arange(-12,13,.125):
            at=hit+d
            groups=place_words(at)
            k=packet(at)[1]
            a,b=[box(contour(i,w,k))for i,w in enumerate(groups[:2])]
            gap=b[0]-a[2]
            if d==0:peaks.append(round(float(gap),3))
            v.append((gap,2314+at))
    return dict(minimum=least(v),on_claps=peaks)

def sustain():
    L=bar('Play','again',201)
    a=L.pieces[2]
    p=L.pieces[3]
    cut=-.206*201+.002
    strokes=cross_section(p.path,cut)
    vals=[]
    for d in np.arange(11,44.01,.125):
        gap,tension,twist,shear,spread=hold_pose(d,368)
        if gap<1.1:continue
        y,front,_=standing(strokes,cut,gap,twist,tension*.37,shear,spread)
        separation=43*plateau(d,9,17,34,43)
        overlap=(y>a.top-4)&(y<a.bottom+4)
        if np.any(overlap):
            margin=min(float(np.min((x-.5*w)[overlap])) for i,x,w,h in front)+separation-a.end
            vals.append((margin,1450+d))
    return least(vals)

def deposit():
    A=bar('Say','again',235).line
    B=bar('Say','louder',235).line
    p=ending('Say','again',235);q=ending('Say','louder',235)
    margin=[];reach=[];cross=[];occluded=[]
    for t in np.arange(4.0,55.01,.125):
        y,x,w,a,skew,mid,press,pulse=pulled(p,q,t)
        first=tx(A.slice(0,6),-lerp(A.cx,B.cx,u(t,16,34))-112*a,-A.cy)
        x0,y0,x1,y1=box(first)
        mask=(y>y0-5)&(y<y1+5)
        l=np.asarray(x)-np.asarray(w)*.5
        r=np.asarray(x)+np.asarray(w)*.5
        if np.any(mask):margin.append((np.min(l[:,mask])-x1,f(62)+t))
        reach.append((960-np.max(r),f(62)+t))
        step=l[1:,mid]-r[:-1,mid]
        cross.append((np.min(step),f(62)+t))
        top,low,s0,s1,_=layout(t)
        if .0001<s0<.9999:occluded.append((top-540-p.cut,f(62)+t))
        if .0001<s1<.9999:occluded.append((low-540+p.cut,f(62)+t))
    return dict(count=[len(p.x),len(q.x)],first_to_left_guide=least(margin),
        last_to_right_edge=least(reach),contacts_at_depth_change=least(cross),
        minimum_overscan=least(occluded))

def brand():
    p,l,ay,i,dot,tbar,tail=line_up()
    overlap=[];centers=[]
    for t in np.arange(BEND_TIME,JOIN+.01,.125):
        a,b=[rail(piece,side,biased(t,BEND_TIME,JOIN,.404 if side else .485),u(t,2518-side*3,2543))for piece,side in ((i,0),(l,1))]
        if not meet(a,b).isEmpty():overlap.append(t)
    shapes=badge()
    rect=sk.Path()
    for r in shapes:rect.addPath(tx(r,960,540,TARGET/131))
    r=rect.computeTightBounds()
    for t in range(JOIN,LOCK+1):
        x,y,s,tip=signature_pose(t)
        c=sk.Path()
        for z in shapes[:2]:c.addPath(tx(z,x,y,s))
        z=shapes[2]
        bounds=z.computeTightBounds()
        shutter=stripe_gate(bounds.left()-130,tip,bounds.top()-3,bounds.bottom()+3,bounds.centerY())
        slit=meet(z,shutter)
        if not slit.isEmpty():c.addPath(tx(slit,x,y,s))
        b=c.computeTightBounds()
        centers.append([abs(b.centerX()-960),abs(b.centerY()-540)])
    return dict(stem_widths=[float(i.computeTightBounds().width()),float(l.computeTightBounds().width())],
        intersections=overlap,final_ink_bounds=box(rect),center=[r.centerX(),r.centerY()],
        travel_max_offset=np.max(centers,axis=0).tolist(),hold=FRAMES-LOCK)

def vowel():
    import sustain as stretch
    original=stretch.structure()[0]
    b=original.computeTightBounds()
    w=b.width()
    width_errors=[]
    middle=[]
    counter=[]
    final=0
    for t in np.arange(1302,1355.01,.25):
        amount,back=stretch.pose(t)
        glyph=stretch.draw_e(amount,back)
        place=glyph.computeTightBounds()
        width_errors.append(abs((w+amount)-place.width()))
        middle.append(abs(place.centerX()-b.centerX()))
        # The release is free after the full duration latches.
        if t<=1335:
            assert abs(place.width()/w-(1+stretch.handle(t)))<.00005
        if t==1335:final=place.width()
        # The three original strokes and two intervening gaps must all
        # stay open across the moving extension, including on the recoil.
        for r in (-.43,-.23,0,.23,.43):
            x=b.centerX()+amount*r
            y0=b.top()-18
            bits=[glyph.contains(x,y0+i*.5) for i in range(208)]
            changes=np.nonzero(np.diff(np.asarray(bits,int)))[0]
            assert len(changes)==6,(t,r,x,changes)
            counter.append((np.min(np.diff(changes)[1::2])*.5,t))
    assert abs(final-2*w)<.001 and max(width_errors)<.001
    return dict(original_width=w,held_width=final,ratio=round(final/w,6),
        maximum_width_error=max(width_errors),maximum_center_delta=max(middle),minimum_air=least(counter))

def hinge():
    from link import words,selected_fold
    ph=phrase('Cue one word on the kick',132,471,-.036)
    src=tx(ph.am[2].path,*ph.origin())
    dest=words()[0]
    face_gap=[];bracket=[];margins=[]
    for t in np.arange(426.,467.01,.125):
        cx,cy,a,b,frame,q,top,bottom=selected_fold(src,dest,t)
        if a is not None and b is not None:
            y0=a.computeTightBounds().bottom()
            y1=b.computeTightBounds().top()
            face_gap.append((y1-y0,t))
        for letter in (a,b):
            if letter is None:continue
            u,v,r,y=box(letter)
            l,h,j,k=box(frame)
            margins.append((min(u-l+17,v-h+20,j-r+17,k-y+17),t))
        if t>=451:
            # Both follow the same live right-hand margin before landing.
            x=words()[1].computeTightBounds().left()+cx+frame.computeTightBounds().width()/2-dest.computeTightBounds().right()
            bracket.append((x-cx-frame.computeTightBounds().right()-17,t))
    report=dict(minimum_gap=least(face_gap),minimum_bracket_clearance=least(margins),
                minimum_adjacent_slot=least(bracket))
    assert min(face_gap)[0]>=-.1 and min(margins)[0]>2 and min(bracket)[0]>4
    return report

def paths_agree(p,q):
    def points(path):
        return np.asarray([(pt.x(),pt.y()) for verb,part in path
                if verb!=sk.Path.kClose_Verb for pt in part])
    a,b=points(p),points(q)
    if a.shape!=b.shape:
        return dict(same_topology=False,maximum_error_px=None)
    return dict(same_topology=True,test_points=len(a),maximum_error_px=float(np.max(abs(a-b))))

def rewrite():
    from take import swell
    old=bar('Play','again',175).line
    new=bar('Say','again',175).line
    after=old.slice(2)
    same=new.slice(1)
    first=after.computeTightBounds().left()
    second=same.computeTightBounds().left()
    app=paths_agree(tx(after,second-first),same)
    large=bar('Say','again',235).line
    change=bar('Say','louder',235).line
    scale=175./235.
    handoff=paths_agree(tx(large.full,-large.cx*scale,-large.cy*scale,scale),tx(new.full,-new.cx,-new.cy))
    word=paths_agree(large.slice(0,6),change.slice(0,6))
    rise=[]
    for j,item in enumerate(swell(f(64))):
        original=tx(change.slice(7+j,8+j),*change.origin())
        rise.append(paths_agree(original,item.whole()))
    return dict(after_first_character=app,editor_into_stage=handoff,
        same_opening=word,match_cut_into_lilac=rise)

def audit():
    guard.budget(P,10)
    data=dict(read=text_changes(),fold=seams(),held=sustain(),change=deposit(),sign=brand(),
              hinge=hinge(),vowel=vowel(),rewrite=rewrite())
    for k in range(2700):
        weights=motion_spec(k)
        assert abs(sum(w for _,w in weights)-1)<1e-8
        assert all(0<=k+dt<2700 for dt,w in weights)
    data['camera_exposures']=sum(len(motion_spec(k))for k in range(2603))-sum(len(motion_spec(k))for k in range(2314,2429))
    emit(P/'proof'/'geometry.json',data)
    for k,v in data.items():print(k,v)
if __name__=='__main__':audit()
