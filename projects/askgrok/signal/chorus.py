"""The Slack conversation forms one continuous curved screen. Source is vector at each scale."""
from studio import *
sys.path.insert(0,str(Q))
from constellation import ink as ii
from constellation.conversation import REPLIES,CHANNEL_ORDER
from page import Page
from graphics import slack
def build():
    # The four people in front use full definition, even when projected at an angle.
    # Wider gutter around the four rows allows a soft focus pull across the tangent.
    g=Page(880,5*304,2.)
    for j,m in enumerate(CHANNEL_ORDER[:4]):
        with g.group(28.,j*304.+24.):
            ii.row(g,m)
    with g.group(28.,1240.):
        # Small, genuine in-context Slack channel label.
        write(g.canvas,'#',0,94,83,560,-.025,LATOB,i=0xE2E9F0,align=0,center=False)
        write(g.canvas,'launch',66,94,75,560,-.005,LATOB,i=0xEFF3F7,align=0,center=False)
        g.area(0,147,813,1.8,0x69717D,.61)
        for k,i in enumerate((0,1,6)):
            with g.group(471.+63*k,38.):
                ii.picture(g,i,size=56)
    texture('dialogue',g.ready())
    g=Page(8*480,11*120)
    factual=[]
    for j,m in enumerate(REPLIES):
        with g.group(j%8*480.+11,j//8*120.+9,.41):
            ii.row(g,m)
            factual.append(dict(placement=j,author=m.name,stamp=m.stamp,text=m.text,reactions=m.reactions))
    texture('bits',g.ready())
    (D/'replies.json').write_text(json.dumps(factual,indent=2,ensure_ascii=False),encoding='utf-8')
    g=Page(960.,444.,2.)
    def title(s,x,y):
        m=place(s,x,y+35.,98,493,-.026,INTER,center=False)
        l,t,r,b=m.ink
        with save(g.canvas):
            g.canvas.translate(x-.5*(l+r),0);g.canvas.drawPath(m.path,ink(0xffffff))
        return [s,'%.1f'%(r-l),t,b]
    print(title('replies',249,75),title('later',668,75))
    for j in range(10):
        title(str(j),48+j*96,220)
    for j,m in enumerate((ii.DAY,ii.HOUR)):
        for k in range(4):
            with g.group(-96+205*k+12*j,197+66*j,.60):
                ii.reactions(g,ii.Message(m.user,m.stamp,m.text,[(m.reactions[0][0],k+1)]))
    texture('ticker',g.ready())
    print('clock',len(REPLIES),REPLIES[0].stamp,REPLIES[-1].stamp)
if __name__=='__main__':build()
