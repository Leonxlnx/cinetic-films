"""Choose one clear center for each editorial handoff."""
from crossings import *

def first(pg):
    pg.clear(BLACK)
    context=[
        (HISTORY[0],374.,153.,2.34,-41.,-46.,.55),
        (HISTORY[1],192.,896.,2.37,16.,-34.,.79),
        (HISTORY[2],188.,1042.,2.37,18.,-38.,.51),
    ]
    labels(pg,context)
    step=680.
    with pg.group(212.,step,2.4):
        count=pg.label('3 replies',0.,8.1,20.,'message',0x909096)
        pg.rule(count.ink[2]+18.,1.,618.,1.,0x59595e,1.2)
    band(pg,TEAM,size=84.)

def dark_at(pg):
    pg.clear(BLACK)
    chosen=symbol(2040.,face='reader')
    rows=[
        (HISTORY[0],184.,66.,2.75,-98.,-9.,.25),
        (HISTORY[1],687.,220.,2.62,-35.,-14.,.31),
        (HISTORY[2],-313.,860.,2.91,61.,7.,.43),
        (HISTORY[3],467.,1046.,2.58,75.,11.,.30),
    ]
    labels(pg,rows)
    pg.text(chosen,0xe9ebee)
    with pg.through(chosen.path):labels(pg,[(*r[:-1],.93) for r in rows],light=True)
    band(pg,NAME,size=90.,face='name')

def actual_tag(pg):
    pg.clear(BLACK)
    t=words(INVOCATION,79.,face='message')
    tag=t.select(MENTION_TEXT)
    l,u,r,d=tag.ink
    pg.area(l-11.,t.baseline-66.,r-l+22.,92.,0x143348,rad=12.)
    pg.text(tag,0x68b6f1)
    pg.text(t.select(QUESTION),WHITE)
    with pg.clip(224.,293.,976.,480.,54.):
        pg.area(224.,293.,976.,480.,WHITE,rad=54.)
        k=79./30.
        with pg.group(t.left-24.*k,t.baseline-53.*k,k):
            composer(pg,INVOCATION,666.,also=True)
    pg.rule(t.ink[2]+11.,495.,t.ink[2]+11.,579.,WHITE,4.,square=True)

def reply_span(pg):
    pg.clear(BLACK)
    entry=words(INVOCATION,79.,face='message')
    tag=entry.select(MENTION_TEXT)
    l,t,r,d=tag.ink
    # Active selection spans the utterance right before the request goes up.
    pg.area(l-10.,entry.baseline-69.,r-l+20.,97.,0x12374a,rad=14.)
    pg.text(tag,0x78c3f5)
    pg.text(entry.select(QUESTION),WHITE)
    pg.rule(entry.ink[2]+13.,495.,entry.ink[2]+13.,579.,WHITE,4.,square=True)
    focus=entry.select(QUESTION)
    rows=[
        (HISTORY[1],76.,75.,2.16,-21.,-26.,.36),
        (HISTORY[2],76.,213.,2.16,-26.,-34.,.49),
        (HISTORY[3],76.,370.,2.16,-34.,-29.,.52),
    ]
    labels(pg,rows)
    stroke_l=l-53.-24.*79./30.
    dy=entry.baseline-53.*79./30.
    pg.area(stroke_l,dy,1642.,84.*79./30.,0x5d5e60,rad=22.,stroke=2.8)
    with pg.group(1689.,dy+42.*79./30.,2.38):send_glyph(pg,0.,0.,True)
    with pg.group(stroke_l,dy+116.*79./30.,2.32):
        pg.area(2.,-12.,23.4,23.4,0xa0a0a4,rad=5.8,stroke=2.3)
        info=pg.label('Also send to',36.,6.,20.,'message',0xb7b7ba)
        pg.label('#launch',info.ink[2]+6.,6.,20.,'sender',0xcfcfd1)

def two_values(pg):
    pg.clear(BLACK)
    line=words(DATE,88.,face='message')
    first=line.select('Friday')
    second=line.select(TWO_WORDS)
    pg.text(line.select('at'),WHITE,.77)
    pg.text(first,WHITE)
    pg.text(line.select('10 AM ET.'),WHITE)
    def remnant(copy,sender,time,x,base,dy):
        def draw(plate):
            lead=words(sender,88.,-39.,0.,'sender',align=1.,ink=False)
            plate.text(lead,0x7d7e82)
            times=words(time,60.,lead.left-48.,0.,'message',align=1.,ink=False)
            plate.text(times,0x494a4d)
            plate.label(copy,0.,0.,88.,'message',0xb8b8ba)
        static_motion(pg,Motion(x,base),draw,(-565.,-91.,970.,39.),0.,dy,exposure=.25)
    remnant('Friday works better.','Eli','9:06 AM',first.left,line.baseline-271.,-44.)
    remnant('10 AM ET?','Maya','9:07 AM',second.left,line.baseline+271.,44.)

def inward_proposal(pg):
    pg.clear(BLACK)
    sentence=words(EMAIL,83.,face='message')
    pg.text(sentence,WHITE)
    x=sentence.left-26.*83./28.
    y=sentence.baseline-163.*83./28.
    with pg.clip(0.,0.,793.,1080.):
        pg.area(0.,0.,793.,1080.,WHITE)
        with pg.group(x,y,83./28.):approval(pg,0.,0.)
    return sentence

def approved(pg):
    # The actual approval strip clears high. The pointer travels with it.
    pg.clear(BLACK)
    scale=2.89
    x=960.-scale*actions_size()*.5
    with pg.clip(0.,0.,1920.,432.):
        pg.area(0.,0.,1920.,432.,WHITE)
        with pg.group(x,194.-201.*scale,scale):
            approval(pg,0.,0.,1.,.04)
    with pg.group(x,194.,scale):
        pointer(pg,choice_width('Allow once')-26.,43.,1.64,.1)
    pg.center(DONE,84.,960.,624.,'message',WHITE)

def narrow(pg):
    pg.clear(BLACK)
    x=143.
    rows=[
        (HISTORY[2],x,105.,1.82,0.,-27.,.46),
        (HISTORY[3],x,207.,1.82,0.,-34.,.55),
        (QUERY,x,309.,1.82,0.,-44.,.7),
        (ANSWER,x,798.,1.82,0.,47.,.71),
        (TASK,x,900.,1.82,0.,55.,.5),
        (RECEIPT,x,1002.,1.82,0.,63.,.36),
    ]
    labels(pg,rows)
    pg.center(THREAD,85.,960.,538.,'reader',WHITE)

def contribute(pg,k):
    (first,dark_at,actual_tag,reply_span,two_values,inward_proposal,approved,narrow)[k](pg)
def alternatives():
    sheet('proof/handoffs-b.jpg',contribute,['3.4','8.6','11.4','12.0','15.2','28.6','35.4','39.6'],2,665)
if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()
