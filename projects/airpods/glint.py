"""Route a strip of light along the refracted lane and onto the real shell.

A short section of the wire carries a moving caustic. Each sample on the
receiving strip is placed in 3D by reflecting the camera ray about the true
normal at the measured contact with the case. The product surface receives
the virtual strip through the same reflection vector and Fresnel response
as the original lights. The cut is still instantaneous.
"""
from cut import *
import core,light

# Positions and normal samples measured by glint_path.trace. Coordinates
# belong to the case model, in cm. The front is curved in both directions.
SHELL=[
 (2.723,-1.380,.828,.645,-.001,.764),
 (2.645,-1.507,.888,.567,-.006,.824),
 (2.600,-1.681,.914,.524,-.025,.851),
 (2.527,-1.853,.948,.456,-.066,.888),
 (2.384,-1.994,.996,.334,-.102,.937),
 (2.233,-2.153,1.021,.241,-.141,.960),
 (2.100,-2.329,1.020,.194,-.198,.961),
 (1.948,-2.454,1.019,.146,-.245,.959),
 (1.765,-2.558,1.012,.093,-.296,.951),
 (1.537,-2.609,1.011,.036,-.323,.946),
 (1.322,-2.672,.991,.007,-.378,.926),
 (1.095,-2.705,.978,.000,-.408,.913),
 (.740,-2.717,.972,.000,-.419,.908),
 (.391,-2.730,.966,.000,-.432,.902),
 (.046,-2.742,.961,.000,-.444,.896),
 (-.417,-2.733,.964,.000,-.436,.900),
 (-.872,-2.724,.969,.000,-.426,.905),
]
LID=[(1.924-.158*t,1.977,-1.653,0.,.423,.906) for t in range(24)]
PATHS=[None,SHELL,LID]
# Address measured by the analytic projection in glint_path.location.
LANES=[(.0,.0,.0,.0),(.57862809,.87673861,.007,.0105),(.76135090,.04170183,.005,.0091)]

CARRIER='''
uniform vec4 causticLane;
uniform float causticPower;
vec3 junctionFlux(float u,float v,float trail,float weight){
    float t=ringTime*60.-2216.;
    float d=u-causticLane.x+causticLane.z*t;
    float swept=v-causticLane.y+.051*d;
    float ramp=smoothstep(-24.,-13.,t)*(1.-smoothstep(-2.,6.,t));
    float sweep=d/(d<.0?.011:.032);
    float band=swept/causticLane.w;
    float bright=exp(-.5*(sweep*sweep+band*band));
    float broad=exp(-.19*(sweep*sweep+band*band));
    vec3 cyan=mix(vec3(.042,.55,1.),vec3(.39,.90,1.),exp(-1.3*sweep*sweep));
    return causticPower*ramp*(.67+.33*weight)*
        (cyan*bright*6.9+vec3(.027,.32,1.)*.61*broad);
}
'''
RECEIVER='''
uniform vec4 strip[10];
uniform vec4 causticAim;
uniform vec3 causticCenter;
vec3 causticReflection(vec3 p,vec3 r){
    float pin=causticAim.y;
    float peak=0.;
    float sky=0.;
    float nearBeam=0.;
    for(int j=0;j<9;j++){
        vec4 a=strip[j];
        vec4 b=strip[j+1];
        vec3 v=a.xyz-p;
        vec3 bar=b.xyz-a.xyz;
        vec3 d=bar-r*dot(bar,r);
        vec3 q=v-r*dot(v,r);
        float x=clamp(-dot(q,d)/max(.000001,dot(d,d)),0.,1.);
        vec3 delta=q+x*d;
        float fall=dot(delta,delta)/(pin*pin);
        float beam=mix(a.w,b.w,x)*smoothstep(.2,1.3,dot(v+bar*x,r));
        peak=max(peak,exp(-.5*fall)*beam);
        sky=max(sky,exp(-.061*fall)*beam);
        nearBeam=max(nearBeam,exp(-.011*fall)*beam);
    }
    vec3 dist=p-causticCenter;
    float envelope=exp(-dot(dist,dist)*.92);
    vec3 concentrated=vec3(.24,.84,1.)*peak*13.9;
    vec3 grazing=vec3(.032,.44,1.)*(sky*3.1+nearBeam*.42);
    return (concentrated+grazing)*envelope*causticAim.x;
}
'''

