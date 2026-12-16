"""Explore the movement of actual authors and replies through the closing phrase."""
from close import *

def read_window(u,i):
    delay=(4-abs(i-4))*1.12
    t=u-delay
    return curve(t,(OPEN,0.),(2275.,.35,.032),(2294.,.77,.013),
            (2338.,1.,.0028),(2386.,1.24,.006),(2440.,1.76,.012))

def column_path(u,i,side,variant):
    parent=history_loc(u,i)
    if i==5 or u<OPEN:return parent
    v=read_window(u,i)
    nominal=BOTTOM-(8-i)*PITCH
    high=i<=4
    direction=-1. if high else 1.
    opacity=parent.opacity
    x=parent.x
    y=parent.y
    if variant==1:
        # The full rows head in opposing directions while the Bot answer stays.
        x+=direction*412.*v
        y=interp(nominal,y,.7+.3*smooth(u,2305.,2398.))
    if variant==2:
        # Keep each row intact only until its words and name leave the center clear.
        if side=='label':
            x-=552.*v
        else:x+=1228.*v
        factor=.22+.78*smooth(u,2290.,2366.)
        if not high:factor=1.
        y=interp(nominal,y,factor)
    if variant==3:
        if high:
            x+=(-1318. if i%2==0 else 936.)*v
            y=interp(nominal,y,.39+.61*smooth(u,2305.,2398.))
        else:
            x+=1392.*v
    if variant==4:
        # The outgoing lines remain whole and run just above and below the copy.
        if high:
            x+=1410.*v if i<4 else 20.*v
            y=interp(nominal,y,.88+.12*smooth(u,2305.,2398.))
        else:
            x-=1667.*v
    return Motion(x,y,parent.k,opacity)

def stack_motion(pg,t,variant):
    if t<OPEN or variant==0:
        timeline(pg,t)
        return
    for i,item in enumerate(FULL_THREAD):
        if i==ANSWER_NUMBER and t>=AUTHOR_RISE:continue
        if variant==2:
            for side in ('label','body'):
                def at(u):return column_path(u,i,side,variant)
                passage(pg,t,item,at,side,.37)
        else:
            def at(u):return column_path(u,i,'both',variant)
            passage(pg,t,item,at,'both',.38)

def revision(pg,t,variant):
    pg.clear(BLACK)
    if t<2468.:stack_motion(pg,t,variant)
    headline(pg,t)
    release_name(pg,t)

def choices():
    from storyboard import sheet
    stamps=[2274.,2297.,2340.]
    def proof(g,k):revision(g,stamps[k%3],k//3)
    sheet('proof/closing-paths.jpg',proof,[str(k//3)+' | %.2f'%(stamps[k%3]/60.) for k in range(15)],3,463)
if __name__=='__main__':
    guard.budget(P,10)
    choices()
