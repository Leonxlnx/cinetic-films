"""The Slack approval is its own light cut. The human click must be unambiguous."""
from matched import *

W=actions_size()
SQUARE_L=choice_width(CHOICES[0])
CARD=Motion.pinned(960.,540.,2.635,(W-90.)*.5,257.*.5)
AIM=Motion.pinned(960.,540.,3.34,W*.5,229.)
HOT=(SQUARE_L-24.5,245.)
PRESS=1997.
LIFT=2005.
FIELD=1658.
SWEEP=1706.
MOVE=1833.
DECIDE=1893.
LOWER=2015.
CLEAR=2061.
LINE=workspace(RECEIPT).words
STILL=Motion.pinned(960.,540.,85./30.,*LINE.anchor())

def sweep_location(u):
    return curve(u,(1655.,-211.),(1664.,25.,29.),(1678.,342.,25.),
                  (1687.5,797.,83.),(1695.,1528.,82.),(1704.,1983.,13.),(1710.,2044.))

def step_one(u):
    """The quote dictates the initial registration. Pull back to include the whole action."""
    q=soft(u,1698.,1752.)
    return scale_motion(QUOTE_PLACEMENT,CARD,q)

def action_place(u):
    if u<LOWER:return scale_motion(step_one(u),AIM,soft(u,MOVE,DECIDE))
    k=curve(u,(2015.,3.34),(2039.,3.125,-.018),(2064.,2.77))
    y=curve(u,(2015.,540.),(2025.,506.,-7.),(2039.,322.,-19.),
                (2059.,-143.,-26.),(2072.,-402.))
    return Motion.pinned(960.,y,k,W*.5,229.)

def action_context(u):
    a=action_place(u)
    # While the options settle the already read explanation keeps moving.
    shift=curve(u,(1839.,0.),(1867.,-103.,-10.),(1883.,-336.,-16.),
                   (1909.,-621.))
    return a.moved(0.,shift)

def upper_text(g):
    heading(g,PERMISSION,0.,26.)
    body(g,ASK,0.,70.)

def white_quote(g):
    g.rule(3.,97.,3.,169.,DIVIDER,6.)
    g.text(SUBJECT,INK)
    g.text(QUOTE,INK)

def approval_pressure(u):
    return smooth(u,1994.,PRESS)*(1.-smooth(u,2001.,LIFT))

def pointer_position(u):
    """Use the precise hot spot on the lower half of Allow once.

    Arrival passes below the other buttons. No state falsely suggests a hover
    over Deny or View details.
    """
    tx,ty=AIM.map(*HOT)
    x=curve(u,(1906.,1480.),(1924.,1210.,-31.),(1944.,713.,-11.),
              (1960.,tx+13.,-2.),(1974.,tx))
    y=curve(u,(1906.,1220.),(1921.,968.,-19.),(1940.,731.,-8.),
              (1955.,641.,-4.),(1974.,ty))
    if u>=2010.:
        pose=action_place(u)
        cx,cy=pose.map(*HOT)
        x=cx+49.*soft(u,2010.,2051.)
        y=cy+9.*smooth(u,2010.,2030.)
    return Motion(x,y,3.69)

def within(u,left=0.,width=SQUARE_L):
    p=pointer_position(u)
    shape=action_place(u)
    x,y=(p.x-shape.x)/shape.k-left,(p.y-shape.y)/shape.k-201.
    # A true 8-unit rounded rectangle.
    dx=max(8.-x,0.,x-width+8.)
    dy=max(8.-y,0.,y-48.)
    return math.hypot(dx,dy)<=8.

def allow_hover(u):
    return smooth(u,1957.,1967.)

def buttons(pg,t):
    play=allow_hover(t)
    press=approval_pressure(t)
    def draw(g):actions(g,0.,201.,play,press)
    travel(pg,t,action_place,draw,(-3.,198.,W+3.,260.),.30,
           sample=(W*.39,229.))

def cursor(pg,t):
    if t<1904. or t>2065.:return
    state=approval_pressure(t)
    travel(pg,t,pointer_position,lambda g:pointer(g,0.,0.,1.,state),
           (-5.,-5.,28.,40.),.37,sample=(1.,1.))

def white_context(pg,t):
    pg.clear(WHITE)
    if t<1899.:
        travel(pg,t,action_context,upper_text,(-92.,-6.,435.,81.),.29,
             sample=(161.,44.))
        travel(pg,t,action_context,white_quote,(-2.,93.,407.,175.),.30,
             sample=(188.,155.))
    buttons(pg,t)

def back_to_thread(u):
    """Bottom edge of the active approval. Black becomes the larger field."""
    return curve(u,(2014.,1120.),(2025.,943.,-31.),(2039.,522.,-28.),
                    (2047.,306.,-31.),(2059.,-73.,-27.),(2070.,-345.))

def receipt_place(u):
    y=curve(u,(2020.,994.),(2032.,865.,-15.),(2042.,701.,-15.),
               (2053.,581.,-6.),(2066.,544.,-.7),(2084.,540.))
    return Motion.pinned(960.,y,STILL.k,*LINE.anchor(),smooth(u,2027.,2044.))

def approval_stage(pg,t):
    if t<SWEEP:
        pg.clear(BLACK)
        dark_quote(pg,t)
        if t>FIELD:
            surface=Page(pg.width,pg.height,pg.rate,back=WHITE)
            white_context(surface,t)
            closing_rule(pg,surface,sweep_location(t-.176),sweep_location(t+.176))
    elif t<LOWER:
        white_context(pg,t)
        cursor(pg,t)
    else:
        pg.clear(BLACK)
        if t<CLEAR:
            surface=Page(pg.width,pg.height,pg.rate,back=WHITE)
            white_context(surface,t)
            closing_rule(pg,surface,back_to_thread(t-.16),back_to_thread(t+.16),axis=1)
        if t>=2027.:
            moving_words(pg,t,LINE,WHITE,receipt_place,.31)
        cursor(pg,t)

def approved_turn(pg,t):
    if t<1655.:contrast_turn(pg,t)
    else:approval_stage(pg,t)

def approval_check():
    a,b,c,d=AIM.box((0.,201.,W,257.))
    assert abs((a+c)*.5-960.)<1.e-6 and abs((b+d)*.5-540.)<1.e-6
    ready=AIM.map(*HOT)
    assert within(PRESS) and within(LIFT)
    assert approval_pressure(PRESS)==1.
    assert approval_pressure(LIFT)==0.
    assert step_one(1687.5)==QUOTE_PLACEMENT
    first=min(t for t in range(1900,1998) if within(t))
    print('First actual hover',first,'hot spot',ready,'full action frame',CARD)
    for t in np.arange(1900.,2006.,.25):
        x=SQUARE_L+16.
        for ident in CHOICES[1:]:
            w=choice_width(ident)
            assert not within(t,x,w),(t,ident)
            x+=w+16.
    for t in np.arange(2027.,2060.,.25):
        upper=receipt_place(t).box(LINE.ink)[1]
        lower=pointer_position(t).box((-5.,-5.,28.,40.))[3]
        if receipt_place(t).opacity>.02:
            assert upper>lower+45.,(t,upper,lower)
            assert upper>back_to_thread(t)+15.,(t,upper,back_to_thread(t))
    for f in (1687.5,1744.,1849.,1863.,1877.,1894.,1976.,1997.):
        print(f,'button right',round(action_place(f).map(W,201.)[0]),
              'quote top',round(action_context(f).map(0.,95.)[1]))
    print('Action alignment, pointer routing and receipt clearance passed.')
if __name__=='__main__':approval_check()