def patch(name,src):
    if name=='filament.vert':
        src=src.replace('void main(){',CARRIER+'\nvoid main(){')
        last='    flux=color*(actual/radius)*alpha*energy*(.84+.53*pulse);'
        if last not in src:raise ValueError(last)
        src=src.replace(last,last+'''
    if(mode==7 && causticPower>0.){
        flux+=junctionFlux(u,v,alpha,weight)*(actual/radius)*energy;
    }''')
    if name=='pod.frag':
        src=src.replace('void main(){',RECEIVER+'\nvoid main(){')
        last='    vec3 result=diffusePart+reflectedPart;'
        if last not in src:raise ValueError(last)
        src=src.replace(last,'''
    if(causticAim.x>.00001 && part==int(causticAim.z) && mat==16){
        vec3 caustic=causticReflection(pos,streetRay);
        reflectedPart+=caustic*F*sqrt(ao)*(.38+.62*glossy)*access.z;
    }'''+last)
    return src

def normalize(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),.000001)

def sample(path,t):
    p=np.asarray(path,'f4')
    def key(k):
        a=p[np.clip(k,0,len(p)-1)]
        return a+np.minimum(k,0)[:,None]*(p[1]-p[0])+np.maximum(k+1-len(p),0)[:,None]*(p[-1]-p[-2])
    ix=np.floor(t).astype(int);v=(t-ix)[:,None]
    a,b,c,d=[key(ix+k) for k in (-1,0,1,2)]
    return b+.5*v*(c-a+v*(2.*a-5.*b+4.*c-d+v*(-a+3.*b-3.*c+d)))

def source_strip(pose,t,version):
    offsets=np.array([-5.8,-4.5,-3.3,-2.1,-.97,.0,.82,1.55,2.4,3.3])
    weight=np.exp(-.5*(offsets/np.where(offsets<0.,2.55,1.49))**2)
    raw=sample(PATHS[version],t+offsets)
    # Anchor the moving light to the rigid product as it rotates and seats.
    pos=raw[:,:3]@pose[:3,:3].T+pose[:3,3]
    normal=normalize(raw[:,3:]@pose[:3,:3].T)
    ray=normalize(pos)
    reflected=ray-2.*normal*(ray*normal).sum(1,keepdims=True)
    emitter=pos+reflected*4.62
    return np.ascontiguousarray(np.c_[emitter,weight],np.float32),tuple(pos[5])

class Trial(Film):
    def __init__(self,width=640,samples=4,response=1):
        self.response=response
        old=core.shader
        def overlay(name):return patch(name,old(name))
        core.shader=light.shader=overlay
        try:super().__init__(width,samples)
        finally:core.shader=light.shader=old
        actor=self.pods.draw
        def draw(poses,h=5,d=16,view=None,t=0.,**kw):
            frame=t*60.-2216.
            level=self.amount*(1.-s(frame,9.5,19.5))
            part=2 if self.style==1 else 3
            if self.style and level>.001 and frame>-.6 and part in poses:
                camera=T(0,0,-d) if view is None else view
                bar,center=source_strip(camera@poses[part],frame,self.style)
                self.pods.p['strip'].write(bar)
                radius=.119 if self.style==1 else .043
                if self.response:
                    spread=s(frame,-.32,5.83)
                    if self.style==1:
                        level*=2.38+1.79*spread
                        radius*=1.22+.55*spread
                    if self.style==2:
                        level*=4.61
                        radius*=1.194
                bind(self.pods.p,causticAim=(level,radius,float(part),0.),causticCenter=center)
            else:bind(self.pods.p,causticAim=(0.,0.,0.,0.))
            return actor(poses,h,d,view,t,**kw)
        self.pods.draw=draw
        self.set_style()
    def set_style(self,style=1,amount=1.):
        self.style=style;self.amount=amount
        bind(self.lines.p,causticLane=LANES[style],causticPower=amount if style else 0.)
