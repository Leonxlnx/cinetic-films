"""A contact sheet of paths. Locate likely shutter combing before rendering.
The test overestimates displacement at glancing edges. It reports places
to inspect, never an automatic requirement for a particular shutter.
"""
from pathlib import Path
import sys,json
HOME=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HOME))
import film,incipit,conversation as ui,order,mint,rig,squares,harvest,recall,crossing,measure,edge,openbook
from paper import *
from clockwork import *
from proof import *
def turn(a):
    w=radians(a)
    return np.array([[cos(w),sin(w)],[-sin(w),cos(w)]])
def stripe(p,q,samples=15):return np.linspace(p,q,num=samples)
def border(data,count=12):
    pts=np.asarray(data)
    return np.concatenate([stripe(p,q,count) for p,q in zip(pts,np.roll(pts,1,axis=0))])
def box(x,y,w,h,n=12):return border([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],n)
def map_face(data,k,p=(0.,0.),anchor=(0.,0.),a=0.):
    return ((data-anchor)@turn(a))*k+p
def circle(x,y,r):
    a=np.linspace(0.,2.*pi,28)
    return np.column_stack((x+r*np.cos(a),y+r*np.sin(a)))
def flat(q):
    p=q.getPoints()
    return np.asarray([[v.x(),v.y()] for v in p])
