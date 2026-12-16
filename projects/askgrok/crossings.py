"""Independent graphic stills, using the language of the actual thread as the moving field."""
from mention_studies import *

def compact(pg,msg,level=1.,light=False,active=False,ink=None):
    text=ink if ink is not None else (INK if light else WHITE)
    stamp=NOTE if light else 0x929296
    authored=(MENTION if light else 0x7bc2f1) if msg.user.app else text
    pg.label(msg.time,0.,0.,24.,color=stamp,aa=level)
    actor=pg.label(msg.user.name,140.,0.,30.,'sender',authored,level)
    x=actor.ink[2]+15.
    if active and msg.body.startswith(MENTION_TEXT):body(pg,msg.body,x,0.)
    else:pg.label(msg.body,x,0.,30.,color=text,aa=level)
    return x

def labels(pg,items,light=False):
    for message,x,base,factor,dx,dy,intensity in items:
        def plot(layer):compact(layer,message,light=light)
        static_motion(pg,Motion(x,base,factor,intensity),plot,(-3.,-30.,875.,10.),dx,dy)

TWO_WORDS='10 AM ET'
def band(pg,answer,x=960.,y=540.,size=84.,level=1.,color=WHITE,face='reader'):
    return pg.center(answer,size,x,y,face,color,level)

def wide_intro(pg):
    pg.clear(BLACK)
    rows=[
        (HISTORY[0],547.,-2.,3.87,-74.,-30.,.36),
        (HISTORY[1],160.,182.,3.3,-17.,-46.,.62),
        (HISTORY[2],524.,951.,3.42,49.,58.,.52),
        (HISTORY[3],240.,1126.,3.96,34.,31.,.32),
    ]
    labels(pg,rows)
    band(pg,TEAM,size=84.)

def at_symbol(pg,variant=0):
    pg.clear(BLACK)
    shape=symbol(2120.,x=960.,y=540.)
    rows=[
        (HISTORY[0],121.,63.,2.73,-48.,-9.,.48),
        (HISTORY[1],827.,270.,2.2,-26.,-23.,.37),
        (HISTORY[2],-365.,846.,2.58,34.,21.,.37),
        (HISTORY[3],503.,1032.,2.42,37.,13.,.37),
    ]
    if variant==0:
        labels(pg,rows)
        pg.text(shape,0xf6f6f7)
        with pg.through(shape.path):
            labels(pg,[(*r[:-1],1.) for r in rows],light=True)
    elif variant==1:
        pg.text(shape,WHITE)
        with pg.through(shape.path):
            stack(pg,99.,-71.,2.07,dy=-42.)
            stack(pg,1459.,-31.,1.95,dy=-23.,messages=(HISTORY[3],HISTORY[1],HISTORY[0],HISTORY[2]))
    else:
        pg.text(shape,WHITE)
        with pg.through(shape.path):
            labels(pg,[(*r[:-1],1.) for r in rows],light=True)
    band(pg,NAME,size=89.,face='name')

def spotted(pg):
    pg.clear(BLACK)
    phrase=words(INVOCATION,79.,face='message')
    tag=phrase.select(MENTION_TEXT)
    l,t,r,d=tag.ink
    pg.area(l-11.,phrase.baseline-66.,r-l+22.,92.,0x143348,rad=12.)
    pg.text(tag,0x68b6f1)
    pg.text(phrase.select(QUESTION),WHITE)
    pg.rule(phrase.ink[2]+14.,492.,phrase.ink[2]+14.,581.,WHITE,4.2,square=True)
    # A reply field opens right through the sentence, keeping its baseline.
    def native(b):
        with b.group(phrase.left-24.*79./30.,phrase.baseline-53.*79./30.,79./30.):
            composer(b,INVOCATION,666.,also=True)
    with pg.clip(0.,0.,788.,1080.):
        pg.area(0.,0.,788.,1080.,WHITE)
        native(pg)

