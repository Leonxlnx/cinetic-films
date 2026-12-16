"""Software-controlled projection, GPU rasterization, one hidden context.
The city mesh is procedural and independent of raster footage. Direct calls use
the workstation queue. Importing this module alone creates no context.
"""
from harbor_mesh import *
import struct,time
from pathlib import Path
from dataclasses import dataclass

LIGHT=unit((-.72,.42,.90))
@dataclass(frozen=True)
class View:
    x:float=0.
    y:float=0.
    z:float=4.
    span:float=278.
    el:float=36.
    az:float=-14.
def axes(view):
    a,e=map(radians,(view.az,view.el));u=cos(a);v=sin(a);b=sin(e);d=cos(e)
    right=(u,-v,0)
    up=(-v*b,-u*b,d)
    eye=(v*d,u*d,b)
    return right,up,eye
def projections(view,ratio=16/9):
    u,v,w=axes(view)
    rows=[]
    for vec,k in zip((u,v,w),(2/view.span,2*ratio/view.span,-1/715)):
        t=[k*q for q in vec]
        rows.append(t+[-(view.x*t[0]+view.y*t[1]+view.z*t[2])])
    rows.append([0.,0.,0.,1.])
    return np.array(rows,dtype='f4')
def project(view,point):
    x,y,_,_=projections(view)@np.array([*point,1.],dtype='f4')
    return float((x+1)*960),float((1-y)*540)
def solve_view(anchor,dest=(960,540),span=260,el=38,az=-15):
    """Pin one point to screen while perspective, staging or scale change."""
    u,v,w=axes(View(el=el,az=az))
    return View(*[q-(dest[0]-960)*span/1920*r-(540-dest[1])*span/1920*t for q,r,t in zip(anchor,u,v)],span,el,az)
WHEELBASE=23.65
def equal_chord(a,b,base):
    lo,hi=0.,1.
    for i in range(15):
        t=(lo+hi)*.5
        p=where(a+t*(b-a))
        if (p[0]-base[0])**2+(p[1]-base[1])**2<WHEELBASE**2:lo=t
        else:hi=t
    return a+(b-a)*t
def cars(d):
    # Four pinned couplers define three rigid lengths, even on a bend.
    lo,hi=WHEELBASE*.5,WHEELBASE*.63
    for _ in range(14):
        radius=(lo+hi)*.5
        left=where(d-radius);right=where(d+radius)
        if (left[0]-right[0])**2+(left[1]-right[1])**2<WHEELBASE**2:lo=radius
        else:hi=radius
    a=d-radius;b=d+radius
    ends=(where(equal_chord(a,a-WHEELBASE*1.3,left)),left,right,where(equal_chord(b,b+WHEELBASE*1.3,right)))
    return [((x+u)/2,(y+v)/2,TRACK_Z,math.atan2(v-y,u-x)) for (x,y,*_),(u,v,*_) in pairwise(ends)]

