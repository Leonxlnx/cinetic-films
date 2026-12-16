"""Temporal exposures at actual scene times. A temporal sample never straddles a cut."""
from seal import *
from bisect import bisect_right

CUTS=[0.,56.5,91.,141.,169.,337.5,386.72,623.,700.,749.,823.,872.,900.,1182.,
      1265.,1427.,1518.,1575.,1660.,1800.,2362.5,2588.,2700.]
# first frame / temporal samples / shutter fraction. Fast accents and edge-on
# movements carry a wider sample budget than stationary work.
SHUTTERS=[
    (0,3,.371),(42,3,.363),(57,3,.384),(65,4,.369),(91,3,.397),(114,2,.361),
    (141,3,.411),(155,4,.388),(169,3,.453),(220,4,.382),(272,3,.416),
    (338,4,.365),(387,3,.414),(416,4,.403),(442,7,.356),(479,5,.354),(495,4,.379),(521,2,.311),
    (531,1,.0),(571,3,.327),(581,5,.311),(608,3,.319),(617,2,.33),(623,2,.368),(658,3,.343),
    (700,4,.372),(709,6,.348),(738,3,.398),(749,3,.363),(823,3,.376),
    (872,2,.325),(887,3,.347),(900,2,.354),(942,1,.0),(998,3,.385),
    (1005,5,.341),(1038,2,.299),(1059,4,.346),(1095,3,.37),(1122,4,.337),
    (1182,3,.359),(1199,4,.357),(1265,5,.417),(1288,8,.442),(1337,4,.358),(1350,3,.377),(1427,2,.376),
    (1518,2,.382),(1530,3,.401),(1575,3,.378),(1660,2,.371),(1774,3,.403),
    (1800,3,.365),(1823,4,.329),(1862,2,.398),(1884,3,.36),(1902,4,.348),
    (1946,2,.375),(1969,4,.318),(2014,3,.359),(2022,5,.37),
    (2035,12,.284),(2069,5,.329),(2084,2,.33),(2093,1,.0),
    (2177,3,.383),(2192,8,.321),(2200,12,.282),(2224,8,.306),(2254,4,.366),
    (2266,2,.376),(2303,3,.361),(2351,2,.339),(2363,4,.35),(2371,6,.338),
    (2403,4,.39),(2444,3,.371),(2480,3,.381),(2529,2,.35),(2572,1,.0)]
STARTS=[x[0] for x in SHUTTERS]

def timing(frame,level=2):
    k=bisect_right(STARTS,frame)-1
    _,count,duration=SHUTTERS[k]
    if level==0:count=1
    elif level==1:
        count=1 if count<=2 else (2 if count<=5 else 4)
    elif level==3 and count>1:count+=1
    elif level==4 and count>1:count*=2
    if count==1:return [(float(frame),0.,0.,1.)]
    # Even strata with equal temporal weights and paired subpixel offsets.
    # A two-sided temporal aperture avoids leading or dragging an impact.
    u=(np.arange(count)+.5)/count-.5
    i=bisect_right(CUTS,frame)
    lo=CUTS[i-1]
    hi=CUTS[i]
    samples=frame+duration*u
    if samples[0]<lo:samples+=lo-samples[0]
    if samples[-1]>=hi:samples-=samples[-1]-hi+.0001
    # Fixed spatial locations keep the support of a static element identical
    # between successive frames, preventing jitter on resting edges.
    angle=np.arange(count)*2.39996323+.7821
    n=np.stack((np.cos(angle),np.sin(angle)),axis=-1)*.177
    n-=n.mean(0)
    if 387<=frame<623 or 900<=frame<1095 or frame>=2400:n*=.0
    return [(float(q),float(x),float(y),1./count) for q,(x,y) in zip(samples,n)]

