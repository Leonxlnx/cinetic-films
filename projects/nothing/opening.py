"""Opening, optical match, wing stroke and physical review. All times are output frames."""
from bench import *
from views import *
from words import *
from math import floor

def interpolate(x,y,t):
    return tuple(mix(np.asarray(x),np.asarray(y),t))

def pose_mix(a,b,k):
    return Pose(a=interpolate(a.a,b.a,k),xy=interpolate(a.xy,b.xy,k),
                **{name:mix(getattr(a,name),getattr(b,name),k) for name in ['s','yaw','pitch','roll','focal','lamp','focus','matte']})

def opening(t):
    # The approaching pupil hits the same measured center as the iris, still
    # moving left. The feet of the optical ribs travel in the opposite direction.
    a=soft(-23.,59.,t)
    b=lin(.0,56.,t)
    ph=mix(2.62,3.54,.21*a+.79*b)
    xy=(1321.-279.*a-78.*b,524.+27.*a-11.*b)
    pose=force_eye(ph,xy,33.66+6.6*a,-17.2+15.2*a,9.-7.8*a,-10.+8.*a,10120.)
    return pose,ph
def aperture_shot(t):
    phase=move(56.,84.,t)
    u=lin(56.,91.,t)
    extent=1.81*out(58.,88.,t)
    point=(*OC,22.72+extent)
    # Compensate for the iris being behind the front element. At contact
    # its image and both reflections match the eye to within two pixels.
    lift=.735*(t-56.)*float(np.exp(-((t-56.)/6.)**2))
    pose=Pose(point,(952.-71.*u+8.8*(1.-phase),541.+21.*u+9.85*(1.-phase)-lift),49.86-5.7*phase,
              yaw=-1.+13.*u,pitch=2.2+9.4*u,roll=-2.2+4.8*phase,
              focal=7226.,lamp=-.54+.81*phase)
    act=Active(extend=extent,aperture=.025+.84*phase+.046*bump(77.,91.,t),bg=.83)
    return pose,act

def front_shot(t):
    u=out(78.,155.,t)
    slide=power(73.,136.,t,1.82)
    pose=Pose(a=(*OC,20.84),xy=(987.+211.*u,613.-31.*u),s=11.12+.78*(1.-slide),
              yaw=-31.+20.*slide,pitch=27.2-15.*slide,roll=-13.6+10.7*u,
              lamp=.63-1.11*u,focal=5333.)
    act=Active(extend=1.81-.84*soft(93.,136.,t),aperture=.883,bg=.08)
    return pose,act
def shutter_shot(t):
    u=soft(129.,169.,t)
    q=power(156.,166.4,t,2.4)-.126*soft(166.4,171.7,t)
    pose=Pose(a=(SH[0],36.45-q*1.46,-SH[1]),xy=(1011.-63.*u,476.+52.*u),s=46.62,
              yaw=18.41+8.*u,pitch=55.+6.*u,roll=6.9-10.9*u,lamp=.23-.52*u,focal=6574.)
    act=Active(shutter=q,flash=soft(166.,169.5,t),bg=1.11)
    return pose,act

def flight(t):
    if t<281.25:
        q=lin(168.75,281.25,t)
        k=11.*(.59*q+.41*soft(.0,1.,q))
        pose,ph=burst(k)
        add=1.-soft(168.,196.,t)
        pose.xy=(pose.xy[0]-172.*add,pose.xy[1]-28.*add)
        return pose,ph,.14
    if t<337.5:
        q=lin(281.25,337.5,t)
        ph=4.63+.96*q+.77*soft(.0,1.,q)
        u=soft(0.,1.,q)
        pose=force_eye(ph,(1262.-91.*u,323.+51.*u),6.04-.18*u,-19.5-14.5*u,18.+16.*u,-7.-9.5*u,6410.)
        return pose,ph,.14+.57*u
    if t<386.72:
        q=lin(337.5,386.72,t)
        u=.64*q+.36*soft(.0,1.,q)
        ph=6.36+1.10*u
        pose=Pose(a=(-12.3,1.3,23.2),xy=(802.+42.*u,354.+169.*u),s=13.87,
                  yaw=-41.4+22.*u,pitch=38.2+7.9*u,roll=-21.8+9.8*u,focal=6530.)
        return pose,ph,.71-.54*u
    q=soft(382.,443.,t)
    ph=7.46+.76*q
    pose=force_eye(ph,(1243.-43.*q,461.+246.*q),6.83-.79*q,-22.+2.5*q,21.-3.*q,-11.+4.*q,6410.)
    return pose,ph,.17-.03*q