VERT="""#version 330
uniform mat4 clipM;
uniform mat4 lightM;
uniform vec3 move;
uniform vec3 stretch;
uniform vec2 rot;
uniform float unfold;
uniform float flip;
uniform vec2 jitter;
in vec3 pos;
in vec3 normal;
in vec3 albedo;
in vec3 uvw;
out vec3 position;
out vec3 N;
out vec3 dye;
out vec3 aux;
out vec3 sc;
out vec2 screen;
void main(){
    mat2 turn=mat2(rot.x,rot.y,-rot.y,rot.x);
    vec3 p=pos*stretch;
    p.xy=turn*p.xy;
    p+=move;
    float rise=smoothstep(.03,.89,unfold + .12*cos(p.x*.035+p.y*.017));
    p.z=mix(p.z,min(1.81,p.z)+(p.z-min(1.81,p.z))*(.002+.998*rise),step(0.,unfold));
    position=p;
    N=vec3(turn*normal.xy,normal.z);
    dye=albedo;
    aux=uvw;
    sc=(lightM*vec4(p,1.)).xyz*.5+.5;
    p.z*=flip;
    gl_Position=clipM*vec4(p,1.);
    gl_Position.xy+=jitter;
    screen=gl_Position.xy*.5+.5;
}
"""
SHADOW_FRAG="""#version 330
void main(){}
"""
FRAGMENT="""#version 330
in vec3 position;
in vec3 N;
in vec3 dye;
in vec3 aux;
in vec3 sc;
in vec2 screen;
uniform vec3 sun;
uniform vec3 eye;
uniform float time;
uniform float flip;
uniform sampler2DShadow shadows;
uniform sampler2D reflection;
uniform sampler2D signage;
uniform vec4 skipper[4];
uniform float passMood;
uniform float level;
out vec4 color;

float hash(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float noise11(vec2 x){
    vec2 i=floor(x);vec2 p=fract(x);p=p*p*(3.-2.*p);
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),p.x),
               mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),p.x),p.y);
}
float lightSample(float ndl) {
    if(min(sc.x,sc.y)<.005||max(sc.x,sc.y)>.995)return 1.;
    vec3 base=vec3(sc.xy,sc.z-.000181-.00049*(1.-ndl));
    vec2 q=vec2(1./float(textureSize(shadows,0).x),0.);
    float s=texture(shadows,base)*.25;
    s+=texture(shadows,base+vec3(q*1.14,0.))*.1875;
    s+=texture(shadows,base-vec3(q*1.14,0.))*.1875;
    s+=texture(shadows,base+vec3(q.yx*1.14,0.))*.1875;
    s+=texture(shadows,base-vec3(q.yx*1.14,0.))*.1875;
    return s;
}
float borderRect(vec2 uv,vec2 bounds){
    vec2 a=abs(uv)-bounds;
    vec2 t=fwidth(uv)*.56+.004;
    vec2 m=1.-smoothstep(-t,t,a);
    return m.x*m.y;
}
vec3 glass(vec3 n,vec2 p,float random) {
    vec3 d=reflect(-eye,n);
    float h=.5+.5*d.z;
    vec3 sky=mix(vec3(.075,.14,.245),vec3(.40,.695,.86),h);
    return sky*(.64+.31*random+.32*p.y);
}
float wakes(vec2 a,float var) {
    float foam=0.;
    for (int i=0;i<4;i++) {
        vec4 u=skipper[i];vec2 dv=u.zw;
        vec2 s=a-u.xy;
        vec2 t=vec2(-dot(dv,s),dot(vec2(-dv.y,dv.x),s));
        float aft=clamp(t.x+2.6,0.,40.);
        float side=abs(t.y)+(var-.5)*.8;
        float triangle=smoothstep(.03,4.2,aft)*(1.-smoothstep(4.,38.,aft));
        float wake=1.-smoothstep(.07,.88,abs(side-1.6-.197*aft));
        wake+=.26*(1.-smoothstep(.05,.46,abs(side-1.6-.31*aft)));
        float propulsion=1.-smoothstep(.05,1.8+.091*aft,side);
        float rippled=.14+.25*pow(abs(sin((aft+var*2.7)*1.31-time*6.8)),3.9);
        propulsion*=smoothstep(7.,8.5,aft)*rippled;
        foam=max(foam,triangle*(wake+propulsion)*(i==1?1.:(i==0?.45:.31)));
    }
    return foam;
}
vec3 water(vec3 P,float sunlight) {
    vec2 a=P.xy;
    float w0=noise11(a*vec2(.084,.50)+time*vec2(.25,-.61));
    float w1=noise11(a*vec2(.185,1.22)-time*vec2(.55,.89)+w0*.82);
    float w2=noise11(a*vec2(.38,2.1)+time*vec2(.41,.78)-w1*.58);
    float wave=.33*w0+.48*w1+.19*w2;
    vec2 disp=vec2(wave-.5,w2-.5)*vec2(.014,.019);
    vec3 mirror=texture(reflection,clamp(screen+disp,vec2(.002),vec2(.998))).rgb;
    float depth=clamp(.19+(P.y-62.)*.007,0.,1.);
    float shimmer=pow(smoothstep(.60,.89,wave),1.05);
    float glassiness=(.18+.48*pow(max(0.,1.-eye.z),1.48))*(.83+.19*w0);
    vec3 sea=mix(vec3(.108,.68,.728),vec3(.065,.435,.693),depth);
    sea*=.78+wave*.37;
    sea=mix(sea,mirror,glassiness);
    sea*=.76+.24*sunlight;
    float glint=shimmer*(.23+.46*pow(max(0.,1.-abs(P.x+65.)*.008),2.));
    sea+=vec3(.92,.74,.50)*glint*sunlight;
    float rope=wakes(a,w1*.42+w2*.58);
    sea=mix(sea,vec3(.79,.945,.94),min(1.,rope*(.4+.84*w2)));
    return sea;
}
void main() {
    vec3 n=normalize(N);
    float ndl=max(0.,dot(n,sun));float sunlight=lightSample(ndl);
    vec2 uv=aux.xy;
    float kind=aux.z;
    vec3 c=dye;
    if(kind>2.5&&kind<3.5) {
        color=vec4(water(position,sunlight),1.);return;
    }
    if(kind>.5&&kind<1.5){
        vec2 st=fract(uv);
        float var=hash(floor(uv)+floor(dye.rg*100.));
        float w=borderRect(st-vec2(.5,.53),vec2(.283,.291));
        float edge=borderRect(st-vec2(.5,.50),vec2(.289,.331));
        c*=1.-edge*.14;
        vec3 pane=glass(n,st,var);
        float highlight=borderRect(st-vec2(.5,.69),vec2(.281,.117));
        if(var>.84)pane=mix(pane,vec3(.97,.77,.53),highlight*.91);
        if(var<.09)pane=mix(pane,vec3(.74,.67,.59),step(.45,st.y)*.87);
        float div1=borderRect(st-vec2(.52,.52),vec2(.014,.30));
        c=mix(c,pane+.058*highlight,w*(1.-div1*.78));
        float sill=borderRect(st-vec2(.5,.22),vec2(.326,.038));
        c=mix(c,vec3(.92,.886,.839),sill);
        c=mix(c,dye*.87,smoothstep(.14,.41,max(fwidth(uv.x),fwidth(uv.y))));
    }else if(kind>1.5&&kind<2.5) {
        float glimmer=smoothstep(.74,.82,fract(position.x*.146+position.y*.115+uv.y*.18+eye.x*.9));
        c=mix(c,glass(n,uv,.5),.69)+glimmer*vec3(.056,.097,.117)*uv.y;
    }else if(kind>4.5&&kind<5.5) {
        c=texture(signage,vec2(uv.x,1.-uv.y)).rgb;
    }
    vec3 ambient=mix(vec3(.195,.215,.334),vec3(.49,.59,.79),.5+.5*n.z);
    float bounce=.16*pow(max(0.,-n.z),1.2);
    vec3 illum=ambient+vec3(1.,.75,.52)*bounce+sunlight*ndl*vec3(1.31,1.07,.72);
    vec3 diff=pow(c,vec3(2.2))*illum;
    vec3 spec=vec3(0.);
    if((kind>1.5&&kind<2.5)||kind>5.5){
        float gloss=pow(max(0.,dot(n,normalize(sun+eye))),42.);
        spec+=vec3(.9,.89,.82)*gloss*sunlight*.37;
    }
    if(kind>3.5&&kind<4.5){diff=pow(dye,vec3(1.94))*1.31;}
    if(kind>4.5&&kind<5.5){diff=pow(c,vec3(2.15))*.96;}
    vec3 linear0=diff+spec;
    c=pow(max(linear0,vec3(.001)),vec3(.4545));
    float fog=smoothstep(.006,.21,gl_FragCoord.z-.49)*.58;
    c=mix(c,vec3(.816,.852,.93),fog);
    c=mix(c,c*vec3(1.04,.986,.96),passMood);
    color=vec4(c,1.);
}
"""
QUAD="""#version 330
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=p;gl_Position=vec4(p*2.-1.,0.,1.);
}
"""
FINISH="""#version 330
in vec2 uv;
out vec4 pixel;
uniform sampler2D field;
uniform sampler2D zbuffer;
uniform vec2 size;
uniform float focus;
uniform float aperture;
uniform float mood;
uniform float unit;
uniform float weight;
uniform bool swapRB;
float occ(vec2 p,float z,vec2 d,float r) {
    vec2 sep=d*r/size;
    float a=texture(zbuffer,p+sep).r;
    float b=texture(zbuffer,p-sep).r;
    float depth=(2.*z-a-b)*1430.;
    float range=max(abs(z-a),abs(z-b))*1430.;
    return smoothstep(.19,.62,depth)*(1.-smoothstep(r/unit+1.4,r/unit+6.,range));
}
void main(){
    vec2 step0=1./size;
    vec2 p=vec2(uv.x,1.-uv.y);
    float z=texture(zbuffer,p).r;
    float circle=clamp((abs(z-focus)-.022)*aperture,0.,5.6);
    vec3 c=texture(field,p).rgb;
    if(circle>.33){
        vec3 blur=c;
        float weight=1.;
        for(int i=0;i<12;i++){
            float a=float(i)*2.399963;
            vec2 q=p+vec2(cos(a),sin(a))*sqrt((float(i)+1.)*.0833)*circle*step0;
            float t=texture(zbuffer,q).r;
            float k=1.-smoothstep(.004,.045,z-t)*.87;
            blur+=texture(field,q).rgb*k;
            weight+=k;
        }
        c=mix(c,blur/weight,smoothstep(.32,.95,circle));
    }
    float contact=occ(p,z,vec2(1.,0.),.86*unit)+occ(p,z,vec2(0.,1.),.86*unit)
                 +occ(p,z,vec2(.707,.707),1.67*unit)+occ(p,z,vec2(.707,-.707),1.67*unit)
                 +occ(p,z,vec2(.86,.5),2.72*unit)+occ(p,z,vec2(-.5,.86),2.72*unit);
    c*=1.-vec3(.031,.029,.022)*contact*(1.-smoothstep(1.,3.,circle));
    float vign=dot((uv-.5)*vec2(1.,.82),(uv-.5)*vec2(1.,.82));
    c*=1.-.287*vign;
    c=mix(c,c*vec3(1.06,1.01,1.)+vec3(.015,.002,.001),mood*.46);
    pixel=vec4(swapRB?c.bgr:c,weight);
}
"""
def sign_pixels():
    s=sk.Surface(768,122);c=s.getCanvas();c.clear(col('244C84'))
    box(c,7,7,754,108,'E9EBE8',4,.94,2)
    box(c,115,22,78,78,RED,17)
    txt(c,'2',154,60,55,'FAF6EC',580,align=.5)
    txt(c,'Harbor',225,57,79,'FFF7ED',534,k=-.038)
    with save(c,605,58):
        line(c,-26,0,27,0,'F9F6ED',6)
        path(c,[(9,-19),(28,0),(9,19)],'F9F6ED',6)
    return s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType).tobytes()

