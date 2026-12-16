"""Light returned from the responsive image, including a real two-surface projection."""
from mobile import *
def construct(scene):
    if 'bounce' in scene.programs:return
    g=scene.gl
    scene.bounce=scene.buffer('bounce',(1024,1024),'f2',2)
    scene.alloc+=1398101
    print('including bent light',round(scene.alloc/2**20,2),'MiB',flush=True)
    if scene.alloc>178e6:raise RuntimeError('GL budget')
    vert=source('facet.vert')
    transport=vert[:vert.index('    float w=1.-where.z*opts.y;')]+source('bounce.vert')+'\n}\n'
    secondary='uniform int start;\n'+vert.replace('float j=float(gl_InstanceID);','float j=float(gl_InstanceID+start);')
    prefix='uniform sampler2D bounce;\nuniform vec4 optical;\n'
    field=prefix+source('field.glsl').replace('    outPixel=vec4(adaptiveSky(base,dusk,opts.w),1.);',source('floor.glsl'))
    shades=source('facet.glsl')
    crystal=prefix+'uniform sampler2D panelImage;\nuniform vec4 panel;\nuniform sampler2D under;\n'+shades.replace('    color=exposure(color);','    color=exposure(color);\n'+source('sapphire.glsl'))
    scene.compile('bounce',source('bounce.glsl'),transport,scene.geo,scene.idx)
    scene.compile('floor',field)
    scene.compile('secondary',shades,secondary,scene.geo,scene.idx)
    scene.compile('sapphire',crystal,secondary,scene.geo,scene.idx)
def optical(scene,info,density=.46,through=.89,strength=1.,light=.42,panel=(.0,.0,.0,.0)):
    construct(scene)
    g=scene.gl
    scene.shadow(info)
    scene.bounce.clear(.0,.0,.0,.0)
    g.enable(gl.BLEND)
    g.blend_func=gl.ONE,gl.ONE
    scene.use('bounce',scene.bounce,castOnly=0,**info).render(gl.TRIANGLES,instances=12)
    g.disable(gl.BLEND)
    scene.units['bounce'].build_mipmaps(0,8)
    config=(density,through,strength,light)
    scene.full('floor',scene.image,('castMap','bounce'),optical=config,**info)
    g.enable(gl.DEPTH_TEST)
    scene.use('secondary',scene.image,('castMap',),castOnly=0,start=6,**info).render(gl.TRIANGLES,instances=6)
    g.disable(gl.DEPTH_TEST)
    scene.keep('back')
    g.enable(gl.DEPTH_TEST)
    scene.use('sapphire',scene.image,('castMap','bounce',('under',scene.units['back']),('panelImage',scene.units['fore'])),castOnly=0,start=0,optical=config,panel=panel,**info).render(gl.TRIANGLES,instances=6)
    g.disable(gl.DEPTH_TEST)
def light_test(scene,t):
    v,n=divmod(round(t),10)
    p=[
      ((-17.,12.,-11.),405.,961.,536.),
      ((-54.,9.,12.),638.,961.,538.),
      ((-26.,48.,-9.),914.,1006.,618.),
      ((31.,61.,18.),1203.,712.,684.),
      ((22.,-28.,27.),509.,995.,548.),
      ((-42.,-39.,14.),896.,834.,681.)
    ][n]
    rot,r,x,y=p
    k=1.
    info=pose(k,r,x,y,rot=rot,spin=.18+.173*n,focus=.358,model=8,finish=4,
           gesture=(.14,.0,.0,.0),night=1.,wave=.26)
    scene.clear()
    glass=[(.56,1.12,1.,.11),(.18,.48,1.,.88),(.042,.23,.7,.25),(.344,.36,1.,.0)][v]
    optical(scene,info,*glass)
if __name__=='__main__':
    posebook(light_test,'deep',[[10*i+k for k in range(6)]for i in range(4)],width=432)
