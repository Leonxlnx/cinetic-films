"""The kingfisher. A continuous anatomical profile, 3D vanes, coverts and articulated wings."""
from shape import *
from scipy.interpolate import PchipInterpolator
# Profile records x, center height, and maximum vertical and lateral radii (mm).
profile=np.array([
    [-48.,1.16,.22,.33],[-45.,1.28,3.98,5.7],[-42.,.89,6.35,7.36],
    [-36.,.58,8.52,9.48],[-31.,.2,10.43,11.38],[-22.,-.52,13.58,13.67],
    [-12.,-1.42,15.82,15.68],[-3.,-1.39,16.86,16.17],[5.,.04,15.92,15.23],
    [11.,1.95,14.55,13.82],[15.,3.31,14.03,13.56],[23.,5.42,14.12,13.89],
    [29.,6.19,13.38,12.41],[34.,6.17,11.15,10.59],[38.,5.44,8.46,8.28],
    [41.,4.46,5.65,5.85],[43.,3.69,3.49,3.81],[45.,3.32,1.26,2.1],[46.3,3.24,.03,.06]
])
shape=PchipInterpolator(profile[:,0],profile[:,1:],axis=0)
def core(x,t):
    y,h,w=np.moveaxis(shape(x),-1,0)
    return vec(x,y+h*np.sin(t),w*np.cos(t))
