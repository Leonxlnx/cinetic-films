"""Write the action in the same gesture as the product pencil.

Single-line skeletons follow the actual proportions of the medium sans.
The final ink is the intersection of full glyph and directed pen travel.
A small deposit of warmer color follows only the leading part of each stroke.
"""
from studio import *

STROKES={
 'D':(( (.081,.013),(.081,.99)),
      ((.012,.065),(.39,.065),(.69,.065,.918,.196,.918,.497),
       (.918,.768,.704,.936,.389,.936),(.02,.936))),
 'r':(( (.187,.006),(.187,.997)),((.187,.50),(.187,.165,.49,.076,1.,.076))),
 'a':(( (.14,.258),(.3,-.033,.894,.032,.894,.331),(.894,.988)),
      ((.84,.432),(.34,.50,.092,.55,.105,.738),(.128,.987,.685,1.04,.855,.648))),
 'w':(( (.053,.012),(.287,.99),(.5,.015),(.712,.99),(.951,.012)),),
 'i':(((.5,.018),(.5,.14)),((.5,.295),(.5,.986))),
 'g':(((.886,.305),(.866,.178,.72,.061,.49,.061),(.233,.061,.093,.198,.093,.345),
       (.093,.521,.26,.634,.51,.634),(.77,.634,.896,.487,.896,.339)),
      ((.91,.013),(.91,.666),(.91,.832,.749,.94,.52,.94),(.31,.94,.184,.853,.152,.785))),
 'h':(((.109,.007),(.109,.997)),
      ((.109,.56),(.11,.45,.281,.334,.546,.334),(.791,.334,.891,.429,.891,.57),(.891,.997))),
 't':(((.456,.001),(.456,.74),(.456,.9,.677,.96,1.,.912)),((.002,.249),(.978,.249))),
 'o':(((.5,.086),(.244,.086,.092,.266,.092,.498),(.092,.733,.258,.917,.5,.917),
       (.742,.917,.908,.733,.908,.498),(.908,.266,.756,.086,.5,.086)),),
 'n':(((.109,.007),(.109,.997)),
      ((.109,.413),(.109,.227,.28,.085,.55,.085),(.818,.085,.891,.231,.891,.393),(.891,.997))),
}

@lru_cache(maxsize=42)
def strokes(ch,width,height):
    pieces=[]
    for coords in STROKES[ch]:
        commands=[tuple(v*(height if j%2 else width) for j,v in enumerate(segment)) for segment in coords]
        q=sk.PathMeasure(path(commands),False,3.)
        pieces.append((q,q.getLength()))
    length=sum(t[1] for t in pieces)
    return pieces,length

def write(c,g,ink,lead,progress,wet=1.,radius=10.6):
    if progress<=.002:return
    if progress>=.999:
        mark(c,g.path,ink)
        return
    if g.text=='.':
        mark(c,g.path,ink,a=progress)
        return
    steps,length=strokes(g.text,g.w,g.h)
    with save(c):
        c.clipPath(g.path,doAntiAlias=True)
        c.translate(g.l,g.t)
        left=progress*length
        strokes_visible=sk.Path()
        shade=ink
        for trace,L in steps:
            if left<=0.:break
            n=min(left,L)
            part=sk.Path()
            trace.getSegment(0.,n,part,True)
            strokes_visible.addPath(part)
            if left<=L:
                x,y=trace.getPosTan(n)[0]
                s=ease(progress,1.,.74)*wet
                shade=grad_rad(x,y,20.,[blend(ink,lead,s),blend(ink,lead,s),
                      blend(ink,0xC74044,s),ink],[0.,.41,.63,1.])
                break
            left-=L
        # A single stroke preserves edge coverage at a crossing.
        mark(c,strokes_visible,shade,radius*2.)

def heading(c,t,caption,parts,x,y,ink,lead):
    for j,ch in enumerate(caption.text):
        if ch==' ':continue
        g=caption.span(j,j+1)
        idx=0 if j<4 else (1 if j<10 else 2)
        group=parts[idx]
        if idx==0:
            at=1051.+3.7*j
            end=at+8.8
            strength=1.
        else:
            width=(g.cx-group.l)/group.w
            at=1062.72+(idx-1)*7.76+8.61*width
            dur=4.13 if ch=='.' else max(3.21,min(5.43,strokes(ch,g.w,g.h)[1]*.0159+1.05))
            end=at+dur
            strength=.68
            if ch=='.':at,end=1080.1,1081.4
        with save(c,x,y):write(c,g,ink,lead,ease(t,at,end),strength,10.6)
