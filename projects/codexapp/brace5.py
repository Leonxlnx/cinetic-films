"""Explore the moving cut edge as the receipt opens to the two file surfaces."""
from gate import *
import revision,inspect
from pathlib import Path
BACKUP=SEE/'before-split'
BACKUP.mkdir(exist_ok=True)
for f in ('revision.py','files.vert','files.glsl'):
    p=BACKUP/f
    if not p.exists():p.write_text(source(f),'utf8')
def compile_parts(w=0,s=0,d=0,lift=0,mode=0):
    vert=(BACKUP/'files.vert').read_text('utf8')
    frag=(BACKUP/'files.glsl').read_text('utf8')
    driver=(BACKUP/'revision.py').read_text('utf8')
    if w:
        driver=driver.replace('gl.TRIANGLES,instances=2','gl.TRIANGLES,instances=4')
        vert=vert.replace('float i=float(gl_InstanceID);','float i=mod(float(gl_InstanceID),2.);')
        vert=vert.replace('vec3 warp(','vec3 bend(')
        vert=vert.replace('void main(){',source('ledge.vert.test').replace('WI',str(float(w)))+'\nvoid main(){\n    fiber=vec2(float(gl_InstanceID>=2),grid.y);')
        frag='in vec2 fiber;\n'+frag
        frag=frag.replace('    float delta=',source(['ledge-clear.glsl.test','ledge-bright.glsl.test'][mode]).replace('LIFT',str(float(lift)))+'\n    float delta=')
        frag=frag.replace('    float rank=',source('ledge-light.test').replace('ST',str(float(s)))+'\n    float rank=')
    if d:
        vert=vert.replace('float(gl_InstanceID>=2)','floor(float(gl_InstanceID)/2.)')
        vert=vert.replace('    lip.y-=',source('ledge-shadow.vert.test')+'\n    lip.y-=')
        frag=frag.replace('if(fiber.x>.5)',source('ledge-shadow.glsl.test').replace('SHADE',str(float(d)))+'\n    if(fiber.x>.5)')
        driver=driver.replace("    scene.use('paragraph',","    g.enable(gl.BLEND)\n    g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA\n    scene.use('paragraph',")
        driver=driver.replace('gl.TRIANGLES,instances=4)','gl.TRIANGLES,instances=6)\n    g.disable(gl.BLEND)')
        assert 'fiber.x>1.5' in frag and 'gl_InstanceID>3' in vert and 'instances=6' in driver
    return vert,frag,driver
def apply(cm,option):
    vert,frag,driver=compile_parts(*option)
    local={}
    exec(driver[driver.index('def curve('):driver.index('def framing_text(')],vars(revision),local)
    revision.curve=local['curve']
    cm.compile('paragraph',frag,vert,cm.geo,cm.idx)
def study(key,variants,frames,w=390,fmt='preview',crop=None):
    camera=Camera(FORMATS[fmt])
    h=round(w*9/16.) if not crop else round(w*(crop[3]-crop[1])/(crop[2]-crop[0]))
    out=Image.new('RGB',(len(variants)*w,len(frames)*(h+18)),(31,35,46))
    pen=ImageDraw.Draw(out)
    for i,choice in enumerate(variants):
        apply(camera,choice)
        for j,f in enumerate(frames):
            room()
            pt=(i*w,j*(h+18))
            img=camera.picture(f)
            if crop:img=img.crop(crop)
            if img.width!=w:img=img.resize((w,h),Image.Resampling.LANCZOS)
            out.paste(img,pt)
            pen.text((pt[0]+5,pt[1]+h+2),f'F{f}    {i}',font=font(11))
    out.save(V/(key+'.jpg'),quality=98,subsampling=0)
    camera.finish()
if __name__=='__main__':study('cut-shade-c',[(0,0),(42,.94,1.18,.299),(38,.96,.96,.34,1)],[726,749,778,800,812],428,'final')
