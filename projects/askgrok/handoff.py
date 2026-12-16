"""A second request adds an explicit approval condition.

The word Friday in the prior reply and the word Friday in the draft have the
same left coordinate. That one small invariant carries the two scenes.
"""
from resolution import *

PRIOR=workspace(ANSWER)
NEW=workspace(TASK)
REQUEST_RUN=NEW.words.select(REQUEST)
ASK_FIRST=NEW.words.select(CHECK)
REQUEST_TAG=NEW.words.select(MENTION_TEXT)
THROUGH=NEW.words.select(MENTION_TEXT+' '+REQUEST)
WRITING=Motion.pinned(960.,540.,80./30.,*THROUGH.anchor())
COMPOSE=native_position(TASK,72.)
SWITCH=1125.
SEND_TASK=1457.
FINISH_SEND=1516.
QUOTE=left(EMAIL,26.,163.,28.)
DRAFT_DATE=QUOTE.select(DATE)
PREFACE=QUOTE.select('We launch')
SUBJECT=left('Launch update',26.,123.,28.,'sender')
QUOTE_PLACEMENT=Motion.pinned(960.,540.,3.,*QUOTE.anchor())
OBSERVED_X=QUOTE_PLACEMENT.box(DRAFT_DATE.ink)[0]
BASE_X=COMPOSE.map(*reply_start(TASK))[0]
MEMORY_SCALE=(OBSERVED_X-BASE_X)/WORDS.ink[0]
MEMORY=Motion(BASE_X,262.,MEMORY_SCALE)
DRAFT=Motion.pinned(OBSERVED_X,QUOTE_PLACEMENT.map(0.,163.)[1],
                    84./30.,WORDS.ink[0],0.)

def editorial_handoff(pg,t):
    if t<1095.:next_intro(pg,t);return
    if t<SWITCH:
        def let_go(u):
            depart=smooth(u,1116.,1130.)
            return Motion(-38.*depart,0.,1.,1.-smooth(u,1119.,1126.))
        moving_words(pg,t,NEXT_LINE,WHITE,let_go,.42)

def place_task(u):
    initial=scale_motion(WRITING,COMPOSE,soft(u,1228.,1290.))
    if u<1448.:return initial
    fall=curve(u,(1448.,0.),(1462.,46.,9.),(1485.,488.,27.),(1509.,1000.))
    return initial.moved(0.,fall)

def task_tag(pg,t):
    if t<SWITCH:return
    def where(u):
        m=place_task(u)
        enter=pickup(u,1123.,16.,43.,0.)
        # On the downbeat the person is already a recognizable recipient.
        return Motion(m.x+enter.x,m.y,m.k,.48+.52*enter.opacity)
    def draw(g):label_dark(g,NEW.words)
    l,u,r,d=REQUEST_TAG.ink
    travel(pg,t,where,draw,(l-6.,-28.,r+6.,12.),.31)

def ask_words(pg,t):
    # The second sentence is one specific condition for the proposed action.
    for token,start,dx,duration in [
        ('Email',1144.,29.,17.),('the waitlist.',1168.,37.,18.),
        ('Ask',1329.,19.,14.),('me',1343.,15.,12.),('first.',1357.,19.,14.)]:
        if t<start:continue
        fragment=NEW.words.select(token)
        def where(u):
            m=place_task(u)
            enter=pickup(u,start,duration,dx,0.)
            return replace(m.moved(enter.x),opacity=enter.opacity)
        moving_words(pg,t,fragment,WHITE,where,.28)

def cursor_pos(u):
    after_request=REQUEST_RUN.ink[2]+3.7
    end=NEW.words.left+NEW.words.advance+2.7
    # Snap the insertion point across the spaces between words. Do not glide over ink.
    level=1.
    if u<1328.:
        px=after_request
        level=smooth(u,1197.,1206.)*(1.-smooth(u,1243.,1248.)+smooth(u,1274.,1279.))
        level*=1.-smooth(u,1323.,1328.)
    elif u<1366.:
        px=end
        level=0.
    else:
        px=end
        level=(smooth(u,1366.,1371.)*(1.-smooth(u,1398.,1402.)+smooth(u,1428.,1432.))
                     *(1.-smooth(u,1448.,1452.)))
    return px,level

