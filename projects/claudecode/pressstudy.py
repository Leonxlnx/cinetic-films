"""Position and lighting studies of the moving scrub. No video output."""
import replay as motion
from replay import *
from dataclasses import replace

A=Touch()
B=Touch(lift=157.,pitch=32.,radius=193.,roll=1.5,surge=.13,enamel=.84,pulse=.85,face=71.,arc=34.)
C=Touch(lift=178.,pitch=39.,radius=265.,roll=2.3,surge=.22,enamel=1.,pulse=1.,face=104.,arc=64.)
D=Touch(lift=135.,pitch=49.,radius=155.,roll=3.1,surge=.24,enamel=.96,pulse=1.1,face=91.,arc=22.)
E=Touch(lift=175.,pitch=30.,radius=173.,roll=1.46,surge=.16,enamel=.92,pulse=1.,face=83.,arc=54.)
F=Touch(lift=144.,pitch=45.,radius=191.,roll=2.1,surge=.18,enamel=.91,pulse=1.28,face=97.,arc=33.)
G=Touch(lift=162.,pitch=44.,radius=205.,roll=1.5,surge=.15,enamel=.89,pulse=1.72,face=104.,arc=48.)
HOLD=Touch(lift=134.,pitch=45.,radius=146.,roll=2.25,surge=.24,enamel=.90,pulse=1.65,face=96.,arc=24.,zoom=.175)
styles=(A,B,C,D,E,F,G,HOLD,TOUCH)
rec=readjson(ROOT/'wave'/'record.json')
signed=np.asarray(rec['peaks'])
tone=np.asarray(rec['tone'])
size=len(signed)
centers=160.+1600.*(np.arange(size)+.5)/size
power=.18+.41*tone[:,0]+.22*tone[:,1]+.19*signed[:,0]
F=2400.

def projection(t):
    m=motion.TOUCH
    pointerX=160.+position_at(t)*1600.
    pl,scale,pitch,roll,(cx,cy)=camera(t)
    pitch,roll=map(radians,(pitch,roll))
    dp=cos(pitch)*scale/F
    dx=sin(pitch)*sin(roll)*scale+cx*dp
    dy=-sin(pitch)*cos(roll)*scale+cy*dp
    distance=centers-pointerX
    close=2**(-(distance/m.radius)**2)
    x,a,w,b=pressure_field(t)
    pulse=a*2**(-((centers-x)/w)**2)
    depth=(load(t)*(.09+.91*close)+pulse)*m.lift*power+b
    h=signed*201.*(1.+grab(t)*.08*2**(-(distance/91.)**2))[:,None]
    tagPlane=overhead(t,pointer(t)[0])
    tagTop=tagPlane(pointer(t)[0],216.9)
    tagBottom=tagPlane(pointer(t)[0],274.5)
    def project(x,y,z):
        px,py,pw=pl.raw(x,y)
        return (px-dx*z)/(pw-dp*z),(py-dy*z)/(pw-dp*z)
    u,v=project(centers,553.6-h[:,0],depth)
    a,b=project(centers,553.6+h[:,1],depth)
    visible=(u>0)&(u<W)
    upper=(u>=tagBottom[0]-93*scale)&(u<=tagBottom[0]+93*scale)
    cx,cy=project(centers,553.6,depth)
    sep=np.diff(cx[visible])
    first=int(np.argmin(abs(centers-pointerX)))
    eye=tagPlane(centers[first],553.6)
    return dict(tagmargin=tagTop[1],taggap=np.min(v[upper]-tagBottom[1]),lowest=np.max(b[visible]),
                nearest=np.min(v[visible]),spacing=np.min(sep),registration=abs(cx[first]-eye[0]),
                depth=np.max(depth),apex=tagBottom[1],fraction=np.mean(v[visible]<0.),x=cx,y=cy)

def envelope(index):
    motion.TOUCH=styles[index]
    items=[projection(t) for t in range(DOWN,2184)]
    print(chr(index+65),motion.TOUCH)
    for k in ('tagmargin','taggap','nearest','spacing','lowest','registration','depth'):
        vals=[q[k] for q in items]
        cutter=min if k in ('tagmargin','taggap','nearest','spacing') else max
        v=cutter(vals)
        print(k,round(v,1),vals.index(v)+DOWN,end=' ')
    print()
    allX=np.asarray([q['x'] for q in items])
    allY=np.asarray([q['y'] for q in items])
    velocity=np.hypot(np.diff(allX,axis=0),np.diff(allY,axis=0))
    travel=np.abs(np.diff(allX,axis=0))
    use=(allX[1:]>0)&(allX[1:]<1920.)
    print('motion',np.round(np.percentile(velocity[use],[50,95,99]),1),
          'horizontal',np.round(np.percentile(travel[use],[50,95,99]),1),
          'maximum ink displacement',round(float(travel[use].max()),2))
    return items

def swatches(tag,choices='ABCD',frames=(2115,2127,2142),width=1280):
    c=Canvas(width)
    spectrum=Spectrum(c)
    imgs=[]
    assert len(choices)*len(frames)<=16
    for letter in choices:
        motion.TOUCH=styles[ord(letter)-65]
        guard.budget(ROOT,10)
        for t in frames:
            c.start(t)
            play(c,spectrum,t)
            imgs.append(c.image())
    board(imgs,tag+'.jpg',len(frames),546)
    c.gpu()
    c.release()

if __name__=='__main__':
    if len(sys.argv)>1:swatches(*sys.argv[1:])
    else:
        for i in range(len(styles)):envelope(i)

