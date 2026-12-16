"""After the editors agree the last person leaves the huddle."""
from studio import *
from voice import say,ORANGE,AZURE
from channel import View
from room import RW,RH,BAR,RR,TOP,frame_bg,gradient,status,controls,controls_at,crop,badge
from controls import arrow,joinvalue
from duet import FELT
from opening import PULP,VIOLET
from etch import exchange,heading,block_position,talking,reply,GROUND,RELIEF
from membrane import print_word,WORD,WIDTH,HEIGHT
from team import avatar,CHIPS

START=1317.
LEAVE=(1467,1471)
BUTTON=controls_at()['leave']
WHEN=say('When the huddle ends,',143.)
STAYS=say('the decision stays.',143.)
EARLY=WHEN.parts('When','the','huddle','ends,')
LATE=STAYS.parts('the','decision','stays.')
CENTER=378.
BY=645.
Z0=1.871
INSET=(CX-Z0*RW*.5,219.,Z0*RW,Z0*RH)
X0,Y0,FULL,DEEP=INSET
ANCHOR=X0+FULL

def call_view(t,take=0):
    base=View(X0,Y0,Z0)
    push=swing(t,1391.,1430.,.422,2.,2.74)
    z=mix(Z0,(4.87,7.24,6.486)[take],push)
    # Anchor the captured bottom-right corner while moving in on Leave.
    e=ANCHOR+68.*push
    b=Y0+DEEP-45.*push
    return View(e-z*RW,b-z*RH,z)

def departing(t):
    return swing(t,1374.,1394.,.439,2.4,2.8)
def room_portrait(c,t,id,take=0):
    enter=swing(t,1324.+1.72*id,1366.+2.*id,.443,2.05,2.71)
    leave=departing(t) if id else 0.
    p=call_view(t,take)
    side=1 if id else -1
    scale=1.-.15*leave
    if leave>=.998:return
    loc=CENTER+side*115.+(115.*departing(t) if not id else 61.*leave)
    x,y=p.p(loc,206.)
    dim=216.*p.z
    if enter<.001:
        talking(c,t,id)
        return
    a,b=cubic((CX+789.*side,GROUND),(CX+822.*side,744.),(CX+248.*side,756.),(x,y),enter)
    d=mix(157.,dim*scale,enter)
    speaker=1. if not id else 0.
    bound=WHITE if not id else None
    border=.019*enter
    if enter<1.:reply(c,t,id,a,b,d)
    with save(c,a,b,d/216.,origin=(108.,108.)):
        if leave>0.:c.saveLayerAlpha(None,round(255.*(1.-leave)**2))
        avatar(c,id,0.,0.,216.,mix(.178,.103,enter),border=bound,st=border)
        flag=ease(t,1354.,1364.)
        if flag>.02:
            with save(c,8.,198.,flag):
                badge(c,id,0.,0.,not id,.68+.23*sin(t*.4),bool(id))
        if leave>0.:c.restore()

def aperture(t):
    # The crease settles on the upper edge where the last call will close.
    q=swing(t,1324.7,1353.,.46,2.,2.56)
    s=swing(t,1325.,1343.,.443,2.,2.58)
    base=WIDTH*1.173
    w=mix(base,W+142,s)
    h=(H+316)*q
    return CX-w*.5,BY-h*.5,w,h,min(20.,h*.46)
def spoken(c,t,variant=RELIEF):
    if t<1320.:
        with save(c,CX,GROUND,1.173):
            print_word(c,t,variant)
        return
    if t>=1343.:return
    q=swing(t,1320.,1341.,.559,2.03,2.25)
    k=1.-q
    z=mix(1.173,1.546,q)
    mag=1.173*(.994*k+.006)
    seal=sin(pi*q)**.67
    if k>.009:
        with save(c,CX,GROUND,z,0,zy=mag):
            print_word(c,t,variant,.55 if mag<.625 else None)
    if t>1330.:
        p=out(t,1330.,1339.,1.43)
        alpha=ease(t,1331.,1338.)*(1.-ease(t,1339.,1343.))
        half=FULL*.5*p
        col=linear((CX-half,0),(CX+half,0),[0x97D6F5,0xCCDCFA,0xDCCBE3,0xFBCFC7])
        box(c,CX-half,BY-4.1*alpha,2.*half,8.2*alpha,col,3.)

