"""Directional occlusion volumes for the moving parts.

Each material surface already has separate visibility from its own geometry.
This bake records the *other* side of contact. A world-space point near an
earpiece can ask how much of its diffuse hemisphere that earpiece blocks.
First-order spherical harmonics retain the directional term. The volume is
evaluated in object space so incoming parts cast on the interior of the case
and the interior of the case casts back onto the incoming parts.
"""
from core import *
import time,argparse

VERT='''#version 430
uniform mat3 A;
in vec3 center;
void main(){
    gl_Position=vec4(A*center,1.);
}'''
FRAG='''#version 430
void main(){}'''
CS='''#version 430
layout(local_size_x=8,local_size_y=8,local_size_z=4) in;
layout(rgba16f,binding=0) uniform image3D volume;
uniform sampler2D depth;
uniform mat3 A;
uniform vec3 L;
uniform vec3 extent;
uniform float span;
void main(){
    ivec3 ijk=ivec3(gl_GlobalInvocationID);
    ivec3 dims=imageSize(volume);
    if(any(greaterThanEqual(ijk,dims)))return;
    vec3 loc=((vec3(ijk)+.5)/vec3(dims)-.5)*extent;
    vec3 uvw=A*loc*.5+.5;
    if(any(lessThan(uvw.xy,vec2(.0)))||any(greaterThan(uvw.xy,vec2(1.))))return;
    float sampleDepth=textureLod(depth,uvw.xy,0.).x;
    if(sampleDepth>.999995)return;
    float crossing=(uvw.z-sampleDepth)*span;
    float visible=smoothstep(-.0016,.0048,crossing);
    if(visible<.001)return;
    vec4 old=imageLoad(volume,ijk);
    imageStore(volume,ijk,old+vec4(L,1.)*visible);
}
'''

def encode(texture,dims,rays):
    w,h,d=map(int,dims)
    # Store xyz in signed channels centered at byte 128. For a hemisphere
    # the magnitude of the first directional moment is exactly 1/4.
    data=np.frombuffer(texture.read(alignment=1),dtype='f2').reshape(d,h,w,4)
    packed=np.zeros(data.shape,'u1')
    for j in range(0,d,8):
        x=data[j:j+8].astype('f4')/rays
        x[:,:,:,:3]=128.+x[:,:,:,:3]*496.
        x[:,:,:,3]*=255.
        packed[j:j+8]=np.rint(np.clip(x,.0,255.)).astype('u1')
    return packed

def bake(path,rays=180,scale=.043,res=896,horizon=1.38):
    ctx=gl.create_standalone_context(require=430)
    p=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
    comp=ctx.compute_shader(CS)
    depth=ctx.depth_texture((res,res))
    depth.repeat_x=depth.repeat_y=False
    depth.compare_func='';depth.filter=(gl.NEAREST,gl.NEAREST)
    target=ctx.framebuffer([],depth)
    start=time.monotonic()
    fields={}
    ctx.enable_only(gl.DEPTH_TEST)
    data=np.load(ASSETS/'airpods.npz')
    middle=[];ranges=[]
    for i in [0,1,2,3]:
        budget(HERE)
        allverts=data['part'+str(i)]
        center=(allverts[:,:3].max(0)+allverts[:,:3].min(0))*.5
        centered=np.ascontiguousarray(allverts[:,:3]-center)
        span=float(np.linalg.norm(centered,axis=1).max())*2.14
        dims=tuple(int(x) for x in (8.*np.ceil((2.*abs(centered).max(0)+2.*horizon)/(scale*8.))))
        extent=np.asarray(dims,'f4')*scale
        middle.append(center)
        ranges.append(extent)
        pos=ctx.buffer(centered)
        vao=ctx.vertex_array(p,[(pos,'3f','center')])
        probes=ctx.texture3d(dims,4,np.zeros((np.prod(dims),4),'f2').tobytes(),dtype='f2',alignment=1)
        probes.bind_to_image(0,read=True,write=True)
        bind(comp,depth=0,span=span,extent=tuple(extent))
        for k in range(rays):
            if k%12==0:budget(HERE);ctx.finish()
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
            bind(comp,A=proj,L=tuple(l))
            comp.run(dims[0]//8,dims[1]//8,dims[2]//4)
            ctx.memory_barrier()
        ctx.finish()
        field=encode(probes,dims,rays)
        fields[f'part{i}']=field
        print(i,dims,field[:,:,:,3].min(),field[:,:,:,3].max(),round(time.monotonic()-start,1),'sec',report(HERE),flush=True)
        for obj in [pos,probes,vao]:obj.release()
    fields.update(center=np.asarray(middle,'f4'),extent=np.asarray(ranges,'f4'),sha=data['sha'],rays=rays)
    np.savez(HERE/path,**fields)
    print(path,round((HERE/path).stat().st_size/1048576,2),'MiB',flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--rays',type=int,default=180)
    a.add_argument('--pitch',type=float,default=.043)
    a.add_argument('--res',type=int,default=896)
    a.add_argument('--horizon',type=float,default=1.38)
    a.add_argument('--out',default='presence.npz')
    args=a.parse_args()
    bake(args.out,args.rays,args.pitch,args.res,args.horizon)
