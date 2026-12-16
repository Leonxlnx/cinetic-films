"""Taro, our ink and gouache kite runner. Art coordinates in the dog's local frame."""
from brush import *
PAPER=0xFFFEF3
NOIR=0x141619
FAWN=0xF9B947
SHADE=0xE2E0D2
RUST=0xE64530

def coat(c):
    outer="""M -160 -12 C -149 -67 -108 -64 -62 -59 Q 28 -47 68 -94
        L 116 -133 L 178 -78 Q 166 -49 158 -44 L 169 -57 Q 157 -24 142 -14
        C 137 49 69 84 19 63 Q -46 41 -90 62 C -128 74 -176 45 -160 -12Z"""
    print_path(c,outer,PAPER,NOIR,6)
    saddle="""M -159 13 C -169 -31 -140 -69 -78 -61 Q 8 -48 60 -87 L 117 -136 L 138 -97
        C 122 -49 115 18 42 17 Q 11 19 24 -7
        C -3 25 -11 2 -34 -3 Q -57 -6 -76 28 L -69 12 Q -98 42 -123 16 Q -159 -12 -159 13Z"""
    daub(c,saddle,NOIR)
    speckle(c,saddle,(-160,-65,112,24),245,0x413E39,1.3)
    daub(c,"M -151 18 Q -105 14 -111 41 Q -129 64 -151 18Z",NOIR)
    for X,Y,R in [(-40,19,4),(-26,12,2.4),(-39,30,1.9),(5,26,2.8),(-50,23,1.2),(37,33,3.8),(43,27,1.8)]:
        oval(c,X,Y,R*1.1,R,NOIR)
    nib(c,'M 82 -45 Q 81 -18 98 -1 M 94 -40 Q 97 -26 105 -19 M 76 -27 L 80 -20',2.4,PAPER)
    nib(c,'M -80 -47 Q -61 -48 -42 -42 M -111 -45 L -94 -48',2.4,PAPER)
    nib(c,'M 54 49 L 43 58 M 57 54 L 49 61 M 60 59 L 52 66',2.,NOIR)

def flag(c):
    print_path(c,'M -2 -5 Q -41 -36 -104 -23 Q -135 -20 -159 -49 C -166 -16 -123 3 -109 2 L -137 9 C -88 31 -48 -13 -10 12Z',RUST,NOIR,4)
    nib(c,'M -19 -1 Q -67 -23 -111 -8',3,NOIR)
    print_path(c,'M -4 -3 C -57 -70 -80 -32 -96 -84 Q -131 -50 -84 -26 Q -43 -21 -11 8Z',PERSIMMON,NOIR,4)
    daub(c,'M -38 -28 Q -64 -44 -96 -48 Q -77 -43 -79 -37Z',PAPER)
    daub(c,'M -22 -12 Q -49 -26 -51 -22 L -21 -4Z',NOIR)

def collar(c):
    print_path(c,'M 60 -94 Q 97 -65 151 -37 Q 153 -29 146 -16 Q 95 -29 51 -76Z',PERSIMMON,NOIR,4.)
    daub(c,'M 62 -87 L 66 -84 L 59 -73 L 55 -75Z M 75 -78 L 79 -76 L 72 -62 L 68 -66Z',PAPER)
    print_path(c,'M 42 -96 Q 58 -107 71 -94 Q 73 -75 59 -71 L 41 -81Z',PERSIMMON,NOIR,3.5)
    nib(c,'M 49 -89 L 61 -80 M 55 -93 L 64 -88',2.,NOIR)
    disk(c,138,-24,5.5,NOIR);disk(c,138,-24,2.1,PAPER)

def tag(c):
    nib(c,'M 0 0 Q 3 8 0 16',3.,NOIR)
    disk(c,0,20,13,NOIR)
    disk(c,0,20,10,SUN)
    nib(c,'M -5 16 L -2 14',2.4,PAPER)
    nib(c,'M 0 20 L 1 31',2.5,NOIR)
    disk(c,0,23,2.8,NOIR)

