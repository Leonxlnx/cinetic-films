"""The typed question, Study suggestion and first Socratic turn."""
from ledger import *
from incipit import ENTRANCE,UI_CUT
from clockwork import *
import chat
AT=(216,220,225,230,235,240)
CHOOSE=312
CONFIRMED=331
SEND=528
STAGE_A=11.681
STAGE_B=12.524
PREFIX='Fit four copies in a '
GRID='7 × 7'
SUFFIX=' square.'
WHY='How much space is left?'
TYPE_SIZE=96.
LEFT=292.
Y1=-226.
Y2=-87.
KERN=-.023
def split(s,z=TYPE_SIZE):return width(s,z,'Text',KERN)+KERN*z
X7=LEFT+split(PREFIX)
Y7=Y1
WIDTH7=width(GRID,TYPE_SIZE,'Text',KERN)
X0=295.;Y0=472.
DELIVERY=(276.,1228.,1.121)
INPUTS=[
    (359,'L'),(361,'eg'),(363,'s '),(366,'3'),(368,' '),(370,'an'),(372,'d '),(375,'4'),(377,'. '),
    (382,'W'),(384,'h'),(386,'y '),(389,'i'),(390,'s '),(392,'th'),(394,'e '),(397,'hy'),(399,'p'),
    (401,'o'),(403,'t'),(405,'en'),(407,'u'),(409,'s'),(411,'e '),(416,'5'),(420,'?')]
GUIDE1=[(553,'Fit '),(559,'four '),(564,'copies '),(570,'in a '),(574,'7 '),(577,'× '),(580,'7 '),(582,'square.')]
GUIDE2=[(595,'How '),(600,'much '),(607,'space '),(613,'is '),(617,'left?')]
assert ''.join(s for _,s in INPUTS)==chat.PROMPT
assert PREFIX+GRID+SUFFIX==chat.FIRST==''.join(s for _,s in GUIDE1)
assert WHY==chat.ASK==''.join(s for _,s in GUIDE2)
def hit(t):return int(floor(t*FPS+.5))
def touch(t,f):
    return ease(t*FPS,f-4,f,1.63)*(1.-ease(t*FPS,f,f+7.,1.7))
def text_at(f,marks):
    return ''.join(ch for stamp,ch in marks if stamp<=f)
def attraction(t):
    return hermite(t,[
        (UI_CUT,*ENTRANCE),
        (3.542,786.,534.,10.15),
        (3.678,658.,552.,6.296),
        (3.946,524.,619.,3.265),
        (4.304,421.,757.,2.148),
        (4.797,478.,817.,2.419),
        (5.178,504.,862.,2.448),
        (5.258,490.,864.,2.492),
        (5.332,399.,819.,2.915),
        (5.423,277.,691.,3.984),
        (5.535,236.,542.,5.404),
        (5.746,225.,537.,5.425),
        (5.929,192.,536.,4.395),
        (6.14,128.,533.,2.524),
        (6.567,84.,534.,1.69),
        (6.939,58.,535.,1.252),
        (7.238,62.,540.,1.241),
        (7.823,62.,539.,1.241),
        (8.352,210.,573.,.731),
        (8.555,220.,570.,.714),
        (SEND/FPS,219.,570.,.713),
        (9.17,211.,847.,.762),
        (9.42,223.,945.,.823),
        (9.947,260.,1154.,1.034),
        (10.616,*DELIVERY),
        (STAGE_A,*DELIVERY)])
SEND_AXIS=2468.-X0
def release(t):
    return ease(t*FPS,SEND,SEND+24.734,1.52)
def lens(t):
    if not 7.804<t<9.42:return attraction(t)
    # Follow the real arrow rather than zoom about the middle of the frame.
    # Compose the mic and arrow clear of all the text before pressing.
    x0,y0,z0=attraction(7.804)
    head=SEND/FPS
    lock=(1102.,493.,4.054)
    if t<head:
        x,y,z=hermite(t,[
            (7.804,x0+SEND_AXIS*z0,y0,z0),
            (8.03,2152.,550.,.934),
            (8.163,1762.,557.,.704),
            (8.224,1762.,557.,.704),
            (8.405,1498.,536.,2.192),
            (8.577,1118.,496.,3.978),
            (8.714,*lock),(head,*lock)])
    else:
        a,b,k=attraction(9.17)
        destination=a+SEND_AXIS*k
        # A reciprocal focal length keeps the submitted question moving
        # monotonically upward even through the rapid change of scale.
        p=release(t)
        z=1./mix(1./lock[2],1./k,p)
        q=p*z/k
        x=mix(lock[0],destination,q)
        y=mix(lock[1],b,q)
        d=ramp(t,9.135,9.42)
        rx,ry,rz=attraction(t)
        x=mix(x,rx+SEND_AXIS*rz,d)
        y=mix(y,ry,d)
        z=mix(z,rz,d)
    return x-SEND_AXIS*z,y,z
@lru_cache(None)
def chosen_forms():
    a,b=(shape('Study',k,-.017)[0] for k in ('Text','Book'))
    if not a.isInterpolatable(b):raise ValueError('Study')
    return a,b
