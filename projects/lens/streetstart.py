"""A pendant drop releases and its city comes into view."""
from light import *
import calligraphy
from scipy.interpolate import PchipInterpolator

@cache
def path():
    # time, center xy in screen heights, diameter, rail position, neck, gravity
    # and temperature ramp. Positions are shared by the capillary and optics.
    keys=a([
        [0.,.078,.101,.428,-.267,.88,0.],
        [.193,.037,.106,.477,-.273,.74,0.],
        [.346,.018,.116,.495,-.294,.46,0.],
        [.475,.011,.134,.491,-.379,.092,0.],
        [.553,.005,.143,.493,-.537,0.,.08],
        [.711,-.014,.107,.528,-.938,0.,.32],
        [.866,-.016,.071,.595,-1.69,0.,.62],
        [1.035,-.011,.023,.738,-2.14,0.,.84],
        [1.195,-.006,.010,1.116,-3.40,0.,1.],
        [1.412,0.,0.,2.759,-6.,0.,1.],
        [1.716,0.,0.,6.416,-8.,0.,1.]
    ])
    return PchipInterpolator(keys[:,0],keys[:,1:],axis=0)

def inputs(s):
    if 'opening' not in s.bank:
        s.bank['opening']=s.target(s.size)
        s.bank['titleInk']=s.texture(calligraphy.tokyo())
    return s.bank['opening'],dict(city=s.photo('nakamise','city0.jpg',3800 if s.fine else 2240),
                                  lettering=s.bank['titleInk'])
def rush(s,t,jitter):
    import lantern
    if 'body' not in s.bank:
        s.bank['body']=s.target(s.size)
    fail=s.bank['body']
    lantern.expose(s,t,jitter)
    s.ctx.copy_framebuffer(fail,s.hdr)
    tex=fail.color_attachments[0]
    s.mipmap(tex)
    return tex
def expose(s,t,jitter=(0.,0.),inversion=1.):
    t=max(0.,t)
    behind=rush(s,t,jitter) if t>=2.36 else s.out.color_attachments[0]
    cam=Eye()
    sh=Shot(t,exposure=.92,glare=.925,rain=.17+step(.49,1.78,t)*.61,grain=.86)
    s.start(cam,sh,jitter)
    out,materials=inputs(s)
    materials.update(hint=behind)
    s.screen(out,'city.glsl',materials)
    street=out.color_attachments[0]
    s.mipmap(street)
    centerX,centerY,width,rail,neck,gravity=path()(min(t,1.716)).tolist()
    s.screen(s.hdr,'first.glsl',dict(inside=street),
             inversion=float(inversion),hang=(centerX,centerY,width/2.,rail),
             state=(neck,gravity,step(1.224,1.69,t),step(.44,.64,t)))
def proof(s,t,shutter=1):
    s.frame()
    for j in range(shutter):
        delta=((j+.5)/shutter-.5)*.51/60.
        expose(s,t+delta)
        s.resolve(1./shutter)
    return s.read()
if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--shutter',type=int,default=1)
    parser.add_argument('--fine',action='store_true')
    parser.add_argument('--label',default='night')
    args=parser.parse_args()
    t0=time.monotonic();s=Stage(args.width,args.fine)
    for t in args.times or [0.,.43,.67,1.,1.3,1.7,2.4,3.3]:
        guard.budget(D)
        image=proof(s,t,args.shutter)
        Image.fromarray(image).save(D/'prev'/f'{args.label}-{t:g}.png')
        print(t,round(time.monotonic()-t0,2),flush=True)

