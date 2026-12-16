"""Explore the first breath, distance between two phrases, and thread pickup.

The pictures in this module are private still comparisons only.
"""
from opening_test_base import *
from storyboard import sheet

GREET=fixed(MEET,90.,960.,540.)
INTRO=fixed(TEAM,84.,960.,537.)
PROMISE=INTRO.select('your AI teammate')
MIDDLE=GREET.select('Meet')
EARLY=GREET.select('Meet Grok')

def greeting_a(u,i):
    a=pickup(u,(-6.,6.,16.)[i],19.,44.,5. if i else 0.)
    return a

def greeting_b(u,i):
    offset=(960.-MIDDLE.anchor()[0])*(1.-soft(u,-7.,20.))
    a=pickup(u,(-12.,2.,11.)[i],15.,35.,2. if i else 0.)
    return a.moved(offset)

def greeting_c(u,i):
    # There is enough ink in the first frame to see the product immediately.
    begin=(-10.,0.,4.)[i]
    end=(9.,16.,24.)[i]
    start=(8.,47.,108.)[i]
    opacity=(.88,.43,.29)[i]
    tr=1.-finish(u,begin,end,3.8)
    level=interp(opacity,1.,smooth(u,begin,end-5.))
    return Motion(tr*start,tr*2.,1.,level)

def greeting_d(u,i):
    # One unit on the second sound. The relationship within the name never changes.
    begin=-9. if not i else -2.
    start=18. if not i else 94.
    travel=1.-finish(u,begin,19.,4.)
    a=.93 if i==0 else .19
    return Motion(travel*start,0.,1.,interp(a,1.,smooth(u,begin,13.)))

def greeting_e(u,i):
    # Name at full size and contrast, one horizontal exposure on each moving piece.
    t=curve(u,(-11.,176.,-13.),(1.,44.,-8.),(8.,8.,-2.),(19.,0.))
    x=(-.127,1.,1.)[i]*t
    return Motion(x,0.,1.,1.)

def greeting_f(u,i):
    a=1.-finish(u,-2.,20.,3.84)
    if not i:return Motion(-6.*a,0.)
    return Motion(62.*a,0.,1.,.51+.49*smooth(u,-1.,13.))

def greeting_g(u,i):
    a=1.-finish(u,-2.,20.,3.94)
    if not i:return Motion(-6.*a,0.)
    delay=7. if i==2 else 0.
    return Motion(58.*a+delay*(1.-finish(u,1.,19.,2.8)),0.,1.,
                  .58+.42*smooth(u,-3.+delay,9.+delay))

GROUPS=('Meet','Grok','Bot,')
OPENERS=(greeting_a,greeting_b,greeting_c,greeting_d,greeting_e,greeting_f,greeting_g)

def show_greeting(pg,t,which):
    pg.clear(BLACK)
    for i,group in enumerate(GROUPS):
        moving_words(pg,t,GREET.select(group),WHITE,lambda u:OPENERS[which](u,i),.34)

