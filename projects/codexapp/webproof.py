"""Render isolated states from the private example. Node executes the event handlers,
viewport, matrix, mesh creation, light and camera in the embedded HTML. A mocked WebGL
command layer records draw calls. The following program links the same ES shaders on
the actual desktop GL driver and replays those commands on a small RGBA surface.
This is intentionally not an end-to-end browser test.
"""
from example_test import *
import numpy as np
from PIL import Image,ImageDraw
from studio import font
def capture():
    p=subprocess.run(['node','--v8-pool-size=1','--single-threaded',str(H/'readpage.js')],
                     check=True,cwd=H,stdout=subprocess.PIPE)
    return json.loads(p.stdout)
def replay():
    raw=capture()
    save(SEE/'event-test.json',{'events':raw['checks'],'poses':raw['poses']})
    g=gl.create_standalone_context(require=430)
    sources=raw['shaders']
    data=raw['arrays']
    vbo=g.buffer(np.array(data['1'],dtype='f4'))
    ibo=g.buffer(np.array(data['2'],dtype='u2'))
    def link(i,frm=True):
        p=g.program(vertex_shader=sources[str(i)],fragment_shader=sources[str(i+1)])
        array=g.vertex_array(p,[(vbo,'2f','grid')],index_buffer=ibo,index_element_size=2)if frm else g.vertex_array(p,[])
        return p,array
    cast=link(1)
    mark=link(3)
    field=link(5,False)
    texture=g.texture((768,768),4)
    texture.repeat_x=texture.repeat_y=False
    depth=g.depth_renderbuffer((768,768))
    shadow=g.framebuffer([texture],depth)
    sheet=Image.new('RGB',(1260,420),'#171b26')
    x=0
    p=ImageDraw.Draw(sheet)
    details=[]
    for pose0 in raw['poses']:
        room()
        args=pose0['state']
        figsize=pose0['width'],pose0['height']
        target=g.texture(figsize,4)
        db=g.depth_renderbuffer(figsize)
        fbo=g.framebuffer([target],db)
        def run(pair,kind=1):
            prog,vao=pair
            for key,body in args.items():
                if key=='castOnly' or key not in prog:continue
                prog[key].value=tuple(body)if isinstance(body,list)else body
            if 'castOnly'in prog:prog['castOnly'].value=kind
            if kind==2:vao.render(gl.TRIANGLES,vertices=3)
            else:vao.render(gl.TRIANGLES,instances=12)
        shadow.use()
        shadow.clear(.0,.0,.0,.0,depth=1.)
        g.enable(gl.DEPTH_TEST)
        run(cast)
        fbo.use()
        texture.use(0)
        texture.build_mipmaps(0,9)
        fbo.clear(.0,.0,.0,.0,depth=1.)
        g.disable(gl.DEPTH_TEST)
        run(field,2)
        g.enable(gl.DEPTH_TEST)
        run(mark,0)
        img=Image.frombytes('RGB',figsize,fbo.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        modes=img.getextrema()
        assert modes[2][1]>142 and modes[0][0]<119
        stats={'leaf':pose0['leaf'],'kind':pose0['kind'],'t':pose0['t'],'extremes':modes,
               'angle':args['turn'],'pressed':pose0['status'],'amount':args['act'][0]}
        details.append(stats)
        print(stats['leaf'],stats['kind'],modes,round(args['act'][0],3),flush=True)
        width=round(376*figsize[0]/figsize[1])
        title=pose0['leaf']+' / '+pose0['kind']
        sheet.paste(img.resize((width,376),Image.Resampling.LANCZOS),(x,0))
        p.text((x+10,388),title,fill='white',font=font(14))
        x+=width+9
        fbo.release();target.release();db.release()
    sheet.crop((0,0,x-9,414)).save(V/'sample.png')
    save(SEE/'replay.json',dict(gl=g.info['GL_RENDERER'],poses=details))
    assert g.error=='GL_NO_ERROR'
    g.release()
if __name__=='__main__':replay()
