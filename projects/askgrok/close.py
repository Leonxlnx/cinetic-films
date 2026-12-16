"""Return the useful reply to its exact thread and finish with the author's name."""
from approval_scene import *

FULL_THREAD=(*HISTORY,QUERY,ANSWER,TASK,PERMISSION,RECEIPT)
TOTAL=9
ANSWER_NUMBER=5
STACK_UNIT=2.14
BOTTOM=978.
PITCH=105.
LEFT=155.
START_GATHER=2156.
GATHERED=2250.
OPEN=2254.
AUTHOR_RISE=2423.
PICKUP=2501.
REST=2592.
END=2700
CLOSING_LINE=fixed(THREAD,85.,960.,540.)
SENDER_ROW=workspace(ANSWER)
SIGNATURE=fixed(NAME,107.,0.,0.,'name')
LAST=fixed(NAME,107.,960.,540.,'name')

def gather_row(u,i):
    # The receipt retains its text. Everything else arrives in chronological order.
    at=soft(u,START_GATHER,GATHERED)
    floor=curve(u,(START_GATHER,540.),(2204.,784.,7.),(2232.,950.,3.),(GATHERED,BOTTOM))
    gap=curve(u,(2150.,390.),(2183.,254.,-4.),(2224.,124.,-1.6),(GATHERED,PITCH))
    y=floor-(8-i)*gap
    if i==8:
        arrival=soft(u,2156.,2218.)
        x=interp(STILL.x,LEFT,arrival)
        k=interp(STILL.k,STACK_UNIT,arrival)
        y=interp(STILL.y,BOTTOM,at)
        return Motion(x,y,k)
    k=STACK_UNIT+.08*(1.-at)
    x=LEFT+(1.-at)*(70.-i*9.)
    level=smooth(u,2152.,2198.)
    return Motion(x,y,k,level)

def unfurl(u,i):
    if i<5:
        rise=curve(u,(OPEN,0.),(2283.,-204.,-8.),(2319.,-310.,-1.5),
                    (2370.,-371.,-1.35),(2413.,-460.,-3.),
                    (2446.,-764.,-12.),(2468.,-1029.))
        y=BOTTOM-(8-i)*PITCH+rise
        x=LEFT+31.*smooth(u,OPEN,2318.)
        return Motion(x,y,STACK_UNIT)
    fall=curve(u,(OPEN,0.),(2283.,126.,4.),(2320.,190.,1.4),
                  (2381.,259.,.89),(2423.,296.))
    # The reply carrying the Bot name is the last line to leave.
    y=BOTTOM-(8-i)*PITCH+fall+(i-5)*43.*smooth(u,2317.,2386.)
    x=LEFT-36.*smooth(u,OPEN,2329.)
    return Motion(x,y,STACK_UNIT)

def history_loc(u,i):
    base=gather_row(u,i) if u<OPEN else unfurl(u,i)
    shade=(.53,.61,.69,.76,.9,.95,.82,.71,.64)[i]
    level=interp(1.,shade,smooth(u,2183.,2248.))
    level*=1.-.44*smooth(u,2256.,2303.)
    if i<5:level*=1.-smooth(u,2404.,2447.)
    if i>5:level*=1.-smooth(u,2321.,2408.)
    return replace(base,opacity=base.opacity*level)

def editorial_row(u,i):
    a=history_loc(u,i)
    if u<OPEN or i==5:return a
    phase=u-(4-abs(i-4))*1.12
    q=curve(phase,(OPEN,0.),(2275.,.35,.032),(2294.,.77,.013),
            (2338.,1.,.0028),(2386.,1.24,.006),(2440.,1.76,.012))
    if i<5:
        y=BOTTOM-(8-i)*PITCH
        vertical=interp(y,a.y,.88+.12*smooth(u,2305.,2398.))
        return replace(a,x=a.x+(1410. if i<4 else 20.)*q,y=vertical)
    return a.moved(-1667.*q)

def timeline(pg,t):
    for i,item in enumerate(FULL_THREAD):
        if i==ANSWER_NUMBER and t>=AUTHOR_RISE:continue
        def pos(u):return editorial_row(u,i)
        if i==8 and t<2236.:
            def preface(u):
                b=pos(u)
                q=smooth(u,2199.,2236.)
                return Motion(b.x-35.*(1.-q),b.y,b.k,b.opacity*q)
            passage(pg,t,item,preface,'label')
            passage(pg,t,item,pos,'body')
            continue
        passage(pg,t,item,pos,'both',.38)

def headline(pg,t):
    if not 2272.<t<2488.:return
    for bit,start in [('All',2273.),('in one',2291.),('thread.',2313.)]:
        if t<start:continue
        chunk=CLOSING_LINE.select(bit)
        def where(u):
            entrance=pickup(u,start,17.,45.,1.3)
            gone=smooth(u,2441.,2496.)
            return Motion(entrance.x,entrance.y-267.*gone,1.,
                          entrance.opacity*(1.-smooth(u,2448.,2480.)))
        moving_words(pg,t,chunk,WHITE,where,.33)

