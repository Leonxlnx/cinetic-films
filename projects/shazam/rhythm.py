from journey import *
from dataclasses import replace
from functools import lru_cache

@lru_cache(maxsize=24)
def setup_shot(seed,count):
    rng=np.random.default_rng(seed)
    q=rng.random((count,7))
    return q
def spray(x,z,start,b,speed,width,seed,number=32):
    # Local jets leave the water in uneven clumps at the two bottom corners.
    v=setup_shot(seed,number)
    t=(b-start)*BEAT-v[:,0]*.108
    side=np.where(v[:,1]>.5,1.,-1.)
    px=x+side*(width*(.68+v[:,2]*.35)+t*(.24+v[:,3]*1.86))
    py=t*speed*(.39+v[:,4]*.73)-4.905*t*t
    pz=z+v[:,5]*.37+t*(v[:,5]*3.56-.7)
    size=width*(.004+(.01+.054*v[:,6]**4)*v[:,2])
    aspect=np.clip(1.05-.079*np.abs(speed*(.39+.73*v[:,4])-9.81*t),.77,1.08)
    m=(t>.0)&(py>-.02)&(py<3.)
    return np.column_stack((px,py,pz,size,aspect,np.clip(t*16.,0.,.86),side))[m].astype('f')
def storm(studio,b):
    # Change time through the gap. Lean into the view through the tunnel,
    # then accelerate out before the picked guitar changes to open chords.
    actual=b
    if -2.94<b<-1.39:
        f=clip((b+2.94)/1.55)
        b=-2.94+1.55*(f+.215*(sin(pi*f)**2))
    if -1.39<=b<0.:
        f=clip((b+1.39)/1.39)
        b=-1.39+1.39*(f-.083*sin(pi*f)**2)
    s=pass_through(studio,b)
    warm=b>=-.66
    stuff=[];feet=[];drops=[];jets=list(s.spray)
    side=1. if warm else -1.
    for i,letter in enumerate(s.glyphs):
        index=letter.atom%4
        x,y,z=letter.pos
        press=0.;bounce=0.
        if letter.atom>=4:
            # Guitar accents and the collective backbeat appear as different motions.
            accents=((1.24,3.,5.46,7.24),(1.54,3.,4.46,6.20),(1.80,3.,4.77,6.46),(2.,3.,5.,6.98))[index]
            for j,on in enumerate(accents):
                dt=actual-on
                k=(1. if j>1 else .49)
                press+=k*hit(dt,0.,.25,.25)
                bounce+=k*hit(dt,.51,.60,.51)
                if -.2<dt<2.1:
                    if j>=2:
                        burst(jets,x,z+.42,1.78+.22*index,13.+dt*31.,.55,index%2==1)
                    drops.append(spray(x,z+.20,on-.15,actual,2.4+.68*k,.46,index*11+j+230,39))
            if -.2<b<2.65:drops.append(spray(x,z-.12,index*.24-.14,b,4.52,.62,index*11+1460,52))
            y-=.064
            y+=.235*bounce-.125*press
            angle=list(letter.angle);angle[0]+=press*7.-bounce*11.
            angle[2]+=(index-1.42)*(-6.*press+7.*bounce)
            if index==3:
                angle[1]-=soft(b,3.8,6.94)*24.
                angle[2]-=soft(b,5.6,7.66)*1.8
                x+=.047*soft(b,4.84,7.)
            ax,ay,az=letter.size
            squash=1.-.12*press+.113*bounce
            if index==0:x+=.056
            pos=(x,y,z+.158*bounce-.037*press)
            letter=replace(letter,pos=pos,angle=tuple(angle),size=(ax/squash**.48,ay*squash,az))
        elif b<-1.7:
            if b<-4.4:drops.append(spray(x,z+.28,-8.13+index*.287,b,4.25,.38,index*63+72,45))
            if -3.4<b<-1.9:drops.append(spray(x,z+.16,-3.02,b,2.53,.39,index*61+53,32))
            press=hit(b,-3.,.36,.18)
            y-=(.047+.053*press)*soft(b,-1.7,-2.36)
            letter=replace(letter,pos=(x,y,z))
        contact=clip(1.25-2.27*max(0.,y-letter.size[1]*.45))
        if (letter.atom>=4)==warm:feet.append((letter.pos[0],letter.pos[2],contact,press))
        stuff.append(letter)
    if -.36<b<1.6:
        drops.append(spray(-.80,-6.11,-.20,b,5.08,.72,92,55))
    # A few much larger parallax clues, held in the thin gate for the camera.
    if -2.61<b<-1.21:
        phase=soft(b,-2.61,-2.1)*soft(b,-1.23,-1.70)
        for i,(dx,dy,z,r) in enumerate([(-.058,-.064,-.18,.023),(.087,.096,-.09,.016),(-.096,.027,-.223,.01),
                    (.074,-.114,-.136,.0084),(-.057,-.123,-.02,.0073),(.068,.073,.127,.0053)]):
            drops.append(np.array([[-.533+dx,.78+dy+(b+1.78)*.031,z,r*phase,1.,.92,1.]],'f'))
    if b>.0:
        # Use the tightest focus on the word, surrounded by space for the spray.
        zoom=soft(b,3.54,6.3)
        s.fov+=3.8*zoom
    s.streak=soft(b,-3.06,-2.19)*soft(b,-1.19,-1.42)
    s.feet=tuple(feet) if len(feet)==4 else ()
    jets.sort(key=lambda i:i[0][2]);s.spray=tuple(jets)
    s.glyphs=stuff
    if drops:
        s.drops=np.concatenate(drops,axis=0)
        s.drops=s.drops[s.drops[:,2].argsort()].copy()
    return s