def opening(c,t):
    # The field changes before the first incoming word.
    if t<1353.:
        box(c,0,0,W,H,FELT)
        if t>=1324.:box(c,*aperture(t)[:4],PULP,aperture(t)[4])
        if t<1341.:heading(c,t)
    else:box(c,0,0,W,H,PULP)

def exit_aperture(t,take=0):
    p=swing(t,1336.,1358.,.421,2.03,2.74)
    approach=swing(t,1391.,1430.,.422,2.,2.74)
    x=X0-81.*approach
    w=FULL+149.*approach
    y=mix(BY,Y0,p)
    alt=0.
    if take:alt=51*approach
    h=mix(0.,DEEP,p)-45.*approach-alt
    y+=alt
    off=swing(t,1471.,1491.,.406,2.21,2.43)
    new_h=h*(1.-off)
    y+=h*.5*off
    w*=1.-.32*off
    x+=FULL*.16*off
    return x,y,w,new_h,RR*Z0

def press_point(t):
    xy=(BUTTON[0]+22.,BUTTON[1]+6.)
    s=swing(t,1420.,1457.,.37,1.81,2.42)
    return cubic((558.,326.),(674.,328.),(731.,365.),xy,s)
def pointer(c,t):
    if not 1420.<t<1478.:return
    p=out(t,1420.,1428.)*ease(t,1478.,1471.)
    ax,ay=press_point(t)
    arrow(c,ax,ay,17.1*p,joinvalue(t,*LEAVE))

def window(c,t,take=0):
    if not 1336.<t<1491.:
        if t<=1336.:
            for i in [0,1]:room_portrait(c,t,i)
        return
    x,y,w,h,r=exit_aperture(t,take)
    if h>.01:
        hot=ease(t,1445.1,1451.1)
        hit=joinvalue(t,*LEAVE)
        card=call_view(t,take)
        box(c,x,y+5.,w,h,0x301032,r,.146*ease(t,1336.,1344.),blur=21.)
        with save(c):
            crop(c,x,y,w,h,r)
            with card.draw(c):
                frame_bg(c)
                gradient(c)
                status(c,t)
                controls(c,over='leave',hover=hot,press=hit)
            if t>=1358.:
                for i in [0,1]:room_portrait(c,t,i,take)
            with card.draw(c):pointer(c,t)
    if t<1358.:
        for i in [0,1]:room_portrait(c,t,i)

def words_above_window(t,take=0):
    # The upper motion of the window lifts four separate impressions.
    x=CX-WHEN.cx
    y=116.-WHEN.cy
    screen=exit_aperture(t,take)
    for j,g in enumerate(EARLY):
        a=1341.3+j*4.77
        p=swing(t,a,a+13.,.38,1.53,2.36)
        if p<=.001:continue
        cx=mix(CX,x+g.cx,.969+.031*p)
        cy=mix(screen[1]-14.,y+g.cy,p)
        yield g,cx,cy,.92+.08*p,p

def then_title(c,t,take=0):
    if not 1341.3<t<1486.:return
    for g,cx,cy,z,p in words_above_window(t,take):
        with save(c,cx,cy,z,0,zy=p):
            g.draw(c,0.,0.,blend(0xB65445,VIOLET,p))

def leave_stage(c,t,take=0,variant=RELIEF):
    if t<START:
        exchange(c,t,variant)
        return
    opening(c,t)
    # The crease is swallowed by the new window and never crosses either face.
    if t<1343.:spoken(c,t,variant)
    window(c,t,take)
    then_title(c,t,take)

def test():
    moments=(1321,1331,1337,1345,1356,1372,1386,1400,1412,1425,1456,1481)
    s,c=page(W*3,4*H,.243,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            leave_stage(c,t)
    export(s,D/'cache'/'leave-A.png')
if __name__=='__main__':test()
