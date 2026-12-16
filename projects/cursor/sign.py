"""2376–2699. One last line of type clears the pointer. The line it leaves
is a loaded stroke. One clean pull uncovers the original flat signature."""
from keep import *
WRITE=shape('Then write the next line.')
FIN_SIZE=WRITE.fit(124.,1475.)
START=WRITE.locate(FIN_SIZE)
L=START[0]+WRITE.ink[0]*FIN_SIZE
R=W-L
LOCK=534.
STILL=2592
def roll_page(c,f):
    pull=fast(f,2377.,2406.)
    y=lerp(H+20.,-22.,pull)
    if f<2406.:
        c.clear(color(BASE_EDITOR))
        c.save()
        c.translate(0.,-860.*pull)
        surrounding(c,f)
        green_row(c,f)
        verdict(c,f)
        arrow(c,decision_cursor(f),1.-smooth(f,2377.,2390.))
        c.restore()
        rect(c,0.,y,W,H+29.,PAPER)
    enter=ease(f,2382.,2409.,(.48,.015,.24,1.))
    yr=lerp(Y+214.,Y,enter)
    layout=WRITE.locate(FIN_SIZE,X,yr)
    c.save()
    clip(c,0.,max(y,yr-89.),W,H)
    for i,p in enumerate(WRITE.words):
        q=ease(f,2382.+i*2.7,2399.+i*2.7,(.47,.007,.205,1.))
        if q<=.001:continue
        WRITE.stamp(c,layout,FIN_SIZE,DARK,q,p,dy=(1.-q)*96.)
    c.restore()
    if f>2397.:
        x=layout[0]+WRITE.ink[0]*FIN_SIZE-20.
        a=smooth(f,2397.,2405.)*(1.-smooth(f,2410.,2418.))
        rect(c,x-2.,yr-67.,4.6,134.,DARK,a)

# The last tip passes underneath all five words. Each group maintains
# its spelling and spacing as it takes its own cue from the pointer.
CLEAR=(2426.,2438.,2450.,2458.,2470.)
def underline_track():
    keys=[(2408.,L-197.,736.,-12.,1.16),(2417.,L-34.,642.,-6.,1.02)]
    for i,(g,t) in enumerate(zip(WRITE.words,CLEAR)):
        x=START[0]+g.ink[0]*FIN_SIZE
        w=g.w*FIN_SIZE
        keys.append((t,x-5.,618.+4.*sin(i*1.76),(-8.,3.,5.,4.,-5.)[i],1.))
        keys.append((t+(5. if i==2 else 7.),x+w*.59,579.+2.*sin(i*1.2),3.7,1.085))
    keys.extend(((2487.,R+25.,609.,11.,1.14),
                 (2497.,R+49.,640.,6.,1.26),
                 (2507.,R+53.,642.,4.,1.28),
                 (2511.,R+56.,639.,3.,1.27),
                 (2517.,R-91.,587.,-8.,1.27),
                 (2524.,995.,506.,-17.,1.4),
                 (2529.,518.,479.,-14.,1.31),
                 (2535.,197.,522.,-3.,1.27),
                 (2539.,151.,575.,.4,1.24),
                 (2543.,160.,629.,3.,1.17)))
    return tuple(keys)
SHUTTLE=underline_track()
def penultimate(c,f):
    for i,p in enumerate(WRITE.words):
        age=f-CLEAR[i]
        # Faster return for the little word in the middle.
        pace=(.93,.98,1.15,.96,.85)[i]
        dy=vertical(age*pace,'first')*(.58+.135*i)
        WRITE.stamp(c,START,FIN_SIZE,DARK,1.,p,dy=dy)
def spread_line(f,p,j,steps=76):
    # A whole print belongs to this one draw. Pressure varies along its
    # length, propagating back to the loaded edge as the hand reverses.
    start=L-63.
    end=R+112.
    full=end-start
    b=sat((p.x-start+13.)/full) if f<2498. else 1.
    if b<.01:return
    t=progress(f,2542.,2592.)
    for s in coords(steps):
        u=s*b
        # A linear change in thickness slipped away from the fast
        # reversing pointer. Feed the leading wave from the middle of
        # its traverse and let pressure take a little longer at the heel.
        r=1.-u
        onset=2512.+17.8*r-15.*r*r+11.6*r**3+3.6*r**9
        grip=progress(f,onset,onset+12.)
        expand=quint(grip,0.,1.)
        width=lerp(23.,314.,expand)
        # Counterstroke keeps a fine pigment edge visible under the indigo.
        if j==0:
            width*=lerp(1.,.912,expand)
            offset=lerp(5.,33.,expand)
        elif j==1:
            width*=lerp(.5,.70,expand)
            offset=lerp(6.,-68.,expand)
        else:
            width*=1.
            offset=-5.*expand
        k=sin(expand*pi)
        offset+=-34.*k
        x=lerp(start,end,u)+expand*lerp(-61.,38.,u)
        y=lerp(649.+8.*sin(u*5.)-19.*u,547.-17.*u+12.*sin(u*6.),expand)+offset
        width*=1.+.037*cos(9.*u)+.062*sin(4.7*u)-.062*cos(s*3.1)
        if f>2542.:
            x+=38.*t*t
            y+=13.*t*sin(u*5.2)
        yield s,u,x,y,width,.12+.053*cos(u*5.7)
