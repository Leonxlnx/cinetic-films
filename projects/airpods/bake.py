"""One-time diffuse visibility bake for the Quick Look mesh.
Only the four moving parts are cached. Inter-object shading is evaluated on set.
The z comparisons are in centimetres.
"""
from core import *
import time

VERT='''#version 430
uniform mat3 A;
in vec3 p;
void main(){
    gl_Position=vec4(A*p,1.);
}'''
FRAG='''#version 430
void main(){}'''
CS='''#version 430
layout(local_size_x=64) in;
layout(std430,binding=0) readonly buffer Buf { vec4 vn[]; };
layout(std430,binding=1) buffer Acc { vec4 accum[]; };
uniform sampler2D depth;
uniform mat3 A;
uniform vec3 L;
uniform float span;
uniform uint count;
void main(){
    uint i=gl_GlobalInvocationID.x;if(i>=count)return;
    vec3 n=vn[i*2u+1u].xyz;
    float cosine=max(0.,dot(n,L));
    if(cosine<.01)return;
    vec3 p=vn[i*2u].xyz+n*.0024;
    vec3 q=A*p*.5+.5;
    float v=0.;
    float diff;
    vec2 h=.25/vec2(textureSize(depth,0));
    for(int k=0;k<4;k++){
        vec2 st=q.xy+vec2(float(k%2)*2.-1.,float(k/2)*2.-1.)*h;
        diff=(q.z-textureLod(depth,st,0.).x)*span;
        v+=1.-smoothstep(.0008,.0018+.0016/max(.08,cosine),diff);
    }
    v*=.25;
    accum[2u*i]+=vec4(L*v, v)*cosine;
    accum[2u*i+1u]+=vec4(L,1.)*cosine;
}'''

def bake(rays=232,res=1792):
    ctx=gl.create_standalone_context(require=430)
    p=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
    comp=ctx.compute_shader(CS)
    depth=ctx.depth_texture((res,res))
    depth.compare_func='';depth.filter=(gl.NEAREST,gl.NEAREST)
    target=ctx.framebuffer([],depth)
    start=time.monotonic()
    fields={}
    ctx.enable_only(gl.DEPTH_TEST)
    data=np.load(ASSETS/'airpods.npz')
    for i in [0,1,2,3]:
        budget(HERE)
        allverts=data['part'+str(i)]
        center=(allverts[:,:3].max(0)+allverts[:,:3].min(0))*.5
        centered=np.ascontiguousarray(allverts[:,:3]-center)
        span=float(np.linalg.norm(centered,axis=1).max())*2.12
        pos=ctx.buffer(centered)
        vao=ctx.vertex_array(p,[(pos,'3f','p')])
        uniq,indices=np.unique(np.ascontiguousarray(allverts[:,:6]),axis=0,return_inverse=True)
        a=np.zeros((len(uniq),8),'f4')
        a[:,:3]=uniq[:,:3]-center
        a[:,4:7]=uniq[:,3:6]
        count=len(a)
        verts=ctx.buffer(a);verts.bind_to_storage_buffer(0)
        a.fill(0.)
        scores=ctx.buffer(a);scores.bind_to_storage_buffer(1)
        for k in range(rays):
            if k%16==0:budget(HERE);ctx.finish()
            y=(k+.5)*2/rays-1
            r=sqrt(1-y*y)
            d=np.pi*(3-np.sqrt(5))*k
            l=vec(r*cos(d),y,r*sin(d))
            proj=lookat(l)[:3,:3]*vec(1,1,-1)[:,None]*(2./span)
            target.use()
            target.clear(depth=1)
            bind(p,A=proj)
            vao.render()
            depth.use(0)
            bind(comp,A=proj,L=tuple(l),count=count,span=span,depth=0)
            comp.run((count+63)//64)
            ctx.memory_barrier()
        ctx.finish()
        vals=np.frombuffer(scores.read(),dtype='f4').reshape(-1,8)
        out=vals[:,:4]/np.maximum(.001,vals[:,7:])
        out[:,:3]-=vals[:,4:7]/np.maximum(.001,vals[:,7:])*out[:,3:]
        print(i, count,'points', np.quantile(out[:,3],[.05,.25,.5,.75,.95]), round(time.monotonic()-start,1),'sec',report(HERE),flush=True)
        fields[f'part{i}']=np.ascontiguousarray(out[indices.reshape(-1)],dtype='f2')
        for obj in [pos,verts,scores,vao]:obj.release()
    fields['sha']=data['sha']
    np.savez(HERE/'visibility.npz',**fields)
if __name__=='__main__':bake()