def emit_marks(trail,t):
    # The outer glyph, counter, question and moving dot.
    if t<ui.UI_CUT:
        x,y,k,a,v=incipit.lens(t)
        anchor=np.array([incipit.DOT_X+.8*v,incipit.DOT_Y+.6*v])
        def local(q):return map_face(q,k,(x,y),anchor,a)
        trail['4 aperture']=local(border(COUNTER,61))
        trail['4 outside']=local(border(FOUR_RING,29))
        pend=map_face(box(-36.,-51.,72.,76.),1.,(267.,343.),a=-53.130102)
        trail['Question hook']=local(pend)
        if t<1.089:
            for j,(xx,yy,h) in enumerate([(86,199,251),(76,535,222)]):
                p=ease(t,.203+.163*j,.891+.198*j,1.48)
                if p<=0.:continue
                origin=xx+(ORIGIN[0]+420.*FOUR_SCALE-.75*(yy-ORIGIN[1])-xx)*(1.-p)
                q=box(origin,yy,525.,h)
                trail['Question line '+str(j)]=local((q-ORIGIN)/FOUR_SCALE)
        p=ease(t,3.115,ui.UI_CUT,1.634)
        z=incipit.ENTRANCE[2]
        w=mix(k*incipit.RADIUS*2,z*5.,p)
        h=mix(k*incipit.RADIUS*2,z*76.,p)
        trail['Dot']=box(x-w*.5,y-h*.5,w,h)
        return
    if t<order.STAGE_A:
        x,y,z=ui.lens(t)
        def local(q):return map_face(q,z,(x,y),(ui.X0,ui.Y0))
        f=ui.hit(t)
        trail['Composer outline']=local(box(86.,366.,2488.,212.,70))
        trail['Arrow']=local(circle(2468.,472.,72.*(1.-.073*ui.touch(t,ui.SEND))))
        trail['Mic']=local(box(2267.,440.,50.,66.))
        trail['Think']=local(box(1908.,439.,251.,68.))
        trail['Plus']=local(box(165.,445.,54.,54.))
        if f>=ui.CHOOSE:
            p=ease(t*FPS,ui.CHOOSE,ui.CONFIRMED-.5,1.532)
            trail['Active Study']=local(box(302.+3.*p,213.+227.*p,257.,64.))
        elif t>4.047:
            p=arrival(t,4.047,4.284,3.719)
            g=.93+.07*p
            trail['Suggestion']=local(box(243.,337.+23.664*(1.-p)-174.*g,681.*g,165.*g))
        if ui.AT[0]<=f<ui.CHOOSE:
            trail['Search key']=local(box(295.,447.,40.*sum(f>=stamp for stamp in ui.AT),54.))
        if f>=ui.INPUTS[0][0] and f<ui.SEND:
            n=width(ui.text_at(f,ui.INPUTS),63.,'Text',-.017)
            trail['Prompt']=local(box(591.,447.,n,54.,70))
        if f>=ui.SEND:
            p=ui.release(t)
            px=mix(591.,1198.,p);py=mix(472.,-535.,p)-500.*ease(t,9.189,9.656,1.806)
            n=width(ui.chat.PROMPT,63.,'Text',-.017)
            trail['Sent']=local(box(px,py-28.,n,54.,70))
        if f>=ui.GUIDE1[0][0]-1:
            trail['Assistant 1']=local(box(113.,ui.Y1-63.,120.,126.))
            trail['Guide 1']=local(box(ui.LEFT,ui.Y1-42.,1500.,81.,80))
        if f>=ui.GUIDE2[0][0]:
            trail['Guide 2']=local(box(ui.LEFT,ui.Y2-42.,1350.,81.,80))
        # Capture the actual local pointer translation without drawing.
        prior=ui.pointer
        def locate(c,p,q,s,*args,**kwargs):trail['Pointer']=local(box(p,q,53.*s,71.*s))
        ui.pointer=locate
        try:ui.cursor(None,t,z)
        finally:ui.pointer=prior
        return
    if t<order.ELSEWHERE:
        x,y,em=order.radius(t)
        z=em/ui.TYPE_SIZE
        def local(q):return map_face(q,z,(x,y),(order.GATE_X,ui.Y1))
        trail['7 by 7']=local(box(ui.X7,ui.Y1-41.,ui.WIDTH7,81.))
        a=ease(t,11.967,12.538,1.747)
        b=ease(t,11.842,12.455,1.766)
        trail['Guide out']=local(box(ui.LEFT-208.*a,ui.Y1-42.,ui.X7-ui.LEFT,81.,57))
        trail['Guide right']=local(box(ui.X7+ui.WIDTH7+208.*a,ui.Y1-42.,322.,81.))
        trail['Question out']=local(box(ui.LEFT,ui.Y2+188.*b-42.,1350.,81.,73))
        return
    if t<mint.MINT:
        left=ease(t,order.DROP-.035,order.DROP+.79,1.76)
        right=ease(t,order.DROP-.011,order.DROP+.548,1.562)
        for i,p in [(0,left),(2,right)]:
            fx,fy,fs=order.DIMS[i]
            dx,dy=((-4.079*118.,0.) if not i else (0.,-4.079*118.))
            x=mix(fx*order.SCALE,dx,p)+(-92. if not i else 73.)*sin(pi*p)
            y=mix(8.+fy*order.SCALE,dy,p)-(31. if not i else 67.)*sin(pi*p)
            h=mix(fs*order.SCALE,.704*118.,p)
            trail['Seven '+str(i)]=box(960.+x-.34*h,540.+y-.5*h,.68*h,h)
        a=ease(t,order.DROP+.081,order.UPRIGHT,1.529)
        fx,fy,fs=order.DIMS[1]
        for j in (0,1):
            strips=np.vstack([box(x-.5*w,-h,w,2.*h,3) for x,h,w,alpha in order.rules(t,118.,j)])
            trail['Ruling '+str(j)]=map_face(strips,1.,(960.+fx*order.SCALE*(1.-a),540.+(8.+fy*order.SCALE)*(1.-a)),a=45.*(a-1.)+90.*j)
        return
    if t<mint.STOP:
        camera=mint.angle(t)
        a,b=mint.advance(t)
        trail['Grid base']=camera.corners(rig.flat(box(0.,0.,7.,7.,20)))
        if t>=mint.FORM[0]:
            for i,phase,j in [(2,0.,0),(2,a,0),(0,b,1),(2,b,1)]:
                q=rig.world(mint.rotate(phase,j),border(vertices(mint.POSES[i])))
                trail['Lift '+str(j)+' piece '+str(i)]=camera.corners(q)
        return
    if t<squares.RELEASE:
        for k,(offset,n,label) in enumerate(squares.SHUTTERS):
            if t<squares.FOLD[k][0]:continue
            taps=[squares.state(t,k,i,j) for i in range(n) for j in range(n)]
            p=np.array(taps)
            a=np.cos(pi*p);b=np.sin(pi*p)
            trail['Cell turns '+str(k)]=np.column_stack((170.+65.*a,162.+65.*b))
        return
    if t<harvest.SUM:
        for j,(src,dst) in enumerate(harvest.pairs()):
            ft=ease(t,19.176+.054*j,harvest.SUM-.083+.065*j,1.711)
            trail['Add '+str(j)]=flat(src)*(1.-ft)+flat(dst)*ft+[-39.*sin(pi*ft)*(1. if j==0 else -1.),0.]
        for k,spec in enumerate(layout()):
            sign=1. if k in (0,2) else -1.
            h,p,q=vertices(spec,squares.PITCH_U)
            pts=[]
            for j in range(24):
                rank=j if k in (1,2) else (47-j)
                at=squares.RELEASE+.177*rank/47.+(.021 if sign<0. else .0)
                amt=ease(t,at,at+.447,1.641); a=(j+1)/24.
                arc=np.asarray(h)*(1.-a)+np.array([p,q])*a
                pts.extend(arc+[squares.TOP[0],squares.TOP[1]+918.*sign*amt])
            trail['Slats '+str(k)]=np.array(pts)
        return
    if t<recall.READY:
        x,y,z=recall.view(t)
        def local(q):return map_face(q,z,(x,y),recall.ANCHOR)
        f=ui.hit(t)
        trail['Student field']=local(box(86.,366.,2488.,212.,70))
        trail['Study token']=local(box(305.,440.,255.,63.))
        if f<recall.ENTER:
            n=width(harvest.RUN+ui.text_at(f,recall.K0),63.,'Text',-.017)
            trail['Student reply']=local(box(591.,447.,n,54.,45))
        else:
            p=ease(t*FPS,recall.ENTER,1296.,1.437)
            x1=mix(harvest.INPUT,1960.,p)
            y1=mix(472.,-494.,p)-438.*ramp(t,21.417,21.86)
            n=width(ui.chat.REPLY,63.,'Text',-.017)
            trail['Student bubble']=local(box(x1,y1-28.,n,54.,45))
        if t>21.511:
            trail['Guide 3']=local(box(ui.LEFT,recall.TOP-42.,610.,81.))
            trail['Guide 4']=local(box(ui.LEFT,recall.BEND-42.,889.,81.))
        return
    if t<23.84:
        cx,cy,u,_=crossing.point(t-24.)
        dx,dy,d=recall.DOT
        a=ease(t,recall.READY,23.741,1.933)
        b=ease(t,23.321,23.806,1.87)
        x=mix(dx,cx,a);y=mix(dy,cy,a);side=mix(d,u*7.,b)
        trail['Next square']=box(x-side*.5,y-side*.5,side,side)
        move=ease(t,recall.READY,23.632,1.731)
        away=ease(t,23.661,24.073,1.68)
        x=recall.END[0]+(ui.LEFT-recall.SOURCE)*recall.END[2]
        y=recall.END[1]+(recall.BEND-472.)*recall.END[2]
        x=mix(x,97.,move);y=mix(y,537.,move)-719.*away
        z=mix(ui.TYPE_SIZE*recall.END[2],163.2,move)
        trail['One square']=box(x,y-.45*z,5.75*z,.91*z)
        top=ease(t,recall.READY,23.592,1.723)
        trail['Top phrase']=box(149.,366.-1124.*top,953.,156.)
        return
    if t<30.48:
        q=t-ASSEMBLY
        x,y,u,theta=crossing.point(q)
        def local(g):return map_face(g,u,(x,y),(3.5,3.5),theta)
        trail['Outer square']=local(box(.0,.0,7.,7.))
        a,b,z,speed=crossing.timing(q)
        for j,spec in enumerate(layout(a,b,z)):trail['Slide '+str(j)]=local(border(vertices(spec)))
        if q<1.53:
            p=arrival(q,-.16,.135);s=arrival(q,.13,.525)
            a=ease(q,.872,1.399,2.38);b=ease(q,1.009,1.526,2.28)
            trail['Power 3']=box(52.,393.+770.*(1.-p)-863.*a,346.,292.)
            trail['Power 4']=box(587.,393.+770.*(1.-s)+835.*b,346.,292.)
        if q>1.18:
            for j,h in enumerate([211.,288.]):
                lo,hi=[(1.215,1.709),(1.353,1.93)][j]
                y=(309.,534.)[j]+h*(1.-arrival(q,lo,hi,3.8))
                trail['Printed '+str(j)]=box(80.-1003.*crossing.leave_word(q),y,753.,194.)
        if 3.901<q<4.797:
            tx=crossing.change(q);offset=226.*sin(tx*pi)
            for k,side in enumerate((-1.,1.)):
                b=1490.-2220.*tx+offset*side
                line=stripe((76.,b+57.),(843.,b+632.25),70)
                line[(line[:,1]<460.)|(line[:,1]>757.)]=np.nan
                trail['Mask '+str(k)]=line
        return
    if t<edge.START:
        q=t-ASSEMBLY
        x,y,u,a=measure.track(q)
        def grid(g):return map_face(g,u,(x,y),(3.5,3.5),a)+np.array([0.,0.])
        def rotated(g):return grid(g@turn(measure.EAR))
        if q<10.989:
            trail['Crossed edge']=rotated(box(-2.5,-2.5,5.,5.,22))
            if q>=INK_BEGIN:
                v=INK_START-INK_SPAN*ease(q,INK_BEGIN,INK_END,INK_POWER)
                trail['Colour inversion']=rotated(stripe((v+INK_LEAN,-INK_RUN),(v-INK_LEAN,INK_RUN),161))
        if q>10.056:
            for j,pts in enumerate([COUNTER,FOUR_RING]):
                trail['Returned '+str(j)]=map_face(border(pts,45),u/FOUR_UNIT,(x,y),COUNTER[0],a)
        if q>6.869:
            amt=ease(q,8.927,9.632,1.958)
            p=ease(q,6.869,7.583,1.746)
            sx=mix(mix(170.,278.,p),INK_FIVE*measure.UNIT,amt)/measure.UNIT
            h=mix(mix(.451*5.,307./measure.UNIT,p),.842,amt)
            glyph=flat(measure.band(5))*h
            trail['Right five']=rotated(glyph@turn(-90.*amt)+[sx,0.])
            if q<10.056:trail['Left five']=rotated(glyph+[-sx*(1.-amt),-1.75*amt])
        return
    if t<openbook.SEND:
        p=ease(t,36.462,37.175,1.659)
        b=ease(t,36.549,37.021,1.673)
        d=ease(t,36.626,37.099,1.666)
        if p<1.:
            trail['Foot']=map_face(border(FOUR_RING),FOUR_SCALE,ORIGIN)+[1440.*p,1080.*p]
        for j,(s,shift,progress) in enumerate([(-1,[-609.*b,812.*b],b),(1,[609.*d,-812.*d],d)]):
            if progress<1.:
                trail['Cut '+str(j)]=map_face(box(-355. if s<0 else 170.,-90.,185.,180.),FOUR_SCALE,(edge.CNT_X,edge.CNT_Y),a=edge.TURN)+shift
        if t<37.348:
            for i,glyph in enumerate(edge.phrases(t)):trail['Final words '+str(i)]=flat(glyph)
        x,y,a,h,w,d=edge.token(t)
        trail['Travelling five']=map_face(box(-w,-d,2.*w,2.*d),1.,(x,y),a=a)
        if t>36.671:
            z=edge.entry(t)
            def local(q):return map_face(q,z,(960.,540.),edge.BASE)
            trail['Final field']=local(box(86.,366.,2488.,212.,72))
            trail['Final Study']=local(box(305.,440.,255.,63.))
        return
    if t<openbook.FINAL:
        x,y,z=openbook.book(t)
        trail['Book']=box(x-29.*z,y-32.*z,58.*z,64.*z)
        if t<39.972:
            p=ease(t,openbook.SEND,39.972,1.487)
            trail['Submitted answer']=box(401.+26.*p,492.-740.*p,1391.,94.)
        if openbook.RELEASE<t<41.529:
            x0,y0,h,x1,y1,H,d,lean=openbook.sheet_pose(t)
            trail['Sheet front']=stripe((x1,y1),(x1+lean,y1+H),25)
            trail['Sheet back']=stripe((x0,y0),(x0+lean,y0+h),25)
            trail['Page curve']=flat(openbook.leaf(t))
        if t>40.742:
            d=arrival(t,40.769,openbook.FINAL,2.527)
            trail['Closing type']=box(419.,599.+69.*(1.-d),1082.,167.)