def head(c):
    face="""M -51 -35 Q -49 -68 -8 -84 C 20 -93 51 -82 65 -52 Q 75 -48 95 -50
        Q 132 -57 146 -42 Q 154 -8 113 12 L 90 23 Q 72 49 42 46 L 24 48 Q -12 54 -39 31Z"""
    print_path(c,face,PAPER,NOIR,5.8)
    black="""M -62 12 Q -65 -64 -27 -78 Q -10 -87 2 -87 L -11 -99 Q 7 -102 23 -83 Q 28 -91 24 -100 Q 39 -96 39 -78 Q 46 -80 49 -88 Q 55 -80 49 -68 C 24 -72 22 -41 18 -15 Q 14 29 -15 45 Q -30 47 -45 39Z"""
    daub(c,black,NOIR)
    cheek="""M 21 -34 Q 28 -72 52 -57 Q 75 -35 42 -12 Q 17 -8 21 -34Z"""
    daub(c,cheek,FAWN)
    daub(c,'M -5 -64 Q 19 -81 14 -52 Q -4 -47 -5 -64Z',FAWN)
    nib(c,'M 27 -61 Q 34 -71 44 -67',4.,NOIR)
    nib(c,'M 57 -62 Q 63 -66 66 -61',3.3,NOIR)
    daub(c,'M 115 -55 C 125 -69 153 -69 157 -52 Q 159 -30 137 -26 Q 122 -25 115 -55Z',NOIR)
    oval(c,134,-55,8,2.6,PAPER,-8)
    oval(c,143,-43,3.8,2.7,0x494543,-33)
    # Smile under a separate layer for the string in his mouth.
    daub(c,'M 60 -1 Q 74 18 123 -2 Q 115 22 75 29 Q 56 26 60 -1Z',NOIR)
    nib(c,'M 53 5 Q 56 -4 66 -6 M 79 9 Q 111 10 126 -7',3.8,NOIR)
    for x,y,r in [(94,-27,2.7),(109,-24,2.3),(103,-15,2.1),(83,-17,1.6),(93,-7,1.8),(81,-31,1.4)]:
        disk(c,x,y,r,NOIR)
    nib(c,'M 16 28 L 23 19 M 22 30 L 28 24 M 29 32 L 32 27',1.8,NOIR)

def ear(c):
    d="""M 7 -7 C -17 -34 -28 -34 -78 -19 Q -120 -8 -163 -25 C -171 20 -125 60 -83 47 L -100 56 Q -60 65 -33 36 Q 1 42 7 -7Z"""
    daub(c,d,NOIR)
    speckle(c,d,(-156,-20,0,60),185,0x46423C,1.15)
    nib(c,'M -67 31 Q -35 40 -16 7 M -33 17 L -27 12 M -92 -4 Q -118 2 -143 -8',2.2,PAPER)
    daub(c,'M -53 -21 Q -25 -32 -11 -17 Q -24 -20 -53 -21Z',0x342E2C)
def eyes(c):
    oval(c,46,-37,6.6,11.8,NOIR,5)
    oval(c,48,-42,2.2,2.8,PAPER)
    oval(c,67,-46,3.6,7.1,NOIR,-13)

def tail(c):
    d="M 1 -21 Q -52 -13 -77 -92 C -97 -126 -127 -126 -119 -77 Q -102 12 0 19Z"
    print_path(c,d,PAPER,NOIR,5.4)
    daub(c,'M 1 -21 Q -49 -14 -65 -65 L -60 -46 L -98 -68 L -88 -55 Q -95 -54 -100 -55 Q -85 -6 0 20Z',NOIR)
    nib(c,'M -85 -71 L -86 -81 M -91 -78 L -94 -88',2.,NOIR)

# Keyframe curves sampled periodically with a C1 Catmull-Rom interpolator.
FORE=v((226,76,-16),(222,123,3),(167,155,8),(74,140,11),(-11,96,44),(33,68,82),(123,107,48),(179,83,2))
REAR=v((-260,68,-31),(-203,106,-59),(-95,109,-82),(-1,103,-19),(23,143,3),(-52,157,6),(-146,124,3),(-228,87,-23))
def cycle(k,t):
    t=(t%1)*len(k)
    j=int(t);u=t-j
    a,b,c,d=[k[i%len(k)] for i in [j-1,j,j+1,j+2]]
    return b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*b-3*c+d-a)))

def toe_x(q,tilt):
    a=radians(tilt)
    angle=a+radians(float(q[2]))
    return q[0]*cos(a)-q[1]*sin(a)+8.*cos(angle)-15.*sin(angle)

