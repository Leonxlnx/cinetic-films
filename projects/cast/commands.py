"""Movement II. Put the command in the sentence and the sentence in the window."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from desk import *
from shorten import shorthand
from cuts import triple as start


MAIL=Place(669,87,4.85)
LEFT=Place(249,520,4.22)
ACTIVE=(103.,76.,1714.,928.)


def mail_words(t):
    q=words("Open Mail.",152,960,545,TITLE)
    time=spine(t,326,341,.46)
    a=q.part("Open")
    b=q.part("Mail.")
    a=a.posed(mix(a.center[0],344,time),mix(a.center[1],606,time),mix(1,.98,time))
    side=spine(t,326,335,.47)
    b=b.posed(mix(b.center[0],1130,side),mix(b.center[1],605,side))
    return a,b


def first_handoff(c,t):
    # The shorthand is replaced in the same line. The final activated word
    # will become the selected result as the command enters the foreground.
    h=spine(t,302,322,.47)
    q=words("that speaks shorthand.",138,960,542,TITLE)
    if h<1:
        c.save()
        clip(c,0,434,W,646)
        c.translate(0,h*229)
        shorthand(c,300)
        c.restore()
    a,b=mail_words(t)
    for i,word in enumerate((a,b)):
        p=spine(t,303+i*2,322+i*3,.48)
        if p>0:
            c.save()
            clip(c,0,434,W,646)
            word.draw(c,WHITE,dy=-229*(1-p))
            c.restore()


def match_title(c,t,b):
    # The same letters move from the editorial sentence into the selected result.
    p=spine(t,335,355,.48,2.36,3.21)
    first=b.part("Mail")
    arrival=MAIL.type(ui_run("Mail",13.83,50,107))
    x0,y0=first.center
    x1,y1=arrival.center
    if p<=.001:
        b.draw(c)
        return
    if p>.999:
        arrival.draw(c)
        return
    a=first.run.style
    s=a.toward(arrival.run.style,p)
    word="Mail." if t<345 else "Mail"
    q=words(word,mix(first.size,arrival.size,p),0,0,s)
    cx,cy=q.part("Mail").center
    x=mix(x0,x1,p)
    y=mix(y0,y1,p)
    q.moved(x-cx,y-cy).draw(c)


def root_mail(c,t,anchor=False):
    a,b=mail_words(t)
    leave=spine(t,393,407,.525,2.4,3.54)
    move=-661*leave
    if anchor:move=0
    if anchor=='inside':move=513*spine(t,394,408,.44,2.1,2.3)
    a.draw(c,WHITE,dx=move)
    if t<333:
        b.draw(c)
        return
    rise=spine(t,333,352,.39,2.64,3.5)
    q=Place(MAIL.x+1478*leave,MAIL.y+1010*(1-rise),MAIL.k)
    position=sum(t>=k for k in (349,357,365))
    entered="mai"[:position]
    accept=math.sin(PI*phase(t,387,406))**2
    command(c,q,entered,"mail",release(t,344,356),1,accept,
            mute_first=t<355,lift_icon=t>=392,top_alpha=smooth(t,345.25,349))
    if t<355:match_title(c,t,b)


def open_draft(c,t):
    # Separate the paper in the real selected icon. Its outline grows into
    # the composition, then the fold becomes the horizontal message rules.
    if t<392:return
    u=spine(t,392,427,.39,2.35,3.7)
    ax,ay=MAIL.point(27,107)
    k=MAIL.k
    x,y,w,h=[mix(a,b,u) for a,b in zip((ax-8*k,ay-5.75*k,16*k,11.5*k),ACTIVE)]
    alpha=1-smooth(t,392,402)
    if alpha>.001:
        at(c,ax,ay,k*alpha)
        icon_bg(c,0x1775E8,0x55C6FB)
        c.restore()
    r=mix(1.9*k,29,u)
    details=smooth(t,403,423)
    compose(c,x,y,w,h,r,1.22,details)
    if details<1:
        pen=1-details
        color0=color(SNOW,0x378FEF,pen)
        lo=5+u*52
        qy=mix(y+h*.64,y+261,u)
        ny=mix(y+h*.11,qy,u)
        stroke(c,[(x+lo,ny),(x+w*.49,qy),(x+w*.51,qy),(x+w-lo,ny)],color0,2.4*pen+.63+1.1*alpha)
        line(c,x+lo,y+h-lo,x+w*.42,mix(y+h*.54,qy,u),color0,2.12*pen+.4+.6*alpha)
        line(c,x+w-lo,y+h-lo,x+w*.58,mix(y+h*.54,qy,u),color0,2.12*pen+.4+.6*alpha)


def half_phrase(c,t,edge,kind='seam'):
    q=halfword()
    shift=149*(spine(t,484,524,.48)-spine(t,581,617,.48))
    q=q.moved(0,-shift)
    if t<480:
        for i,k in enumerate(("Give it","half","the screen.")):
            a=q.part(k)
            reveal(c,a,t,428+9*i,451+9*i,0xDD4445 if i==1 else INK,(-1 if i==1 else 1),1.02,.08)
        return
    if t<656:
        q.draw(c,WHITE)
        c.save()
        clip(c,0,0,edge,1080)
        q.part("Give it").draw(c,INK)
        q.part("half").draw(c,0xDC4545)
        q.part("the screen.").draw(c,INK)
        c.restore()
        return
    # The same small word crosses the seam and enters the next instruction.
    old=1-phase(t,656,670)
    if old>0:
        l=q.part("Give it half")
        x,y,r,d=l.box
        c.save()
        clip(c,0,y,960,d)
        dy=-(1-old**2)*132
        q.part("Give it").draw(c,INK,dy=dy)
        q.part("half").draw(c,0xDC4545,dy=dy)
        c.restore()
        c.save()
        clip(c,961,y,1920,d+10)
        q.part("screen.").draw(c,WHITE,dy=-dy)
        c.restore()
    k=spine(t,657,678,.37,2.15,3.4)
    form=copy_words()
    from crease import trip
    height=51 if kind=='plain' else 0
    carry=q.part("the").toward(form.part("the"),k).moved(0,height*math.sin(PI*k))
    trip(c,carry,k,kind)
    reveal(c,form.part("Copy"),t,663,678,INK)
    reveal(c,form.part("time."),t,669,681,0xDA4445)


def left_command(c,t):
    if t<501 or t>=610:return
    u=spine(t,501,527,.42)
    v=spine(t,586,610,.54)
    plate=Place(LEFT.x,LEFT.y+695*(1-u+v),LEFT.k)
    n=sum(t>=k for k in (520,528,535,541))
    hold=math.sin(PI*phase(t,579,597))**2
    command(c,plate,"left"[:n],"left",release(t,516,533),1,hold)


def left_draft(c,t):
    grow=spine(t,441,492,.48)
    base=(0,0,1920,1080)
    shrink=spine(t,592,648,.420,2.52,2.35)
    x,y,w,h=(mix(a,b,grow) for a,b in zip(ACTIVE,base))
    w-=960*shrink
    compose(c,x,y,w,h,29*(1-grow),1.22,1)
    return w+x


def switch(c,t,old,new,tag,a,b):
    # Hold the common article while verbs and objects change on opposite sides.
    for i,(before,after) in enumerate(zip(("Copy","time."),("Then","place."))):
        x=old.part(before)
        y=new.part(after)
        l=min(x.box[0],y.box[0])-2
        r=max(x.box[2],y.box[2])+2
        lo=min(x.box[1],y.box[1])-2
        hi=max(x.box[3],y.box[3])+2
        p=spine(t,a+6*i,b+6*i,.45)
        d=(hi-lo)*1.48+4
        color0=INK if i==0 else 0xDA4445
        c.save()
        clip(c,l,lo,r,hi)
        if p<1:x.draw(c,color0,dy=-p*d)
        if p>0:y.draw(c,color0,dy=(1-p)*d)
        c.restore()
    old.part("the").toward(new.part("the"),smooth(t,a,b+6)).draw(c,INK)


def copy_pair(c,t):
    old=copy_words(0)
    new=copy_words(1)
    if t<750:
        old.part("Copy the").draw(c,INK)
        old.part("time.").draw(c,0xDA4445)
    elif t<785:switch(c,t,old,new,"the",750,777)
    else:
        new.part("Then the").draw(c,INK)
        new.part("place.").draw(c,0xDA4445)


def scene(c,t,memory_track="off"):
    if t<302:
        start(c,t)
        return
    c.clear(argb(BLACK))
    if t<325:
        first_handoff(c,t)
        return
    if t<411:root_mail(c,t,'inside')
    if t<427:
        from envelope import unfold
        unfold(c,t,MAIL,ACTIVE,'ivory')
        return
    edge=left_draft(c,t)
    if t>=664:program(c,t,memory_track=memory_track)
    if t<681:half_phrase(c,t,edge)
    else:copy_pair(c,t)
    left_command(c,t)
