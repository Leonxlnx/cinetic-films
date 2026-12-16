"""The same five encoded bars in the terminal, the space cut into it and the player."""
from ink import *
from scipy.ndimage import gaussian_filter1d

def frequency_table():
    rec=readjson(ROOT/'wave'/'record.json')
    peaks=np.asarray(rec['peaks'],dtype=np.float32)
    tone=np.asarray(rec['tone'],dtype=np.float32)
    src=np.concatenate([peaks,tone],axis=1)
    atlas=[src]
    for j in range(1,64):
        r=j/63.
        sigma=.28+18.7*r**2.1
        q=gaussian_filter1d(src,sigma,axis=0,mode='wrap')
        q[:,:2]=np.minimum(1.35,q[:,:2]*(1.+r*.32))
        atlas.append(q)
    return np.asarray(atlas,dtype='f4')

class Spectrum:
    def __init__(self,c,studies=False):
        self.c=c
        g=c.gl
        # Exact signed levels at the first texture row. Next rows show lower
        # and lower temporal bandwidths of the same view to expose longer beats.
        atlas=frequency_table()
        c.spectrumBytes=atlas.nbytes
        self.n=atlas.shape[1]
        self.tex=g.texture((self.n,64),4,atlas.tobytes(),dtype='f4')
        self.tex.repeat_x=True
        self.tex.repeat_y=False
        self.tex.filter=gl.LINEAR,gl.LINEAR
        self.layers=program(g,'layers','layers')
        self.sections=g.vertex_array(self.layers,[])
        self.track=program(g,'track','track','#define INK_STUDIES' if studies else '')
        self.meter=g.vertex_array(self.track,[])
    def light(self,x=X,y=Y,width=1160.,height=445.,depth=560.,lift=0.,scale=1.,gap=0.,fade=130.,
              offset=.45,reach=.38,blur=.047,soften=.78,count=14,details=500,drift=.035,
              yaw=0.,pitch=-24.,roll=0.,focus=1970.,fan=0.,flip=0.,decay=.18,variation=.62,
              highlight=870.,spread=515.,grain=.036,alpha=1.,edge=1.42,fill=1.,tint=.54,fiber=.1,
              offsetHue=1.,wire=0.,fog=.12,reflection=1.,dark='2A100E',mid='A53D2A',hot='F0724C',lip='FFCD9D',
              aperture=0.,wall=0.):
        if alpha<=.001:return
        c=self.c
        c.flush()
        self.tex.use(0)
        pl=stage(x,y,scale,yaw,pitch,roll,focus,0.,0.)
        u,v,w=map(radians,(yaw,pitch,roll))
        a=-sin(u)*cos(v)
        b=-sin(v)
        d=cos(u)*cos(v)*scale/focus
        r=((a*cos(w)-b*sin(w))*scale+d*x,(a*sin(w)+b*cos(w))*scale+d*y,d)
        p=self.layers
        u={
            'uWave':0,'uOrigin':pl.p,'uRight':pl.a,'uDown':pl.b,'uDepth':r,
            'uBody':(width,height,depth,lift),'uSound':(offset,reach,blur,soften),
            'uStack':(count,details,drift,variation),'uShape':(flip,fan,0.,decay),
            'uGap':(gap,fade,aperture,wall),'uEdge':(highlight,spread,grain,alpha),
            'uFinish':(edge,fill,tint,fiber),'uLens':(offsetHue,wire,fog,reflection),
            'uOutput':c.shape,'uDark':rgb(dark),'uMid':rgb(mid),'uHot':rgb(hot),'uLip':rgb(lip)}
        for name,val in u.items():
            if name in p:p[name]=val
        self.sections.render(gl.TRIANGLE_STRIP,vertices=(details+1)*2,instances=2*count)
    def ui(self,p,x=960,y=532,width=1600,height=496,stretch=0.,drag=0.,alpha=1.,columns=None,
           weight=.72,radius=1.,amplitude=201.,phase=0.,span=1.,smoothing=0.,energy=0.,
           ruler=1.,line=1.,pen=4.,flag=12.,done='DF6845',ahead='343330',pin='D7562C',scale='B0ABA0',
           beam=91.,polish=0.,strike=.08,trail=(0.,0.),solo=0.,plane=None,grow=(8000.,80.,0.,0.),
           ticks=(0.,0.,0.,0.),lineup=(1.,0.),pin_motion=(0.,0.,0.,0.),hover=(0.,0.),handle=.0,
           growth_shift=.0):
        if alpha<=.001:return
        c=self.c
        c.flush()
        self.tex.use(0)
        pl=(plane or c.plane).shift(x,y)
        sh=self.track
        extra=238.*(1.-lineup[0]) if ticks[3]>.001 else 0.
        u={'uWave':0,'uOrigin':pl.p,'uRight':pl.a,'uDown':pl.b,
           'uBody':(width,height,34.+abs(trail[0])+extra,36.+abs(trail[1])),
           'uValues':(p,stretch,drag,alpha),
           'uStroke':(columns or self.n,weight,radius,amplitude),
           'uPhase':(phase,span,smoothing,energy),
           'uMarker':(ruler,line,pen,18.),
            'uLight':(beam,polish,strike,float(getattr(self,'finish',c.res))),
           'uMotion':(*trail,flag,solo),
           'uPinMotion':pin_motion,
           'uHover':hover,
           'uHandle':handle,
           'uGrow':grow,
           'uGrowShift':growth_shift,
           'uDash':ticks,'uExpansion':lineup,
           'uDone':rgb(done),'uNext':rgb(ahead),'uPin':rgb(pin),'uRule':rgb(scale)}
        for key,value in u.items():
            if key in sh:sh[key]=value
        self.meter.render(gl.TRIANGLE_STRIP,vertices=4)

