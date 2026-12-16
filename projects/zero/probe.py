"""Color and geometry assertions for a hero pose at delivery density."""
from garden import *
import garden
base=garden.shader
extra="""
    if(organ==0) {
      if(reveal.z==1.)c=vec3(species.x/27.,species.z,species.w);
      if(reveal.z==2.)c=n*.5+.5;
      if(reveal.z==3.)c=vec3(occ,st);
      if(reveal.z==4.)c=vec3(any(isnan(c))?1.:0.,any(isinf(c))?1.:0.,.077);
      if(reveal.z==5.)c=vec3(species.y,fract(species.x*.39),species.z);
    }
"""
def debugShader(name,*a,**kw):
    s=base(name,*a,**kw)
    if name=='plant.frag':
        s=s.replace('fragColor=vec4(max(c,vec3(0.)),z);',extra+'fragColor=vec4(max(c,vec3(0.)),z);')
    return s
garden.shader=debugShader
r=Garden(1280,720,2)
pose=Pose(1.,3.2,1.255,5.,1.365,.143)
orig=Garden.show
for i in range(6):
    raw=Path(P/'garden.py').read_text().replace('p.ivory,0.,1.','p.ivory,'+str(i)+'.0,1.')
    import textwrap
    func=textwrap.dedent(raw[raw.index('    def show(self'):raw.index('    def render(self')])
    exec(func)
    q=show(r,pose)
    arr=np.frombuffer(q.read(components=4,alignment=1),np.uint8).reshape(720,1280,4)[::-1]
    print(i,arr[206,699],arr[175,718],arr[184,692],arr[212,545],flush=True)
    cv.imwrite(str(P/'review'/f'd{i}.jpg'),cv.cvtColor(arr[100:390,450:817],cv.COLOR_RGBA2BGR))
r.close()
