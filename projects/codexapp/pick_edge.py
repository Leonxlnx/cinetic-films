from brace5 import compile_parts
from edge_clearance import measure
from gate import *
import subprocess
def choose():
    option=(38.,.96,.96,.34,1)
    vert,frag,driver=compile_parts(*option)
    vert=vert.replace('out vec2 fiber;', '''// Pair 0 is the two files, pair 1 the two curved cut faces
// and pair 2 their soft projected band, all in page coordinates.
out vec2 fiber;''')
    vert=vert.replace('\nif(gl_InstanceID>3) {','\n    if(gl_InstanceID>3) {')
    frag=frag.replace('\nif(fiber.x>1.5){','\n    if(fiber.x>1.5){')
    frag=frag.replace('\nfloat horizon=','\n    float horizon=')
    frag=frag.replace('if(tension.x<.012)discard;','if(tension.x<.0001)discard;')
    frag=frag.replace('outPixel=vec4(exposure(crystal),1.);','outPixel=vec4(exposure(crystal),smoothstep(.0,.13,tension.x));')
    assert all(v in vert for v in ('gl_InstanceID>3','float radius=38.0','fiber=vec2(floor'))
    assert all(v in frag for v in ('fiber.x>1.5','fiber.x>.5','smoothstep(.0,.13,tension.x)'))
    assert 'instances=6' in driver
    for name,value in [('files.vert',vert),('files.glsl',frag),('revision.py',driver)]:
        path=H/name
        if source(name) not in ((SEE/'before-split'/name).read_text('utf8'),value):raise ValueError(name)
        path.write_text(value,'utf8')
    camera=Camera(FORMATS['preview'])
    info=measure(camera,option)
    assert min(info['top'][1],info['bottom'][2])>=60.
    save(SEE/'edge-freespace-final.json',info)
    camera.finish()
if __name__=='__main__':
    choose()
    subprocess.run([sys.executable,'-B',str(H/'recipe.py'),'site'],check=True)
    subprocess.run([sys.executable,'-B',str(H/'shutter.py'),'--key','prism-shutter','--frames','45','716','739','765','796','815','823','964','2075'],check=True)