def answers(pg):
    pg.clear(BLACK)
    phrase=words(DATE,89.,face='message')
    start=phrase.select('Friday')
    end=phrase.select(TWO_WORDS)
    first=HISTORY[1]
    second=HISTORY[2]
    auxiliary=words('Friday works better.',89.,face='message')
    auxiliary2=words('10 AM ET?',89.,face='message')
    pg.text(phrase.select('at'),WHITE,.89)
    pg.text(start,WHITE)
    pg.text(phrase.select('10 AM ET.'),WHITE)
    x1=start.ink[0]-auxiliary.select('Friday').ink[0]
    x2=end.ink[0]-auxiliary2.select(TWO_WORDS).ink[0]
    def upper(b):
        b.text(auxiliary,WHITE,.6)
        b.label('Eli',auxiliary.left-125.,auxiliary.baseline,89.,'sender',0x727274)
        b.label('9:06 AM',auxiliary.left-431.,auxiliary.baseline,62.,'message',0x595961)
    def lower(b):
        b.text(auxiliary2,WHITE,.6)
        b.label('Maya',auxiliary2.left-230.,auxiliary2.baseline,89.,'sender',0x727274)
        b.label('9:07 AM',auxiliary2.left-536.,auxiliary2.baseline,62.,'message',0x595961)
    static_motion(pg,Motion(x1,-252.),upper,(-300.,450.,1820.,610.),1.,-32.)
    static_motion(pg,Motion(x2,252.),lower,(50.,450.,1840.,610.),-1.,37.)

def single_question(pg):
    pg.clear(BLACK)
    ask=words(QUESTION,88.,face='message')
    context=(
        (HISTORY[0],331.,61.,2.62,-25.,-18.,.315),
        (HISTORY[1],121.,251.,2.62,21.,-43.,.56),
        (HISTORY[2],434.,884.,2.62,-37.,42.,.48),
        (HISTORY[3],205.,1041.,2.62,35.,21.,.35),
    )
    labels(pg,context)
    pg.text(ask,WHITE)
    e=ask.ink[0]-32.
    w=line(MENTION_TEXT,'message').width(88.)
    pg.area(e-w-12.,ask.baseline-78.,w+24.,101.,0x103246,rad=16.)
    pg.label(MENTION_TEXT,e-w,ask.baseline,88.,'message',0x7fc9fd)

def proposed_mail(pg):
    pg.clear(BLACK)
    sentence=words(EMAIL,83.,face='message')
    pg.text(sentence,WHITE)
    x=sentence.left-26.*83./28.
    y=sentence.baseline-163.*83./28.
    # A horizontal motion makes room for the actor, subject and approval.
    with pg.clip(0.,0.,995.,1080.):
        pg.area(0.,0.,995.,1080.,WHITE)
        with pg.group(x,y,83./28.):approval(pg,0.,0.)
    return sentence

def release(pg):
    pg.clear(BLACK)
    scale=2.9
    x=960.-scale*actions_size()*.5
    with pg.clip(0.,0.,1920.,545.):
        pg.area(0.,0.,1920.,545.,WHITE)
        with pg.group(x,401.-201.*scale,scale):
            approval(pg,0.,0.,1.,.04)
    with pg.group(x,401.,scale):
        with pg.clip(0.,(544.-401.)/scale,actions_size()+2.,14.):
            pg.area(-4.,0.,actions_size()+8.,60.,WHITE)
            actions(pg,hover=1.,down=.04)
        pointer(pg,choice_width('Allow once')-23.,52.,1.9)
    pg.center(DONE,82.,960.,733.,'message',WHITE)

def closing(pg):
    pg.clear(BLACK)
    rows=[
        (HISTORY[1],160.,-18.,1.96,7.,-153.,.18),
        (HISTORY[2],160.,88.,1.96,7.,-138.,.22),
        (HISTORY[3],160.,197.,1.96,7.,-127.,.36),
        (QUERY,160.,309.,1.96,7.,-93.,.51),
        (ANSWER,160.,821.,1.96,3.,81.,.63),
        (TASK,160.,932.,1.96,3.,96.,.37),
        (RECEIPT,160.,1041.,1.96,3.,111.,.24),
    ]
    labels(pg,rows)
    pg.center(THREAD,85.,960.,538.,'reader',WHITE)

def proposal(pg,k):
    (wide_intro,at_symbol,spotted,answers,proposed_mail,release,closing,single_question)[k](pg)
def study():
    sheet('proof/handoffs-a.jpg',proposal,['3.3','8.6','11.4','15.2','28.6','35.4','39.6','12.3'],2,665)
if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()
