"""One visual sentence from a group of four messages to a live invocation.

The counter of the @ opens around the product name. Both layers carry the same
conversation. The sign moves to its real place and no longer serves as a mask.
"""
from slack_dark import *

TAG_SIZE=79.
TAG_SCALE=TAG_SIZE/30.
TARGET=workspace(QUERY)
BODY=TARGET.words
MENTION_RUN=BODY.select(MENTION_TEXT)
LABEL_RUN=BODY.select(NAME)
AT_CHAR=BODY.select('@')
FULL=body_pose(QUERY,TAG_SIZE)
ISOLATED=Motion.pinned(960.,540.,TAG_SCALE,*MENTION_RUN.anchor())
SENT=native_position(QUERY,TAG_SIZE)
CUT=477.
BIND=519.
BORDER_START=547.
POST=666.
POST_END=703.
POSTED=Motion(125.,561.,2.50)

def text_track(t):
    centered=scale_motion(ISOLATED,FULL,soft(t,531.,572.))
    return scale_motion(centered,SENT,soft(t,574.,614.))

def question_at(u):
    home=text_track(u)
    final=home.box(AT_CHAR.ink)
    last=final[2]
    h=curve(u,(474.,1535.,-20.),(477.,1467.,-23.),(486.,1230.,-31.),
                  (495.,900.,-53.),(507.,233.,-39.),(516.,TAG_SIZE))
    right=curve(u,(474.,1066.,-23.),(477.,1018.,-13.),(485.,991.,-1.6),
                 (492.,972.,-5.),(503.,870.,-8.),(517.,ISOLATED.box(AT_CHAR.ink)[2]))
    if u>=517.:right=last
    k=h/30.
    cy=interp(540.,home.map(*AT_CHAR.anchor())[1],smooth(u,499.,516.))
    return Motion.pinned(right,cy,k,AT_CHAR.ink[2],AT_CHAR.anchor()[1])

def native_sign(u):
    pos=question_at(u)
    return left('@',pos.x+AT_CHAR.left*pos.k,pos.y,30.*pos.k)

COUNTER_SHIFT=centre_offset('message')
START_SIZE=30.*question_at(CUT).k
JOIN_X=native_sign(CUT).anchor()[0]+COUNTER_SHIFT[0]*START_SIZE
JOIN_V=-13.+23.*big_at(1000.,0.,0.,'message').ink[2]*.001

def counter_x(u):
    return curve(u,(410.,923.),(442.,960.),(452.,944.,-3.6),
            (460.,926.,-2.1),(463.,908.,-15.),(470.,651.,-53.),
            (474.,483.,-18.),(CUT,JOIN_X,JOIN_V),(481.,JOIN_X-5.))

def type_window(u):
    """Same native Lato outline as the mention, registered around its open center."""
    if u>=CUT:return native_sign(u)
    h=curve(u,(406.,17200.),(431.,4760.,-225.),(442.,3018.,-60.),
            (454.,2580.,-24.),(460.,2420.,-30.),(466.,2110.,-72.),
            (470.,1830.,-63.),(474.,1549.,-35.),(CUT,START_SIZE,-23.),(480.,1400.))
    y=540.+COUNTER_SHIFT[1]*h*smooth(u,462.,CUT)
    return big_at(h,counter_x(u),y,'message')

def letter_gap(u):
    gap=TAG_SCALE*(LABEL_RUN.ink[0]-AT_CHAR.ink[2])
    return curve(u,(476.,45.,24.),(CUT,69.,21.5),(481.,99.),
                 (490.,66.,-2.8),(509.,11.8,-1.),(518.,gap))

def named_target(u):
    at=question_at(u)
    home=text_track(u)
    edge=at.box(AT_CHAR.ink)[2]
    left_edge=edge+letter_gap(u)
    size=curve(u,(475.,87.),(483.,91.),(511.,TAG_SIZE))
    k=size/30.
    cy=interp(540.,home.map(*LABEL_RUN.anchor())[1],smooth(u,482.,512.))
    return Motion.pinned(left_edge,cy,k,LABEL_RUN.ink[0],LABEL_RUN.anchor()[1])

NAME_JOIN=named_target(CUT)
NAME_X=NAME_JOIN.map(*LABEL_RUN.anchor())[0]

