"""Projection of signed, band-limited sections, with an analytic shutter per edge."""
from soundprint import *
from inspect import signature

DEFAULTS={k:p.default for k,p in signature(Spectrum.light).parameters.items() if k!='self'}

def uniforms(args):
    opts=DEFAULTS|args
    x,y,z=opts['x'],opts['y'],opts['scale']
    yaw,pitch,roll,f=opts['yaw'],opts['pitch'],opts['roll'],opts['focus']
    pl=stage(x,y,z,yaw,pitch,roll,f,0.,0.)
    u,v,w=map(radians,(yaw,pitch,roll))
    a=-sin(u)*cos(v)
    b=-sin(v)
    d=cos(u)*cos(v)*z/f
    depth=((a*cos(w)-b*sin(w))*z+d*x,(a*sin(w)+b*cos(w))*z+d*y,d)
    def row(*names):return tuple(opts[k] for k in names)
    wall=opts['wall']
    start=opts.get('tip',lerp(opts['gap'],-opts['width'],wall))
    return np.asarray((
        (*pl.p,opts.get('mirror',0.)),(*pl.a,opts.get('bookend',0.)),
        (*pl.b,opts.get('carry',0.)),(*depth,opts.get('limit',132.)),
        row('width','height','depth','lift'),row('offset','reach','blur','soften'),
        row('count','details','drift','variation'),(opts['flip'],opts['fan'],opts.get('lead',0.),opts['decay']),
        (start,opts['fade'],opts['aperture'],wall)
        ),dtype=np.float32)

class Contours:
    def __init__(self,a):
        self.c=a.c
        glc=self.c.gl
        self.shader=program(glc,'contours','contours')
        self.surface=glc.vertex_array(self.shader,[])
        self.tex=a.tex
    def draw(self,sequence,t,shutter=.348,taps=30.,stock=.0,pigment=.0):
        opts=DEFAULTS|sequence(t)
        if opts['alpha']<=.0001:return
        c=self.c
        c.flush()
        self.tex.use(0)
        def row(*names):return tuple(opts[k] for k in names)
        u={
            'uWave':0,
            'uEdge':row('highlight','spread','grain','alpha'),
            'uFinish':row('edge','fill','tint','fiber'),
            'uLens':row('offsetHue','wire','fog','reflection'),
            'uOutput':c.shape,
            'uIntegration':(taps,stock,pigment,shutter),
            'uDark':rgb(opts['dark']),'uMid':rgb(opts['mid']),
            'uHot':rgb(opts['hot']),'uLip':rgb(opts['lip']),
        }
        p=self.shader
        for k,r in u.items():
            if k in p:p[k]=r
        p['uState'].write(uniforms(opts).tobytes())
        p['uOpen'].write(uniforms(sequence(t-.5*shutter)).tobytes())
        p['uClose'].write(uniforms(sequence(t+.5*shutter)).tobytes())
        self.surface.render(gl.TRIANGLE_STRIP,vertices=(opts['details']+1)*2,instances=2*opts['count'])

def expose(a,seq,t,**kwargs):
    if not hasattr(a,'contours'):a.contours=Contours(a)
    a.contours.draw(seq,t,**kwargs)