def early():
    times=(0.,6.,12.,20.)
    codes=[chr(65+i)+'  %.2f'%(t/60.) for i in range(len(OPENERS)) for t in times]
    def pose(pg,i):show_greeting(pg,times[i%len(times)],i//len(times))
    sheet('proof/opening-contact.jpg',pose,codes,4,363)

def title_exit(t,which):
    if which==0:
        q=smooth(t,65.,88.)
        return Motion(-76.*q,-.8*q,1.,1.-smooth(t,69.,81.))
    if which==1:
        q=smooth(t,65.,83.)
        return Motion(-177.*q,0.,1.,1.-smooth(t,69.,77.))
    if which==2:
        q=smooth(t,59.,95.)
        return Motion(0.,-221.*q,1.,1.-smooth(t,69.,88.))
    if which==3:
        if t>=78.:return Motion(0.,0.,1.,0.)
        x=curve(t,(58.,0.),(74.,-9.,-1.6),(77.,-16.,-3.1),(83.,-42.))
        return Motion(x,0.)
    if which==4:
        q=smooth(t,62.,89.)
        return Motion(-47.*q,-132.*q,1.,1.-smooth(t,68.,81.))
    raise ValueError(which)

def second_arrival(t,which,i):
    first=(76.,86.,97.,132.,140.)[i]
    size=(49.,41.,51.,31.,44.)[i]
    dy=1.
    if which==1:
        first-=1.
    if which==2:
        if i<3:
            dt=(-2.,-3.,-4.)[i]
            first+=dt
            size*=.5
            dy=(90.,49.,28.)[i]
    if which==3:
        if i==0:return Motion((1.-finish(t,77.,91.,3.2))*29.,0.,1.,float(t>=78.))
    if which==4:
        if i<3:dy=(22.,14.,8.)[i]
    return pickup(t,first,16.,size,dy)

def headline_cross(pg,t,which=0):
    pg.clear(BLACK)
    early_thread(pg,t)
    if t<95.:
        moving_words(pg,t,GREET,WHITE,lambda u:title_exit(u,which),.36)
    for i,partname in enumerate(('your','AI','teammate','in','Slack.')):
        def show(u):
            a=second_arrival(u,which,i)
            dx=(960.-PROMISE.anchor()[0])*(1.-soft(u,117.,150.))
            return a.moved(dx)
        moving_words(pg,t,INTRO.select(partname),WHITE,show,.32)

def joins():
    times=(72.,77.,80.,86.,102.)
    codes=[chr(65+i)+'  %.2f'%(t/60.) for i in range(5) for t in times]
    def pose(pg,i):headline_cross(pg,times[i%len(times)],i//len(times))
    sheet('proof/opening-cuts.jpg',pose,codes,len(times),311)
    
def report():
    for label,unit in [('First line',GREET),('Meet',MIDDLE),('To Grok',EARLY),
            ('Second line',INTRO),('Pre Slack',PROMISE)]:
        print(label,'visible bounds',np.round(unit.ink,1),'center',np.round(unit.anchor(),1),
              'baseline',round(unit.baseline,1))
    for which,fn in enumerate(OPENERS):
        print('Approach',chr(65+which))
        for t in (0.,5.,8.,14.,21.,30.):
            parts=[fn(t,i) for i in range(3)]
            boxes=[p.box(GREET.select(bit).ink) for p,bit in zip(parts,GROUPS)]
            gaps=[b[0]-a[2] for a,b in zip(boxes[:-1],boxes[1:])]
            speed=[fn(t+.5,i).x-fn(t-.5,i).x for i in range(3)]
            print('%4.1f'%t,'left',np.round([a[0] for a in boxes],1),
                  'gaps',np.round(gaps,1),'opacity',np.round([p.opacity for p in parts],2),
                  'velocity',np.round(speed,1))

def revised(pg,t,i):
    """Keep enough contrast through the cut to answer the introduction once."""
    pg.clear(BLACK)
    early_thread(pg,t)
    if t<84.:
        for n,chunk in enumerate(GROUPS):
            def where(u):
                a=OPENERS[(3,4,5,6)[i]](u,n)
                leave=curve(u,(58.,0.),(74.,-6.,-.8),(83.,-24.,-4.),(92.,-63.))
                return a.moved(leave)
            moving_words(pg,t,GREET.select(chunk),WHITE,where,.33)
        return
    half=(PROMISE.anchor()[0],960.)
    for n,chunk in enumerate(('your','AI','teammate','in','Slack.')):
        anchor=(79.,81.,90.,129.,138.)[n]
        if t<anchor:continue
        def place(u):
            a=pickup(u,anchor,16.,(57.,59.,44.,38.,41.)[n],(0.,0.,1.,1.,1.)[n])
            if n==0:a=replace(a,opacity=1.)
            if i==1 and n==1:a=replace(a,opacity=1.)
            if i==2 and n<2:a=Motion(36.*(1.-finish(u,83.,99.,3.93)),0.)
            if i==3 and n<2:
                w=.68+.32*smooth(u,83.,93.)
                dx=curve(u,(82.,29.,-6.),(89.,5.,-1.6),(100.,0.))
                a=Motion(dx,0.,1.,w if n else 1.)
            x=(half[1]-half[0])*(1.-soft(u,117.,150.))
            return a.moved(x)
        moving_words(pg,t,INTRO.select(chunk),WHITE,place,.31)

def revised_board():
    times=(0.,7.,84.,96.,139.)
    codes=[chr(65+i)+'  %.2f'%(t/60.) for i in range(4) for t in times]
    def pose(pg,i):revised(pg,times[i%len(times)],i//len(times))
    sheet('proof/opening-revision.jpg',pose,codes,len(times),324)

if __name__=='__main__':
    guard.budget(P,10)
    for cmd in sys.argv[1:]:globals()[cmd]()
