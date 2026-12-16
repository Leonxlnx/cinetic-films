"""The observed bubble, capillary fracture and official centered artwork."""
from frame import *
import opening
import spray

LAST_CUT=2326.
PUNCTURE=spray.FIRST
LOCK=spray.HOLD
SYMBOL_W=194.
REAR=2.

def symbol(c):
    # The unmodified off-white press path is centered by its visible extrema.
    mark(c,960.,540.,SYMBOL_W,'symbol',SNOW)

def register(s):
    if 'signature' not in s.parent.setup:
        a,ss,c=plate(s.w,s.h,None)
        stop_clear(c)
        c.scale(s.z,s.z)
        symbol(c)
        s.stage.register('signature',a[:,:,3])
        s.parent.setup['signature']=True
    if 'aerosol' not in s.assets:
        s.assets['aerosol']=spray.Spray(s.stage)

def hero(f):
    t=(f-LAST_CUT)/60.
    fall=curve(f,2326.,2484.,(.24,.56,.47,.94))
    anticipate=curve(f,2326.,2419.,(.31,.06,.33,1.))
    slow=smooth(f,2420.,2536.)
    push=curve(f,2308.,2555.,(.17,.61,.41,.92))
    aim=(-.186+.016*anticipate,-.454-.041*anticipate)
    # A tiny axisymmetric ring-down decays before the rupture. The sphere
    # retains volume to first order, with antipodal departures in x and y.
    mode=.0057*sin(.23+2.*pi*1.42*t)*exp(-1.2*max(0.,t))
    x=947.+17.1*fall-5.3*slow
    y=566.-31.*fall+6.8*slow
    r=397.+23.*push
    travel=spray.travel(f)/pi
    light=.053+.061*fall-.021*slow
    return {**opening.BUBBLE,
            'center':(x,y),'radius':r,'aim':aim,'squeeze':mode,
            'pose':.041+.029*fall,'light':light,
            'time':2.13+1.23*push,
            'dark':.54+.264*anticipate+.076*slow,
            'pop':travel,'style':4,
            'extra':(smooth(f,2382.,2480.),REAR,0.,0.),
            'grain':.89*smooth(f,2501.,2444.)}

def expose(f,base,quality):
    if quality<2:return base
    if f<2420 or f>2541:return base
    # Angular material motion is integrated at the exposure, independent
    # of spatial supersampling. The stationary logo remains registered.
    amount=(spray.travel(f+.5)-spray.travel(f-.5))/pi*.428
    count=6 if f<2513 else 7
    return {**base,'thrust':(0.,0.,0.,amount),'shutter':count}

def draw(s):
    # Keep one registered alpha mask through the entire reveal and hold.
    # Swapping to a second type surface here changes anti-aliasing by a
    # level. At LOCK the last liquid event is gone and the image is fixed.
    f=min(s.f,LOCK)
    register(s)
    cfg=expose(f,hero(f),s.quality)
    s.stage.begin('orb',quality=s.quality,**cfg)
    if spray.FIRST<f<LOCK:
        s.assets['aerosol'].draw(f,cfg,s.w)
    s.rgba=s.stage.finish()

def inspect():
    p,b=actual_logo('symbol')
    print('film hold',2700-LOCK,'path tight bounds',b,'rendered',SYMBOL_W,SYMBOL_W*b.height()/b.width())
    print('ray centers and first exposure of the mark')
    samples=[]
    w=SYMBOL_W*.5
    scale=SYMBOL_W/b.width()
    for t in range(int(PUNCTURE),int(spray.LAST)+1):
        m=hero(t)
        x,y=m['center']
        r=m['radius']
        travel=m['pop']*pi
        def unveiled(xy):
            u,v=(xy[0]-x)/r,(xy[1]-y)/r
            normal=spray.Axis(u,v,-sqrt(max(.0,1.-u*u-v*v)))
            dot=normal.x*spray.S.x+normal.y*spray.S.y+normal.z*spray.S.z
            return acos(dot)<travel
        xg=0;yg=0
        for ix in range(-10,11):
            for iy in range(-10,11):
                px=ix*w/10.
                py=iy*w*b.height()/b.width()/10.
                if p.contains(px/scale+b.centerX(),py/scale+b.centerY()):
                    xg+=1
                    if unveiled((960+px,540+py)):yg+=1
        samples.append((t,yg/max(1,xg)))
    for threshold in (.001,.1,.25,.5,.75,.9,1.):
        print(threshold,next(t for t,value in samples if value>=threshold))

if __name__=="__main__":
    inspect()