def evaluate():
    records={};worst={};guard.budget(HOME)
    for i in range(COUNT):
        if i%80==0:guard.budget(HOME)
        t=i/FPS
        first={};last={}
        emit_marks(first,t-.5*EXPOSURE/FPS)
        emit_marks(last,t+.5*EXPOSURE/FPS)
        n=film.sample_count(t)
        row=[]
        for key in first.keys() & last.keys():
            a,b=first[key],last[key]
            if a.shape!=b.shape:continue
            active=(np.minimum(a[:,0],b[:,0])<1920.)&(np.minimum(a[:,1],b[:,1])<1080.)&(np.maximum(a[:,0],b[:,0])>.0)&(np.maximum(a[:,1],b[:,1])>.0)
            if not active.any():continue
            delta=np.sqrt(np.sum((a[active]-b[active])**2,axis=1))
            span=round(float(delta.max()),2)
            cell=(round(span/n,3),i,key,n,span)
            if cell[0]>.025:row.append(cell)
            if key not in worst or cell>worst[key]:worst[key]=cell
        records[i]=sorted(row,reverse=True)
    for v in sorted(worst.values(),reverse=True):
        if v[0]>.85:print(*v)
    (S/'velocity.json').write_text(json.dumps(records))
if __name__=='__main__':evaluate()
