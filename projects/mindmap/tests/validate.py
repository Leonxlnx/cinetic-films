"""Link all production fragment programs. No textures, renders or draw calls."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
from screen import *
programs=[
    ('color.glsl','face.glsl','inquiry.glsl','scan.frag'),
    ('color.glsl','inquiry.glsl','crease.glsl','blackfold.glsl','title.glsl','transition.frag'),
    ('color.glsl','title.glsl','mapB.frag'),
    ('color.glsl','duet.glsl','response.frag'),
    ('color.glsl','fill.glsl','wind.frag'),
    ('color.glsl','face.glsl','fill.glsl','union.frag'),
    ('color.glsl','face.glsl','close.frag'),
]
def check():
    guard.budget(C,10)
    ctx=gl.create_standalone_context(require=430)
    errors=0
    start=time.monotonic()
    for parts in programs:
        code='#version 430\n'+'\n'.join(source(f) for f in parts).replace('// INSERT TRIAD',source('triad.glsl'))
        try:
            p=ctx.program(vertex_shader=VERTEX,fragment_shader=code)
            print(parts[-1],len(list(p)),round(time.monotonic()-start,3),flush=True)
            p.release()
        except gl.Error as e:
            errors+=1
            print(parts[-1],str(e),flush=True)
    ctx.release()
    if errors:raise SystemExit(1)
if __name__=='__main__':check()