def ornithology():
    g=Mesh();rng=np.random.default_rng(1284)
    x,t=np.meshgrid(np.linspace(-48,46.3,102),np.linspace(0,2*pi,104),indexing='ij')
    pos=core(x,t);nn=normalize(np.cross(np.gradient(pos,axis=0),np.gradient(pos,axis=1)))
    g.grid(pos,vec(x,t*13.,0.),0,n=nn)
    # Plumage, modeled roots and raised tapered tips. Each plume has its own UV.
    count=0
    for part in range(3):
        length,width,first,last,nrows,nt=(3.76,1.45,-43.,9.,30,74) if part==0 else ((2.63,1.16,8.95,39.6,24,85) if part==1 else (1.60,.92,39.,43.6,6,47))
        i,j=np.meshgrid(np.linspace(first,last,nrows),np.arange(nt),indexing='ij')
        span=2*pi/nt
        ph=(j+(np.arange(nrows)%2)[:,None]*.5+rng.uniform(-.135,.135,i.shape))*span
        x=(i+rng.uniform(-.37,.37,i.shape)).ravel()
        t=ph.ravel()
        roi=core(x,t)
        tangent=normalize(core(x+.04,t)-core(x-.04,t))
        side=normalize(core(x,t+.01)-core(x,t-.01))
        normal=normalize(np.cross(tangent,side))
        sweep=normalize(-tangent+side*(.136*np.cos(t*2.7)+rng.normal(0,.107,len(x)))[:,None])
        side=normalize(np.cross(normal,sweep))
        num=len(x);count+=num
        L=rng.uniform(.86,1.21,num)*length
        W=rng.uniform(.77,1.17,num)*width
        U,V=np.meshgrid(np.array([0.,.42,.78,.966,1.]),[-1.,-.24,.26,1.],indexing='ij')
        u=U[None,:,:,None];v=V[None,:,:,None]
        # Single central rachis, round camber and a serrated outer silhouette.
        shaft=roi[:,None,None,:]+sweep[:,None,None,:]*L[:,None,None,None]*(u-.17)
        flank=.61*W[:,None,None,None]*np.sqrt(np.maximum(.001,1.-u**6))*v
        rise=L[:,None,None,None]*(.024+.087*u-.034*v**2-.017*u*u)
        xyz=shaft+flank*side[:,None,None,:]+rise*normal[:,None,None,:]
        nm=normalize(normal[:,None,None,:]+v*side[:,None,None,:]*.091+(.054-u*.10)*sweep[:,None,None,:])
        ids=rng.uniform(-1,1,num)
        uv=vec(U[None],V[None],ids[:,None,None])
        ntri=tris(*U.shape)
        tri=(ntri[None,:,:]+(np.arange(num)*U.size)[:,None,None]).reshape(-1,3)
        g.add(xyz,nm,uv,1,part,tri)
    # Sculpted upper and lower bill converge on one fine point, with a physical seam.
    for sign in (-1,1):
        a,b=np.meshgrid(np.linspace(0,1,66),np.linspace(0,pi,29),indexing='ij')
        x=34.55+46.35*a
        cy=3.76+.74*a-.24*a*a
        w=4.88*(1.-a)**.904+.05
        h=(4.53 if sign==1 else 2.96)*(1.-a)**.89+.027
        h*=1.+.037*np.cos(13.2*a)
        yy=(np.sin(b)**1.17)*h+.024*(1-a)
        bb=vec(x,cy+yy*sign,w*np.cos(b))
        g.grid(bb,vec(a,b,0.),2,float(sign),flip=sign<0)
    for sign in [-1,1]:
        g.orb((31.53,7.74,11.66*sign),(3.65,3.49,1.54),3,float(sign),22)
        g.orb((31.41,7.61,12.16*sign),(3.17,3.09,1.63),4,float(sign),28)
        g.orb((44.6,5.52,3.54*sign),(1.20,.32,.18),5,float(sign),10)
    # Tail fans with a small lag behind the thorax.
    for k in range(12):
        t=(k-5.5)/5.5
        u,w=np.meshgrid(np.linspace(0,1,19),np.array([-1.,-.7,-.38,-.1,0,.14,.56,.89,1.]),indexing='ij')
        xx=-35.6-u*(36.2-6*t*t)
        zz=5.*t+u*t*7.7+2.3*w*np.sqrt(np.maximum(.0001,1.-u**12))
        yy=1.37+.65*np.sin(u*pi)-3.32*u-1.1*t*t-.31*w*w-.27*w
        xyz=vec(xx,yy,zz)
        g.grid(xyz,vec(u,w,k),6,float(t))
    # Two short orange shanks and fine curved toes in their folded flight position.
    for sgn in [-1,1]:
        g.tube([[-23.,-6.,4.2*sgn],[-28.,-8.67,4.7*sgn],[-34.8,-9.17,5.4*sgn],[-40.,-8.52,5.8*sgn]],[1.68,1.17,.92,.72],7)
        g.orb((-39.97,-8.51,5.79*sgn),(.98,.86,1.04),7,steps=8)
        for k in [-1,0,1]:
            pts=[[-39.7,-8.6,sgn*(5.78+.22*k)],[-42.,-8.62-.23*k,sgn*(5.74+.59*k)],[-45.1,-8.05-.32*k,sgn*(5.83+.86*k)],[-47.62+1.23*k*k,-7.21,sgn*(5.88+1.04*k)]]
            g.tube(pts,[.56,.52,.45,.37],7,steps=8)
            p=pts[-1]
            g.tube([p,np.array(p)+[-.74,.65,0],np.array(p)+[-.72,1.19,.06]],[.33,.16,.01],5,steps=8)
    for sign in (-1,1):
        g.orient(id=float(sign))
        # Base contour through the secondary and primary tips. The distribution and
        # overlapping widths make the emargination visible as the hand extends.
        ends=[(-42.1,19.),(-45.4,24.8),(-46.35,31.7),(-46.7,38.85),(-47.5,46.0),
              (-48.6,53.35),(-48.,60.1),(-47.3,66.68),(-47.0,73.45),(-46.39,80.58),
              (-45.46,87.44),(-43.64,94.82),(-40.72,101.74),(-36.0,108.63),
              (-29.94,114.02),(-23.81,118.58),(-17.53,121.2),(-10.2,121.88),(-3.2,120.17),(3.4,114.53)]
        def shaft(i):
            t=i/19.
            x=np.interp(i,[0,3,7,10,14,19],[-5.7,-5.7,-3.3,2.98,6.3,12.4])
            z=np.interp(i,[0,3,7,10,14,19],[11.3,21.8,36.4,46.6,53.,62.6])
            return np.array([x,z])
        def feather(start,tip,width,mat,idx,layer,thickness=.77):
            u,v=np.meshgrid(np.array([0,.068,.151,.239,.349,.483,.598,.712,.796,.873,.923,.958,.985,.995,1.]),np.array([-1.,-.84,-.63,-.34,-.08,0.,.08,.44,.77,1.]),indexing='ij')
            ray=tip-start
            axis=normalize(ray)
            side=np.array([axis[1],-axis[0]])
            axisratio=np.clip((idx-9.)/10.,0.,1.) if mat==10 else .05
            vpos=v*(1.-np.sign(v)*(.115+axisratio*.124))
            half=width*.5*(.53+.47*np.sin(.22+u*2.35))*np.maximum(.0001,1-u**14)**(.415+axisratio*.205)
            half*=1.-.048*np.exp(-((u-.754)*9.)**2)*axisratio
            bend=(-.72-1.21*axisratio)*np.sin(pi*u)+(u**3)*1.76*axisratio
            pos=start+ray*u[:,:,None]+(vpos*half+bend)[:,:,None]*side
            x,z=pos[:,:,0],pos[:,:,1]
            # Raise each cover row at root and seat its outer edge on the next.
            h=layer+2.1*np.sin(np.clip((z-10.)/112.,0.,1.)*pi)-.092*(x+3.)**2/41.
            h+=thickness*(.19-.5*v*v+.41*v-.10*u)+.07*np.sin(.13*z+idx)
            xyz=vec(x,h+2.34,z*sign)
            uv=vec(u,v,idx)
            g.grid(xyz,uv,mat,layer,flip=sign<0)
        for k,end in enumerate(ends):
            feather(shaft(k),np.array(end),10.67 if k<14 else 10.77-.17*(k-14),10,k,0.)
        # Curved shoulder and leading-edge solid.
        u,v=np.meshgrid(np.linspace(0,1,58),np.linspace(0,2*pi,38),indexing='ij')
        z=8.34+77.8*u
        xx=np.interp(u.ravel(),[0,.18,.39,.66,.80,1],[9.3,6.8,10.48,13.26,13.86,7.24]).reshape(u.shape)
        xx+=.64*np.sin(u*2*pi)
        ww=11.38*(1.-u)**.62+.02
        hh=4.22*(1.-u)**.94+.08
        xyz=vec(xx+ww*np.cos(v)-ww*.57,3.41+hh*np.sin(v)+.52*np.sin(u*pi),z*sign)
        g.grid(xyz,vec(u,v,z),11,0.,flip=sign>0)
        # Separate leading mantle row with a varying little recurved edge.
        def mantle(u,v):
            z=8.34+77.8*u
            xx=np.interp(u.ravel(),[0,.18,.39,.66,.80,1],[9.3,6.8,10.48,13.26,13.86,7.24]).reshape(u.shape)+.64*np.sin(u*2*pi)
            ww=11.38*(1.-u)**.62+.02
            hh=4.22*(1.-u)**.94+.08
            return vec(xx+ww*(np.cos(v)-.57),3.41+hh*np.sin(v)+.52*np.sin(u*pi),z*sign)
        rows=25
        for coat in (-1,1):
            i,j=np.meshgrid(np.arange(rows),np.arange(7),indexing='ij')
            start=(.015+.90*(i+.33*(j%2)+rng.uniform(-.135,.135,i.shape))/rows).ravel()
            theta=(.015+.365*(j+rng.uniform(-.16,.16,j.shape))).ravel()
            m=len(start)
            idd=rng.uniform(-1,1,m)
            U,V=np.meshgrid([0.,.37,.68,.84,.961,1.],[-1.,-.44,.0,.44,1.],indexing='ij')
            u=U[None];v=V[None]
            seed=idd[:,None,None]
            d=start[:,None,None]
            w0=theta[:,None,None]
            tail=np.sqrt(np.clip(1.-u**6,.001,1.))
            wq=.69*u+.086*seed+.322*v*tail
            uq=d+.048*u-.004*v*tail
            vq=(w0+wq)*coat
            base=mantle(uq,vq)
            nm=normalize(vec(np.cos(vq)*.82,np.sin(vq),sign*(.14-.022*v)))
            rise=.18+.24*u+.064*seed+.07*(1-v*v)-.133*d
            pos=base+nm*rise[:,:,:,None]
            uv=vec(u,v,seed)
            tri=(tris(*U.shape)[None]+(np.arange(m)*U.size)[:,None,None]).reshape(-1,3)
            g.add(pos,nm,uv,17,coat,tri)
        # Three staggered rows of coverts with smaller shafts at the shoulder.
        for row,(num,length,level,width) in enumerate([(21,.57,1.19,9.07),(20,.405,2.08,8.74),(19,.27,2.91,8.54),(17,.175,3.67,7.64)]):
            for i in range(num):
                j=(i+.28*(row%2))/(num-.66)*19.
                j=min(j,19.)
                base=shaft(j);j0=min(18,int(j))
                dest=mix(np.array(ends[j0]),np.array(ends[j0+1]),j-j0)
                offset=np.array([1.37+row*1.52,1.38*row])
                start=base+offset
                tip=mix(base,dest,length+rng.uniform(-.038,.017))+offset*.51
                tip+=np.array([-1.38,1.55])
                feather(start,tip,width*(1.-.052*row),12+row,i+.12*row,level,.57)
        # Shorter golden underwing coverts.
        for i in range(17):
            j=19.*i/16.
            base=shaft(j);dest=np.array(ends[round(j)])
            feather(base,mix(base,dest,.44)+[-.83,0],9.26,16,i,-.81,.49)
    print('Airframe',count,'individual body plumes, 10 primaries per wing',g.n,'vertices',flush=True)
    return g.assemble()

