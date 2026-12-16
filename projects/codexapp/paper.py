"""Register the twelve lines on the six major surfaces, then expose their true geometry."""
from delta import *
ADD=0x227e4a
ONE='Your comment becomes code.'
WEB_SRC=H/'example'
ROW_H=90.
PRECISION=56.
CODE=tuple((WEB_SRC/'hover/src/motion.js').read_text('utf8').splitlines())
TAP=tuple((WEB_SRC/'index/src/motion.js').read_text('utf8').splitlines())
def inkline(text):
    import re
    colors=[]
    tokens=re.finditer(r'".*?"|const|if|else|[a-zA-Z_]+|=>|.',text)
    for match in tokens:
        tok=match.group(0)
        if tok in ('const','if','else','=>'):c=0x9a36a6
        elif tok.startswith('"'):c=0x1f6c82
        elif tok in ('mark','logo','touch','open','close','toggle','follow'):c=0x1559ad
        elif tok in ('matchMedia','mountSymbol'):c=0x7366b4
        elif tok in ('onpointerenter','onpointerleave','onpointermove','onclick'):c=0x1555a8
        else:c=0x212933
        colors+=[c]*len(tok)
    return tuple(colors)
def inkpos(text,tok,em=PRECISION,x=198.):
    at=text.index(tok)
    return x+em*.6*(at+.5*len(tok))
def proof(q,strokes=0,zoom=1.,gap=.0,center=0.,light=.0,active_line=5,slide=.0,night=.0):
    # Source text uses one glyph advance, always taken directly from the executable demo.
    # An idle line before each addition remains visible as in a context diff.
    q.tile(-6.,-6.,1932.,1092.,0.,0xf9fbfe)
    source=CODE if not strokes else TAP
    if strokes:
        lines=range(9,21)
        header='src/motion.js'
        first=13
    else:
        lines=range(0,12)
        header='src/motion.js'
        first=3
    for i,ln in enumerate(lines):
        t=i*ROW_H+center
        if gap>.0:t+=gap*(1. if i>=active_line else -1.)
        if t>1100. or t<-100.:continue
        row=q.group(.0,t)
        if ln==0:
            row.tile(.0,-1.,1920.,92.,0.,0xf1f2f4)
            row.text(header,84.,44.,38.,'display',0x42454a)
            row.text('+10',356.,44.,38.,'text',ADD)
            row.tile(.0,88.,1920.,2.,.0,0xe3e5e8)
            continue
        if ln>len(source):continue
        text=source[ln-1]
        isadd=ln>=first
        strength=light*float(i==active_line)
        base=0xeafbf0 if isadd else 0xffffff
        gutter=0xd9f4e3 if isadd else 0xf6f7f9
        fill=blend(base,0xc0f4dc,strength)
        row.tile(-4.,-.26,1928.,ROW_H+.54,0.,fill)
        row.tile(.0,-.26,105.,ROW_H+.54,.0,gutter)
        row.text(str(ln),80.,45.,39.,'mono',0x587269 if isadd else GRAY,ax=1.,track=.0)
        if isadd:row.text('+',146.,45.,52.,'mono',0x2d814d,track=.0,ax=.5)
        if text:
            row.text(text,198.-slide,64.9,PRECISION,'mono',FG,track=.0,ax=None,ay=None,parts=inkline(text))
def prism_sheet(scene,light):
    """Oversample the actual diff once its highlight is fully set. This source texture
    stays in page coordinates as the camera moves. Pixel jitter belongs to geometry."""
    factor=getattr(scene,'paper_scale',0.)
    scene.clear()
    old=scene.jitter
    scene.jitter=(.0,.0)
    if factor<=.0:
        proof(scene.ui,light=light)
        scene.keep()
    else:
        if 'printed' not in scene.units:
            width=round(1920*factor);height=round(1080*factor)
            scene.paper_cache=scene.buffer('printed',(width,height),'f1')
            scene.alloc+=int(width*height*4*.334)
            scene.paper_level=None
            if scene.alloc>177e6:raise RuntimeError('GL budget')
        if scene.paper_level!=light:
            scene.paper_cache.clear(1.,1.,1.,1.)
            proof(scene.ui,light=light)
            scene.flush(scene.paper_cache)
            tx=scene.units['printed']
            tx.build_mipmaps(0,7)
            tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            scene.paper_level=light
    scene.jitter=old
