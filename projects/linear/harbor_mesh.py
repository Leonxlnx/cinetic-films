"""Hand-built miniature harbor geometry. Coordinate constants match the route replay."""
from inkline import *
from bay import measures,pts
import random as ran
from itertools import pairwise
from functools import lru_cache

@cache
def vec_color(s):
    k=rgb(s)
    return (((k>>16)&255)/255.,((k>>8)&255)/255.,(k&255)/255.)
def unit(v):
    a,b,c=v;l=sqrt(a*a+b*b+c*c)
    if l<.00000001:return (0.,0.,1.)
    return (a/l,b/l,c/l)
def norm(a,b,c):
    x,y,z=b[0]-a[0],b[1]-a[1],b[2]-a[2]
    u,v,w=c[0]-a[0],c[1]-a[1],c[2]-a[2]
    return unit((y*w-v*z,z*u-w*x,x*v-u*y))
def midpoint(a,b):return tuple((u+v)*.5 for u,v in zip(a,b))
def plus(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def mul(v,k):return (v[0]*k,v[1]*k,v[2]*k)
def wrap_points(x,y,z,offsets,theta=0.):
    cs=cos(theta);sn=sin(theta)
    return [(x+dx*cs-dy*sn,y+dy*cs+dx*sn,z) for dx,dy in offsets]
def rect_points(x,y,z,w,d,theta=0.):
    a=w*.5;b=d*.5
    return wrap_points(x,y,z,[(-a,-b),(a,-b),(a,b),(-a,b)],theta)
def lift(v,h):return [(x,y,z+h) for x,y,z in v]
def dim(s,p):
    return blend(s,'020713',p)
def pale(s,p):
    return blend(s,'FFFFF0',p)
SOLID=0;FACADE=1;GLASS=2;SEA=3;LIGHT=4;SIGN=5;SHINE=6;HUSH=7
class Mesh:
    """Static triangle buffers, with per-face UVs retained for windows and signage."""
    def __init__(self):
        self.v=[]
    def arr(self):
        return np.asarray(self.v,dtype='f4').reshape(-1,12)
    def tri(self,a,b,c,clr,n=None,k=SOLID):
        v=self.v
        col0=vec_color(clr);n=n or norm(a,b,c)
        v.append(a+n+col0+(0.,0.,k));v.append(b+n+col0+(1.,0.,k));v.append(c+n+col0+(1.,1.,k))
    def face(self,a,b,c,d,clr,n=None,k=SOLID,uv=(1.,1.),low=None):
        n=n or norm(a,b,c);w,h=uv
        col0=vec_color(clr);lo=vec_color(low) if low else col0
        A=a+n+lo+(0.,0.,k);B=b+n+lo+(w,0.,k);C=c+n+col0+(w,h,k);D=d+n+col0+(0.,h,k)
        self.v.extend((A,B,C,A,C,D))
    def strip(self,bottom,top,clr,k=SOLID,low=None):
        for i in range(len(bottom)):
            j=(i+1)%len(bottom)
            self.face(bottom[i],bottom[j],top[j],top[i],clr,k=k,low=low)
    def disk(self,pts_,clr,up=True,k=SOLID):
        n=(0.,0.,1.) if up else (0.,0.,-1.)
        for i in range(1,len(pts_)-1):self.tri(pts_[0],pts_[i],pts_[i+1],clr,n,k)
    def brick(self,x,y,z,w,d,h,clr,theta=0.,k=SOLID,roof=None,shade=0.,base=False,uv=None):
        if h<0:z+=h;h=-h
        q=rect_points(x,y,z,w,d,theta);r=lift(q,h)
        if h:
            low=dim(clr,shade) if shade else None
            if uv:
                for i in range(4):
                    j=(i+1)%4
                    self.face(q[i],q[j],r[j],r[i],clr,k=k,low=low,uv=(uv[i%2],uv[-1]))
            else:self.strip(q,r,clr,k,low)
        self.face(*r,roof or clr,(0.,0.,1.),k if k!=FACADE else 0)
        if base:self.face(*q,dim(clr,.23),(0.,0.,-1.),SOLID)
    def cylinder(self,x,y,z,r,h,clr,sides=8,r2=None,k=SOLID,angle=0.,shade=0.):
        if r2 is None:r2=r
        bot=[];top=[]
        for i in range(sides):
            a=angle+i*2*pi/sides
            c=cos(a);s=sin(a)
            bot.append((x+c*r,y+s*r,z));top.append((x+c*r2,y+s*r2,z+h))
        self.strip(bot,top,clr,k,dim(clr,shade) if shade else None)
        if r2>0:self.disk(top,clr,k=k)
    def bar(self,p,q,width,clr,k=SOLID):
        x,y,z=p;dx,dy,dz=(q[0]-x,q[1]-y,q[2]-z)
        h=sqrt(dx*dx+dy*dy)
        if h<1e-6:
            self.brick(x,y,z,width,width,dz,clr,k=k)
            return
        ux=dx/h;uy=dy/h;angle=math.atan2(dz,h)
        side=(-uy*width*.5,ux*width*.5,0.)
        vertical=(-ux*sin(angle)*width*.5,-uy*sin(angle)*width*.5,cos(angle)*width*.5)
        def end(u):
            return [plus(u,plus(mul(side,s),mul(vertical,t))) for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        a=end(p);b=end(q)
        self.strip(a,b,clr,k)
    def rounded(self,x,y,z,w,d,h,rad,clr,k=SOLID,sides=5,topsize=.99):
        def loop(r,dx,dy,z):
            pts0=[]
            for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
                for i in range(sides):
                    t=(j+i/(sides-1))*pi/2.
                    pts0.append((x+(dx*.5-r)*sx+r*cos(t),y+(dy*.5-r)*sy+r*sin(t),z))
            return pts0
        q=loop(rad,w,d,z);r=loop(rad*topsize,w*topsize,d*topsize,z+h)
        self.strip(q,r,clr,k)
        self.disk(r,clr,k=k)
    def seed(self,x,y,z,a,b,h,clr,sides=7,n=4):
        prev=[]
        for j in range(n+1):
            t=-pi/2+pi*j/n;w=cos(t);zz=z+h*sin(t)
            q=[(x+a*w*cos(i*2*pi/sides),y+b*w*sin(i*2*pi/sides),zz) for i in range(sides)]
            if prev:
                for i in range(sides):
                    k=(i+1)%sides
                    if j==1:self.tri(prev[i],q[k],q[i],dim(clr,.16))
                    elif j==n:self.tri(prev[i],prev[k],q[k],pale(clr,.04))
                    else:self.face(prev[i],prev[k],q[k],q[i],clr)
            prev=q
    def transform(self,matrix,offset=(0,0,0)):
        a=self.arr()
        a[:,:3]=a[:,:3]@matrix.T+np.asarray(offset)
        a[:,3:6]=a[:,3:6]@matrix.T
        self.v=list(map(tuple,a.tolist()))

@cache
def railway_curve():
    _,ms,_=measures(1)
    return ms,pts(1)
def where(distance,side=0,z=0):
    ms,center=railway_curve()
    d=center+distance;u=max(0.,min(d,ms.getLength()))
    (x,y),(dx,dy)=ms.getPosTan(u)
    return x+(d-u)*dx-side*dy,y+(d-u)*dy+side*dx,z,math.atan2(dy,dx)
def wpoint(d,side,z):return where(d,side,z)[:3]
def extrude_curve(m,intervals,width,z,h,clr,sideoffset=0,base=True,rim=None):
    prev=None
    for d in intervals:
        p=wpoint(d,sideoffset-width/2,z)
        q=wpoint(d,sideoffset+width/2,z)
        r=(p[0],p[1],z+h)
        s=(q[0],q[1],z+h)
        if prev is not None:
            op,oq,or_,os=prev
            m.face(or_,r,s,os,rim or clr,(0.,0.,1.))
            m.face(op,p,r,or_,clr,low=dim(clr,.15));m.face(q,oq,os,s,clr,low=dim(clr,.15))
            if base:m.face(op,p,q,oq,clr,(0.,0.,-1.))
        prev=p,q,r,s
    return m

# Units match the map above. The viaduct sits at 11.6, the car underframe at 12.62.
TRACK_Z=12.62
PAPER='FBF6E8';PUTTY='D6C9B2';METAL='697585';STEEL='405467';BLUE='314F8A';SNOW='FFFAEA';RED='EA532D'
def rails():
    m=Mesh()
    knots=list(range(-579,582,3))
    extrude_curve(m,knots,10,8.35,2.4,'CEC5B3',rim='938D85')
    for s in (-1,1):
        extrude_curve(m,knots,.49,9.45,1.58,'F9F6EB',4.90*s)
        extrude_curve(m,knots,.40,8.47,.65,'36527B',4.93*s,False)
        extrude_curve(m,knots,.35,11.06,.40,'9B9E99',1.73*s,False,'E0DDD3')
        extrude_curve(m,knots,.18,12.33,.16,'AAB3B8',4.77*s,False)
    for d in range(-578,580,3):
        x,y,z,w=where(d,0,10.73)
        m.brick(x,y,z,.78,5.08,.38,'47555D',w)
    for d in range(-579,580,9):
        x,y,z,w=where(d,4.78,10.87)
        m.brick(x,y,z,.2,.26,1.56,'C4C8CB',w)
    for d in range(-572,574,26):
        x,y,z,w=where(d)
        m.brick(x,y,-1.2,3.8,5.51,2.77,'958D7F',w)
        m.brick(x,y,1.53,4.01,6.35,.67,'A89F8F',w)
        m.brick(x,y,2.1,2.95,4.86,5.42,'C3BAA7',w,shade=.24)
        m.brick(x,y,7.24,3.8,9.62,1.33,'E6DDC5',w)
        # A light catenary on the far edge. Leave an opening above the platform.
        if abs(d)<51:continue
        x,y,z,w=where(d,-4.78,10.95)
        m.brick(x,y,z,.36,.34,11.3,'455365',w)
        x,y,z,w=where(d,-2.36,21.82)
        m.brick(x,y,z,.27,5.67,.33,'65757E',w)
        m.bar(wpoint(d,-4.68,19.1),wpoint(d,-1.47,21.85),.2,'596979')
        if not (-78<d<0):
            for i in range(4):
                t=i/4;u=t+.25
                a=wpoint(d+26*t,.12,21.71-.38*sin(t*pi))
                b=wpoint(d+26*u,.12,21.71-.38*sin(u*pi));m.bar(a,b,.12,'2A3644')
    return m
def train_car(index=1):
    m=Mesh();front=index==1;rear=index==-1
    shell='FFFCEC';accent='FC5F38';glass='182E46';length=28.7;width=7.6
    m.rounded(0,0,.03,27.2,6.53,1.1,.78,'2E3948')
    for s in (-1,1):
        for x in (-9.8,-7.3,7.3,9.8):
            m.brick(x,2.44*s,-1.25,1.91,1.47,1.92,'293649')
            m.brick(x,3.22*s,-.74,1.24,.17,1.07,'586879')
    m.rounded(0,0,1.05,length,width,1.39,1.41,shell)
    m.rounded(0,0,2.36,length,width,.88,1.42,accent,k=SHINE)
    m.rounded(0,0,3.16,length,width,2.74,1.42,glass,k=GLASS,topsize=.993)
    m.rounded(0,0,5.82,length-.16,width-.08,.7,1.38,shell,topsize=.975)
    m.rounded(0,0,6.50,length-.67,width-.24,.51,1.33,'ECE8DE',topsize=.967)
    m.rounded(0,0,7,length-1.63,width-.56,.36,1.35,'F8F5ED',topsize=.958)
    for s in (-1,1):
        for x in (-11,-8.65,-5.80,-2.86,0,2.86,5.80,8.65,11):
            m.brick(x,s*3.794,3.2,.36,.11,2.67,'263C54')
        for x in (-7.15,7.15):
            m.brick(x,s*3.818,1.17,3.6,.18,4.87,'364459')
            for j in (-1,1):
                m.brick(x+.876*j,s*3.911,1.23,1.61,.12,4.68,'ECECE6')
                m.brick(x+.876*j,s*3.998,3.0,1.2,.088,2.45,'193C53',k=GLASS)
        m.brick(.0,s*3.809,5.91,23.2,.10,.29,'FC6541')
        # shell ventilation caps
        m.rounded(6*s,0,7.27,5.93,4.35,.56,.58,'D3D7D1',sides=3)
        m.rounded(6*s,0,7.76,4.63,3.52,.11,.58,'9EACB7',sides=3)
        for k in range(-3,4):
            m.brick(6*s+k*.55,0,7.86,.24,3.33,.07,'CFD6D7')
    m.rounded(0,0,7.29,3.04,3.72,.34,.52,'CAD2D9',sides=3)
    if index:
        # Raked wraparound cab and shallow lower spoiler.
        n=index
        m.rounded(14*n,0,1.35,2.03,6.65,1.31,.79,shell,topsize=.89)
        m.rounded(14*n,0,2.49,1.71,6.69,.67,.67,accent,topsize=.82)
        x1=14.75*n;x2=13.93*n
        m.face((x1,-2.61,3.08),(x1,2.61,3.08),(x2,2.41,6.01),(x2,-2.41,6.01),'132B3A',(n*.94,0,.26),GLASS)
        for s in (-1,1):
            m.brick(index*14.86,s*1.95,2.64,.18,1.23,.43,'FFFFEC' if front else 'FF372A',k=LIGHT)
        m.bar((x1+n*.03,0,3.08),(x2+n*.03,0,5.89),.22,glass)
        m.brick(index*14.29,0,6.12,.10,4.45,.42,'122D45')
        m.brick(index*14.38,0,6.22,.14,2.72,.24,'FFBC60',k=LIGHT)
    for n in (-1,1):
        if n==index:continue
        m.brick(15.08*n,0,1.2,2.15,5.66,4.59,'1F333E')
        for d in (14.56,15.17,15.79):
            m.brick(n*d,0,1.22,.26,6.02,4.86,'3B4B58')
    return m

def pine(m,x,y,h,c,wide=1,z=1.9):
    m.cylinder(x,y,z,.34,h*.42,'704D37',5,.29)
    m.seed(x,y,z+h*.66,h*.25*wide,h*.25*wide,h*.39,c,8,4)
def trees(m,rng,x,y,length,count=6,dy=0):
    for i in range(count):
        u=(i+rng.uniform(-.17,.17))/max(1,count-1)
        h=rng.uniform(8.7,13.2);xx=x+length*u;yy=y+dy*u
        pine(m,xx,yy,h,rng.choice(['51885D','8AA947','62A357','50874B','7CA644','B2BA55']),rng.uniform(.8,1.36))
def house(m,rng,x,y,w,d,h,c,roof='tiled',z=1.9):
    # Facade UVs follow real bays. The material shader adds mullions and blind variation.
    m.brick(x,y,z,w,d,h,c,k=FACADE,roof=dim(c,.15),shade=.18,uv=(max(2,round(w/4.55)),max(2,round(d/4.5)),max(2,round(h/4.7))))
    cornice='F5E9CE';apex=z+h
    m.brick(x,y,apex-.36,w+.46,d+.46,.67,cornice)
    if roof=='tiled':
        tiles=rng.choice(['CC6144','C84B34','E88557','397886','526B83','B85039','516A76'])
        p=rect_points(x,y,apex+.37,w+1.5,d+1.25)
        variety=.5+.5*math.sin(1.13*x+y*.65)
        rz=apex+.4+min(d,w)*(.22+.139*variety)
        hip=0 if variety<.3 else min(w*.216,d*.21)
        u=(x-w*.5-.75+hip,y,rz);v=(x+w*.5+.75-hip,y,rz)
        m.face(p[0],p[1],v,u,tiles);m.face(p[2],p[3],u,v,tiles)
        fringe=tiles if hip else pale(c,.2)
        m.tri(p[0],u,p[3],fringe,unit((-1,0,.8 if hip else 0)))
        m.tri(p[2],v,p[1],fringe,unit((1,0,.8 if hip else 0)))
        m.brick(x,y,rz-.28,w+1.53-2*hip,.61,.58,pale(tiles,.23))
        m.brick(x+w*.28,y-d*.11,rz-.85,1.48,1.38,2.67,'F4E6CA')
        m.brick(x+w*.28,y-d*.11,rz+1.77,1.84,1.74,.44,'8A725D')
        if .09<variety<.36:
            for dx in [-.29,0,.29]:
                m.brick(x+dx*w,y+d*.29,apex+.6,2.87,2.6,.59*(rz-apex),cornice,roof=dim(tiles,.46))
                m.brick(x+dx*w,y+d*.29+1.34,apex+.25*(rz-apex),1.68,.17,1.36,'364751',k=GLASS)
                m.brick(x+dx*w,y+d*.29,apex+.57+.59*(rz-apex),3.29,3.21,.34,dim(tiles,.37))
        elif variety>.59:
            m.bar(p[3],u,.29,pale(tiles,.21));m.bar(p[2],v,.29,pale(tiles,.21))
            for j in range(1,6):
                f=j/6.
                a=tuple(lerp(z0,z1,f) for z0,z1 in zip(p[3],u))
                b=tuple(lerp(z0,z1,f) for z0,z1 in zip(p[2],v))
                m.bar(a,b,.12,dim(tiles,.24))
    else:
        m.brick(x,y,apex+.31,w-.88,d-.88,.08,'C8C8BC')
        m.brick(x+.8,y-.9,apex+.37,w*.45,d*.47,1.96,pale(c,.16),roof='EAE8DC')
        m.brick(x-w*.22,y+d*.29,apex+.37,w*.27,d*.24,.88,'8F9DA1',roof='B8C6C7')
        if h>41 and rng.random()<.54:
            m.brick(x+.8,y-.9,apex+2.2,.38,.38,h*.14,STEEL)
    # Storefront canopy
    if h<30:
        color=rng.choice(['F5EADA','C85B3D','346F85','DFC661'])
        m.brick(x,y+d/2+.63,z+3.26,w*.82,1.6,.56,color)
        if rng.random()<.36:
            for i in range(5):m.brick(x+(i-2)*w*.15,y+d/2+.64,z+3.24,w*.074,1.65,.62,'FAF5E7')
        # Slender iron balconies on a subset of the waterfront houses.
        if y>-83 and int(abs(x)*.63)%3==0:
            for j in range(1,round(h/4.7)):
                a=z+j*h/round(h/4.7)+.63
                m.brick(x,y+d*.5+.78,a,w*.81,1.62,.26,'F8EBD4')
                m.brick(x,y+d*.5+1.56,a+1.27,w*.81,.12,.19,'425963')
                for u in range(12):
                    m.brick(x+(u/11.-.5)*w*.81,y+d*.5+1.56,a,.13,.13,1.28,'374754')
def harbor_station():
    m=Mesh()
    for x in (-40,-19,0,19,40):
        m.brick(x,25,1.8,3.1,7.3,9.61,'B7AF98')
        m.brick(x,25,10,4,10.8,1.46,'D6D0BC')
    m.brick(0,25.9,11.06,95,10,2.41,'E8DBBE',roof='D4C6AC')
    m.brick(0,30,13.48,94.7,.58,.047,'E4AD46')
    m.brick(0,25.2,13.48,94.7,.36,.05,'F8EDDA')
    # Station roof and steel supports behind the train, never obstructing the doors.
    for x in range(-42,45,14):
        m.brick(x,24.5,13.3,.7,.7,9.07,BLUE)
        m.bar((x,24.5,19),(x,29,21.98),.43,BLUE)
        m.bar((x,24.5,19),(x,20.2,22.64),.43,BLUE)
    m.brick(0,24,21.89,92.4,11.5,.87,'376591',roof='5F91A7')
    m.brick(0,29.88,21.82,92.56,.36,1.08,'FBE7C7')
    for x in range(-42,45,7):m.brick(x,24,22.7,.19,11.55,.18,'6CA0AE')
    for x in [-23,23]:
        m.brick(x,21,21.6,.48,.56,10.32,STEEL)
    m.brick(0,21,23.15,49,1.7,8.64,'F7F1DE',roof='E8E6D8')
    # This sign is a printed texture, with tight, measured text.
    m.face((-23.87,21.91,23.7),(23.87,21.91,23.7),(23.87,21.91,31.28),(-23.87,21.91,31.28),'354FA9',(0.,1.,0.),SIGN)
    # Neighboring platforms correspond to the existing stops on the replay.
    for x in (-184.,184.):
        y=-57
        for dx in [-17,-8,0,8,17]:
            m.brick(x+dx,y,1.76,2.95,6.12,9.7,'A6A39C')
            m.brick(x+dx,y,13.4,.51,.51,7.63,BLUE)
        m.brick(x,y,11.06,38,7.22,2.41,PUTTY,roof='D4C6AC')
        m.brick(x,y+3.03,13.46,38,.44,.066,'FDAD42')
        m.brick(x,y,20.72,38,8,.93,'366698',roof='6393A7')
        m.brick(x,y+3.84,20.72,38,.32,1.,PAPER)
        for i in range(-16,17,4):m.brick(x+i,y,21.64,.18,7.94,.17,'78A6AA')
    return m
def waterfront():
    m=Mesh()
    # Hand-authored contour sampled from the map's ferry terminal.
    edge=[(-540,44),(-341,44),(-321,21),(-254,43),(-213,48),(-165,13),(-139,9),(-115,22),(-109,39),(-90,52),(-55,67),(-27,68),(-18,70),(18,72),(58,67),(83,58),(112,40),(122,10),(144,-4),(160,4),(177,20),(229,49),(291,91),(421,102),(540,102)]
    for (x,y),(u,v) in pairwise(edge):
        m.face((x,-405,1.78),(u,-405,1.78),(u,v,1.78),(x,y,1.78),'DEDBCA',(0.,0.,1.))
        m.face((u,v,-2),(x,y,-2),(x,y,1.78),(u,v,1.78),'C5AC8B',(0.,1.,0.),low='827668')
        m.bar((x,y,1.72),(u,v,1.72),.87,'F7E3BE')
    outposts=[(-148,7,9,29,-5),(-173,14,9,24,-20),(-185,22,7,21,-24),(-199,33,8,20,-28),
            (-81,52,10,18,22),(-65,58,8,15,22),(-43,64,8,20,0),(-29,65,9,19,0),(-14,67,7,26,0),(12,68,11,28,0),
            (32,65,9,19,-7),(46,65,7,15,-7),(75,56,10,23,-19),(160,1,7,21,30),(175,14,8,23,30),(188,23,9,25,30),(204,32,8,23,30)]
    for x,y,w,d,deg in outposts:
        theta=radians(deg);xx=x-sin(theta)*d*.5;yy=y+cos(theta)*d*.5
        m.brick(xx,yy,.98,w,d,.71,'86735A',theta,roof='C0916D')
        for i in range(int(d/1.5)):
            t=i*1.5
            m.brick(x-sin(theta)*t,y+cos(theta)*t,1.68,w,.13,.05,'F6C8A8',theta)
        for t in (d*.42,d*.92):
            for side in (-1,1):
                m.cylinder(x-sin(theta)*t+cos(theta)*w*.46*side,y+cos(theta)*t+sin(theta)*w*.46*side,-.5,.46,2.68,'5B5750',7)
    return m
def main_district():
    m=Mesh();rng=ran.Random(2026)
    colors=['F6E7C8','EDB991','CCE4DE','DBE3D8','F2EDE3','E38B70','C4D7DC','FAD299','F0DCA9','D7E2EE','FFDDB2']
    # Asymmetric cityscape. A low area intentionally frames the station.
    for j in range(9):
        y=-25-37*j
        m.brick(0,y-18,1.775,1000,7.9,.05,'ABB4B6')
        for i in range(-28,28):m.brick(i*15,y-18,1.83,6.8,.24,.02,'FEF5DA')
        x=-440.
        while x<445:
            w=rng.uniform(12.5,28.7);d=rng.uniform(14,24.8)
            u=x+w*.5
            if j<2 and abs(u)>92:
                x+=w+2.7
                continue
            if rng.random()<.075 and j<6:
                m.brick(u,y,1.76,w,d,.18,'AAC66B')
                trees(m,rng,x+1,y+2,w-2,3,rng.uniform(-6,6))
            else:
                h=rng.uniform(10.3,24.2)+min(3,j)*rng.uniform(1,6.3)
                if j>=2 and rng.random()<.22:h+=rng.uniform(12,44)
                if j==0:h*=.74
                if j<=1 and abs(u)<46:h*=.72
                house(m,rng,u,y,w,d,h,rng.choice(colors),'tiled' if h<25 else 'flat')
            x+=w+rng.choice([2.35,1.4,1.35,5.,9.2])
    for s in (-1,1):
        for k in range(7):
            x=s*(118+k*29)
            m.brick(x,-191,1.79,4.,298.,.037,'B2B7B3')
            if k<=1:continue
            w=rng.uniform(12,24)
            y0=-21
            if s==-1 and k in [4,5]:y0=-58
            if s==-1 and k==3:y0=-18
            house(m,rng,x,y0,w,18,rng.uniform(12.8,22.8),rng.choice(colors))
            if k>2 and (s==1 or k<=4):house(m,rng,x,5,w,18,rng.uniform(11,20),rng.choice(colors))
    # A waterfront promenade with a small tree row and poplar accents.
    m.brick(0,5,1.78,196,10.42,.09,'C5CEC7')
    for x in range(-90,91,9):m.brick(x,5,1.89,4.25,.25,.036,PAPER)
    for x0 in [-88,20]:
        trees(m,rng,x0,-.8,69,7)
    m.brick(0,16,1.84,124,9.2,.12,'D3D8CA')
    m.brick(0,52.4,1.79,122.55,8.48,.1,'B2B7B6')
    for x in range(-58,59,8):
        if abs(x)>14:m.brick(x,52.4,1.895,4.35,.27,.06,'FEF6E1')
    for x in [-51,-28,18,34]:trees(m,rng,x,45.4,14,3)
    for x in [-47,-37,-20,-9,16,21,40,52]:
        m.cylinder(x,60,1.8,.17,6.55,'344C55')
        m.seed(x,60,8.51,.49,.49,.51,'FFFCED')
    for s in (-1,1):
        trees(m,rng,76*s,16,25*s,4,-21)
        trees(m,rng,107*s,-51,44*s,5,-12)
        trees(m,rng,200*s,20,54*s,5,13)
    for x in range(-13,15,3):m.brick(x,52.4,1.91,1.28,7.7,.04,PAPER)
    return m

def lighthouse(x=77,y=73):
    m=Mesh()
    m.cylinder(x,y,-1,6.48,2.83,'917B67',12,6.0)
    m.cylinder(x,y,1.78,5.7,1.9,PAPER,14,5.4)
    for j in range(5):
        m.cylinder(x,y,3.64+4.4*j,4.55-j*.39,4.47,RED if j%2==1 else PAPER,16,4.16-j*.39)
    m.cylinder(x,y,25.7,3.86,.92,BLUE,16)
    for i in range(8):
        a=i*pi/4
        m.brick(x+3.6*cos(a),y+3.6*sin(a),26.55,.18,.18,1.85,BLUE)
    m.cylinder(x,y,27.98,3.83,.21,BLUE,16)
    m.cylinder(x,y,26.49,2.26,3.9,'FFF3BC',10,k=LIGHT)
    for i in range(6):
        a=i*pi/3
        m.brick(x+2.2*cos(a),y+2.2*sin(a),26.52,.23,.23,3.82,BLUE)
    m.cylinder(x,y,30.28,3.5,2.8,RED,12,.31)
    m.cylinder(x,y,32.96,.28,2.4,STEEL)
    return m
def launch(sail=False,index=0):
    m=Mesh()
    hull='EBEDEA' if index%3 else 'F8E9CC'
    bot=[(-5.1,-1.4,.02),(3,-1.3,.02),(6,0,.02),(3,1.3,.02),(-5.1,1.4,.02)]
    top=[(-5.35,-1.84,1.41),(3,-1.83,1.41),(6.6,0,1.54),(3,1.83,1.41),(-5.35,1.84,1.41)]
    m.strip(bot,top,hull,low='617386');m.disk(top,hull)
    m.brick(-1,0,1.39,5.1,2.83,1.06,BLUE)
    m.brick(-1,0,2.39,5.7,3.12,.44,RED if index%3==0 else PAPER)
    if sail:
        m.bar((.1,0,2.41),(.2,0,15.72),.18,STEEL)
        m.tri((.05,.1,15.1),(-4.65,.1,3.11),(.02,.1,3.05),PAPER,(.25,.58,.77))
        m.tri((.43,.1,13.7),(.35,.07,3.02),(5.4,.12,2.8),RED if index%3==1 else 'FFE7B7',(.23,.66,.72))
    return m
def sea():
    m=Mesh();m.face((-900,-555,0),(900,-555,0),(900,665,0),(-900,665,0),'3E91AE',(0.,0.,1.),SEA)
    return m
def sail_traffic(t):
    return [(-18+5.25*t,111-1.27*t,.11*cos(t*2),-.27,.8,1),
            (-112+8*t,83+2.62*t,.14*sin(t*2),.34,1.06,0),
            (160-4.1*t,90-1.17*t,.12*sin(t*2+.8),3.41,1.30,1),
            (66-9*t,177-1.15*t,.14*cos(t*2),3.3,1.42,0),
            (-107,124,.18*cos(t*2-.5),-.7,.83,1)]

def commuter(m,x,y,z,shade,coat,sz=1.):
    # Turned and painted miniature timber figures.
    m.cylinder(x,y,z,.42*sz,1.61*sz,'36454C',6)
    m.cylinder(x,y,z+1.06*sz,.63*sz,1.48*sz,coat,8,.456*sz,shade=.21)
    m.seed(x,y,z+2.79*sz,.49*sz,.49*sz,.58*sz,shade,7,4)
    m.seed(x,y-.07*sz,z+3.09*sz,.49*sz,.51*sz,.31*sz,'413635',8,3)

def promenade():
    m=Mesh();rng=ran.Random(221)
    # Keep one broad reading area at the station. Activity clusters at the edges.
    for x,y,z in [(36,28,13.49),(21,26,13.47),(-41,27.8,13.47),(-38.3,28.3,13.47),
                  (-58,45,1.89),(-55.4,45,1.89),(4,63,1.88),(6.6,64,1.88),
                  (46,60.7,1.9),(56.4,62,1.91),(-32,13.7,1.9),(-94,26.8,1.86),
                  (-135,-7.3,1.8),(-140.8,-7,1.9),(-145.2,-7,1.9),(-76,59.7,1.8)]:
        coat=rng.choice(['E54C37','245888','489B9A','F1C15D','3F735C','89B4CC','FAF0D8'])
        shade=rng.choice(['82452D','E1A261','EEBD91','CD895B'])
        commuter(m,x,y,z,shade,coat,rng.uniform(.82,1.01))
    for x in [-32,32]:
        for y,z in [(26.28,13.49),(61.5,1.81)]:
            for dx in [-2.5,2.5]:
                m.brick(x+dx,y,z,.41,1.27,.85,'515C60')
                m.brick(x+dx,y-.57,z+.48,.27,.31,1.5,'455C60')
            m.brick(x,y,z+.82,6.16,1.23,.25,'A36F43')
            m.brick(x,y-.6,z+1.54,6.13,.14,.53,'AC7C52')
    # Kiosk, striped parasols and locked bicycles leave the sightline to the train open.
    for x,y,h in [(-76,42,10.7),(90,33,9.3),(-136,-11,11.6)]:
        m.brick(x,y,1.8,12.9,8.1,h,'EEDABB',shade=.18)
        m.brick(x,y+4.1,4.63,10.26,.19,h*.30,'30526A',k=GLASS)
        m.brick(x,y+4.11,4.2,11.15,1.48,.6,'995D39')
        m.brick(x,y,h+1.7,14.4,10.1,.59,'F9F3E2')
        m.brick(x,y,h+2.29,11.93,7.83,.24,'A5B8C2')
        m.brick(x,y+5.37,h+.47,13.2,3.8,.66,'EB5D38')
        for j in range(5):m.brick(x+(j-2)*2.6,y+5.37,h+.46,1.3,3.91,.73,'F7EED0')
    for x,y in [(-95,38),(-88,46),(101,28),(78,40),(-158,-6)]:
        m.cylinder(x,y,1.83,.21,5.1,'DBD1B6')
        m.cylinder(x,y,3.0,1.82,.31,'FAF2DE',9)
        for i in range(10):
            def r(i):
                a=i*.2*pi
                return (x+4.38*cos(a),y+4.38*sin(a),6.86)
            shade='E8E3CD' if not i%2 else ('CA6138' if x<0 else '3674A4')
            m.tri(r(i),r(i+1),(x,y,9.02),shade)
        for i in [-1,1]:
            m.cylinder(x+2.68*i,y,1.83,.41,.81,'7C9099',6)
            m.cylinder(x+2.68*i,y,2.61,.82,.22,'9C714C',6)
    # Stair to the elevated terminus and its front rails.
    for i in range(14):
        z=1.90+i*.827
        x=-64+i*1.35
        m.brick(x,23,z,1.36,5.79,.81,'D7C6A8',base=True)
        m.brick(x-.45,23,z+.798,.31,5.76,.04,'F9EFDA')
        if not i%2:
            for y in [20.29,25.69]:m.brick(x,y,z+.71,.18,.18,2.11,STEEL)
    for y in [20.28,25.69]:
        m.bar((-64,y,4.68),(-46.5,y,15.46),.28,STEEL)
        m.bar((-64,y,1.72),(-46.5,y,12.43),.86,'C4B499')
    # Each landing is built like a low concrete plinth.
    for s in (-1,1):
        x=60.5*s
        for j in range(15):
            def at(r,i):
                th=i*pi/30
                return (x+s*sin(th)*r,42.4+cos(th)*r,1.886)
            m.face(at(5.76,j),at(14.24,j),at(14.24,j+1),at(5.76,j+1),'B2B7B6',(0.,0.,1.))
        m.brick(x+10*s,25.9,1.791,8.48,33.,.095,'B2B7B6')
        for y in range(13,42,8):m.brick(x+10*s,y,1.89,.22,4,.02,PAPER)
        for x0,y0,theta,count in [(100*s,19.5,0,5),(22*s,65.1,0,10),(140*s,-7,0,4)]:
            for j in range(count):
                x1=x0+s*(j-(count-1)*.5)*3.1
                m.cylinder(x1,y0,1.79,.28,1.38,'354453',6)
                m.cylinder(x1,y0,3.05,.31,.17,'F7AA4A',6)
    for x in [-44,-29,-14,12,32,46]:
        y=63+5*cos(x*.08)
        for j in (-1,1):
            a=x+j*2
            m.cylinder(a,y,1.81,.38,1.1,'244355',6)
            m.cylinder(a,y,2.85,.54,.33,'1B2A31',8)
    # Ocean side masonry at the quay. Green plantings interrupt the stone.
    for x,y,w,d in [(-124,1,18,8),(-48,12.9,11.6,4.7),(-79,25,10,7.4),(108,17,11.8,9.2),
                    (-180,-17,27,17),(181,-17,19,10),(82,-1,14,7.6),(-105,23,9.1,6.8),
                    (-298,-23,41,20),(-249,26,48,20),(-341,-6,16,12),(-286,-64,21,11),
                    (-328,21,9,13),(-362,12,29,18),(-279,-71,24,16),(-130,-76,53,18)]:
        m.brick(x,y,1.79,w+.61,d+.61,.48,'C4B393')
        m.brick(x,y,2.24,w,d,.19,'9EB163')
        for i in range(max(2,round(w/7))):
            dx=(i+.5)*w/round(w/7)-w/2
            pine(m,x+dx,y,rng.uniform(7.6,11.6),rng.choice(['6A9146','82A358','A0B653','528551']),1,z=2.23)
    return m

def seabird():
    m=Mesh()
    m.seed(0,0,0,1.25,.51,.51,'FCF6E6',7,4)
    m.seed(.96,0,.24,.5,.44,.47,'F5F1E4',7,4)
    m.tri((1.12,-.17,.23),(1.69,0,.16),(1.11,.24,.23),'FF8F2B',(0.,0.,1.))
    m.tri((-1.82,-.63,.19),(-.58,0,-.04),(-1.82,.63,.19),'F8EEE0',(0.,0.,1.))
    return m
def wing():
    m=Mesh()
    for s in [-1,1]:
        m.face((-.6,.18*s,.03),(.77,.18*s,.03),(.58,2.3*s,1.2),(-.61,2.32*s,.89),'FFF8E9',(0.,0.,1.))
        m.face((-.61,2.32*s,.89),(.58,2.3*s,1.2),(-.3,4.07*s,.48),(-.87,3.97*s,.38),'FFFEF3',(0.,0.,1.))
        m.tri((-.3,4.07*s,.48),(-1.29,4.9*s,.19),(-.87,3.97*s,.38),'4B5666',(0.,0.,1.))
    return m
def birds(t):
    for lag,x0,y0,z0,k in [(0,75,64,27,.91),(-.3,78,56,22,.77),(.55,70,72,25,.72)]:
        p=t+lag
        a=-1.98+p*.684
        x=x0+cos(a)*26.4
        y=y0+sin(a)*28.3
        h=z0+2.05*cos(a*2.7)+sin(4.2*p)*.41
        dz=.73+1.26*max(0.,cos(p*2.31))*sin(p*11.58)
        yield (x,y,h),a+pi*.5,k,dz