def scrub(t):
    # Press-to-detent travel. Each stop accelerates, briefly loads and settles.
    x=0.
    for a,b,h in [(650.,683.,3.),(700.,743.,4.),(752.,776.,4.),(787.,808.,-2.),(811.,822.,1.)]:
        q=power(a,b,t,1.94)
        swing=bump(b-3.1,b+4.1,t)*.056
        x+=h*q+(swing if h>0 else -swing)
    return x

PRINT_SIZE=74.
PRINT_WEIGHT=520
PRINT_KERN=-.015
def print_align():
    one=word('One print.',PRINT_WEIGHT,spacing=PRINT_KERN)
    k=PRINT_SIZE/one.units
    # Locate midpoint of the five letters in the actual final line, independent
    # of the surrounding spaces and of any side bearings in the font.
    points=[]
    for gl,gx,gy,cluster,_ in one.chars:
        if cluster<4 or cluster>8:continue
        box=gl.computeTightBounds()
        points.extend([(gx+box.left(),gy+box.top()),(gx+box.right(),gy+box.bottom())])
    lo,hi=np.min(points,axis=0),np.max(points,axis=0)
    return tuple(np.asarray((960.,540.))+((hi+lo)*.5-one.mid)*[k,-k])
ALIGN=print_align()
def gap_center():
    line=word('One print.',PRINT_WEIGHT,spacing=PRINT_KERN)
    k=PRINT_SIZE/line.units
    pts=[]
    for gl,gx,gy,cluster,_ in line.chars:
        if cluster==2:pts.append(gx+gl.computeTightBounds().right())
        if cluster==4:pts.append(gx+gl.computeTightBounds().left())
    return 960.+(float(np.mean(pts))-line.mid[0])*k
GAP=gap_center()
def review_shot(t):
    idx=scrub(t)
    act=Active(spin=idx*pi/6.,review=idx,bg=.265)
    if t<700.:
        start=rear_home()
        stop=Pose(a=(.0,.0,-13.126),xy=(936.,544.),s=11.68,yaw=201.5,pitch=14.,roll=5.1,lamp=-.59)
        pose=pose_mix(start,stop,soft(625.,699.,t))
    elif t<749.:
        u=lin(700.,749.,t)
        pose=Pose(a=(-34.,7.86,-14.),xy=(1012.-164.*u,496.+11.*u),s=27.29,
                  yaw=207.+5.*u,pitch=19.-8.*u,roll=6.7-9.*u,lamp=-.69+.87*u,focal=5672.)
    elif t<823.:
        u=soft(736.,841.,t)
        pose=Pose(a=(0.,0.,-13.),xy=(972.-26.*u,532.+16.*u),s=11.98,
                  yaw=170.8+16.9*u,pitch=5.+4.8*u,roll=-3.8+5.9*u,lamp=.24-.36*u)
    elif t<872.:
        u=soft(814.,883.,t)
        pose=Pose(a=(-36.,-11.,-13.),xy=(994.-117.*u,484.-14.*u),s=26.85-4.1*u,
                  yaw=208.-18.*u,pitch=18.5-11.2*u,roll=7.9-5.*u,lamp=-.83+.69*u)
    else:
        u=power(883.,898.,t,2.51)
        act.printKey=u-.114*bump(898.,904.,t)
        angle=1.-out(859.,900.,t)
        pose=Pose(a=(-PRINT[0],PRINT[1],-14.24+act.printKey*1.26),xy=(ALIGN[0],ALIGN[1]-10.2*angle),
                  s=PRINT_SIZE/4.51,yaw=180.+24.*angle,pitch=8.*angle,roll=3.*angle,lamp=.04)
    return pose,act

