"""One question, ten moving units of type, one precise punctuation handoff."""
from fraction import *
from dataclasses import dataclass
ASPECT=16./9.
SW,SH=792,704
PAD=24
@dataclass
class Layout:
    origin:tuple
    radius:float
    bands:list
def compose(choice=0):
    atlas=[];bands=[]
    for row,(words,k,ls,x,y,w) in enumerate([
        (['What','would','you'],'italic',-.036,.072,.204,.45),
        (list('change?'),'bold',-.019,.065,.391,.561)]):
        if choice==1:
            if row==0:x=.061;y=.179;w=.532
            else:x=.061;y=.352;w=.532
        pieces=[];pen=0.
        for word in words:
            q,advance,m=shape(word,k,ls)
            b=q.computeTightBounds()
            pieces.append((word,q,pen,b,m))
            pen+=advance+ls+(.195 if not row else 0.)
        left=min(pen+b.left()/m for _,q,pen,b,m in pieces)
        right=max(pen+b.right()/m for _,q,pen,b,m in pieces)
        highest=min(b.top()/m for _,q,pen,b,m in pieces)
        em=w/(right-left)
        for word,q,pen,b,m in pieces:
            u0=x+em*(pen+b.left()/m-left)
            v0=y+em*(b.top()/m-highest)*ASPECT
            dx=em*b.width()/m;dy=em*b.height()/m*ASPECT
            field=mask(q,SW-2*PAD,SH-2*PAD,PAD)
            atlas.append(field)
            pu=dx*PAD/(SW-PAD*2);pv=dy*PAD/(SH-PAD*2)
            bounds=(u0-pu,v0-pv,dx+pu*2.,dy+pv*2.)
            bands.append(bounds)
            if word=='?':
                # Source Sans Black's lower counter is 200 by 208 units.
                x0=x+em*(pen+226/m-left);y0=y+em*(-92./m-highest)*ASPECT
                r=102.*em/m
                drop=(v0+em*(-220.-b.top())/m*ASPECT-bounds[1])/bounds[3]
    np.save(TEX/f'question-{choice}.npy',np.stack(atlas))
    (TEX/f'question-{choice}.json').write_text(json.dumps(dict(bands=bands,dot=[x0,y0,r],drop=drop),indent=2),'utf8')
    print(choice,'dot',x0,y0,r,drop,flush=True)
class Question:
    def __init__(self,lens,choice=0):
        self.lens=lens;self.ctx=lens.ctx
        self.p,self.vao=lens.program('query.frag','query.vert',48,22)
        key=f'question-{choice}'
        self.table=json.loads((TEX/f'{key}.json').read_text('utf8'))
        bands=np.ascontiguousarray(self.table['bands'],'f4')
        self.p['bounds'].write(bands.tobytes())
        atlas=np.load(TEX/f'{key}.npy')
        tex=self.ctx.texture_array((SW,SH,len(atlas)),1,atlas,dtype='f2')
        tex.build_mipmaps()
        tex.repeat_x=tex.repeat_y=False
        tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        tex.anisotropy=4.
        self.type=tex
        self.dot=tuple(self.table['dot'])
    def place(self,t,tm,drop=False,style=0):
        if t<2.78:return
        self.type.use(5)
        send(self.p,title=5,seconds=t,gate=self.lens.size,cut=self.table['drop'] if drop else 1.1,style=style)
        self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        self.ctx.depth_func='<='
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.vao.render(instances=10)
        self.ctx.enable_only(gl.NOTHING)
if __name__=='__main__':compose(0);compose(1)
