"""Explore the actual at-sign as the only aperture between Slack and the black field."""
from conversation import *
from movement import *
from storyboard import sheet

@lru_cache(maxsize=12)
def symbol_axis(face):
    shape=words('@',1000.,0.,0.,face)
    return shape.opening(aspect=4.8,resolution=640)

def symbol(size=2040.,x=960.,y=540.,face='name'):
    cx,cy=symbol_axis(face).center
    return words('@',size,x-cx*size*.001,y-cy*size*.001,face)

def tintrow(pg,msg,x=0.,y=0.,light=1.,avatar=True):
    shade=blend(0x000000,0xffffff,light)
    item=blend(BLACK,0xc0c0c5,light)
    if avatar:
        pg.area(x-90.,y,72.,72.,item,rad=11.)
        pg.center(msg.user.initial,38.,x-54.,y+36.,'name',0x181818)
    actor=pg.label(msg.user.name,x,y+26.,30.7,'sender',shade)
    end=actor.ink[2]
    if msg.user.app:
        at=end+13.
        pg.area(at,y+1.,51.,28.,blend(BLACK,0x545457,light),rad=4.8)
        pg.center('APP',19.7,at+25.5,y+14.8,'sender',item)
        end=at+51.
    pg.label(msg.time,end+11.,y+26.,20.,'message',item)
    pg.label(msg.body,x,y+70.,30.,'message',shade)

def stack(pg,x,y,unit=1.6,dx=0.,dy=0.,dark=False,messages=None):
    whole=messages if messages is not None else (*HISTORY,QUERY,ANSWER,TASK)
    for k,item in enumerate(whole):
        top=y+k*108.*unit
        def content(b):
            if dark:tintrow(b,item,light=.82)
            else:row(b,item,0.,0.)
        p=Motion(x,top,unit)
        static_motion(pg,p,content,(-95.,-3.,715.,88.),dx,dy)

def sweep(pg,signs,positions,*,dark=True,pan=0.,alpha=1.):
    for k,(message,x,y,scale,speed) in enumerate(positions):
        def draw(plate):
            if dark:tintrow(plate,message,light=alpha)
            else:row(plate,message,0.,0.)
        static_motion(pg,Motion(x+pan,y,scale),draw,(-96.,-3.,750.,89.),speed,0.)

def study1(pg,k):
    pg.clear(BLACK)
    chosen=symbol((2060,1910,1330,1610,2700,2240)[k],face='reader' if k in (3,5) else 'name')
    if k==0:
        pg.text(chosen,WHITE)
        with pg.through(chosen.path):
            stack(pg,170.,-193.,2.08,dy=-17.)
            stack(pg,1360.,155.,1.66,dy=12.,messages=(HISTORY[1],HISTORY[2],HISTORY[3],HISTORY[0]))
        pg.center(NAME,87.,face='name',color=WHITE)
    if k==1:
        with pg.through(chosen.path,True):
            pg.area(0,0,1920,1080,0x242424)
            stack(pg,151.,-42.,2.15,dy=-34.,dark=True)
            stack(pg,1287.,133.,2.03,dy=25.,dark=True,messages=(HISTORY[1],HISTORY[2],HISTORY[3],HISTORY[0]))
        pg.area(610.,288.,696.,502.,BLACK)
        pg.center(NAME,91.,face='name',color=WHITE)
    if k==2:
        pg.text(chosen,WHITE)
        with pg.through(chosen.path):
            sweep(pg,None,[
                (HISTORY[0],485.,38.,2.56,0.),(HISTORY[1],528.,316.,2.38,-36.),
                (HISTORY[2],394.,583.,2.67,48.),(HISTORY[3],825.,800.,2.64,-59.),
            ],dark=False)
    if k==3:
        pg.text(chosen,0x353535)
        with pg.through(chosen.path):
            sweep(pg,None,[
                (HISTORY[0],505.,76.,2.26,0.),(HISTORY[1],497.,341.,2.08,-30.),
                (HISTORY[2],394.,583.,2.67,58.),(HISTORY[3],825.,800.,2.64,-45.),
            ])
        pg.center(NAME,78.,face='name',color=WHITE)
    if k==4:
        pg.text(chosen,0xf6f6f7)
        with pg.through(chosen.path):
            sweep(pg,None,[
                (HISTORY[0],460.,-96.,2.63,-15.),(HISTORY[1],840.,130.,2.86,-47.),
                (QUERY,238.,385.,2.64,74.),(HISTORY[2],537.,670.,3.55,-18.),
                (HISTORY[3],970.,933.,2.64,51.),
            ],dark=False)
        pg.center(NAME,91.,face='name',color=WHITE)
    if k==5:
        outside=[
            (QUERY,216.,-42.,2.59,-60.),(HISTORY[1],1214.,184.,2.26,-34.),
            (HISTORY[0],124.,467.,2.15,84.),(HISTORY[2],1172.,680.,2.03,-42.),
            (HISTORY[3],472.,912.,2.24,21.)]
        sweep(pg,None,outside,dark=True,alpha=.33)
        pg.text(chosen,WHITE)
        with pg.through(chosen.path):sweep(pg,None,outside,dark=False)
        pg.center(NAME,88.,face='name',color=WHITE)

def one():
    sheet('proof/at-one.jpg',study1,[str(k) for k in range(6)],3,560)
if __name__=='__main__':
    guard.budget(P,10)
    for arg in sys.argv[1:]:globals()[arg]()