SKY="""#version 330
in vec2 uv;
uniform float time, mode;
out vec4 outColor;
float noise(vec2 p){
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
float beam(vec2 p,vec2 origin,float r){vec2 d=(p-origin)/r;return exp(-dot(d,d));}
void main(){
    vec2 p=uv;float t=time;
    float high=beam(p,vec2(.31+.035*t,.65),.37);
    vec3 a=mix(vec3(.71,.83,.88),vec3(.953,.967,.968),p.y);
    a=mix(a,vec3(.992,.971,.929),high*.77);
    vec3 blue=mix(vec3(.024,.146,.256),vec3(.29,.64,.76),p.y);
    blue=mix(blue,vec3(.69,.85,.85),high*.93);
    blue+=vec3(.11,.08,.04)*beam(p,vec2(.84+.19*sin(t*.4),.31),.148);
    vec3 paper=mix(vec3(.899,.895,.86),vec3(.995,.99,.97),high);
    vec3 c=mix(mix(a,blue,min(mode,1.)),paper,max(0.,mode-1.));
    outColor=vec4(c+(noise(gl_FragCoord.xy)-.5)*.003,1.);
}"""
class BirdKey:
    """Depth pass from the right softbox using the animated wing geometry."""
    def __init__(self,c,air,vertices,triangles,side=1152):
        self.c=c;self.side=side
        self.depth=c.depth_texture((side,side))
        self.depth.compare_func='<='
        self.depth.filter=(gl.LINEAR,gl.LINEAR)
        self.depth.repeat_x=self.depth.repeat_y=False
        self.target=c.framebuffer(depth_attachment=self.depth)
        source=(D/'plume.vert').read_text(encoding='ascii')
        source=source.replace('#version 330','#version 330\n#define OCCLUSION_PASS')
        frag="""#version 330
centroid in vec3 vLocal;
flat in float vCode;
void main(){
    if(vCode>=9.&&abs(vLocal.y)>.971)discard;
}"""
        self.program=c.program(vertex_shader=source,fragment_shader=frag)
        # The loft casts the combined shadow of the body. Removing the
        # shallow fuzz gives the light a stable silhouette in the macro.
        index=triangles[vertices[triangles[:,0],9]!=1.]
        self.indices=c.buffer(index.astype('i4').tobytes())
        self.va=c.vertex_array(self.program,[(air.vb,'3f 12x 3f 3f','position','local','surface')],self.indices)
    def draw(self,pose,phase):
        axis=normalize(np.array((.71+.16*pose.lamp,.88,.68)))
        x=normalize(np.cross([.0,1.,.0],axis))
        y=np.cross(axis,x)
        view=np.stack([x,y,axis])@pose.mat()
        self.target.use();self.c.viewport=(0,0,self.side,self.side)
        self.target.clear(depth=1.)
        self.c.disable(gl.CULL_FACE|gl.BLEND);self.c.enable(gl.DEPTH_TEST)
        setval(self.program,toLamp=view,phase=phase)
        self.va.render(gl.TRIANGLES)
        return view
    def release(self):
        for item in [self.va,self.indices,self.program,self.target,self.depth]:item.release()

