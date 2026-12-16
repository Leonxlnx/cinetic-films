"""The actionable line remains readable as the editorial voice returns."""
from studio import *
from registration_type import Transfer
from screenprint import matrix
from opening import PULP,VIOLET
from proofword import TONE
from notespage import CHECK
from handoff import read,TASK_LINE,ENDING,FINAL,written_pose,HOLD,roll,impression,group,caption

@lru_cache(maxsize=1)
def casting():return Transfer(TASK_LINE,ENDING,'print')

ACTION_PRINT=TASK_LINE.pick('print')
ART_PRINT=ENDING.pick('print')
ACTION_REST=TASK_LINE.parts('Send the blue cover to','print','by noon.')
LINK=2292.
STAMP=2331.
LAND=2362.

def target(t):
    # The ink first rests in the center, then gives the printed page headroom.
    s=swing(t,2381.,2420.,.48,2.1,2.74)
    z=mix(1.,.932,s)
    y=mix(CY,129.,s)
    return CX-ENDING.cx*z,y-ENDING.cy*z,z

# Distance and velocity at each pressure joint. The opening is timed to the
# width actually in ink. Moving the blue word early keeps the expanding
# sentence centered even while the left-hand letters are still being set.
PACE=((2334.,0.,0.),(2336.,.063,.044),(2343.,.435,.049),
      (2350.,.77,.046),(2355.,.946,.021),(2362.,1.,0.))

def distance(t):
    if t<=PACE[0][0]:return 0.
    if t>=PACE[-1][0]:return 1.
    for (s,x,dx),(e,y,dy) in zip(PACE,PACE[1:]):
        if s<=t<=e:
            r=(t-s)/(e-s)
            slope=(e-s)*r*(1-r)*(dx*(1-r)-dy*r)
            return mix(x,y,r*r*(3.-2.*r))+slope

def keyword(t):
    x,y,z=written_pose(t)
    old=(x+ACTION_PRINT.cx*z,y+ACTION_PRINT.cy*z,ACTION_PRINT.w*z)
    grow=swing(t,2303.,2334.,.427,2.08,2.63)
    center=vblend(old,(CX,CY,583.),grow)
    bias=23.*sin(pi*grow)
    px,py,w=center
    px+=bias;py-=.82*bias
    q=swing(t,2334.,LAND,.429,2.1,2.86)
    tx,ty,sz=target(t)
    last=(tx+sz*ART_PRINT.cx,ty+sz*ART_PRINT.cy,ART_PRINT.w*sz)
    return mix(px,last[0],distance(t)),mix(py,last[1],q),mix(w,last[2],q)

FRAGMENTS=TASK_LINE.parts('Send','the','blue','cover','to','print','by','noon.')
TYPESET=ENDING.parts('knows','exactly','what','to','print.')[:4]

def roll_away(c,t,x,y,z):
    # The paper lifts away in two directions, starting at the retained word.
    # No letter is cut halfway by its neighbour as the type changes size.
    start=(2303.9,2302.,2300.5,2299.,2297.5,0.,2299.5,2301.)
    with save(c,x,y,z):
        for i,g in enumerate(FRAGMENTS):
            if i==5:continue
            u=ease(t,start[i],start[i]+9.8)
            if u>=.997:continue
            side=1. if i>5 else -1.
            shift=side*16.4*u
            color=blend(UI,WHITE,ease(u,.17,.94))
            with save(c,g.cx+side*u*.8,g.cy+shift,1.-.044*u,origin=(g.cx,g.cy)):
                mark(c,g.path,color)
                if i==0:
                    box(c,TASK_LINE.l-19.41,TASK_LINE.cy-6.15,11.84,11.84,
                        blend(CHECK,WHITE,ease(u,.17,.94)),2.55,s=.89)

def available(t):
    x,_,width=keyword(t)
    right=x+width*.5+ENDING.r-ART_PRINT.r
    return W-right,mix(.755,1.,ease(t,2341.,LAND))

def open_up(c,t):
    matrix(c,t,*available(t),ENDING,TYPESET,VIOLET,TONE)

def close_action(c,t,option=0):
    # Keep the actual checkbox open until the paper leaves the screen.
    if t<2305.:
        impression(c,t,2)
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            caption(c,t)
    else:
        box(c,0,0,W,H,WHITE)
        if roll(t)>0.:
            from duet import FELT
            box(c,0,0,W,roll(t),FELT)
    px,py,wi=keyword(t)
    x,y,z=written_pose(t)
    if option:
        if t<2315.:roll_away(c,t,x,y,z)
    elif t<2324.:
        with save(c,x,y,z):
            end=ACTION_REST[0]
            a=ease(t,2299.,2312.)
            b=ease(t,2302.,2316.)
            if a<.99:
                with save(c):
                    clip=min(end.r+1.,(px-wi*.5-x)/z-1.6)
                    crop(c,-24.,-13.,clip+24.,17.,0,False)
                    dy=-18.*a
                    box(c,TASK_LINE.l-19.41,TASK_LINE.cy-6.15+dy,11.84,11.84,CHECK,2.55,s=.89)
                    end.draw(c,0.,dy,UI,'origin','baseline')
            last=ACTION_REST[2]
            if b<.99:
                with save(c):
                    clip=max(last.l-1.,(px+wi*.5-x)/z+1.6)
                    crop(c,clip,-13.,max(0.,last.r+1.-clip),17.,0,False)
                    last.draw(c,0.,17.*b,UI,'origin','baseline')
    tone=blend(UI,TONE,ease(t,2295.,2314.))
    casting().draw(c,px,py,wi,tone,ease(t,2305.,2330.))

def fill_out(c,t,option=0):
    x,y,z=target(t)
    p=swing(t,2334.,LAND,.429,2.1,2.86)
    px,py,wi=keyword(t)
    if t<LAND:
        box(c,0.,0.,W,H,WHITE)
        casting().draw(c,px,py,wi,TONE,1.)
    else:
        q=ease(t,2367.,2413.)
        box(c,0.,0.,W,H,blend(WHITE,PULP,q))
    cap=px-wi*.5-25.
    if t>=LAND:
        off=swing(t,2485.,2514.,.38,1.9,2.6)
        if off>=1.:return
        with save(c,x,y-267.*off,z):
            for i,g in enumerate(FINAL):
                g.draw(c,0.,0.,TONE if i==3 else VIOLET,'origin','baseline')
        return
    if option:
        open_up(c,t)
        return
    with save(c):
        crop(c,0.,0.,max(.01,cap),H,0,False)
        for j,g in enumerate(FINAL[:3]):
            a=(2336.,2341.,2347.)[j]
            q=out(t,a,a+14.2,2.78)
            if q<=.001:continue
            with save(c,x,y,z):
                crop(c,g.l-3.,g.t-3.,g.w+6.,g.h+6.)
                g.draw(c,0.,(1.-q)*(g.h+4.),VIOLET,'origin','baseline')

def print_line(c,t,option=1):
    if t<LINK:return read(c,t)
    if t<2334.:return close_action(c,t,option)
    fill_out(c,t,option)

def test():
    times=(2129.,2152.,2198.,2227.,2280.,2303.,2310.,2319.,2334.,2346.,2354.,2368.)
    s,c=page(W*3,4*H,.25,PULP)
    for i,t in enumerate(times):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            print_line(c,t)
    export(s,D/'cache'/'handoff-C.png')
if __name__=='__main__':test()
