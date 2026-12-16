"""One turn of each band and the four rules around the spark."""
from instrument import *
from timing import REPRISE,FLIP,TITLE,BOW,SEAL
from interface import planar
import reprise
from endline import lockup

def phrase(text,width,height,style,gap):
    # The gap is optical, independent of the width and tracking axes.
    family,weight,tracking,wide=style
    left,right=[shape(t,family,weight,tracking,wide)[0] for t in text.split(' ')]
    l=left.computeTightBounds();r=right.computeTightBounds()
    sx=(width-gap)/(l.width()+r.width())
    space=gap/sx
    q=sk.Path()
    q.addPath(left,-l.left(),.0)
    q.addPath(right,l.width()+space-r.left(),.0)
    b=q.computeTightBounds();sy=height/b.height()
    m=sk.Matrix.MakeAll(sx,.0,-b.centerX()*sx,.0,sy,-b.centerY()*sy,.0,.0,1.)
    out=sk.Path();q.transform(m,out)
    return out
def prepare(fine):
    n=1.5 if fine else 1.
    masks=[];edges=[]
    styles=(('Three acts.',(WIDE,819,-.017,101),96.),('One sheet.',(WIDE,815,-.019,104),91.))
    for title,style,space in styles:
        p,c=sheet(1920.,512.,n)
        c.translate(960.,256.);c.drawPath(phrase(title,1668.,333.,style,space),paint(W))
        img=alpha(p)[:,:,0];mask=(img>127).astype('u1')
        f=cv.distanceTransform(mask,cv.DIST_L2,5)-cv.distanceTransform(1-mask,cv.DIST_L2,5)
        masks.append(img)
        edges.append(np.clip(f*(4.4/n)+127.5,.0,255.).astype('u1'))
    return np.dstack((*masks,*edges))

def resources(s):
    if 'copy-front' not in s.bank:
        p,c=sheet(288.,65.,6.,W)
        blit(c,lockup(),.0,.0,288.)
        s.bank['copy-front']=dict(words=s.texture(prepare(s.fine)),mark=s.texture(pixels(p)))
    return s.bank['copy-front']

def press(s):
    if 'press' in s.bank:return s.bank['press']
    n=291 if s.fine else 189
    parts=[];indices=[]
    # Coordinates are x, height, thickness and surface, then row ordinal.
    # A separate set of vertices for each face keeps both images square.
    cross=[((-1.,1.),(1.,1.),1.),((1.,1.),(1.,-1.),.0),
           ((1.,-1.),(-1.,-1.),-1.),((-1.,-1.),(-1.,1.),.0)]
    x=np.linspace(-1096.,1096.,n+1,dtype='f4')
    ids=np.arange(2*(n+1),dtype='i4').reshape(n+1,2)
    order=np.stack((ids[:-1,0],ids[1:,0],ids[:-1,1],ids[:-1,1],ids[1:,0],ids[1:,1]),-1)
    for i in range(12):
        for left,right,side in cross:
            v=np.zeros((n+1,2,5),'f4')
            v[:,:,0]=x[:,None];v[:,:,1:3]=[left,right];v[:,:,3]=side;v[:,:,4]=i
            indices.append(order+len(parts)*ids.size);parts.append(v)
    ctx=s.ctx
    vbo=ctx.buffer(np.concatenate(parts).tobytes());ibo=ctx.buffer(np.concatenate(indices).tobytes())
    p=ctx.program(vertex_shader='#version 430\n'+LIB.split('float aa(')[0]+glsource('turn.vert'),
                  fragment_shader='#version 430\n#define LOUVER\n'+LIB+glsource('types.glsl')+glsource('turn.glsl'))
    vao=ctx.vertex_array(p,[(vbo,'4f 1f','rail','index')],ibo)
    page,c=sheet(1920.,1080.,1.5 if s.fine else 1.)
    c.translate(960.,540.);reprise.reprise(c,FLIP)
    s.bank['press']=(p,vao,s.texture(pixels(page)))
    return s.bank['press']
def expose(s,t,jitter=(0.,0.)):
    if t<FLIP:return reprise.expose(s,t,jitter)
    s.start(t,jitter);s.grain=.09*step(FLIP,FLIP+.286,t)*(1.-step(TITLE,40.,t))
    atlas=resources(s)
    if t<TITLE:
        p,draw,stock=press(s)
        s.color.clear(.053,.067,.137,1.)
        s.color.use();s.ctx.disable(gl.CULL_FACE|gl.BLEND);s.ctx.enable(gl.DEPTH_TEST)
        configure(p,**s.camera(),start=FLIP)
        s.use(p,dict(stock=stock,**atlas))
        draw.render(gl.TRIANGLES)
        s.ctx.disable(gl.DEPTH_TEST)
    else:
        s.screen(s.color,'types.glsl',atlas)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=592)
    parser.add_argument('--label',default='claim')
    args=parser.parse_args()
    base=time.monotonic();s=Stage(args.width)
    for t in args.times or [37.34,37.61,38.07,38.48,38.71,39.19,39.72,40.,40.29,40.81]:
        guard.budget(D);s.frame();expose(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
    print(len(args.times),round(time.monotonic()-base,2),flush=True)
