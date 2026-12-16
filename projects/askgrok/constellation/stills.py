"""Private, hand-selected pose boards. No video or sequential frame outputs."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from constellation.space import *

OUT=HERE/'boards'
OUT.mkdir(exist_ok=True)

def sheet(file,fn,labels,cols=2,w=544,q=1.):
    h=round(w*9./16.)
    gap=8
    stride=h+28+gap
    paper=Page(gap+cols*(w+gap),gap+math.ceil(len(labels)/cols)*stride,back=0x1B1E22)
    for i,stamp in enumerate(labels):
        pic=Page(rate=q,back=BACK)
        fn(pic,stamp)
        buf=cv2.resize(pic.ready(),(w,h),interpolation=cv2.INTER_AREA)
        x=gap+(w+gap)*(i%cols)
        y=gap+stride*(i//cols)
        paper.paste(np.ascontiguousarray(buf),x,y)
        paper.label(str(stamp),x+1.,y+h+19.,14.,'message',0xB9C1CB)
    keep('constellation/boards/'+file,paper)

def bookends():
    validation()
    def sample(pg,t):
        if t==675:boundary(pg,False)
        elif t==1068:boundary(pg,True)
        elif t==767:
            pose(pg,DAY,Motion(255.,235.))
            pose(pg,HOUR,Motion(834.,599.))
        else:
            for i,group in enumerate(THREADS[:3]):
                y=102.
                for msg in group:
                    pose(pg,msg,Motion(45.+i*629.,y,.57))
                    y+=185.
    sheet('bookends.jpg',sample,[675,767,'Thread samples',1068],2,660,1.)

def field():
    from constellation.depth import draw,ink_alignment
    ink_alignment()
    sheet('field-a.jpg',draw,[693,711,729,744,760,782,803,831,852,881,900,957],3,455,.36)

def proof():
    from constellation.depth import draw
    sheet('field-b.jpg',draw,[719,750,775,802,844,890],2,742,.5)

def controls():
    from constellation import draw_answer,draw_question,draw_reply
    def pose(pg,i):
        if i==675:draw_question(pg.canvas)
        if i==970:draw_answer(pg.canvas)
        if i==1068:draw_reply(pg.canvas)
        if i=='Follow-up':print('active insertion',draw_reply(pg.canvas,'Invite the waitlist.'))
    sheet('handoff.jpg',pose,[675,970,1068,'Follow-up'],2,662,1.)

def track():
    from constellation.depth import draw
    sheet('move-a.jpg',draw,[962,980,989,996,1004,1011,1018,1026,1033,1044,1052,1068],3,454,.38)

def rich():
    from constellation.depth import draw
    sheet('rays-a.jpg',draw,[707,736,755,792,842,880,985,998,1013,1034],2,547,.4)

def selected():
    from constellation.depth import draw
    sheet('rays-b.jpg',draw,[714,737,751,765,788,815,835,866,900,995,1008,1039],3,477,.41)

def crossings():
    from constellation.depth import draw
    sheet('fork.jpg',draw,[701,724,733,745,758,778],2,652,1.)
    sheet('answer.jpg',draw,[842,867,881,888,897,911],2,652,1.)

def focus():
    from constellation.depth import draw
    sheet('detail.jpg',draw,[765,800,900,1008],2,839,1.)

def polish():
    from constellation.depth import draw
    sheet('join.jpg',draw,[823,842,856,871,881,892,900,914],2,551,1.)
    sheet('ribbon.jpg',draw,[984,994,1008,1016,1024,1034],2,722,1.)

def entrance():
    from constellation import render
    def pose(pg,t):render(pg.canvas,t)
    sheet('conversation.jpg',pose,[675,703,727,733,747,762,771,788,802],3,538,1.)

def release():
    from constellation import render
    def pose(pg,t):render(pg.canvas,t)
    entrance()
    sheet('convergence.jpg',pose,[822,844,864,883,900,928],2,662,1.)
    sheet('reply.jpg',pose,[970,982,991,1005,1014,1025,1039,1068],2,582,1.)

def arrangement():
    from constellation.depth import draw
    import constellation.network as table
    import constellation.filament as links
    import json
    offsets=json.loads((HERE/'trial-offsets.json').read_text(encoding='utf-8'))
    def apply(plan,delta):
        state=list(plan)
        state[1]+=delta[0]
        state[2]+=delta[1]
        return tuple(state)
    original=table.ARRANGEMENT
    table.ARRANGEMENT=tuple(apply(a,(b[0]-s[0],b[1]-s[1])) for a,b,s in zip(original,offsets,table.SHIFTS))
    table.network.cache_clear()
    links.network_segments.cache_clear()
    sheet('spacing-a.jpg',draw,[713,731,741,752,768,788,816,840],2,610,.40)
    table.ARRANGEMENT=original
    table.network.cache_clear()
    links.network_segments.cache_clear()

if __name__=='__main__':
    guard.budget(HERE.parent,10)
    for cmd in sys.argv[1:]:globals()[cmd]()
