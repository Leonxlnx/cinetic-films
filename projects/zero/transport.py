"""The second sentence becomes an actual control, one glyph at a time."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from stage import *
from motion import curve
from studio import FULL,FULL_BOX,SCALE,DETAIL,DETAIL_Z,DETAIL_BOX,before_edit,edited_pose,revised_phase,overlay
from controls import inspector
from opening import SIZE,WEIGHT,TRACK,TYPE,line_center,measure,at
from site_art import grip,slider,shade
from pack import pose_for

SENTENCE='Bud to bloom'
X,Y=line_center(SENTENCE)
LEFT=X
RIGHT=X+at(SENTENCE,'bloom')
T=X+at(SENTENCE,'to')
O=X+at(SENTENCE,'o bloom')
OL,OT,OR,OB=measure('o')
OSC=(O+(OL+OR)*.5,Y+SIZE*.346+(OT+OB)*.5)
# Match the contact at 21% across the cut into the wider preview.
# The track moves beneath the grip while the iris reveals the revision.
FOOT_Z=2.25
CONTACT=FULL_BOX[0]+SCALE*FULL.dot(.21)
LANDING=FULL_BOX[1]+SCALE*FULL.base
FOOT_BOX=(CONTACT-FULL.dot(.21)*FOOT_Z,LANDING-FULL.base*FOOT_Z,FULL.w*FOOT_Z,FULL.h*FOOT_Z)
REGISTER=FOOT_BOX[0]+FOOT_BOX[2]*.5-960.
assert FOOT_BOX[0]<0. and FOOT_BOX[1]<0.
def register(f):
    return curve(f,(1316.,0.),(1328.,.21),(1346.,.93),(1358.,1.))*REGISTER
START=960.-.5*FULL.rail*FOOT_Z
END=1920.-START
A=960.-FULL.icon_distance*FOOT_Z
B=1920.-A
KNOB=FULL.knob*FOOT_Z
ICON=28.*FOOT_Z

def weft(f):
    return revised_phase(f)

def mechanism(f):
    # The t crossbar stretches in both directions. The counter of the o
    # closes, preserving the width that becomes the pink handle.
    opening=curve(f,(1270.,0.),(1288.,.128),(1306.,.749),(1325.,1.))
    burnish=smooth(1314.,1331.,f)
    y=curve(f,(1287.,OSC[1]),(1308.,547.),(1321.,607.),(1331.,742.),(1344.,894.),(1358.,LANDING))
    x=curve(f,(1280.,OSC[0]),(1297.,OSC[0]+15.),(1316.,924.),(1332.,872.),(1353.,START+REGISTER),(1365.,START+REGISTER))
    x+=FULL.rail*FOOT_Z*weft(f)
    radius=interp((OR-OL)*.49,KNOB*.5,smooth(1292.,1330.,f))
    return opening,burnish,x,y,radius

def reduces(f,p,left):
    # The two endpoint drawings take the physical size of the live icons.
    # Their stems stay pinned just outside the arriving words.
    p.develop=(0.,0.,0.,.001)
    if f<1270.:return p
    settle=curve(f,(1270.,0.),(1288.,.057),(1299.,.296),(1309.,.861),(1316.,1.))
    scale=curve(f,(1270.,1.),(1283.,.951),(1298.,.556),(1308.,.21),(1316.,.076 if left else .095))
    p.develop=(0.,0.,0.,.001+settle)
    if f>=1273.5:p.matte=1.
    p.target=interp(p.target,.411 if left else .269,settle)
    envelope=mechanism(f)
    dx=A if left else B-960.
    p.cx=interp(p.cx,dx/960.,settle)
    p.cy=interp(p.cy,envelope[3]/1080.,settle)
    p.field/=scale
    p.aperture*=scale
    p.elev=interp(p.elev,.44 if left else .613,settle)
    return p

def print_left(f,variant='A'):
    intro=smooth(1207.,1238.,f)
    leave=1.-smooth(1271.,1308.,f) if variant=='B' else 1.
    p=Pose(open=.106+.066*smooth(1226.,1290.,f),yaw=-.33+.003*(f-1192.),
           elev=.478,time=(f-1192.)/60.,field=1.003,target=.342,cy=.464,cx=.382,
           paper=1.,ink=(0.,0.,1.,.0002+1.116*min(intro,leave)),aperture=1.3)
    return p if variant=='B' else reduces(f,p,True)

def print_right(f,variant='A'):
    p=before_edit(f,DETAIL)
    repose=curve(f,(1214.,0.),(1229.,.483),(1245.,.879),(1268.,1.))
    x,y,w,h=DETAIL_BOX
    p.field=interp(p.field*1080./h,2.139,repose)
    p.cx=interp((x+w*.5-960.)/960.,.622,repose)
    p.cy=interp((y+h*p.cy)/1080.,.455,repose)
    p.elev=interp(p.elev,.721,repose)
    p.paper=1.
    leave=1.-smooth(1279.,1317.,f) if variant=='B' else 1.
    p.ink=(0.,0.,1.,1.116*leave+.0002)
    return p if variant=='B' else reduces(f,p,False)

def illustrations(stage):
    f=stage.f;c=stage.c
    if stage.frame<1214:
        p=before_edit(f,DETAIL)
        p.paper=smooth(1192.,1211.,f)
        p.ink=(0.,0.,smooth(1196.,1212.,f),0.)
        amount=1.-smooth(1192.,1207.,f)
        p.dusk=amount
        stage.specimen(p,DETAIL_BOX)
        if amount>.002:
            with move(c,0,0,DETAIL_Z,alpha=amount,bounds=rect(0,0,320.*DETAIL_Z,1080.)):
                inspector(c,1189.,1080./DETAIL_Z)
            overlay(c,DETAIL_BOX,DETAIL,1.,show=amount,chosen=amount,tools=amount)
    else:
        right=lambda t:print_right(t)
        stage.specimen(right(f),(960.,0.,960.,1080.),path=right)
    if f>=1205.:
        left=lambda t:print_left(t)
        stage.specimen(left(f),(0.,0.,960.,1080.),path=left)

def iris_size(f):
    return curve(f,(1316.,21.,.39),(1324.,136.),(1332.,644.),(1340.,1425.),(1348.,1900.))

def curtain(stage,f):
    if stage.variant=="B" and f<1337.:return
    if f<1315.5:return
    c=stage.c
    active=stage.variant!='B' and f<1348.
    p=edited_pose(f)
    if active:
        # The mask has a separate eleven-slice analytic exposure in the
        # compositor. The central 3D sample is shared by the sharp lettering.
        k=float(stage.frame)
        left=mechanism(k-.125)
        right=mechanism(k+.125)
        cx,cy=mechanism(k)[2:4]
        p.iris=(cx,cy,iris_size(k),.252)
        p.orbit=((right[2]-left[2])*4.,(right[3]-left[3])*4.,
                 (iris_size(k+.125)-iris_size(k-.125))*4.,k)
    p.dusk=1.
    stage.specimen(p,FOOT_BOX,path=edited_pose if not active else None)

@cache(1)
def ligature():
    """Recover both real Geist contours and their moving tangent handles."""
    shape,_,em=shaping('o',WEIGHT,TRACK,False)
    box=shape.computeTightBounds()
    cx=(box.left()+box.right())*.5;cy=(box.top()+box.bottom())*.5
    def point(p):return (p.x()-cx)*SIZE/em,(p.y()-cy)*SIZE/em
    def normalized(q):
        n=math.hypot(*q)
        return q[0]/n,q[1]/n
    rings=[]
    begin=True
    for _,points in shape:
        if len(points)==1:
            begin=True
            continue
        if begin:
            rings.append([])
            begin=False
        a,b,d=map(point,points)
        A=normalized(a);D0=normalized(d)
        # Intersect two tangents. The quadratic keeps the original
        # counter winding and rounds exactly into a circular outline.
        denominator=1.+A[0]*D0[0]+A[1]*D0[1]
        B0=((A[0]+D0[0])/denominator,(A[1]+D0[1])/denominator)
        rings[-1].append((a,b,d,A,B0,D0))
    assert len(rings)==2
    shape,_,em=shaping('t',WEIGHT,TRACK,False)
    stem=sk.Path()
    bars=[]
    seen=0
    for _,pts in shape:
        if len(pts)==1:
            seen+=1
            if seen==1:stem.moveTo(pts[0].x(),pts[0].y())
            elif seen==2:stem.close()
            continue
        if seen>1:
            bars.append((pts[-1].x(),pts[-1].y()))
        elif len(pts)==2:stem.lineTo(pts[1].x(),pts[1].y())
        elif len(pts)==3:stem.quadTo(pts[1].x(),pts[1].y(),pts[2].x(),pts[2].y())
    x,y=zip(*bars)
    return stem,em,(min(x),max(x),min(y),max(y)),rings

def draw_counter(c,f,x,y,r):
    u=smooth(1279.,1297.,f)
    if u<.0001:
        label(c,'o',O+x-OSC[0],Y+y-OSC[1],SIZE,TYPE,WEIGHT,TRACK,0)
        return
    outer=sk.Path()
    inner=max(.0,r-interp(7.43,r,smooth(1294.,1316.,f)))
    for which,ring in enumerate(ligature()[-1]):
        d=inner if which else r
        if d<.016:continue
        def tween(a,b):return x+interp(a[0],d*b[0],u),y+interp(a[1],d*b[1],u)
        for j,(a,b,q,A,B,Q) in enumerate(ring):
            if j==0:outer.moveTo(*tween(a,A))
            outer.quadTo(*tween(b,B),*tween(q,Q))
        outer.close()
    c.drawPath(outer,pen(TYPE))

def iris_contacts(x,f,variant):
    """Two intersections of the actual aperture with the crossbar."""
    if f<1315.5 or variant=='B' and f<1336.5:return x,x
    if f>=1348. or variant=='B':return -2.,1922.
    shift=.0142*math.cos(f*.102)-.0065*math.sin(f*.133)
    radius=iris_size(f)
    return x-radius*(1.-shift),x+radius*(1.+shift)

def crossbar(c,f,x,y,r,polish,variant):
    stem,em,bar,_=ligature()
    left,right,top,bottom=bar
    center=(top+bottom)*.5
    bar0=Y+SIZE*(.346+center/em)
    height=(bottom-top)*SIZE/em
    shrink=smooth(1280.,1299.,f)
    ybar=interp(bar0,y,shrink)
    if shrink<.998:
        c.save()
        c.translate(T,ybar)
        c.scale(SIZE/em,SIZE/em*(1.-shrink))
        c.translate(0.,-center)
        c.drawPath(stem,pen(TYPE))
        c.restore()
    extent=curve(f,(1284.,0.),(1295.,.187),(1308.,.765),(1321.,1.))
    thick=interp(height,3.*FOOT_Z,extent)
    origin=interp(T+left*SIZE/em,START-.5*thick,extent)+register(f)
    stop=interp(T+right*SIZE/em,END+.5*thick,extent)+register(f)
    with move(c):
        if f<1312.:cut(c,x-r+.5,y-r-.2,2.*r-1.,2.*r+.4,r,minus=True)
        radius=smooth(1284.,1294.,f)*.5*thick
        # Outside the iris the line is still ink on paper. Reverse only
        # the portion already on the pond. Keep both sides legible.
        left,right=iris_contacts(x,f,variant)
        def rail(ink,a):
            panel(c,origin,ybar-.5*thick,stop-origin,thick,ink,radius,a)
        if left>origin or right<stop:
            with move(c):
                if left<right:cut(c,left,ybar-thick,right-left,2.*thick,minus=True)
                rail(blend(TYPE,BARK,polish),1.-.42*polish)
        if left<right:
            with move(c):
                cut(c,left,ybar-thick,right-left,2.*thick)
                rail(blend(TYPE,MIST,polish),1.-.68*polish)

def phrasing(c,f,variant='A'):
    roll=curve(f,(1211.,0.),(1220.,.552),(1237.,1.))
    spacing,polish,x,y,r=mechanism(f)
    if f<1211.:return
    if f<1274.:
        # A controlled word group. This is the readable plate.
        for anchor,word,start in [(LEFT,"Bud",1215.),(T,"to",1219.),(RIGHT,"bloom",1223.)]:
            a=smooth(start,start+12.,f)
            delta=17.*(1.-a)*(1. if anchor<T else -1.)
            label(c,word,anchor+delta,Y,SIZE,TYPE,WEIGHT,TRACK,0,a)
        return
    for anchor,word,dest,delay,key in [(LEFT,"Bud",A,0.,'BUD'),(RIGHT,"bloom",B,3.,'OPEN')]:
        l,t,rgt,bt=measure(word)
        initial=anchor+(l+rgt)*.5
        now=interp(initial,dest,spacing)
        center=Y+SIZE*.346+(t+bt)*.5+y-OSC[1]
        if f<1315.5:
            # The words are real ink under the moving foreground mattes.
            # Register their centers on the shrinking printed specimens.
            left=key=='BUD'
            position=print_left(f).cx*960.-19. if left else 960.+print_right(f).cx*960.
            retract=smooth(1291.+.47*delay,1305.+.47*delay,f)
            now=interp(now,position,retract)
            shrink=smooth(1288.+.57*delay,1306.+.57*delay,f)
            shown=1.-smooth(1301.+.36*delay,1306.+.36*delay,f)
            if shown>.002:
                with move(c,now,center,1.-shrink*.469):
                    label(c,word,-(l+rgt)*.5,-(t+bt)*.5-SIZE*.346,SIZE,TYPE,WEIGHT,TRACK,0,shown)
        else:
            dest+=register(f)
            l,rim=iris_contacts(x,f,variant)
            arrived=min(dest-l,rim-dest)
            passed=smooth(-15.,34.,arrived)
            tone=blend(BARK,ROSE if key=='OPEN' else MIST,passed)
            stamp(c,key,dest,y,ICON*interp(.9,1.,land(1316.,1335.,f)),tone)
    crossbar(c,f,x,y,r,polish,variant)
    if f<1315.5:draw_counter(c,f,x,y,r)
    else:
        circle(c,x,y,r,blend(TYPE,ROSE,polish))
        grip(c,x,y,2.*r,0.,0.,polish,smooth(1321.,1338.,f))

def draw(stage):
    c=stage.c;f=stage.f
    occlude=1274<=stage.frame<1316
    if stage.frame<1316 and not occlude:illustrations(stage)
    curtain(stage,f)
    if stage.frame<1358:
        y=mechanism(f)[3]
        group=rect(209.,y-84.,1502.,168.) if f<1315.5 else rect(403.+register(f),y-66.,1114.,132.)
        samples=10 if 1289<=f<1305 else (6 if f>1279. else 3)
        stage.layer(group,lambda t:phrasing(c,t,stage.variant),samples)
        if occlude:illustrations(stage)
    else:
        with move(c,FOOT_BOX[0],FOOT_BOX[1],FOOT_Z):
            def rail_at(t):
                slider(c,FULL,weft(t),smooth(1357.,1365.,t),smooth(1360.,1366.,t),
                       number=smooth(1358.,1367.,t),value=weft(stage.frame))
            stage.layer(rect(302.,548.,516.,163.),rail_at)
    if stage.frame>=1341:
        def cursor_at(t):
            _,_,x,y,r=mechanism(t)
            ox=curve(t,(1341.,51.),(1352.,21.),(1364.,2.),(1416.,.0))
            oy=curve(t,(1341.,92.),(1355.,31.),(1365.,.8),(1416.,SCALE))
            mode='hand' if stage.frame>=1356 else 'arrow'
            return x+ox,y+oy,1.98,mode,smooth(1341.,1356.,t),smooth(1361.,1366.,t)
        stage.cursor(cursor_at)
