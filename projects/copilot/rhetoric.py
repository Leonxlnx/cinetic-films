"""Lay type on independent crease axes while preserving the font’s spacing."""
from stage import *
IVORY,ACID,LILAC=0xEFFFF5,0xB9FC69,0xCCA0FF
class Type:
    def __init__(self,st):
        self.st=st
        self.lens=st.lens
        self.prog,self.page=self.lens.program('sheaf.frag','sheaf.vert',72,23)
    def line(self,words,x,y,z,at,settled,leave,delay=0.,space=-.038,weight=TITLE,
             depth=0.,camera=None,wave=.0,sweep=0.,out=.0):
        plain=' '.join(s[0] for s in words)
        w=width(plain,z,weight,space)
        left=x-.5*w
        prefix=''
        for j,(s,ink) in enumerate(words):
            part=width(s,z,weight,space)
            atx=left+(width(prefix,z,weight,space)+z*space if prefix else 0.)+.5*part
            d=delay*(atx-x)/max(1.,w)
            open_=min(settled-d,leave+d)
            if open_>.001:self.word(s,atx,y,z,open_,ink=ink,weight=weight,space=space,
                delay=delay*part/max(w,1.),roll=1. if settled<=leave else -1.,
                camera=camera,wave=wave,sweep=sweep-(atx-x)*.00072,out=out)
            prefix+=s+' '
    def word(self,s,x,y,z,aperture,ink=IVORY,weight=TITLE,space=-.038,delay=0.,roll=1.,
             camera=None,wave=.0,sweep=0.,out=0.,tilt=(0.,0.,0.),alpha=1.,depth=0.):
        if aperture<=-.1 or alpha<=.001:return
        a=self.prog;ctx=self.lens.ctx
        w=width(s,z,weight,space)
        dims=(ceil(w+.22*z),ceil(1.43*z))
        pic=self.st.glyph(s,dims,z,weight,space,scale=min(4.,3510./dims[0]))
        pic.use(0)
        send(a,**(camera or view()),dims=dims,center=(x,y,depth),icon=0,object=mat(*tilt),
            unfold=aperture,delay=delay,run=sweep,wave=wave,opacity=alpha,
            signRoll=roll,ink=tuple(i/255. for i in ((ink>>16)&255,(ink>>8)&255,ink&255)))
        ctx.enable_only(gl.BLEND)
        ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        for d in (4.1,0.):
            send(a,thick=d)
            self.page.render()
        ctx.enable_only(gl.NOTHING)
def typecase(st):
    if not hasattr(st,'typecase'):st.typecase=Type(st)
    return st.typecase
