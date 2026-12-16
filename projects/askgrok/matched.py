"""White editorial interlude. Match the exact basis of the next noun."""
from answer_edge import *

NOUN=NEXT_LINE.select('work.')
ARTICLE=NEXT_LINE.select('the')
NEXT_NOUN=NEW.words.select('waitlist.')
NEXT_ARTICLE=NEW.words.select('the')
DX=NOUN.ink[0]-WRITING.box(NEXT_NOUN.ink)[0]
DY=NEXT_LINE.baseline-WRITING.map(0.,0.)[1]
CUTTING=WRITING.moved(DX,DY)

def positive_exit(pg,t):
    pg.clear(WHITE)
    if t<981.:
        def pull(u):
            depart=smooth(u,949.,980.)
            return Motion(HERO.x-9.*depart,HERO.y-183.*depart,HERO.k,
                          1.-smooth(u,958.,978.))
        moving_words(pg,t,WORDS,INK,pull,.29)

def next_phrase(pg,t):
    prefix=NEXT_LINE.select('Then hand off')
    lead=960.-prefix.anchor()[0]
    for partname,start,offset in [('Then',968.,42.),('hand off',982.,51.),('the work.',1025.,39.)]:
        if t<start:continue
        chunk=NEXT_LINE.select(partname)
        def where(u):
            enter=pickup(u,start,16. if partname=='Then' else 19.,offset,25. if partname=='Then' else 1.)
            return enter.moved(lead*(1.-soft(u,1000.,1040.)),0.)
        moving_words(pg,t,chunk,INK,where,.29)

def compact_command(u):
    return scale_motion(CUTTING,WRITING,soft(u,SWITCH,1190.))

def match_cut(pg,t,variant=0):
    if t<SWITCH:
        pg.clear(WHITE)
        if variant==0 or t<1116.:
            pg.text(NEXT_LINE,INK)
        elif variant==1:
            pg.text(ARTICLE,INK)
            for direction,token in [(-1.,'Then hand off'),(1.,'work.')]:
                def leave(u):
                    q=smooth(u,1116.,1130.)
                    return Motion(0.,direction*79.*q,1.,1.-smooth(u,1119.,1128.))
                moving_words(pg,t,NEXT_LINE.select(token),INK,leave,.34)
        else:
            pg.text(NEXT_LINE,INK)
        return
    pg.clear(BLACK)
    def mark(u):
        a=compact_command(u)
        if variant==1:
            return a.moved(0.,38.*(1.-finish(u,SWITCH,1139.,3.2)))
        return a
    def noun(u):
        a=compact_command(u)
        if variant==1:return a.moved(0.,-38.*(1.-finish(u,SWITCH,1139.,3.2)))
        return a
    def tag(g):
        l,u,r,d=REQUEST_TAG.ink
        progress=1. if variant!=0 else .46+.54*finish(t,SWITCH,1142.,2.8)
        g.area(l-4.5,-26.2,r-l+9.,36.5,HIGHLIGHT,progress,rad=5.1)
        g.text(REQUEST_TAG,blend(WHITE,ICE,progress))
    l,u,r,d=REQUEST_TAG.ink
    travel(pg,t,mark,tag,(l-5.,-28.,r+6.,11.),.32)
    moving_words(pg,t,NEW.words.select('Email'),WHITE,mark,.27)
    moving_words(pg,t,NEXT_ARTICLE,WHITE,compact_command,.24)
    moving_words(pg,t,NEXT_NOUN,WHITE,noun,.27)
    active_field(pg,t)

def contrast_turn(pg,t,variant=0):
    if t<827.:first_turn(pg,t)
    elif t<949.:sweep(pg,t,0)
    elif t<1072.:
        positive_exit(pg,t)
        next_phrase(pg,t)
    elif t<1205.:match_cut(pg,t,variant)
    else:second_turn(pg,t)

def check():
    a=NEXT_NOUN
    b=CUTTING.box(a.ink)
    assert abs(NOUN.ink[0]-b[0])<.001
    assert abs(NOUN.baseline-CUTTING.map(0.,a.baseline)[1])<.001
    pre=NEXT_LINE.select('Then hand off')
    post=CUTTING.box(NEW.words.select('Email').ink)
    assert abs(pre.ink[2]-post[2])<2.
    print('Shared noun left %.2f and baseline %.2f'%(b[0],NOUN.baseline))
    print('Previous gap %.2f. Next gap %.2f.'%(NOUN.ink[0]-ARTICLE.ink[2],
                    b[0]-CUTTING.box(NEXT_ARTICLE.ink)[2]))
    print('Match movement %.2f × %.2f.'%(DX,DY))

def compare():
    from storyboard import sheet
    stamps=[835,850,860,873,897,972,1006,1072,1124,1125,1135,1244]
    def pose(g,i):contrast_turn(g,stamps[i],0)
    sheet('proof/matched-turn.jpg',pose,['%.2f'%(a/60) for a in stamps],3,508)
def turns():
    from storyboard import sheet
    stamps=[1120,1124,1125,1129,1134,1147]
    def pose(g,i):contrast_turn(g,stamps[i],1)
    sheet('proof/matched-shift.jpg',pose,['%.2f'%(a/60) for a in stamps],2,562)
if __name__=='__main__':
    guard.budget(P,10)
    check()
    for arg in sys.argv[1:]:globals()[arg]()
