"""Paired treatments of the same stable sort.
Each stage and name moves on the same ruled surface as its starting time.
The two inversions are shown one at a time.
"""
from instrument import *
import acts
from scipy.interpolate import PchipInterpolator
from timing import LIFT
def masters(i,n):
    p,c=sheet(1920.,288.,n)
    when,name,place=ROWS[i]
    # The central logotype preserves the concert's word spacing and voice.
    c.save()
    c.translate(958.,144.)
    w,h=acts.GATE[i]
    c.scale(714./w,(183.,136.,157.)[i]/h)
    c.translate(-960.,-540.)
    acts.masthead(c,i,W)
    c.restore()
    showtime(c,when,304.,144.,125.,measure(when,125.,756,-.042,WIDE,109),W,.5)
    label(c,place,1608.,144.,126.,741,W,track=ROOM_TRACKS[i],align=.5,family=WIDE,width=110)
    script=alpha(p)[:,:,0]
    p,c=sheet(1920.,288.,n)
    label(c,when,304.,144.,114.,529,W,track=-.022,align=.5)
    label(c,name,958.,144.,117.,549,W,track=-.034,align=.5)
    label(c,place,1608.,144.,117.,532,W,track=-.028,align=.5)
    ui=alpha(p)[:,:,0]
    p,c=sheet(1920.,288.,n)
    c.save();c.translate(958.,144.)
    c.scale(714./w,(183.,136.,157.)[i]/h);c.translate(-960.,-540.)
    acts.masthead(c,i,W,stroke=6.7);c.restore()
    edge=alpha(p)[:,:,0]
    return np.dstack((script,ui,edge))