def pose_by_frame(t):
    if t<91.:return aperture_shot(t)
    if t<141.:return front_shot(t)
    if t<169.:return shutter_shot(t)
    if t<900.:return review_shot(t)
    raise ValueError(t)

OPTICAL="""#version 330
in vec2 uv;
uniform sampler2D image;
uniform float frame;
out vec4 outColor;
float sat(float v){return clamp(v,0.,1.);}
float gauss(float x){return exp(-x*x);}
float power(float a,float b,float t){float x=sat((t-a)/(b-a));return x*x/(x*x+(1.-x)*(1.-x));}
void main(){
    vec2 p=uv*vec2(1920.,1080.);
    float t=frame;
    vec3 c=texture(image,uv).rgb;
    if(t<56.){
        float width=124.7-39.4*power(-20.,46.,t);
        float q=(p.x+.12*p.y-2.6*t)/width;
        float center=mix(387.,2299.,power(-13.,54.,t));
        float a=1.-smoothstep(292.,531.,abs(p.x+.12*p.y-center));
        float x=fract(q)-.5;
        float arc=sqrt(max(.0,1.-x*x*3.93));
        float drop=a*(.21+.79*(1.-smoothstep(25.,48.,t)));
        vec2 shift=vec2((x*x*x*191.+9.*x)*drop,(arc-.66)*4.8*drop)/vec2(1920.,1080.);
        vec3 l=texture(image,uv+shift*1.02).rgb;
        vec3 m=texture(image,uv+shift).rgb;
        vec3 r=texture(image,uv+shift*.966).rgb;
        c=vec3(l.r,m.g,r.b);
        float stripe=gauss((x+.391-.09*sin(.25*t+q*.44))*29.);
        float dark=gauss((abs(x)-.5)*19.);
        c*=1.-.24*dark*drop;
        c+=vec3(.192,.242,.305)*stripe*drop;
    }
    float hit=smoothstep(165.6,169.6,t)*(1.-smoothstep(169.6,179.6,t));
    c=mix(c,vec3(.994,.993,.974),hit*.809);
    outColor=vec4(clamp(c,.0,1.),1.);
}"""

class CameraStory:
    def __init__(self,c,target,flat,r,b,contact,words):
        self.c=c;self.src=target;self.flat=flat
        self.r=r;self.b=b;self.archive=contact;self.words=words
        self.opt=Pass(c,OPTICAL)
        self.r.archive=self.archive
    def boost(self,t):
        self.flat.use()
        self.src.resolve().use(0)
        self.opt.draw(image=0,frame=t)
        return self.flat.resolve()
    def sample(self,t):
        if t<56.5:
            pose,phase=opening(t)
            self.b.draw(self.src,pose,phase=phase,time=t/60.,bg=.15)
            return self.boost(t)
        if t<169. or t>=623.:
            pose,active=pose_by_frame(t)
            self.r.draw(self.src,pose,active,time=t/60.)
            if 165.<t<169.:return self.boost(t)
            return self.src.resolve()
        if t<446.:
            pose,phase,sky=flight(t)
            self.b.draw(self.src,pose,phase=phase,time=(t-169.)/90.,bg=sky)
        if t<180.:return self.boost(t)
        if t>=389.:
            src=self.src.resolve() if t<446. else self.r.blank
            return self.words.draw(self.flat,t,src,self.archive)
        return self.src.resolve()
    def release(self):self.opt.release()
