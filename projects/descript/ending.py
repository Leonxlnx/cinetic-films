"""A show opener. The final syllable plays itself back into editorial type."""
from words import *
import audition as ab,cut,lamps,cards,signal_type as sound,fold

OUTCOME='You made a countdown'
BENEFIT='without recording one.'
END_WORD='one.'
BRAND='Descript'
SIZE=134
NAME_SIZE=174
NAME_WEIGHT=446
BRAND_LAYER=run(BRAND,NAME_SIZE,NAME_WEIGHT)
LAST_LINE=run(BENEFIT,SIZE)
ONE=LAST_LINE.select(END_WORD)
PREFIX=LAST_LINE.select('without recording')
HIT=cut.FINAL_HIT
START_FOLD=2371
END_FOLD=2405
SOLO=2521
VOICE=2552
SEAL=2556
LOCK=2584
SOUND_WIDTH=698
HEIGHT=78
N_BARS=112

def resolution(c):
    return 1920 if abs(c.getTotalMatrix().getScaleX())>.7 else 1008

def expansion_picture(width,z):
    # The last camera position really is the last exposure of the red clip.
    # An advancing aperture optically enlarges the finished frame. Give its
    # captions the same vanishing point as the stage, keeping the title still.
    shot=lamps.sample('one',105,width)
    if z<=.001:return shot
    s,c=layer(width,width*9//16)
    c.drawImage(shot,0,0)
    c.scale(width/W,width/W)
    box(c,FULLRECT,BLACK,0,.23*z,shader=linear(0,H*.48,0,H,
        [tint(BLACK,0),BLACK,tint(BLACK,.06)],[0,.69,1]))
    cards.caption(c,cut.DOWN,'one',CX,H*.75,122,a=z,reveal=z)
    return s.makeImageSnapshot()

def expansion_window(f):
    return between(ab.BASE,FULLRECT,ease(f,2112,HIT))

def expand(c,f):
    """The final count is over. Keep the red cue for the breath into the show."""
    fill(c,ab.BACK)
    z=1-ease(f,2112,2119)
    # Clear the line just before the upper edge of the stage reaches it.
    # The smaller timed caption remains attached to the take beneath.
    title=1-ease(f,2112,2116)
    if title>0:write(c,ab.TITLE1,CX,ab.TITLE_Y,ab.HEAD,CANVAS,a=title)
    img=expansion_picture(resolution(c),z)
    r=expansion_window(f)
    # The farthest moving corner determines sample count. Every point
    # travels its own path toward the outside of the frame. The shutter is
    # shorter than the gap between successive cues.
    shutter=.295
    start=expansion_window(f-shutter*.5)
    stop=expansion_window(f+shutter*.5)
    dist=hypot(start.left()-stop.left(),start.top()-stop.top())
    N=max(1,min(19,ceil(dist*abs(c.getTotalMatrix().getScaleX())/.92)))
    if N==1:
        with clipped(c,r,4*(1-ease(f,2112,HIT))):image(c,img,r)
        return
    with exposure_surface(c,bounds(stop.left()-2,stop.top()-2,
                                  stop.right()+2,stop.bottom()+2)) as d:
        if d is None:return
        for j in range(N):
            t=f+((j+.5)/N-.5)*shutter
            window=expansion_window(t)
            with clipped(d,window,4*(1-ease(t,2112,HIT))):
                exposure_sample(d,img,window,1./N)

def show(c,f):
    """The completed opener. The enlarged slate is rendered directly at output density."""
    t=f-HIT
    w=resolution(c)
    plate=lamps.render('show',t,w,copy=False)
    image(c,plate,FULLRECT)
    lamps.slate(c,t)

def curtains(c,f):
    """Combine the five projected light pools into a single sheet of paper.

    Evaluate the penumbra against the actual lamp aim. The final field has
    no independent shine or gradient. Its color is constant before the
    first long word has even entered.
    """
    t=f-HIT
    w,h=640,360
    x=(np.arange(w,dtype='f')[None,:]+.5)*(W/w)
    y=(np.arange(h,dtype='f')[:,None]+.5)*(H/h)
    opacity=np.zeros((h,w),'f')
    additive=np.zeros_like(opacity)
    for i,state in enumerate(lamps.show_lights(t)):
        tag,lx,ly,lz,px,pz,rad,mag=state
        ax,ay=lamps.project(lx,ly,lz)
        bx,by=lamps.deck(px,pz)
        half=lamps.FOCAL*rad/pz
        wait=[10,4,0,6,12][i]
        q=ease(f,2208+wait,2258+wait)
        if q<.001:continue
        slope=(bx-ax)/(by-ay)
        edge=ax+(y-ay)*slope
        dist=np.clip((y-ay)/(by-ay),0,1.15)
        radius=13+dist*(half*.92-13)+610*q**2.17
        reach=radius-np.abs(x-edge)
        top=ay-255*q
        bottom=by+378*q
        distance=np.minimum(np.minimum(y-top,bottom-y),reach)
        blur=41+48*(1-q)
        body=np.clip(.5+distance/blur,0,1)
        core=body*body*(3-2*body)
        strength=ease(q,.031,.45)
        opacity+=core*strength
        additive+=np.exp(np.clip(distance*.021,-12,0))*strength
    opacity=np.minimum(1,opacity+np.minimum(1,additive)*.18)
    clean=ease(f,2245,2263)
    a=1-(1-opacity)*(1-clean)
    out=np.empty((h,w,4),'uint8')
    highlight=np.minimum(1,opacity**.64+clean)
    for i,(edge,paper) in enumerate(zip(rgb(MELON)[::-1],rgb(CANVAS)[::-1])):
        out[:,:,i]=np.rint(a*(edge+(paper-edge)*highlight))
    out[:,:,3]=np.rint(a*255)
    image(c,dataimg(out,True),FULLRECT)
    if f>=2244:outcome(c,f)

def outcome(c,f):
    sentence(c,f,('You','made a','countdown'),SIZE,(2244,2261,2292),duration=(14,16,19),
             active=CORAL,mode=('split','upper','wipe'),lead=9,slot=20)
def isolate(c,f):
    """The two sides of one shaped line separate without a tracking jump."""
    q=ease(f,2491,SOLO)
    xa,ya=ONE.anchor()
    x=CX+xa*(1-q)
    y=CY+ya*(1-q)
    l,t,r,b=PREFIX.ink
    # The beginning leaves on its own cut boundary. The last visible word
    # keeps the same spacing until that edge touches it.
    if f<2498:
        xx=CX-xa*q
        edge=ease(f,2477,2498)
        with clipped(c,center(CX,CY,W,162)):
            move(c,PREFIX,xx,CY-157*edge,PLUM,
                 vx=-velocity(lambda z:xa*ease(z,2491,SOLO),f),
                 vy=-velocity(lambda z:157*ease(z,2477,2498),f),
                 a=1-ease(f,2484,2497))
    vx=-velocity(lambda z:xa*ease(z,2491,SOLO),f)
    vy=-velocity(lambda z:ya*ease(z,2491,SOLO),f)
    tone=blend(PLUM,CORAL,gate(f,2463,2486,2492,SOLO))
    move(c,ONE,x-xa,y-ya,tone,vx=vx,vy=vy)

def fixed_pitch(text,size,weight):
    w=ceil(inkdim(run(text,size,weight))[0])+8
    return w/N_BARS

def last_motion(c,f):
    # Both ends use exactly the same 112 source amplitude bins. One last
    # recording, and a single centered signature on a simple brand field.
    if f<VOICE:
        sound.transcribe(c,f,SOLO,VOICE,text=END_WORD,size=SIZE,order=('one',),
           initial_width=SOUND_WIDTH,initial_amp=HEIGHT,source=PLUM,detail=CORAL,
           pitch=fixed_pitch(END_WORD,SIZE,460),final=PLUM,origin='out',reverse=True,stagger=.32)
    elif f<SEAL:
        sound.wave(c,('one',),CX-SOUND_WIDTH*.5,CY,SOUND_WIDTH,HEIGHT,PLUM,SOUND_WIDTH/N_BARS,.57)
    elif f<LOCK:
        sound.transcribe(c,f,SEAL,LOCK,text=BRAND,size=NAME_SIZE,weight=NAME_WEIGHT,
           order=('one',),initial_width=SOUND_WIDTH,initial_amp=HEIGHT,source=PLUM,
           detail=CORAL,pitch=fixed_pitch(BRAND,NAME_SIZE,NAME_WEIGHT),
           final=PLUM,origin='left',stagger=.43)
    else:
        with posed(c,CX,CY):draw(c,BRAND_LAYER.path,PLUM)

def finish(c,f):
    fill(c,CANVAS)
    if f<START_FOLD:outcome(c,f)
    elif f<=END_FOLD:fold.roll(c,f,START_FOLD,END_FOLD,OUTCOME,BENEFIT,SIZE)
    elif f<SOLO:isolate(c,f)
    else:last_motion(c,f)
def draw_ending(c,f):
    if f<2112:ab.draw_audition(c,f)
    elif f<HIT:expand(c,f)
    elif f<2263:
        show(c,f)
        if f>=2211:curtains(c,f)
    else:finish(c,f)

if __name__=='__main__':
    from stills import board
    board('ending',[2107,2117,2123,2128,2144,2163,2215,2229,
        2236,2247,2254,2278,2318,2368,2385,2405,
        2427,2491,2504,2526,2537,2555,2571,2584],400,4)

