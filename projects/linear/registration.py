"""Pose, seam and coverage checks on the actual functions. No renderer."""
from projection import *
import signature as S
import siding as B
import bay
import itertools as it
import express as X

def value(p):
    if isinstance(p,np.ndarray):return p.tolist()
    return [float(j) for j in p]
def gap(p,q):
    return float(np.linalg.norm(np.array(p,dtype=float)-np.array(q,dtype=float)))
def inspect():
    report={}
    def seam(name,left,right,max_px=.2):
        interp=gap(left,right)
        report[name]=dict(outgoing=value(left),incoming=value(right),residual_px=round(interp,5),tolerance=max_px)
        print(name,round(interp,4),'px',flush=True)
        if interp>max_px:print('Revisit',name,left,right,flush=True)
    seam('crest lift',(O.nose(72)-(501+2*X.PITCH-68)*O.K,O.YY+O.K*43),O.detachment(72)[:2])
    seam('initial H',O.detachment(99)[:2],(O.H0+O.width('H')*.5,O.SY))
    seam('question dot',O.question_dot(209)[:2],(960.,544.+3*35))
    seam('label exchange',(960.,730.),(960.,544.+3*62))
    cap=U.annotation_pose(403)
    seam('comment pin',(cap[0],cap[1]-41*cap[2]),C.latch(567))
    seam('file link',(U.FILE_START,U.NOTE_Y),(lerp(U.FILE_START,C.R0-10,sweep(567,568,631,.063,.14)),U.NOTE_Y))
    for i,name in enumerate((C.WEST,C.EAST)):
        seam('name goes to '+name,C.bridge(655,i)[:2],(C.R_NAME,C.rline(1 if i==0 else 3,655)))
    seam('insertion',C.latch(679),(C.GUTTER,C.MIDDLE))
    for j,w in enumerate((C.WEST,C.NAME,C.EAST)):
        start=(C.R_NAME+C.RX*len(w)*.5,C.rline(j+1,717),C.RS)
        seam('departure of '+w,start,B.position(717,j))
        station=((B.WEST_X,B.BAY_X,B.EAST_X)[j],B.LOWER if j==1 else B.UPPER,B.SCHEMATIC)
        seam('platform at '+w,B.position(B.SPLIT,j),station)
        if j<2:
            target=(C.T_WEST if j==0 else C.T_HARBOR)+C.TW*len(w)*.5
            seam('assertion literal '+w,B.position(852,j),(target,C.TY+C.TH*(j+1),C.TS))
    seam('station becomes operator',B.DOT_B,T.OPERATOR)
    _,_,left,_,_=T.track_figure(922)
    seam('punctuation underline',(left,C.CHECK_START+C.TS*.59+(T.OPERATOR[1]-C.CHECK_START-C.TS*.59)*pulse(922,913,9,9)),T.OPERATOR)
    seam('arrival on the test',(T.progress(1032),T.track_figure(1032)[4]),(T.TARGET_X,T.TARGET_Y))
    _,cx,cy,z=T.lay(1164)
    q=bay.measures(0)[1]
    p=q.getPosTan(bay.pts(0))[0]
    seam('preview replay',((T.APP_X+1920)*.5,659.-48*2.62),(cx+z*p.x(),cy+z*p.y()))
    _,cx,cy,z=T.lay(1536)
    v=V.shot(1536)
    for point in (bay.WEST,(0,35),bay.EAST):
        x,y=point
        seam('flat map '+str(x),(cx+z*x,cy+z*y),H.project(v,(x,y,0.)))
    loc=[]
    slips=[]
    separation=[]
    for f in range(1535,2091):
        now=V.shot(f);d=V.distance(f);z=V.rising_track(f)
        points=H.cars(d)
        p0=H.where(d)
        point=H.project(now,(*p0[:2],z))
        loc.append(point)
        if 1576<=f<=1665:
            M=H.projections(now)
            p=bay.measures(1)[1].getPosTan(bay.pts(1)+d)[0]
            m=projected_point(M,p.x(),p.y(),z)
            slips.append([f,gap(m,point)])
        for p,q in it.pairwise(points):
            def tip(px,s):
                return (px[0]+s*H.WHEELBASE*.5*cos(px[3]),px[1]+s*H.WHEELBASE*.5*sin(px[3]),px[2])
            a=H.project(now,tip(p,1));b=H.project(now,tip(q,-1))
            separation.append((f,gap(a,b)))
    velocities=np.diff(np.asarray(loc),axis=0)
    acceleration=np.linalg.norm(np.diff(velocities,axis=0),axis=1)
    speed=np.linalg.norm(velocities,axis=1)
    stats=dict(peak_velocity=float(speed.max()),peak_acceleration=float(acceleration.max()),
               train_handoff_slip=max(slips,key=lambda j:j[1]),maximum_coupler_gap=max(separation,key=lambda j:j[1]))
    report['miniature']=stats
    print('miniature',stats)
    a,b,l,d,e,r=D.sails(D.FOLD)
    t=(D.FOLD-1683)/60
    x,y,z,r0,s0,_=H.sail_traffic(t)[0]
    mast=H.project(V.shot(D.FOLD),(x+s0*(.05*cos(r0)-.1*sin(r0)),y+s0*(.05*sin(r0)+.1*cos(r0)),z+s0*15.1))
    seam('sail mast',mast,a)
    seam('rail perspective',D.rail_pose(D.MATCH),D.rolling(D.MATCH))
    seam('rail velocity',
         np.subtract(D.rail_pose(D.MATCH),D.rail_pose(D.MATCH-.05))/.05,
         np.subtract(D.rolling(D.MATCH+.05),D.rolling(D.MATCH))/.05,.1)
    def coverage(f):
        p=np.asarray(D.sails(f)[:3],dtype='f4')
        screen=np.array([[0,0],[1920,0],[1920,1080],[0,1080]],dtype='f4')
        cover,_=cv.intersectConvexConvex(p,screen)
        return float(cover)/(1920*1080)
    cover={str(f):round(coverage(f),5) for f in (2064,2072,2076,2081,2086,2087,2087.99)}
    print('sail coverage',cover);report['sail coverage']=cover
    seam('last track stop',E.line_handle(2526),(E.END_X,E.END_Y))
    seam('sun',bezier((E.END_X,E.END_Y),(E.END_X+55,369),(1010,351),(960.,540.-61*1.09),sm(2592,2533,2592)),(960,540-61*(218/200)))
    a,b,d,u,v=S.datum()
    seam('terminal rail',(d[0]+(u[0]-d[0])+(v[0]-u[0]),d[1]),v)
    fpath=P/'proof'/'registration.json'
    fpath.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report
if __name__=='__main__':inspect()