def press_hair(c,f,p,tag,j):
    img,shader=medium(tag)
    points=[]
    uv=[]
    steps=54 if f<2512. else 76
    sides=3 if f<2512. else 12 if f<2542. else 7
    # The wet edge loads the remaining bristles before they let go.
    # This shift is applied only to the material being lifted.
    catch=charge(f)
    for s,u,x,y,width,tilt in spread_line(f,p,j,steps):
        for v in coords(sides):
            z=v-.5
            px,py=x-z*width*tilt,y+z*width
            if catch>.002:
                distance=px-opening(p.x,py,0.,SHEAR)
                if -115.<distance<226.:
                    bend=catch*exp(-((distance-31.)/65.)**2)
                    px+=10.2*bend
                    py+=bend*(14.2*z+2.67*sin(v*11.+u*31.-.088*f))
            points.append((px,py))
            # The bristle pattern remains fixed while the brush is put down.
            # Its first 90% is drawn intact even in the middle of the stroke.
            tx=.5+(lerp(s,u,.81) if j!=1 else 1.-lerp(s,u,.81))*(img.width()-1)
            ty=.5+v*(img.height()-1)
            uv.append((tx,ty))
    if points:mesh(c,points,uv,steps,sides,shader)
def wipe_x(f):
    if f<=2543.:return 160.
    t=progress(f,2543.,2592.)
    # Smooth acceleration with velocity remaining as the hand leaves frame.
    u=cubic(0.,.10,.74,1.,t)
    return lerp(160.,1933.,u)
def pull_coat(f):
    if f<=2543.:return route(f,SHUTTLE)
    x=wipe_x(f)
    t=progress(f,2543.,2592.)
    return Spot(x,629.-22.*sin(t*pi)+42.*t,3.+5.*sin(t*pi),1.17+.12*sin(t*pi))
def opening(x,y,phase,tilt):
    # A deckle cut based on the diagonal of the inked stroke.
    return x+(y-626.)*tilt+phase*(3.25*sin(.173*y)+1.62*sin(.37*y+1.)+1.79*cos(.023*y))
SHEAR=-.238
def charge(f):
    return smooth(f,2542.,2553.)*(1.-smooth(f,2575.,2587.))
def ridge(c,x,phase,alpha):
    # A shallow lip and a thin pressure highlight. Both only darken or
    # lighten existing pigment, never the uncovered paper or artwork.
    for depth,offset,tone,strength in ((24.,7.,0x080D15,.10),(8.,5.2,0x141820,.16),
                                      (3.4,1.9,0xF5EFE1,.19),(1.2,6.8,0xE7EAF7,.14)):
        line=sk.Path()
        for y in range(297,795,3):
            run=opening(x,y,phase,SHEAR)+offset
            if y==297:line.moveTo(run,y)
            else:line.lineTo(run,y)
        pen=stroke(tone,depth,alpha*strength)
        pen.setBlendMode(sk.BlendMode.kSrcATop)
        c.drawPath(line,pen)
def traced(c,f,point):
    if f<2414.:return
    c.save()
    if f>2540.:
        # The artwork beneath is never recolored or distorted. The lift
        # removes pigment on an oblique line in register with the mouse.
        x=wipe_x(f)
        phase=smooth(f,2540.,2548.)
        edge=sk.Path()
        tilt=SHEAR
        edge.moveTo(opening(x,0.,phase,tilt),-2.)
        for y in range(0,1085,3):edge.lineTo(opening(x,y,phase,tilt),y)
        edge.lineTo(2200.,H+4.)
        edge.lineTo(2200.,-4.)
        edge.close()
        c.clipPath(edge,doAntiAlias=True)
    wet=charge(f)
    if wet>.002:c.saveLayer(sk.Rect.MakeLTRB(0.,274.,W,809.),None)
    for j,key in enumerate(('straw','oxide','lapis')):press_hair(c,f,point,key,j)
    if wet>.002:
        ridge(c,x,phase,wet)
        c.restore()
    c.restore()
def signed(c,f):
    if f<2418.:roll_page(c,f)
    if f>=STILL:
        mark(c,width=LOCK)
        return
    if 2418.<=f<2541.:penultimate(c,f)
    if f>=2541.:mark(c,width=LOCK)
    p=pull_coat(f)
    if f>=2414.:traced(c,f,p)
    if f>2411.:arrow(c,p,smooth(f,2411.,2420.))
if __name__=="__main__":
    print(L,R,FIN_SIZE,SHUTTLE[-1],brand()[1],pull_coat(2591))
    b=Board(1080)
    signed(b.c,2553.)
    b.save('proofs/sign.jpg')