def plant(spec,phase,tilt,travel,far):
    # The ink pose comes from the authored run cycle. Near touchdown, let the
    # planted toe move precisely at the speed of the grass beneath the puppet.
    source=cycle(spec,phase)
    if travel is None:return source
    pivot=.276 if spec is FORE else .606
    u=((phase-pivot+.5)%1.)-.5
    strength=1.-ramp(abs(u),.119 if isinstance(travel,tuple) else .099,.185)
    if strength<.001:return source
    a=radians(tilt)
    if isinstance(travel,tuple):
        target=travel[(0 if spec is FORE else 2)+int(far)]
    else:
        target=toe_x(cycle(spec,pivot),tilt)-u*travel
    dx=(target-toe_x(source,tilt))*strength
    return source+v(dx*cos(a),-dx*sin(a),0.)
FAR_LAG=.152
@lru_cache(maxsize=256)
def stride_point(fore,far,phase,tilt,travel):
    # The far legs trail by just over a seventh of a stride. Keep both pairs
    # distinct in silhouette as the paws pass one another in projection.
    p=(phase-(FAR_LAG if far else 0.))%1.
    toe=plant(FORE if fore else REAR,p,tilt,travel,far)
    if not far:return toe
    pivot=.276 if fore else .606
    outside=ramp(abs((p-pivot+.5)%1.-.5),.084,.178)
    lift=(18.+(0. if fore else 24.*pulse((p-.908+.5)%1.-.5,0.,.119)))*outside
    dx=-13. if fore else 13.
    dy=2.-lift
    if fore:
        dy+=35.*pulse((p-.838+.5)%1.-.5,0.,.079)
    a=radians(tilt)
    return toe+v(dx*cos(a)+dy*sin(a),dy*cos(a)-dx*sin(a),0.)
def limb(c,j,phase,stride=1.,tilt=0.,travel=None,suspend=0.):
    fore=j<2;far=j%2==1
    x,y,angle=stride_point(fore,far,phase,tilt,travel)
    x=float(x);y=float(y);angle=float(angle)
    if far and suspend:
        # A silhouette pose for the suspended instant at the apex. The
        # trailing pair still returns to the planted cycle before touchdown.
        x+=(-24. if fore else 24.)*suspend
        y+=(39. if fore else 56.)*suspend
        angle+=(15. if fore else -8.)*suspend
    root=v(88 if fore else -107,10 if fore else 4)
    if far:root[0]+=12
    x=mix(root[0]+(-20 if far else 15),x,stride)
    y=mix(165.,y,stride)
    angle*=stride
    end=v(x,y)
    axis=unit(end-root)
    length=np.linalg.norm(end-root)
    n=v(-axis[1],axis[0])*(1 if fore else -1)
    bend=min(60,float(sqrt(max(12.,97**2-(length*.5)**2))))
    elbow=mix(root,end,.5)+n*bend
    reaching=ramp(x,108.,220.) if fore else 0.
    wrist=end-v(9.+11.*reaching,19.-11.*reaching)+n*4
    if not fore:
        elbow=mix(root,end,.30)+n*bend
        wrist=mix(root,end,.7)-n*bend*.45
    elbow=mix(mix(root,end,.45),elbow,max(.2,stride))
    rads=(29. if fore else 36.,18. if fore else 22.,12.5,12.)
    joints=np.stack([root,elbow,wrist,end],0)
    tangent=unit(np.gradient(joints,axis=0))
    sides=np.stack([tangent[:,1],-tangent[:,0]],1)*v(*rads)[:,None]
    p,q=joints+sides,joints-sides
    X,Y=end
    d=sk.Path().moveTo(*p[0]).quadTo(*p[1],*mix(p[1],p[2],.54)).quadTo(*p[2],*p[3])
    d.lineTo(*q[3]).quadTo(*q[2],*mix(q[2],q[1],.54)).quadTo(*q[1],*q[0])
    d.quadTo(*(root-v(0,55)),*p[0]).close()
    fill=SHADE if far else PAPER
    palm=sk.Path(trace('M -13 -3 Q -12 -13 -4 -9 C 21 -12 30 -1 28 11 Q 27 16 19 16 L -6 16 Q -17 13 -13 -3Z'))
    rot=sk.Matrix.RotateDeg(angle)
    rot.postTranslate(float(X),float(Y))
    palm.transform(rot)
    hand=sk.Op(d,palm,sk.PathOp.kUnion_PathOp)
    print_path(c,hand,fill,NOIR,5.,.16)
    xf(c,X,Y,1,angle)
    nib(c,'M 13 14 Q 11 9 15 5 M 20 14 Q 19 10 21 9',2.1,NOIR)
    c.restore()
    if not fore:
        oval(c,*(root*.4+elbow*.6),9,7,NOIR)
    else:
        oval(c,*(root*.6+elbow*.4),6,9,NOIR)
    if not far:
        # Open the limb toward the body so the drawing reads as one gesture.
        oval(c,root[0],root[1]-1,33 if fore else 40,29 if fore else 35,fill)
        if fore:nib(c,'M 69 -8 Q 83 11 102 5',2.6,NOIR)
        else:
            oval(c,-106,-8,24,18,NOIR,-17)
            oval(c,-84,8,6,5,NOIR)