class Kingfisher:
    def __init__(self,c):
        self.c=c
        self.sky=Pass(c,SKY)
        self.p=program(c,'plume')
        geo=ornithology()
        self.obj=Batch(c,geo,self.p)
        self.key=BirdKey(c,self.obj,*geo)
        self.shade=.81
    def draw(self,target,pose,phase=0.,time=0.,bg=0.,mask=False):
        key=self.key.draw(pose,phase)
        target.use()
        if not mask:self.sky.draw(mode=bg,time=time)
        self.c.enable(gl.DEPTH_TEST)
        pose.write(self.p)
        self.key.depth.use(4)
        # A physical 69.6 x 42.96 mm aperture shows a slightly narrower crop
        # of the camera gate. Preserve the proportions of the model on paper.
        aspect=1920.*target.h/(1080.*target.w)
        setval(self.p,phase=phase,toLamp=key,shadeMap=4,shadeWeight=self.shade,apertureRatio=aspect)
        self.obj.render()
    def release(self):
        for x in [self.key,self.obj,self.p,self.sky]:x.release()

def proofs(width=1280,label='flight'):
    start=time.monotonic()
    c=gl.create_standalone_context(require=330)
    guard.budget(D,10)
    b=Kingfisher(c);tar=Target(c,width,samples=4)
    print('Build',round(time.monotonic()-start,3),guard.report(D))
    cases=[(1.48,-17.,17.,-6.,5.17,0.),(4.63,-23.,23.,-7.,5.43,1.),(.0,-18.,22.,-10.,6.9,2.),(2.85,-3.,-33.,5.,6.34,1.),(5.15,-7.,43.,0.,4.18,2.),(3.91,-8.,10.,-5.,17.6,0.)]
    for i,(p,y,a,r,s,col) in enumerate(cases):
        pose=Pose(xy=(945,591 if i==0 else 473),s=s,yaw=y,pitch=a,roll=r)
        if i==5:pose.a=(25,4,0)
        start=time.monotonic()
        b.draw(tar,pose,p,bg=col)
        out=tar.read()
        print(i,round(time.monotonic()-start,3))
        write_jpg(out,f'{label}-{i}.jpg')
    print(guard.report(D));b.release();tar.release();c.release()
if __name__=='__main__':proofs(int(sys.argv[1]) if len(sys.argv)>1 else 1280)