def insert(c,t):
    # The black Study icon in the matching result and the blue selected
    # token have one origin. This transfer is an editorial transition.
    p=ease(t*FPS,CHOOSE,CONFIRMED-.5,1.532)
    z=mix(.932,1.,p)
    x=mix(333.,336.,p)
    y=mix(245.,472.,p)
    shade=tint(chat.TYPE,chat.PEN,ramp(p,.16,.835))
    e=1.-ramp(p,.04,.57)
    if e>.001:
        k=.63+.37*e
        xf(c,x,y,k)
        rr(c,-90.,-76.,681.,165.,56.,BLACK,.12*e,0.,34.)
        rr(c,-90.,-82.,681.,165.,56.,WHITE,e)
        rr(c,-90.,-82.,681.,165.,56.,0xE4E4E4,e,3.)
        rr(c,-72.,-64.,645.,129.,38.,0xEDEDED,e)
        c.restore()
    chat.page_icon(c,x,y,z,shade)
    a,b=chosen_forms()
    mark=sk.Path()
    if not a.interpolate(b,1.-p,mark):raise ValueError('Study')
    c.drawPath(transform(mark,x+54.,y+.367*63.,63./2048.),paint(shade))
def suggest(c,t):
    # Popup follows the final character, without covering the typed text.
    a=arrival(t,4.047,4.284,3.719)
    if a<=0:return
    g=.93+.07*a
    if a<1.:layer(c,a)
    chat.suggestion(c,g,ramp(t,4.702,4.885),.116*(1.-a))
    if a<1.:c.restore()
def cursor(c,t,z):
    if t<4.417 or t>9.7:return
    x,y=hermite(t,[
        (4.417,1128.,713.),
        (4.669,744.,448.),
        (4.864,603.,293.),
        (5.074,587.,265.),
        (5.224,587.,265.),
        (5.478,751.,553.),
        (5.676,888.,656.),
        (6.228,1255.,704.),
        (6.987,1836.,865.),
        (7.681,2253.,823.),
        (7.934,2296.,723.),
        (8.36,2428.,573.),
        (8.549,2496.,501.),
        (8.703,2491.,492.),
        (8.823,2491.,492.),
        (9.037,2564.,587.),
        (9.463,2786.,896.)])
    v=1.-.093*(touch(t,CHOOSE)+touch(t,SEND))
    scale=.872 if t<6.45 else mix(.872,1.532,ramp(t,6.45,7.987))
    if t>7.8:scale*=1.-.231*ramp(z,1.23,3.98)
    pointer(c,x,y,scale*v,.0,0x050506)
def compose(c,t):
    f=hit(t)
    slide=release(t)
    sent=f>=SEND
    incoming=CHOOSE<=f<CONFIRMED
    selected=f>=CHOOSE
    string=('@study'[:sum(f>=a for a in AT)] if not selected else (text_at(f,INPUTS) if not sent else ''))
    blink=1.-ramp(t,4.313,4.395)+ramp(t,4.837,4.912)
    blink*=1.-ramp(t,7.375,7.468)+ramp(t,7.754,7.817)
    visible=.0 if incoming or sent else blink
    _,y,z=lens(t)
    chat.field(c,string,selected,visible,touch(t,SEND),False,not incoming,chat.shadow(y,z))
    if not selected:suggest(c,t)
    if incoming:insert(c,t)
    if sent:
        # The input lifts to a right-aligned user turn. The view then
        # follows the answer upward.
        x=mix(591.,1198.,slide)
        y=mix(472.,-535.,slide)-500.*ease(t,9.189,9.656,1.806)
        w=width(chat.PROMPT,63.,'Text',-.017)+118.
        rr(c,x-59.,y-64.,w,129.,63.,0xEFEFEF,ramp(slide,.03,.44))
        chat.word(c,chat.PROMPT,x,y,False)
    cursor(c,t,z)
def stream(c,t,x,y,marks,em=TYPE_SIZE,weight='Text'):
    f=hit(t)
    cur=text_at(f,marks)
    if not cur:return
    # Complete words become stable immediately. Only the leading token
    # has a moving edge. The user can read back from any point.
    j=sum(a<=f for a,_ in marks)-1
    old=text_at(marks[j][0]-1,marks)
    k=arrival(t*FPS,marks[j][0]-.45,marks[j][0]+2.692,2.399)
    span=mix(width(old,em,weight,KERN) if old else 0.,width(cur,em,weight,KERN)+.126*em,k)
    rectclip(c,x-.129*em,y-em,span+.129*em,em*2.)
    txt(c,cur,x,y,em,chat.TYPE,weight,KERN,0.)
    c.restore()
def guide(c,t):
    # Keep the whole mark in frame as the response begins.
    if hit(t)<GUIDE1[0][0]-1:return
    chat.symbol(c,171.,Y1,207.)
    stream(c,t,LEFT,Y1,GUIDE1)
    stream(c,t,LEFT,Y2,GUIDE2)
def first(c,t):
    c.clear(color(chat.WEB))
    x,y,z=lens(t)
    frame(c,x,y,z,(X0,Y0))
    compose(c,t);guide(c,t)
    c.restore()
def grid_bounds():
    # Coordinates of the phrase once the response is fully readable.
    x,y,z=DELIVERY
    return (x+z*(X7-X0+WIDTH7*.5),y+z*(Y1-Y0),TYPE_SIZE*z)