def page_plate(scene):
    if getattr(scene,'paper_scale',0.)>.0:return scene.units['printed']
    return scene.units['fore']
def cutpaper(scene):
    if 'sheet-print' in scene.programs:return
    vert=source('facet.vert')
    vert=vert.replace('void main(){',source('crease.glsl')+'\nvoid main(){')
    vert=vert.replace('    vec3 p=surface(u,v,j,a,k,inner,spin,stagger);\n    where=turn*p;',
                       '''    vec3 p=path(u,v,j,a,k,inner,spin,stagger);
    where=p;
    vec2 printed=flatUV(u,v,j);
    foldData=vec4(printed,phase(printed,u,j,a),inner);''')
    # Both tangent directions live in the moving, world-space sheet.
    vert=vert.replace('surface(a1','path(a1').replace('surface(u,a2','path(u,a2')
    assert all(term in vert for term in ('path(a1+e','path(u,a2+e','path(u,a2-e'))
    vert=vert.replace('across=turn*dv;', 'across=dv;')
    vert=vert.replace('normal=turn*(n0*','normal=(n0*')
    frag='in vec4 foldData;\nuniform sampler2D code;\n'+source('facet.glsl')
    frag=frag.replace('    color=exposure(color);','    color=exposure(color);\n'+source('printed.glsl'))
    scene.compile('sheet-shadow',source('cast.glsl'),vert,scene.geo,scene.idx)
    scene.compile('sheet-print',frag,vert,scene.geo,scene.idx)
def paper(scene,info,progress,strength=.8,apex=(.64,.46),view=(0.,0.,1920.,1080.),underpaint=True):
    # 'fore' is the live source plate.
    cutpaper(scene)
    g=scene.gl
    f=dict(info,drawIn=(progress,*apex,strength),printView=view)
    g.disable(gl.BLEND)
    g.enable(gl.DEPTH_TEST)
    scene.caster.clear(0.,0.,0.,0.,depth=1.)
    scene.use('sheet-shadow',scene.caster,castOnly=1,**f).render(gl.TRIANGLES,instances=12)
    g.disable(gl.DEPTH_TEST)
    scene.units['castMap'].build_mipmaps(0,7)
    if underpaint:
        scene.clear()
        scene.full('field',scene.image,('castMap',),**info)
    g.enable(gl.DEPTH_TEST)
    scene.use('sheet-print',scene.image,('castMap',('code',page_plate(scene))),castOnly=0,**f).render(gl.TRIANGLES,instances=12)
    g.disable(gl.DEPTH_TEST)
def pageProof(scene,f):
    scene.clear()
    k=f/100.
    q=scene.ui
    proof(q,light=.62)
    scene.keep()
    if scene.unit==1:
        info=pose(.95,746.,x=803.,y=614.,rot=(-31.,18.,-7.),model=8,finish=3,gesture=(.44,.0,.284,.45),wave=.4)
    elif scene.unit==2:
        info=pose(1.,633.,rot=(17.,-19.,22.),model=8,finish=4,gesture=(.29,.0,.218,.76),wave=.2)
    else:
        info=pose(1.,436.,rot=(-16.,-12.,-11.),model=8,finish=4,gesture=(.54,.0,.06,.24),wave=.24)
    paper(scene,info,k)
if __name__=='__main__':
    posebook(pageProof,'paper',[[0,14,24,31,37,43,50,56,62],[67,73,78,83,87,91,94,97,100]],width=448)
