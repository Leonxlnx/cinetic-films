"""Two decisions in the thread become a single compact answer."""
from invocation import *

LIVE=Motion(125.,568.,2.50)
WORDS=workspace(ANSWER).words
FRIDAY=WORDS.select('Friday')
PREP=WORDS.select('at')
TIME=WORDS.select('10 AM ET')
PERIOD=WORDS.select('.')
FINAL_SCALE=88./30.
HERO=Motion.pinned(960.,540.,FINAL_SCALE,*WORDS.anchor())
JOINED=790.
RELEASE=839.
PARK=902.

@dataclass(frozen=True)
class Decision:
    msg:Message
    part:str
    tail:str
    target:object
    bias:float
    delay:float
    start:float
    gap:float

DAY=Decision(HISTORY[1],'Friday','works better.',FRIDAY,-1.,0.,733.,194.)
HOUR=Decision(HISTORY[2],'10 AM ET','?',TIME,1.,4.,737.,220.)
DECISIONS=(DAY,HOUR)

def question_position(u):
    v=curve(u,(703.,POSTED.y),(719.,481.,-12.),(739.,218.,-4.),(748.,200.),
               (818.,200.),(849.,84.,-10.),(872.,-237.))
    dim=1.-.56*smooth(u,709.,738.)+.47*smooth(u,782.,812.)
    return Motion(POSTED.x,v,POSTED.k,dim*(1.-smooth(u,818.,865.)))

def result_track(u):
    # Move the date in full, with a much longer coast than the reply itself.
    x=curve(u,(RELEASE,LIVE.map(*WORDS.anchor())[0]),
           (864.,1055.,-12.),(882.,966.,-1.),(PARK,960.))
    y=interp(LIVE.map(*WORDS.anchor())[1],540.,soft(u,RELEASE,882.))
    k=interp(LIVE.k,FINAL_SCALE,soft(u,840.,891.))
    return Motion.pinned(x,y,k,*WORDS.anchor())

def decision_position(item,u):
    original=workspace(item.msg).words.select(item.part)
    a=original.anchor()
    b=LIVE.map(*item.target.anchor())
    lead=1.-finish(u,item.start,item.start+31.,3.73)
    late=1.-soft(u,755.+item.delay,785.+item.delay)
    x=b[0]-item.bias*lead*404.
    y=b[1]+item.bias*item.gap*late+59.*lead
    return Motion.pinned(x,y,LIVE.k,*a,smooth(u,item.start,item.start+16.))

def decision(pg,t,item):
    if t<item.start or t>=JOINED:return
    block=workspace(item.msg)
    actual=block.words.select(item.part)
    tail=block.words.select(item.tail)
    def give(u):return decision_position(item,u)
    def fragile(u):
        a=give(u)
        fade=1.-smooth(u,748.+item.delay,770.+item.delay)
        return replace(a,opacity=a.opacity*fade*.76)
    # Copy to the right of a source phrase has no place in the final answer.
    passage(pg,t,item.msg,fragile,'label',.30)
    moving_words(pg,t,tail,0xa9a9ae,fragile,.35)
    moving_words(pg,t,actual,WHITE,give,.32)

def result_label(u):
    release=smooth(u,RELEASE,874.)
    entering=1.-finish(u,750.,781.,2.78)
    base=result_track(u)
    return Motion(base.x-109.*entering-144.*release,base.y,base.k,
                 smooth(u,751.,775.)*(1.-release))

def connective(pg,t):
    if t<766. or t>=JOINED:return
    for target,start,dx in ((PREP,769.,22.),(PERIOD,778.,3.)):
        if t<start:continue
        def enter(u):
            a=pickup(u,start,11.,dx,0.)
            return replace(LIVE.moved(a.x),opacity=a.opacity)
        moving_words(pg,t,target,WHITE,enter,.24)

def extract(pg,t):
    if t<=756.:outer_reply(pg,t)
    if t<=875.:
        passage(pg,t,QUERY,question_position,'both',.32)
        passage(pg,t,ANSWER,result_label,'label',.30)
    if t<JOINED:
        for part in DECISIONS:decision(pg,t,part)
        connective(pg,t)
    else:
        moving_words(pg,t,WORDS,WHITE,result_track,.29)

NEXT_LINE=fixed(NEXT,85.,960.,540.)
def next_intro(pg,t):
    if t<981.:
        def leave(u):
            up=smooth(u,949.,984.)
            return Motion(HERO.x-9.*up,HERO.y-115.*up,HERO.k,1.-smooth(u,953.,978.))
        moving_words(pg,t,WORDS,WHITE,leave,.34)
    if t>967.:
        lead=NEXT_LINE.select('Then hand off')
        prefix_center=lead.anchor()[0]
        for token,start,dx in [('Then',968.,33.),('hand off',982.,50.),('the work.',1025.,46.)]:
            if t<start:continue
            chunk=NEXT_LINE.select(token)
            def entering(u):
                beat=pickup(u,start,19.,dx,14. if token=='Then' else 1.2)
                offset=(960.-prefix_center)*(1.-soft(u,1000.,1040.))
                return beat.moved(offset,0.)
            moving_words(pg,t,chunk,WHITE,entering,.31)

def first_turn(pg,t):
    pg.clear(BLACK)
    if t<POST_END:opening_master(pg,t)
    elif t<949.:extract(pg,t)
    else:next_intro(pg,t)

def check():
    for item in DECISIONS:
        go=decision_position(item,JOINED)
        original=workspace(item.msg).words.select(item.part)
        loc=go.box(original.ink)
        hit=LIVE.box(item.target.ink)
        assert np.allclose(loc,hit,atol=.2),(loc,hit)
        print(item.part,tuple(round(x) for x in loc))
    assert np.allclose(result_track(PARK).box(WORDS.ink),HERO.box(WORDS.ink),atol=.08)
    for u in np.linspace(721.,756.,71):
        q=question_position(u)
        early=decision_position(DAY,u)
        if early.opacity>.05:
            # text of the upper source must never meet the outgoing question
            top=early.box(workspace(DAY.msg).combined_box)[1]
            bottom=q.box(workspace(QUERY).combined_box)[3]
            assert top>bottom+8.,(u,top,bottom)
    print('Release center',HERO.map(*WORDS.anchor()))
    print('Native request anchor',POSTED.map(*BODY.anchor()))
    print('Source decisions match the final shaped answer.')
if __name__=='__main__':check()