# Screen directions specify where a jet arrives on the camera glass.
# The drop itself is a refractive spheroid at a finite depth in front of it.
SPRITZ=((-6.18,-.82,-.38,.043, .92),(-5.89,.75,-.33,.027,.93),
        (-2.77,.87,.42,.023,.55),(.78,-.77,.23,.033,.81),
        (1.35,.86,.27,.019,.78),(3.47,.71,-.28,.032,1.02),
        (3.62,-.80,-.33,.044,.85),(6.68,.64,.32,.021,1.3))
def glazed(studio,b):
    s=storm(studio,b)
    co=look(s.pos,s.target,s.roll)
    slope=tan(radians(.5*s.fov))
    beads=[]
    for j,(at,x,y,radius,rate) in enumerate(SPRITZ):
        t=(b-at)*BEAT*rate
        if not -.29<t<.87:continue
        side=copysign(1.,x)
        v=setup_shot(1897+j*51,6)
        for k,row in enumerate(v):
            u=t-(0. if k==0 else .109*row[0]-.04)
            h=max(u,0.)
            # Compression followed by a short slip down the window.
            depth=.085+.81*max(-u,0.)**1.4
            roll=(h*.14+h*h*1.85)*(.8+.3*row[5])
            ox=x+min(u,0.)*.83*side+sin(11.*u)*.002*h
            oy=y+min(u,0.)*4.-3.3*min(u,0.)**2-roll
            squeeze=sin(h*72.)*exp(-h*31.)
            weight=1. if k==0 else .085+.13*row[1]
            if k>0:
                ox+=(-.5+row[2])*.27;oy+=(row[3]-.48)*.34
            if abs(oy)>1.38 or abs(ox)>1.2:continue
            local=np.array([depth*slope*ox,depth*slope*.5625*oy,-depth])
            world=np.asarray(s.pos)+co@local
            shape=1.+.096*squeeze-.28*min(1.,abs(u)*3.)
            stretch=radius*slope*.085*weight*(1.+.097*squeeze)*(1.-.29*clip(h/.68))
            opacity=.86*soft(u,-.28,-.091)*soft(h,.78,.49)
            beads.append([*world,stretch,shape,opacity,-3.])
    if beads:
        drops=np.asarray(beads,'f')
        if len(s.drops):s.drops=np.concatenate([s.drops,drops])
        else:s.drops=drops
    return s