ACCUM="""#version 330
in vec2 uv;
uniform sampler2D piece;
uniform float gain,outerOnly;
out vec4 outColor;
void main(){
    vec3 srgb=texture(piece,uv).rgb;
    // A compact 2.0 encoding makes radiance blending cheap and avoids a
    // dark outline where fast white stock passes the blue background.
    // At the fastest part of the lamination reveal the outer ribs cross
    // close to one pitch in a frame. The center retains its short shutter.
    float stop=mix(1.,smoothstep(.38,.93,abs(2.*uv.x-1.)),outerOnly);
    float weight=stop*gain;
    outColor=vec4((srgb*srgb)*weight,weight);
}"""
FINISH="""#version 330
in vec2 uv;
uniform sampler2D piece;
uniform float multisampled;
out vec4 outColor;
void main(){
    vec4 c=texture(piece,vec2(uv.x,1.-uv.y));
    if(multisampled>.5)c.rgb=sqrt(max(c.rgb/max(c.a,.001),vec3(.0)));
    outColor=vec4(clamp(c.rgb,.0,1.),1.);
}"""
class Exposure:
    def __init__(self,width=1920,quality=2,study=False,samples=4):
        self.film=Film(width,study=study,samples=samples)
        self.c=c=self.film.c
        self.sampled=quality
        self.sz=self.film.src.sz
        self.mix=c.texture(self.sz,4,dtype='f2')
        self.collect=c.framebuffer([self.mix])
        self.packet=c.texture(self.sz,4)
        self.dst=c.framebuffer([self.packet])
        self.accum=Pass(c,ACCUM)
        self.finish=Pass(c,FINISH)
        self.cache=None;self.calls=0
        print('Exposure build',guard.report(D),flush=True)
    def pass_into(self,dst,src,op,blend=False,**params):
        dst.use();self.c.viewport=(0,0,*self.sz)
        self.c.disable(gl.DEPTH_TEST|gl.CULL_FACE|gl.BLEND)
        if blend:
            self.c.enable(gl.BLEND)
            self.c.blend_func=gl.ONE,gl.ONE
        src.use(0)
        op.draw(piece=0,**params)
        self.c.disable(gl.BLEND)
    def capture(self,index):
        assert isinstance(index,int) and 0<=index<=2699
        if index>=ART_F and self.cache is not None:return self.cache
        samples=timing(index,self.sampled)
        count=len(samples)
        STRATUM[0]=samples[1][0]-samples[0][0] if count>1 else .0
        extend=soft(1294.,1306.,index)*(1.-soft(1318.,1332.,index))
        if self.sampled==2 and count==8 and extend>0.:
            # Add symmetric outside samples at the same temporal spacing.
            # Premultiplied weights are normalized per pixel in FINISH.
            for step in (1,2,3):
                dt=STRATUM[0]*(step+(count-1)*.5)
                _,dx,dy,w=samples[step-1]
                samples.extend([(index-dt,dx,dy,w*extend),(index+dt,-dx,-dy,w*extend)])
        if count>1:
            self.collect.use();self.c.viewport=(0,0,*self.sz)
            self.collect.clear(.0,.0,.0,.0)
        for sample_index,(t,x,y,w) in enumerate(samples):
            JITTER[:]=[x,y]
            texture=self.film.sample(t)
            self.calls+=1
            if count>1:self.pass_into(self.collect,texture,self.accum,blend=True,gain=w,outerOnly=float(sample_index>=count))
        JITTER[:]=.0
        STRATUM[:]=.0
        self.pass_into(self.dst,self.mix if count>1 else texture,self.finish,multisampled=float(count>1))
        data=self.packet.read(alignment=1)
        if index>=ART_F:self.cache=data
        return data
    def rgb(self,index):
        w,h=self.sz
        return np.frombuffer(self.capture(index),np.uint8).reshape((h,w,4))[:,:,:3].copy()
    def release(self):
        for v in [self.accum,self.finish,self.collect,self.mix,self.dst,self.packet,self.film]:v.release()

def stats():
    for q in range(3):
        data=[timing(i,q) for i in range(ART_F+1)]
        print('quality',q,'actual raster samples',sum(len(z) for z in data),'maximum',max(len(z) for z in data))
        for i,frames in enumerate(data):
            for t,dx,dy,w in frames:
                assert bisect_right(CUTS,float(i))==bisect_right(CUTS,t)
if __name__=='__main__':stats()
