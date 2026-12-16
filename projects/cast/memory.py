"""Movement III. A pair of words changes order and the invitation gives up 'it'."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from commands import *
import commands

HISTORY=Place(124,289,4.27)
SITE_PATH=(940,854,672,651)
CLOCK_PATH=(1650,1190,53,.071,.345,20)


def cubic(a,b,c,d,k):
    return a*(1-k)**3+3*b*k*(1-k)**2+3*c*k*k*(1-k)+d*k**3


def route(start,end,control,p):
    x,y=start
    goalx,goaly=end
    if len(control)==4:
        return cubic(x,control[0],control[2],goalx,p),cubic(y,control[1],control[3],goaly,p)
    a,b,kick,lo,hi,extra=control
    # Hold the clock above the lifting venue, then settle it below the row
    # before the widening selection reaches the right side of the panel.
    u=phase(p,0,.12)
    y-=kick*math.sin(PI*u)**2
    v=spine(p,lo,hi,.42,1.58,2.4)
    settle=spine(p,.49,.995,.42,1.4,1.55)
    return cubic(x,a,b,goalx,p),mix(y,goaly,v)+extra*(v-settle)


def location(source,target,position,via,side=1,gain=1,hue=False):
    """Use the same physical datum for the printed copy and its paper edge."""
    p=clamp(position)
    if p<.001:return source,WHITE,None
    if p>.999:return target,WHITE,None
    x,y=route(source.center,target.center,via,p)
    scale=mix(source.size,target.size,p)
    first,last=source.run.style,target.run.style
    style=first.toward(last,p)
    q=words(source.text,scale,x,y,style)
    strength=math.sin(PI*p)*gain
    side0=side*strength
    col=color(WHITE,0xFF7872,math.sin(PI*p)**3) if hue else WHITE
    if strength<.021:return q,col,None
    props=dict(depth=(48+36*side)*strength,yaw=(.11*side0,-.31*side0),twist=(.12*side0,.395*side0),
         rise=-.21*side0,wave=.182*side0,curl=.29*side0,phase0=.72*p-.36,
         shade=strength,rake=(1-p,.32*strength),edge=1.97*strength,face_size=216)
    return q,col,props


def transfer(c,source,target,position,via,side=1,gain=1,fade=1,hue=False):
    """A changing optical master carries each source into its exact UI counterpart."""
    if fade<=.002:return
    q,col,render=location(source,target,position,via,side,gain,hue)
    if render is None:q.draw(c,col,fade)
    else:leaf(c,q,col,a=fade,**render)


def docks():
    dt,site=listing_lines(False)
    site2=HISTORY.type(history_label("East Hall",107))
    date2=HISTORY.type(history_label("Friday at 6",145))
    return site,site2,dt,date2


def remember(c,t):
    q=words("Raycast remembers both.",130,960,147,TITLE,1600)
    if t<931:
        for i,k in enumerate(("Raycast","remembers","both.")):
            a=q.part(k)
            reveal(c,a,t,893+i*3,912+i*3,RED if i==2 else WHITE,(-1 if i==2 else 1),1.08,.04)
    else:
        dy=-264*spine(t,1021,1048,.55)
        q.part("Raycast remembers").draw(c,WHITE,dy=dy)
        q.part("both.").draw(c,RED,dy=dy)


def archive(c,t,under='off'):
    c.clear(argb(BLACK))
    if t<916:
        leave=spine(t,872,911,.48,2.4,3.8)
        c.save()
        c.translate(-961*leave,0)
        compose(c,0,0,960,1080,0,1.22)
        copy_pair(c,880)
        c.restore()
        c.save()
        c.translate(0,-568*spine(t,869,897,.40))
        program(c,t,hide=True)
        c.restore()
    if t>=880:remember(c,t)
    rim=None
    if under=="band" and t<953:
        from bookmark import foundation,outline
        venue,goal,*_=docks()
        rim=outline(venue,goal,spine(t,870,953,.46,2.34,2.85),SITE_PATH,(*HISTORY.point(27,107),HISTORY.k),HISTORY)
    if t>(913 if under=="band" else 911):
        # The two entries spread the interior of the interface. Header clears last.
        p=spine(t,911,953,.37,2.5,3.4)
        # Keep a single opaque impression. The handoff happens only when
        # both outlines have reached exactly the same glyph coordinates.
        a,b=float(t>=953),float(t>=972)
        entered="Fri"[:sum(t>=f for f in (994,1003,1012))]
        filter_move=spine(t,994,1008,.40,2.15,3.54)
        c.save()
        act=spine(t,1033,1053,.58)
        c.translate(0,act*74)
        if rim is None:clip(c,0,840-571*p,mix(181,1920,release(t,911,946)),840+255*p)
        else:foundation(c,t,rim)
        docs=(t>=953 or under=="off",t>=972 or under=="off")
        panels=(smooth(t,927,934),smooth(t,923,928)) if rim is not None else (1,1)
        history(c,HISTORY,entered,filter_move,(a,b),smooth(t,950,972),documents=docs,
                selection=not(under=="band" and t<953),headings=panels)
        c.restore()
    if t<972:
        site,site2,dt,date2=docks()
        a=spine(t,870,953,.46,2.34,2.85)
        b=spine(t,887,972,.50,2.63,2.45)
        if under!="off":
            from bookmark import travel,backing
            if t<953:
                backing(c,site,site2,a,SITE_PATH,(*HISTORY.point(27,107),HISTORY.k),under,1,HISTORY,rim)
                travel(c,t,site,site2,a,SITE_PATH,(*HISTORY.point(27,107),HISTORY.k),under)
            travel(c,t,dt,date2,b,CLOCK_PATH,(*HISTORY.point(27,145),HISTORY.k),under,-1)
        transfer(c,dt,date2,b,CLOCK_PATH,-1,.88)
        if t<953:transfer(c,site,site2,a,SITE_PATH,1,1,1,True)


def once_text():
    return words("Write your invite once.",139,960,540,TITLE,1650)


def save_text():
    return words("Save it as a Snippet",143,960,540,TITLE,1630)


def write_once(c,t,method='press'):
    q=once_text()
    n=save_text()
    old_it=q.part("invite").part("it")
    new_it=n.part("it")
    if t<1146:
        # The light paper answers the previous dark query at the same cap height.
        q0=q.part("Write your invite")
        press(c,q0,INK,release(t,1052,1070,2.7))
        occ=phase(t,1056,1116)
        height=(1-smooth(t,1056,1072))*.67+math.sin(PI*occ)**2*.27
        gate=release(t,1055,1072)
        if gate<1:
            press(c,q.part("once."),0xD94647,gate)
        elif height>.01:
            relief(c,q.part("once."),0xD94647,height*2.9)
        else:
            sweep(c,q.part("once."),t,1125,1143,0xD94647,INK,-1)
        if t>=1126:sweep(c,old_it,t,1126,1144,INK,0xD94647,-1)
        return
    # Keep exactly the i and t from the earlier word as the new sentence is set.
    from inkbeats import first_join
    move,vertical,sx,sy=first_join(t,method)
    if t<1159:
        p=push(t,1145,1158,1.77)
        c.save()
        clip(c,0,432,W,640)
        q.span(0,old_it.start).draw(c,INK,dy=231*p)
        q.span(old_it.stop).draw(c,INK,dy=231*p)
        c.restore()
    if t<1175:
        now=old_it.toward(new_it,move)
        now.draw(c,0xD94647,dy=vertical,sx=sx,sy=sy)
    else:sweep(c,new_it,t,1176,1192,0xD94647,INK)
    for i,k in enumerate(("Save","as a","Snippet")):
        s=n.part(k)
        if t<1187:reveal(c,s,t,(1153,1164,1166)[i],(1170 if method=='long' else 1164,1177,1179)[i],INK,-1,1.4,-.085)
        elif i==2:sweep(c,s,t,1187,1207,INK,0xD94647)
        else:s.draw(c,INK)


def search_snippet(c,t,arrival="above"):
    q=save_text()
    p=Place(185,13,5.07)
    query="sni"[:sum(t>=k for k in (1228,1239,1248))]
    accept=math.sin(PI*phase(t,1275,1294))**2
    # The heading sits over the very row that will replace it. A moving
    # paper edge makes enough time to read the line during the search.
    c.clear(argb(BLACK))
    command(c,p,query,"snippet",release(t,1228,1247),1,accept,next_alpha=smooth(t,1242,1255))
    if t>=1250:return
    a=spine(t,1207,1227,.56,2.2,3.1)
    b=spine(t,1219,1238,.46)
    turn=spine(t,1232,1250,.63,2.6,1.76)
    scale=math.cos(PI*.5*turn)
    lean=math.sin(PI*turn)
    top=mix(-3,429,a)
    bottom=mix(1083,670,b)
    c.save()
    # The outgoing paper turns about the gap between Results and the
    # selection. Its receding edge never strikes through Create Snippet.
    gap=436. if arrival=="above" else 540.
    c.translate(0,gap+(540-gap)*scale)
    c.skew(-.097*lean,.032*lean*(scale if arrival=="above" else 1.))
    c.scale(1,scale)
    c.translate(0,-540)
    shade=linear((0,top),(0,bottom),[(0,color(PAPER,0xC8C5C1,turn)),(.57,PAPER),(1,color(PAPER,0xE2DAD0,turn))])
    rect(c,-142,top,W+142,bottom,shade)
    if turn>.001:line(c,-142,top,W+142,top,WHITE,1.2+turn*3)
    q.part("Save it as a").draw(c,INK)
    q.part("Snippet").draw(c,0xD94647)
    c.restore()


def memory(c,t,under="band"):
    if t<869:return commands.scene(c,t,under)
    if t<1053:return archive(c,t,under)
    c.clear(argb(PAPER))
    if t<1207:return write_once(c,t)
    return search_snippet(c,t)