FOCUS=history_loc(AUTHOR_RISE,ANSWER_NUMBER)
FOCUS_X,FOCUS_Y=FOCUS.map(*SENDER_ROW.name.anchor())
INITIAL_W=(SENDER_ROW.name.ink[2]-SENDER_ROW.name.ink[0])*FOCUS.k
FINAL_W=SIGNATURE.ink[2]-SIGNATURE.ink[0]

def brand_track(u):
    cx=curve(u,(AUTHOR_RISE,FOCUS_X),(2452.,FOCUS_X+35.,2.8),
                 (2493.,775.,6.5),(2516.,898.,4.),(2541.,954.,.62),(2563.,960.))
    cy=curve(u,(AUTHOR_RISE,FOCUS_Y),(2450.,FOCUS_Y-38.,-3.8),
                (2495.,703.,-6.1),(2521.,602.,-2.7),(2537.,574.,-1.57),
                (2558.,551.,-.57),(REST,540.,-.06))
    width=interp(INITIAL_W,FINAL_W,soft(u,2458.,2574.))
    light=interp(FOCUS.opacity,1.,smooth(u,2424.,2482.))
    return cx,cy,width,light

def actor_motion(u):
    cx,cy,w,alpha=brand_track(u)
    text=SENDER_ROW.name
    k=w/(text.ink[2]-text.ink[0])
    return Motion.pinned(cx,cy,k,*text.anchor(),alpha)

def signature_motion(u):
    cx,cy,w,alpha=brand_track(u)
    return Motion(cx,cy,w/FINAL_W,alpha)

def release_name(pg,t):
    if t<AUTHOR_RISE:return
    if t<PICKUP:
        if t<2485.:
            def stamp(u):
                a=actor_motion(u)
                leave=smooth(u,2436.,2484.)
                return Motion(a.x-leave*197.,a.y,a.k,
                       FOCUS.opacity*(1.-smooth(u,2434.,2474.)))
            def body(u):
                a=actor_motion(u)
                leave=smooth(u,2436.,2484.)
                return Motion(a.x+leave*232.,a.y,a.k,
                       FOCUS.opacity*(1.-smooth(u,2434.,2474.)))
            moving_words(pg,t,SENDER_ROW.stamp,MEDIUM,stamp,.32)
            def after(g):
                at=SENDER_ROW.badge
                g.area(at,-24.3,51.,27.5,0x353639,rad=4.8)
                g.center('APP',19.7,at+25.5,-10.65,'sender',0xb7b9ba)
                g.text(SENDER_ROW.words,WHITE)
            travel(pg,t,body,after,
                (SENDER_ROW.badge-2.,-27.,SENDER_ROW.words.ink[2]+3.,11.),.32)
        moving_words(pg,t,SENDER_ROW.name,blend(CHAT,WHITE,smooth(t,2423.,2479.)),
                     actor_motion,.35)
    else:
        moving_words(pg,t,SIGNATURE,WHITE,signature_motion,.37)

def finish_sequence(pg,t):
    pg.clear(BLACK)
    if t>=REST:
        pg.text(LAST,WHITE)
        return
    if t<2468.:timeline(pg,t)
    headline(pg,t)
    release_name(pg,t)

def frame(pg,t):
    if t<0. or t>=END:raise ValueError(t)
    if t<START_GATHER:approved_turn(pg,t)
    else:finish_sequence(pg,t)

def close_checks():
    old=receipt_place(START_GATHER)
    first=gather_row(START_GATHER,8)
    assert np.allclose(old.box(LINE.ink),first.box(LINE.ink),atol=.05)
    for i in range(TOTAL):
        a,b=gather_row(OPEN,i),unfurl(OPEN,i)
        assert np.allclose(a.map(),b.map(),atol=1.e-6)
    for u in np.arange(2156.,2330.,.5):
        for i in range(TOTAL-1):
            p1=history_loc(u,i)
            p2=history_loc(u,i+1)
            if min(p1.opacity,p2.opacity)<.04:continue
            end=p1.box(workspace(FULL_THREAD[i]).combined_box)[3]
            top=p2.box(workspace(FULL_THREAD[i+1]).combined_box)[1]
            assert top>end+7.,(u,i,end,top)
    for u in np.arange(2276.,2435.,.5):
        upper=history_loc(u,4).box(workspace(QUERY).combined_box)[3]
        lower=history_loc(u,5).box(workspace(ANSWER).combined_box)[1]
        assert upper<CLOSING_LINE.ink[1]-10. and lower>CLOSING_LINE.ink[3]+10.,(u,upper,lower)
    assert np.allclose(FOCUS.map(),actor_motion(AUTHOR_RISE).map(),atol=.001)
    ax=actor_motion(PICKUP).box(SENDER_ROW.name.ink)
    bx=signature_motion(PICKUP).box(SIGNATURE.ink)
    assert np.allclose((ax[0],ax[2]),(bx[0],bx[2]),atol=.001)
    assert np.allclose(signature_motion(REST).box(SIGNATURE.ink),LAST.ink,atol=.01)
    assert np.allclose(LAST.anchor(),(960.,540.),atol=.001)
    print('Author to brand',np.round(ax,2),np.round(bx,2))
    print('Signature',LAST.ink,'visible height',LAST.ink[3]-LAST.ink[1])
    print('Thread spacing and wordmark alignment passed.')
if __name__=='__main__':close_checks()