def rotation(rx,ry,rz):
    x,y,z=np.deg2rad([rx,ry,rz])
    s,c=math.sin,math.cos
    return (a([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@
            a([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@
            a([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]]))
@cache
def lens(treatment):
    # time, center xy, distance, focal, pitch, yaw, roll, height, pitch
    table=a([
        [-.6,-112.,-27.,1742.,1751.,-5.,-7.,3.,1.,1.],
        [.1,-66.,14.,1814.,1703.,-4.,-7.,2.8,1.,1.],
        [.59,18.,-3.,1937.,1741.,-1.,-3.,.0,1.,1.],
        [.937,-162.,-122.,1960.,1809.,4.,8.,-3.1,1.,1.035],
        [1.223,-18.,-167.,1987.,1843.,6.,13.,-4.1,1.,1.056],
        [1.738,41.,-36.,1782.,1704.,1.,4.,-1.6,1.,1.],
        [2.,28.,21.,1827.,1673.,-3.,-1.,1.5,1.,1.],
        [2.267,-114.,134.,1933.,1773.,-6.,-11.,2.1,1.,1.028],
        [2.534,64.,147.,2031.,1867.,-4.,-9.,2.36,1.,1.039],
        [2.961,34.,36.,1870.,1709.,-1.,-1.,1.21,1.,1.],
        [3.371,0.,0.,1641.,1602.,.0,.0,.0,1.,1.],
        [4.,0.,0.,1691.,1661.,.0,.0,.0,1.,1.]])
    table[:,2]*=.48
    table[:,7]*=.67
    if treatment==1:
        table[:,5:8]*=a([.87,.36,.33])
        table[:,1:3]*=.34
    return PchipInterpolator(table[:,0],table[:,1:],axis=0)
def pose(t,treatment):
    return lens(treatment)(np.clip(t,-.6,4.)).tolist()
def lettering_boxes(pages):
    # Find the actual ink of each word in the concert and text-field
    # cuts. Work in band coordinates to account for the outer bleed.
    tables=[]
    for channel in (0,1):
        field=[]
        for img in pages:
            n=img.shape[1]/1920.
            for left,right in ((-960.,-410.),(-410.,410.),(410.,960.)):
                x0=round((left+960.)*n);x1=round((right+960.)*n)
                mask=cv.compare(np.ascontiguousarray(img[:,x0:x1,channel]),92,cv.CMP_GT)
                u,v,w,h=cv.boundingRect(mask)
                if w*h<1:raise ValueError('A moving label has no visible ink.')
                x=(u+x0+.5*w)/n-960.;y=(v+.5*h)/n-144.
                scale=144./137. if channel else 1.
                field.append((x,y*scale,w/n,h*scale/n))
        tables.append(a(field))
    return tables
def frequency_gaps():
    """Tight ink at the two ends of the full size FM poster, in artwork coordinates."""
    when,_,place=ROWS[1]
    out=[]
    span=measure(when,103.,770,-.051,WIDE,121)
    for k,text,family,weight,tracking,width in (
            (0,when,CELL,CLOCK_WEIGHT,CLOCK_TRACK,100),(1,place,WIDE,770,ROOM_TRACKS[1],112)):
        q,em,advance=shape(text,family,weight,tracking,width)
        box=q.computeTightBounds()
        scale=span/(advance*em) if not k else 103./em
        origin=(k-.5)*acts.GATE[1][0]-k*advance*em*scale
        out.append((origin+box.centerX()*scale,276.,box.width()*scale,box.height()*103./em))
    return a(out)
def mesh(s):
    if 'weaver' not in s.bank:
        ctx=s.ctx
        n=880 if s.fine else 488;h=20 if s.fine else 11
        x,y=np.meshgrid(np.linspace(-2048,2048,n+1,dtype='f4'),np.linspace(-1.,1.,h+1,dtype='f4'))
        p=np.stack((x,y),axis=-1)
        k=np.arange((n+1)*(h+1),dtype=np.int32).reshape(h+1,n+1)
        ids=np.stack((k[:-1,:-1],k[:-1,1:],k[1:,:-1],k[1:,:-1],k[:-1,1:],k[1:,1:]),-1)
        vbo=ctx.buffer(p.tobytes());ibo=ctx.buffer(ids.tobytes())
        program=s.program('weave.glsl','#version 430\n'+LIB.split('float aa(')[0]+glsource('weave.vert'))
        vao=ctx.vertex_array(program,[(vbo,'2f','domain')],ibo)
        pages=[masters(i,1.5 if s.fine else 1.) for i in range(3)]
        for name,value in zip(('printFrame','uiFrame'),lettering_boxes(pages)):
            program[name].write(value.tobytes())
        program['fmSource'].write(frequency_gaps().tobytes())
        bank=[s.texture(page) for page in pages]
        s.bank['weaver']=(program,vao,bank)
    return s.bank['weaver']
def expose(s,t,jitter=(0.,0.),treatment=0,mode=0,fold=1.,white=.0,under=None,limits=(.0,.0)):
    s.start(t,jitter);s.grain=.644
    c=s.color
    c.clear(.043,.051,.075,1.)
    p,draw,bank=mesh(s)
    c.use()
    s.ctx.disable(gl.CULL_FACE|gl.BLEND);s.ctx.enable(gl.DEPTH_TEST)
    x,y,d,focal,rx,ry,rz,h,span=pose(t,treatment)
    if mode==1:x,y,d,focal,rx,ry,rz,h,span=[0.,0.,1700.,1700.,.0,.0,.0,1.,1.]
    if mode==2:
        x,y,d,focal,rx,ry,rz,h,span=mix(a([x,y,d,focal,rx,ry,rz,h,span]),a([0.,0.,1700.,1700.,.0,.0,.0,1.,1.]),max(step(2.84,3.257,t),1.-step(-.585,.067,t))).tolist()
    configure(p,**s.camera(),turning=rotation(rx,ry,rz),glass=(x,y,d,focal),pitch=(h,span),
              swaps=LIFT,style=treatment,mode=mode,fold=fold,white=white,whiteLimits=limits)
    for i in ORDER:
        configure(p,act=i)
        s.use(p,dict(letters=bank[i],prior=under or bank[i]))
        draw.render(gl.TRIANGLES)
    s.ctx.disable(gl.DEPTH_TEST)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='weave')
    parser.add_argument('--variant',type=int,default=0)
    args=parser.parse_args()
    base=time.monotonic();s=Stage(args.width)
    for t in args.times or [0.,1.,1.35,1.8,2.214,2.44,2.79,3.54]:
        guard.budget(D);s.frame();expose(s,t,treatment=args.variant);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
    print(len(args.times),round(time.monotonic()-base,2),flush=True)
