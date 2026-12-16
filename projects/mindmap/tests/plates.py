import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
from glyph import *
import moderngl as m
guard.budget(C,10)
ctx=m.create_standalone_context(require=330)
prog=ctx.program(vertex_shader="""#version 330
void main(){
    vec2 q=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(q*2.-1.,0.,1.);
}""",fragment_shader=source('plate.glsl'))
vao=ctx.vertex_array(prog,[])
fbo=ctx.framebuffer([ctx.texture((960,540),4)])
p=plate('yellow',885,.009,92,8)
s=distance(p)
tex=ctx.texture((s.shape[1],s.shape[0]),1,s.tobytes(),dtype='f2')
tex.repeat_x=tex.repeat_y=False
tex.filter=(m.LINEAR,m.LINEAR)
tex.use(0)
fbo.use()
prog['title'].value=0
prog['size'].value=fbo.size
for j,(t,k,u,z,l,s) in enumerate([(1.,.7,.74,.018,1.,0.),(.85,.8,1.2,.013,1.,1.),(.78,-.9,.15,.035,.94,2.),(.87,.75,-.53,.022,.97,2.)]):
    for name,val in zip(('time','skew','turns','layers','lens','style'),(t,k,u,z,l,s)):prog[name].value=val
    vao.render(m.TRIANGLES,vertices=3)
    img=np.frombuffer(fbo.read(),np.uint8).reshape((540,960,3))
    cv.imwrite(str(F/f'typeA{j}.png'),img[:,:,::-1])
    print(j,img.min(),img.max(),img.mean(),ctx.error,flush=True)