def active_field(pg,t):
    if t<1195.:return
    x,y=reply_start(TASK)
    final=reply_size(TASK)
    # Room for a further instruction opens on the right while the first sentence stays legible.
    def geometry(u):
        pr=place_task(u)
        width=interp(THROUGH.advance+136.,final,soft(u,1230.,1290.))
        corner=pr.map(x,y)
        return Motion(*corner,pr.k,smooth(u,1229.,1266.)),width
    def origin(u):return geometry(u)[0]
    def border(b):
        width=geometry(t)[1]
        b.area(0.,0.,width,84.,OUTLINE_DARK,rad=8.,stroke=1.36)
    def check(b):
        b.area(2.,106.,23.4,23.4,0xa0a0a4,rad=5.8,stroke=2.3)
        info=b.label('Also send to',36.,123.7,20.,'message',0xb7b7ba)
        b.label('#launch',info.ink[2]+6.,123.7,20.,'sender',0xcfcfd1)
    def send(u):
        ol,w=geometry(u)
        cx,cy=ol.map(w-46.,42.)
        press=1.-.065*smooth(u,1450.,1457.)+.065*smooth(u,1458.,1467.)
        return Motion(cx,cy,ol.k*press,smooth(u,1252.,1277.))
    travel(pg,t,origin,border,(-4.,-4.,final+4.,88.),.33)
    travel(pg,t,origin,check,(0.,104.,236.,134.),.31)
    travel(pg,t,send,lambda n:send_glyph(n,0.,0.),(-14.,-14.,14.,14.),.31)
    px,level=cursor_pos(t)
    if level>.001:
        def bar(g):rule_caret(g,px,0.,level)
        travel(pg,t,place_task,bar,(px-3.,-28.,px+3.,8.),.29)

def date_memory(u):
    if u<=1452.:
        return Motion(BASE_X,262.-321.*(1.-finish(u,1298.,1351.,3.2)),
                      MEMORY_SCALE,.74*smooth(u,1302.,1355.))
    # Preserve the left of the date exactly as the row changes its point size.
    y=curve(u,(1452.,262.),(1470.,316.,7.),(1488.,485.,7.),
               (1502.,554.,2.),(1514.,DRAFT.y))
    k=interp(MEMORY_SCALE,DRAFT.k,soft(u,1461.,1513.))
    op=interp(.74,1.,smooth(u,1459.,1494.))
    return Motion.pinned(OBSERVED_X,y,k,WORDS.ink[0],0.,op)

def prior_sender(u):
    m=date_memory(u)
    vanish=smooth(u,1453.,1489.)
    return Motion(m.x-149.*vanish,m.y,m.k,m.opacity*(1.-vanish))

def draft_lead(pg,t):
    if t<1498.:return
    def pose(u):
        q=pickup(u,1498.,16.,-34.,0.)
        return replace(QUOTE_PLACEMENT.moved(q.x),opacity=q.opacity)
    moving_words(pg,t,PREFACE,WHITE,pose,.26)

def dark_quote(pg,t):
    # Conserve the proposed email across the reversal from editorial to native.
    with pg.group(QUOTE_PLACEMENT.x,QUOTE_PLACEMENT.y,QUOTE_PLACEMENT.k):
        pg.text(QUOTE,WHITE)
        if t>1598.:
            reveal=finish(t,1598.,1645.,2.8)
            pg.rule(3.,169.-72.*reveal,3.,169.,0x5f6063,6.,smooth(t,1598.,1614.))
        if t>1610.:
            with pg.group(0.,12.*(1.-finish(t,1610.,1637.,3.4))):
                pg.text(SUBJECT,0xcacacc,smooth(t,1610.,1623.))

def request(pg,t):
    pg.clear(BLACK)
    if t<SWITCH:
        editorial_handoff(pg,t)
        return
    if t<1498.:
        active_field(pg,t)
        task_tag(pg,t)
        ask_words(pg,t)
    if 1298.<t<FINISH_SEND:
        passage(pg,t,ANSWER,prior_sender,'label')
        moving_words(pg,t,WORDS,WHITE,date_memory,.31)
        draft_lead(pg,t)
    if t>=FINISH_SEND:dark_quote(pg,t)

def second_turn(pg,t):
    if t<1095.:first_turn(pg,t)
    else:request(pg,t)

def check_handoff():
    quoted=QUOTE_PLACEMENT.box(DRAFT_DATE.ink)
    assert np.allclose(DRAFT.box(WORDS.ink),quoted,atol=.1)
    for u in np.linspace(1350.,1514.,165):
        loc=date_memory(u).box(WORDS.ink)
        x,y,X,Y=loc
        assert abs(x-OBSERVED_X)<.05
        if u<1498.:
            y_task=place_task(u).map(0.,-56.)[1]
            assert y_task-Y>44.,(u,y_task,Y)
    for u in np.linspace(1115.,1292.,120):
        home=place_task(u)
        x=home.box(THROUGH.ink)[0]
        right=home.box(THROUGH.ink)[2]
        assert x>150. and right<1770.,(u,x,right)
    print('Friday stays fixed at %.2f. The date meets the draft exactly.'%OBSERVED_X)
    print('Dark approval quote',QUOTE_PLACEMENT.box(QUOTE.ink))
    print('New reply bounds',COMPOSE.map(*reply_start(TASK)),COMPOSE.k*reply_size(TASK))
if __name__=='__main__':check_handoff()
