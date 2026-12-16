"""Flat artwork. A single projected page holds both the original and the extracted details."""
from pick import *
from press import outline
INK=0x1b1b1e
CONTROL=0x3e3e41
def curve(a,b,u,p=1.):
    return mix(a,b,u**p)
def grid(n,m):
    x,y=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1),indexing='ij')
    q=np.stack((x,y),axis=2).reshape(-1,2).astype('f4')
    return q,vertices(n,m)
def camera(pan=(960.,540.),zoom=1.,angle=0.,optical=(0.,0.)):
    return dict(pan=pan,zoom=float(zoom),angle=radians(angle),optical=optical)
class Graph(Pick):
    def __init__(self,width=944,look=2):
        super().__init__(width,look)
        q,k=grid(175,4)
        self.compile('graph','graph.glsl',('shape',),vertex='graph.vert',
                     buffers=[(self.gl.buffer(q),'2f','cell')],index_buffer=self.gl.buffer(k))
        self.texture('empty',np.zeros((2,2),'uint8'))
        self.labels={}
        self.cue=[]
        for i,word in enumerate(HEADS):
            full,rings=outline(word)
            dot=rings[-1]
            middle=.5*(dot.max(axis=0)+dot.min(axis=0))+[0.,.302]
            radius=.25*sum(dot.max(axis=0)-dot.min(axis=0))
            tex,w=alpha(word,'Semibold',HEAD_LS,em=532,h=1.32)
            # Punctuation is an independently animated mask. Its original contour
            # comes from the same Inter typeface as the answer.
            p=4+middle[0]*532
            edge=round(p-radius*532-1.)
            v=tex.shape[0]*.5+middle[1]*532
            tex[round(v-radius*532-2):round(v+radius*532+2),edge:]=0
            key=f'head-free{i}'
            self.texture(key,tex,6)
            self.cue.append((key,tex.shape[1]/532.,tex.shape[0]/532.,middle,radius))
    def prepare(self,t,bg=(.982,.985,.99),view=None):
        self.ms.clear(*bg,1.)
        self.gl.disable(gl.DEPTH_TEST)
        self.gl.enable(gl.BLEND)
        self.gl.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        self.view=view or camera()
        self.t=float(t)
    def art(self,key,origin,size,mode=0,col=INK,opacity=1.,stop=(0.,0.),radial=(108.,108.),sweep=(0.,0.),arc=1.,tilt=0.,glow=0.,shade=(.5,0.),view=None,ink_cap=0.):
        if opacity<=.001:return
        p=np.array(g.rgb(col))/255.
        self.draw('graph',self.ms,(key,),n=-1,clock=self.t,origin=origin,extent=size,tilt=radians(tilt),
                  paint=p,alpha=float(opacity),stop=stop,radial=radial,sweep=sweep,mode=mode,glow=float(glow),
                  shade=shade,inkLimit=float(ink_cap),arc=float(arc),**(view or self.view))
    def stamp(self,pos,r,glow=0.,identity=.5,col=INK,opacity=1.,view=None):
        if r<.02:return
        self.art('empty',pos,(4*r,4*r),4,col,opacity,glow=glow,shade=(identity,0.),view=view)
    def label(self,tag,s,k='Semibold',track=-.018,em=350,h=1.26):
        if tag not in self.labels:
            tex,w=alpha(s,k,track,em,h)
            self.texture(tag,tex,4)
            self.labels[tag]=(tex.shape[1]/em,tex.shape[0]/em,w)
        return self.labels[tag]
    def fragment(self,tag,s,xy,height,k='Semibold',track=-.018,em=350,h=1.26,anchor=.5,**kwargs):
        w,d,advance=self.label(tag,s,k,track,em,h)
        a,b=xy
        self.art(tag,(a+height*advance*(.5-anchor),b),(w*height,d*height),**kwargs)
    def origin(self,i):
        line,_,_,x,w,r=Entries[i]
        tx=960.+(x-7.5)*102.
        ty=540.+(line-3)*1.36*102.
        em=102.*w/self.text[i,1][1]
        return np.array([tx+em*4./512.,ty]),em
    def title(self,i,origin,em,**kwargs):
        tag,w,h,point,r=self.cue[i]
        self.art(tag,origin+[(w*.5-4./532)*em,0],(w*em,h*em),**kwargs)
    def detail(self,i,origin,em):
        tag,w,h,point,r=self.cue[i]
        return origin+point*em,r*em
    def filler(self,row,part,**kwargs):
        label=self.mesh.get((row,part))
        if not label:return
        key,w,h,offset=label
        x=960.+(w*.5-4./294+offset-7.5)*102.
        y=540.+(row-3)*1.36*102.
        self.art(key,(x,y),(w*102.,h*102.),**kwargs)