def inner_name(u):
    if u>=CUT:return named_target(u)
    x=counter_x(u) if u<460. else curve(u,
            (460.,926.,-2.1),(466.,940.,10.),(472.,1112.,39.),
            (476.,1245.,15.),(CUT,NAME_X,9.65),(481.,NAME_X+16.))
    scale=curve(u,(405.,80.5/30.),(461.,80.5/30.),
                  (CUT,NAME_JOIN.k,.025),(481.,NAME_JOIN.k+.056))
    return Motion.pinned(x,540.,scale,*LABEL_RUN.anchor(),smooth(u,434.,445.))

def ring_entries(u,i):
    # Preserve the incoming typesetting and focus at f405, then increase peripheral speed.
    state=apart(u,i)
    q=smooth(u,430.,452.)
    exit_u=smooth(u,464.,509.)
    side=(-1.,-1.,1.,1.)[i]
    push=(u-457.)*(9.5+3.1*(i%2))*q
    delta=side*push*(1.-exit_u)
    return state.moved(delta,side*27.*exit_u)

def ambient_rows(pg,t,inverted=False):
    for i,entry in enumerate(HISTORY):
        def context(u):
            pos=ring_entries(u,i)
            if inverted:
                alpha=.93*smooth(u,419.,442.)*(1.-smooth(u,468.,CUT))
            else:
                priority=1.-.33*smooth(u,430.,449.)
                alpha=pos.opacity*priority*(1.-smooth(u,472.,522.))
            return replace(pos,opacity=alpha)
        focus=interp(focus_value(404.,i),1.,smooth(t,405.,442.))
        compact_live(pg,t,entry,context,.34,invert=inverted,focus=focus)

def show_inner(pg,t,inverted=False):
    ambient_rows(pg,t,inverted)
    if t<434.:return
    moving_words(pg,t,LABEL_RUN,INK if inverted else WHITE,inner_name,.24,maximum=4.2)

def mention_mask(pg,t):
    # A single alpha plate supplies both sides of the glyph boundary.
    show_inner(pg,t,False)
    if t<=410.:return
    plate=Page(pg.width,pg.height,pg.rate,back=blend(0xf2f3f5,WHITE,smooth(t,465.,CUT)))
    show_inner(plate,t,True)
    alpha=coverage_mask(pg,t,type_window,.29,54.,.82)
    cover(pg,plate,alpha)

def native_mention(pg,t):
    paint=blend(WHITE,ICE,smooth(t,493.,518.))
    if t>=503.:
        def background(g):
            l,u,r,d=MENTION_RUN.ink
            coverage=finish(t,503.,523.,2.55)
            g.area(l-4.5,-26.2,(r-l+9.)*coverage,36.5,HIGHLIGHT,
                  smooth(t,503.,513.),rad=5.1)
        l,u,r,d=MENTION_RUN.ink
        travel(pg,t,text_track,background,(l-5.,-27.,r+5.,11.),.27)
    if t<521.:
        motion_letter(pg,t,native_sign,paint,.29,43.)
        moving_words(pg,t,LABEL_RUN,paint,named_target,.24,maximum=4.2)
    else:
        moving_words(pg,t,MENTION_RUN,ICE,text_track,.27)

def spoken_question(pg,t):
    if t<544.:return
    # Slightly anticipatory phrasing. Do not separately animate the punctuation.
    for token,start in [('When',544.),('are we',557.),('launching?',572.)]:
        if t<=start:continue
        fragment=BODY.select(token)
        def spoken(u):
            pos=text_track(u)
            delta=pickup(u,start,16.,24.,1.1)
            return Motion(pos.x+delta.x,pos.y+delta.y,pos.k,delta.opacity)
        moving_words(pg,t,fragment,WHITE,spoken,.28)

def posted_position(u):
    return scale_motion(SENT,POSTED,soft(u,POST-4.,POST_END))

