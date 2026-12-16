"""Measure real ink separation in the lower sentence and its release.

The two line masks, official lockup and colored rules are retained separately in
the four color channels of one proof. The first three shadows move with their
own letters, and deliberate overlaps between the rules and mark are measurable.
The production fragment and source masks are used directly.
"""
from instrument import *
import farewell,json
from timing import FPS

def program(s):
    z=glsource("types.glsl")
    # Keep the native fill, outline and wipe equations. Read each line with its
    # colored shadows in isolation, separating the spark from the four rules.
    z=z[:z.index("vec3 typeImage")]
    z=z.replace("page=mix(page,realLogo,show);",
                "page=vec3(strength(realLogo)*show,.0,.0);")
    z=z.replace("page=mix(page,pen,a*exposure*tail*k);",
                "page.g=max(page.g,strength(pen)*a*exposure*tail*k);")
    z+="""
    in vec2 st;
    void main() {
        vec2 p=(st-.5-jitter)*FRAME;
        vec2 pos=p/(1.+.021*phase(40.083,41.945));
        float off=quint((clock-41.847-.163*(.5+p.x/1668.))/.461);
        float a=strength(title(vec3(1.),pos,off));
        float b=strength(sentence(vec3(1.),pos,off));
        vec2 c=signoff(vec3(.0),p,off).rg;
        fragColor=vec4(a,b,c);
    }
    """
    prefix="#version 430\n#define FINE\n"+LIB+"""
    float strength(vec3 c){return 1.-min(c.r,min(c.g,c.b));}
    """
    shader=s.ctx.program(vertex_shader=SCREEN,fragment_shader=prefix+z)
    s.use(shader,farewell.resources(s))
    return shader,s.ctx.vertex_array(shader,[])

def linegap(a,b):
    # Number of completely empty rows in a column that contains both lines.
    overlap=np.logical_and(a.any(axis=0),b.any(axis=0))
    if not np.any(overlap):return
    gap=b.argmax(axis=0)-(len(a)-a[::-1].argmax(axis=0))
    x=int(np.argmin(np.where(overlap,gap,len(a)+1)))
    return int(gap[x]),x

def proof(width=384):
    s=Stage(width,True)
    p,q=program(s);s.out.use();s.ctx.disable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
    full={}
    for i in [*range(2374,2442),2461,2490,*range(2516,2576),2599,2711]:
        if i%18==0:guard.budget(D)
        s.clock=i/FPS;configure(p,**s.camera())
        q.render(gl.TRIANGLES,vertices=3)
        rgba=np.frombuffer(s.out.read(components=4,alignment=1),dtype=np.uint8).reshape((s.h,s.w,4))
        a,b,c,d=np.moveaxis(rgba>68,-1,0)
        row={'frame':i,'pixels':[int(u.sum()) for u in (a,b,c,d)],'mark_and_rules':int((c&d).sum()),'type_and_mark':int(((a|b)&c).sum())}
        g=linegap(a,b)
        if g is not None:row.update(gap=g[0],x=g[1])
        full[i]=row
    print(width,'narrowest gap',min((v['gap'],i,v['x']) for i,v in full.items() if 'gap' in v and i<2516))
    print('type against the mark',max((v['type_and_mark'],i) for i,v in full.items()))
    print('pen meets spark or letters',[(i,v['mark_and_rules']) for i,v in full.items() if v['mark_and_rules']])
    out=D/'cache'/f'proof-{width}.json'
    out.write_text(json.dumps(list(full.values()),indent=2)+'\n','utf8')
    return full

if __name__=='__main__':
    proof(*map(int,sys.argv[1:]))