class Miniature:
    def __init__(self,width=1920,ss=1.28,shadow=2048):
        if not os.environ.get('CINETIC_JOB_CAPPED') and not os.getenv('CODEX_LOCAL_REBUILD'):
            # On the shared Windows workstation, the queue launcher gives each render its budget.
            import psutil
            if 'queue_run.py' not in ' '.join(psutil.Process().parent().cmdline()):
                raise RuntimeError('Run the miniature through projects/queue_run.py')
        guard.budget(P,10)
        import moderngl as gl
        self.gl=gl
        self.ctx=ctx=gl.create_standalone_context(require=330)
        print('Harbor renderer',ctx.info['GL_RENDERER'],flush=True)
        self.width=width;self.height=round(width*9/16)
        self.sample=(round(width*ss/16)*16,round(width*ss/16)*9)
        self.base=ctx.program(vertex_shader=VERT,fragment_shader=FRAGMENT)
        self.dark=ctx.program(vertex_shader=VERT,fragment_shader=SHADOW_FRAG)
        self.finish=ctx.program(vertex_shader=QUAD,fragment_shader=FINISH)
        self.q=ctx.vertex_array(self.finish,[])
        def image(d):
            s=ctx.texture(d,4);s.repeat_x=s.repeat_y=False;s.filter=gl.LINEAR,gl.LINEAR;return s
        self.shadow=ctx.depth_texture((shadow,shadow));self.shadow.compare_func='<='
        self.shadow.repeat_x=self.shadow.repeat_y=False
        self.shadow.filter=gl.LINEAR,gl.LINEAR
        self.depth_target=ctx.framebuffer([],self.shadow)
        self.water=image((max(256,width//2),max(144,self.height//2)))
        self.reflect_target=ctx.framebuffer([self.water],ctx.depth_renderbuffer(self.water.size))
        self.bg=image(self.sample);self.z=ctx.depth_texture(self.sample);self.z.compare_func=''
        self.z.repeat_x=self.z.repeat_y=False;self.z.filter=gl.NEAREST,gl.NEAREST
        self.normal_target=ctx.framebuffer([self.bg],self.z)
        self.out_target=ctx.framebuffer([image((width,self.height))])
        self.sign=ctx.texture((768,122),4,data=sign_pixels());self.sign.build_mipmaps()
        self.sign.repeat_x=self.sign.repeat_y=False
        self.geos={}
        for name,fn in [('shore',waterfront),('city',main_district),('details',promenade),('station',harbor_station),('rails',rails),('tower',lighthouse),('ocean',sea),('boat',lambda:launch(False)),('sail',lambda:launch(True,1)),('bird',seabird),('wings',wing)]+[(f'car{j}',lambda j=j:train_car(j)) for j in [-1,0,1]]:
            data=fn().arr()
            if not np.all(np.isfinite(data)):raise ValueError(name)
            buf=ctx.buffer(data)
            self.geos[name]=(ctx.vertex_array(self.base,[(buf,'3f 3f 3f 3f','pos','normal','albedo','uvw')]),ctx.vertex_array(self.dark,[(buf,'3f 36x','pos')]))
            print(name,len(data)//3,flush=True)
        self.base['shadows']=0;self.base['reflection']=1;self.base['signage']=2
        self.finish['field']=3;self.finish['zbuffer']=4;self.finish['size']=(self.width,self.height)
        self.base['sun']=LIGHT
        sunview=View(0.,5.,12.,658.,math.degrees(math.asin(LIGHT[2])),math.degrees(math.atan2(LIGHT[0],LIGHT[1])))
        self.sunmat=projections(sunview,1).T.copy()
        self.base['lightM'].write(self.sunmat)
        self.buffer=ctx.buffer(reserve=4*self.width*self.height,dynamic=True)
    def draw(self,t,view,distance,unfold=1.05,aperture=30,mood=.8,jitter=(0.,0.),target_bytes=None,weight=1.):
        ctx=self.ctx;gl=self.gl
        ctx.enable(gl.DEPTH_TEST)
        viewmat=projections(view).T.copy()
        locs=[(n,(0,0,0),0,(1,1,1)) for n in ('shore','city','details','rails','station','tower')]
        for i,(x,y,z,rot) in enumerate(cars(distance)):
            locs.append((f'car{i-1}',(x,y,z),rot,(.745,.845,.92)))
        traffic=sail_traffic(t)
        self.base['skipper']=[(x,y,cos(a)/d,sin(a)/d) for x,y,_,a,d,_ in traffic[:4]]
        for x,y,z,angle,size,sail in traffic:
            locs.append(('sail' if sail else 'boat',(x,y,z),angle,(size,)*3))
        for pos,angle,size,dz in birds(t):
            locs.append(('bird',pos,angle,(size,)*3))
            locs.append(('wings',pos,angle,(size,size,size*dz)))
        self.sign.use(2)
        for k,pg,target in [(1,self.dark,self.depth_target),(-1,self.base,self.reflect_target),(0,self.base,self.normal_target)]:
            if k==-1 and view.el>83:continue
            target.use()
            target.clear(.74,.86,.92,1.,depth=1.)
            pg['clipM'].write(self.sunmat if k==1 else viewmat)
            pg['unfold']=unfold
            pg['flip']=-1 if k==-1 else 1
            pg['jitter']=(0,0) if k else (jitter[0]*2/self.width,jitter[1]*2/self.height)
            if k!=1:
                self.shadow.use(0)
                if k==0:self.water.use(1)
                else:self.sign.use(1)
                pg['time']=t;pg['eye']=axes(view)[2];pg['passMood']=mood
            for name,pos0,rot0,scale0 in locs:
                pg['move']=pos0;pg['rot']=(cos(rot0),sin(rot0));pg['stretch']=scale0
                self.geos[name][int(k==1)].render()
            if k==0:
                pg['move']=(0,0,0);pg['rot']=(1.,0.);pg['stretch']=(1,1,1)
                self.geos['ocean'][0].render()
        self.out_target.use();ctx.disable(gl.DEPTH_TEST)
        self.bg.use(3);self.z.use(4)
        self.finish['focus']=.5;self.finish['aperture']=aperture;self.finish['mood']=mood
        self.finish['unit']=self.width/view.span
        self.finish['weight']=weight
        self.finish['swapRB']=target_bytes is not None
        if weight<1:
            ctx.enable(gl.BLEND)
            ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE
        self.q.render(vertices=3)
        if weight<1:ctx.disable(gl.BLEND)
        if target_bytes is not None:
            if target_bytes is not False:self.out_target.read_into(target_bytes,components=4,alignment=1)
            return
        self.out_target.read_into(self.buffer,components=4,alignment=1)
        return self.buffer.read()
    def skimage(self,*a,**kw):
        raw=self.draw(*a,**kw)
        return sk.Image.frombytes(raw,(self.width,self.height),colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kOpaque_AlphaType,copy=True)
    def close(self):
        self.ctx.release()

def lineup():
    return [
        (2.,View(x=-40,y=18,z=13,span=352,el=42,az=-24),-73,1),
        (0.,View(x=0,y=0,z=0,span=620,el=90,az=0),-221,.23),
        (3.,solve_view((0,35,15),(960,554),198,24,12),-2,1),
        (3.4,solve_view((0,35,15),(869,457),314,29,25),0,1),
        (3.1,View(x=0,y=45,z=16,span=235,el=33,az=0),-9,1),
        (5.18,solve_view((0,35,15),(960,554),198,24,12),0.,1.05,52,.71),
        (1.36,solve_view((-163,-36,15),(671,392),474,55,-18),-186,.84,36,.71),
        (3.2,solve_view((-51,34,15),(736,466),296,38,-16),-57,1.05,41,.71),
        (5.7,solve_view((0,35,15),(904,526),153,17,5),0.,1.05,54,.71)
    ]
def stillcheck(indices,width):
    t0=time.perf_counter()
    m=Miniature(width,1.25,2048)
    print('built',round(time.perf_counter()-t0,3),flush=True)
    try:
        for i in indices:
            guard.budget(P,10)
            t0=time.perf_counter()
            frame=m.skimage(*lineup()[i])
            print('still',i,round(time.perf_counter()-t0,3),flush=True)
            frame.save(str(P/'proof'/f'quay{i}.png'),sk.kPNG)
    finally:m.close()
if __name__=='__main__':
    stillcheck([int(i) for i in sys.argv[1:]] or [0],1440)