def composer_plate(pg,t):
    if t<BORDER_START or t>698.:return
    width=reply_size(QUERY)
    x,y=reply_start(QUERY)
    def drawing(plate):
        delta=finish(t,BORDER_START,611.,2.83)
        end=interp(358.,width,delta)
        plate.area(0.,0.,end,84.,OUTLINE_DARK,
                   smooth(t,552.,587.),rad=8.,stroke=1.36)
    def check(plate):
        plate.area(2.,106.,23.4,23.4,0xa0a0a4,rad=5.8,stroke=2.3)
        info=plate.label('Also send to',36.,123.7,20.,'message',0xb7b7ba)
        plate.label('#launch',info.ink[2]+6.,123.7,20.,'sender',0xcfcfd1)
    def position(u):
        origin=text_track(u)
        dx,dy=origin.map(x,y)
        return Motion(dx,dy+53.*smooth(u,662.,691.),origin.k,1.-smooth(u,656.,678.))
    travel(pg,t,position,drawing,(-3.,-3.,width+4.,86.),.30)
    def check_pose(u):
        a=position(u)
        q=smooth(u,575.,611.)
        return Motion(a.x,a.y+47.*(1.-q),a.k,q*a.opacity)
    travel(pg,t,check_pose,check,(-2.,102.,239.,135.),.29)
    def send_pose(u):
        a=position(u)
        cx,cy=a.map(width-46.,42.)
        q=smooth(u,579.,599.)
        emphasis=1.-.065*smooth(u,657.,664.)+.065*smooth(u,665.,670.)
        return Motion(cx+21.*smooth(u,665.,678.),cy,a.k*emphasis,q*a.opacity)
    travel(pg,t,send_pose,lambda g:send_glyph(g,0.,0.),(-13.,-14.,14.,14.),.4)
    if 578.<t<666.:
        def caret(plate):
            amount=(smooth(t,578.,591.)*(1.-smooth(t,621.,625.)+smooth(t,648.,652.))
                     *(1.-smooth(t,657.,664.)))
            rule_caret(plate,BODY.left+BODY.advance+2.7,0.,amount)
        end=BODY.left+BODY.advance+2.7
        travel(pg,t,text_track,caret,(end-3.,-28.,end+3.,8.),.29)

def outer_reply(pg,t):
    if not 577.<t<756.:return
    def unit(u):
        return interp(2.14,2.50,soft(u,653.,706.))
    def drop(u):
        return curve(u,(635.,0.),(656.,0.),(696.,-102.,-3.),(737.,-422.,-11.),(755.,-671.))
    for i,item in enumerate(HISTORY[1:]):
        def arrive(u):
            q=finish(u,580.+i*1.25,629.+i*1.25,3.2)
            x=interp(75.,POSTED.x,soft(u,654.,705.))
            y=80.+141.*i-518.*(1.-q)+drop(u)
            return Motion(x+20.*(1.-q),y,unit(u),
                          (.46,.60,.69)[i]*q*(1.-smooth(u,661.,738.)))
        compact_live(pg,t,item,arrive,.32,focus=.49)

def invoke(pg,t):
    if t<CUT:mention_mask(pg,t)
    else:
        if t<=522.:ambient_rows(pg,t)
        if t<625.:
            composer_plate(pg,t)
            native_mention(pg,t)
            spoken_question(pg,t)
        else:
            composer_plate(pg,t)
            passage(pg,t,QUERY,posted_position,'body')
        outer_reply(pg,t)
        if t>668.:
            def at(u):
                p=posted_position(u)
                q=finish(u,668.,705.,2.8)
                return Motion(p.x-116.*(1.-q),p.y,p.k,smooth(u,669.,697.))
            passage(pg,t,QUERY,at,'label')

def opening_master(pg,t):
    pg.clear(BLACK)
    if t<405.:
        early_thread(pg,t)
        opening_copy(pg,t)
    else:invoke(pg,t)

def selfcheck():
    for stamp in (519.,525.,542.,553.,567.,582.,615.):
        # The independent pieces reach the true shaped pair exactly.
        a=question_at(stamp)
        b=named_target(stamp)
        c=text_track(stamp)
        assert np.allclose(a.box(AT_CHAR.ink),c.box(AT_CHAR.ink),atol=.05)
        assert np.allclose(b.box(LABEL_RUN.ink),c.box(LABEL_RUN.ink),atol=.05)
    for stamp in np.linspace(477.,524.,95):
        a=question_at(stamp)
        b=named_target(stamp)
        gap=b.box(LABEL_RUN.ink)[0]-a.box(AT_CHAR.ink)[2]
        assert gap>7.,(stamp,gap)
    for stamp in (471.,474.,476.,477.,480.,486.,493.,510.,517.,519.,532.,572.,648.):
        if stamp<CUT:
            print(stamp,'mask',np.round(type_window(stamp).ink),
                 'name',np.round(inner_name(stamp).box(LABEL_RUN.ink)))
        else:
            print(stamp,'sign',np.round(native_sign(stamp).ink),
                 'name',np.round(named_target(stamp).box(LABEL_RUN.ink)))
    print('Invocation aligns.')
if __name__=='__main__':selfcheck()