def floor_offset(phase,angle,travel=None):
    """Project the four contact points into the inclined running frame."""
    a=radians(angle)
    pts=[stride_point(fore,far,phase,angle,travel) for fore in (True,False) for far in (False,True)]
    ys=sorted(p[0]*sin(a)+p[1]*cos(a)+8.*sin(a+radians(float(p[2])))+15.*cos(a+radians(float(p[2]))) for p in pts)
    # A small ease where supporting toes exchange the weight.
    foot=ys[-1]+max(0.,4.-(ys[-1]-ys[-2]))**2/16.
    f=(phase+.5)%1.-.5
    flight=86.*max(0.,1.-((f+.005)/.219)**2)**1.33
    flight+=18.*max(0.,1.-((abs(f)-.5)/.076)**2)**1.66
    return foot+flight
def run(s,t,x=0,y=0,z=0,size=1,angle=0,phase=None,stride=1.,gaze=0.,carry=True,floor=None,lock=1.,markers=None,travel=None,suspend=0.):
    phase=t*1.78 if phase is None else phase
    q=2*pi*phase
    lev=stride*(19*sin(q-.67)+4*cos(2*q+1.5))
    center=y+size*lev
    if floor is not None:center=mix(center,floor-size*floor_offset(phase,angle,travel),lock)
    with s.group(x,center,z,size,rz=angle):
        with s.group(-137,-16,-7,rz=15*sin(2*q+.55)+6*sin(8*t)):
            cut(s,'tail',(-126,-128,137,156),tail,0)
        for far in [True,False]:
            # Live legs. Each outline is generated at the shutter sample.
            def legs(c):
                for i in [0,2]:limb(c,i+(1 if far else 0),phase,stride,angle,travel,suspend)
            cut(s,'legs-'+str(far),(-300,-42,600,245),legs,-3 if far else 2,scale=2. if s.high else 1.,refresh=True)
        with s.group(53,-85,-5,rz=8*cos(q+1)-4):
            cut(s,'scarf',(-167,-92,186,115),flag,0)
            if markers is not None:markers['pennant']=s.point(-157,-46,-1)
        cut(s,'body',(-173,-140,369,225),coat,0,scale=3. if s.high else 2.)
        cut(s,'collar',(29,-111,143,110),collar,6)
        with s.group(138,-24,9,rz=31+26*sin(q-.54)):
            cut(s,'tag',(-17,-8,34,48),tag,0)
        with s.group(126,-92+9*stride*sin(q-.45),10,rz=-8+3*sin(q+1)+gaze):
            cut(s,'head',(-76,-108,244,170),head,0,scale=3. if s.high else 2.)
            blink=max(pulse(t%3.73,1.39,.049),pulse(t%4.17,3.45,.052))
            with s.group(47,-40,1,(1.,max(.08,1.-blink),1.)):
                cut(s,'eyes',(-12,-16,48,38),lambda c:(c.translate(-47,40),eyes(c)),1,scale=3. if s.high else 2.)
            with s.group(-23,-53,4,rz=-18+17*cos(q+.65)+7*cos(2*q)+18*stride):
                cut(s,'ear',(-175,-42,204,115),ear,0,scale=3. if s.high else 2.)
            mark=s.point(113,6,6)
            if markers is not None:markers['crown']=s.point(-22,-104,10)
            if not carry:
                with s.group(68,14,2,rz=25+18*cos(q)):
                    cut(s,'tongue',(-19,-8,39,47),lambda c:print_path(c,'M -9 0 C -12 34 12 39 11 0Z',PERSIMMON,NOIR,3),0)
            return mark

if __name__=='__main__':
    s=Press(800)
    for j in [0,1,2,3]:
        guard.budget(HERE)
        s.start();s.cam(0,-10,0,span=780,aperture=.6)
        s.card(None,0,0,-24,w=1400,h=800,color=0xFFDC61)
        run(s,j*.142)
        s.expose()
        cv.imwrite(str(HERE/'prev'/f'run{j}.png'),s.read()[:,:,::-1])
    s.release()

