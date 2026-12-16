from ribbons import *
from dataclasses import dataclass
M=15.
Lines=[]
Body='Text'
Tracking=-.012
for token in NOTE.split(' '):
    if not Lines or g.width(Lines[-1]+' '+token,1,Body,Tracking)>M:Lines.append(token)
    else:Lines[-1]+=' '+token
Entries=[]
for j,word in enumerate(DETAILS):
    line=next(i for i,s in enumerate(Lines)if word+'.'in s)
    left,right=Lines[line].split(word+'.')
    l=g.width(left,1,Body,Tracking)
    w=g.width(word+'.',1,Body,Tracking)
    r=g.width(right,1,Body,Tracking)
    Entries.append((line,left,right,l,w,r))
def emphasis(label,j):
    line,prefix,suffix,x,w,r=Entries[j]
    em=294
    h=int(1.36*em)
    s=sk.Surface(ceil(g.width(label,1,Body,Tracking)*em+8),h)
    c=s.getCanvas();c.clear(0)
    if prefix:inklabel(c,prefix,4,h*.5,em,Body,Tracking)
    if suffix:inklabel(c,suffix,4+em*(x+w),h*.5,em,Body,Tracking)
    body=HEADS[j]
    em2=em*w/(labelshape(body)[1]+8/512.)
    inklabel(c,body,4+em*x+em2*4./512,h*.5,em2,'Semibold',HEAD_LS)
    return np.ascontiguousarray(s.toarray()[:,:,3])
class Paragraph(Strip):
    def __init__(self,width=944,look=0):
        super().__init__(width,look)
        self.mesh={}
        self.compile('note','read.glsl',('letters','marked'),vertex='read.vert',buffers=[(self.vb,'3f 3f 2f','pos','normal','code')],index_buffer=self.ib)
        for j,label in enumerate(Lines):
            fields={'all':(label,0.)}
            entry=next((x for x in Entries if x[0]==j),None)
            if entry:
                _,prefix,suffix,l,w,r=entry
                fields.update({'left':(prefix,0.),'right':(suffix,l+w)})
            for kind,(text,offset)in fields.items():
                if not text.strip():continue
                key=f'row{j}{kind}'
                arr,width=alpha(text,Body,Tracking,em=294,h=1.36)
                self.texture(key,arr,6)
                if entry and kind=='all':
                    marked=emphasis(text,Entries.index(entry))
                    if arr.shape!=marked.shape:raise ValueError((text,arr.shape,marked.shape))
                    self.texture(key+'Bold',marked,6)
                self.mesh[j,kind]=(key,arr.shape[1]/294,arr.shape[0]/294,offset)
    def field(self,j,part,distance):
        key,w,h,offset=self.mesh[j,part]
        n=200
        data=np.zeros((n+1,NY+1,8),dtype='f4')
        x=np.linspace(0.,1.,n+1)[:,None]
        y=np.linspace(0.,1.,NY+1)[None,:]
        data[:,:,0]=x*w+offset-4./294
        data[:,:,1]=(y-.5)*h
        data[:,:,2]=distance
        data[:,:,3]=(part=='right')-(part=='left')
        data[:,:,6]=x
        data[:,:,7]=y
        name=('passage',j,part,distance)
        # Each line keeps one immutable local grid per focal paragraph.
        # Only the camera and pressure change during a move.
        prog=self.programs['note'][0]
        vertex=self.gl.buffer(data)
        vao=self.gl.vertex_array(prog,[(vertex,'3f 3f 2f','pos','normal','code')],index_buffer=self.ib)
        self.programs[name]=prog,vao
    def typefield(self,j,part,distance,cam):
        if (j,part)not in self.mesh:return
        key,w,h,offset=self.mesh[j,part]
        name=('passage',j,part,distance)
        if name not in self.programs:self.field(j,part,distance)
        marked=key+'Bold' if key+'Bold'in self.textures else key
        self.draw(name,self.ms,(key,marked),n=200*NY*6,**cam)
    def frame(self,t):
        i=int(t//3)%3
        t=t%3
        line,prefix,suffix,lef,w,r=Entries[i]
        self.ms.clear(.982,.985,.99,1.)
        self.gl.enable(gl.DEPTH_TEST|gl.BLEND)
        self.gl.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        angle=6*sin(.7*t)
        view=dict(spin=g.mat(-7.,-11.+angle,-6.),move=(12.,-8.,0.),eye=(0.,0.,0.),lens=2310.,focus=(0.,0.))
        def body(offset):
            cam=dict(clock=t,look=self.look,pivot=lef+w/2.,em=193.,**view)
            for j in range(len(Lines)):
                if j==line:
                    for part in ('left','right'):self.typefield(j,part,0,cam)
                else:self.typefield(j,'all',j-line,cam)
        body(0)
        hero_em=min(432.,1390/self.text[i,1][1])
        hero_w=hero_em*self.text[i,1][1]
        left=-(hero_w*.485)
        right=left+hero_w
        hero=[(left,0,0,hero_em,0,0),(right,0,0,hero_em,0,0)]
        self.draw(f'press{i}',self.ms,n=-1,leftX=left,em=hero_em,t=t,look=self.look,relief=(-74.,26.,-122.),sway=.71,**view)
        b=self.draw_strip(i,1,hero,t,view,20)
        return self.finish()
if __name__=='__main__':
    opt=args()
    check(Paragraph(opt.width,opt.look),opt)

