"""Independent drawing of the Raycast Mac 2 controls measured in MEASURE.md.
The shape, glass and all contents are live. There is no screenshot in the film.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from press import *
from glass import draw as lit_panel


@dataclass(frozen=True)
class Place:
    x:float
    y:float
    k:float
    def point(self,x,y):
        return self.x+x*self.k,self.y+y*self.k
    def enter(self,c):
        at(c,self.x,self.y,self.k)
    def type(self,q):
        return Type(q.run,self.x+q.x*self.k,self.y+q.baseline*self.k,q.size*self.k,q.start,q.stop)
    def between(self,b,p):
        return Place(mix(self.x,b.x,p),mix(self.y,b.y,p),mix(self.k,b.k,p))


def root_at(x,y,k,u=27,v=32):
    return Place(x-u*k,y-v*k,k)


@lru_cache(60)
def continuous(x,y,w,h,r):
    """Corner tangent comes in more gradually than a circular roundrect."""
    r=min(r,h*.5,w*.5)
    b=.304*r
    p=skia.Path()
    p.moveTo(x+r,y)
    p.lineTo(x+w-r,y)
    p.cubicTo(x+w-b,y,x+w,y+b,x+w,y+r)
    p.lineTo(x+w,y+h-r)
    p.cubicTo(x+w,y+h-b,x+w-b,y+h,x+w-r,y+h)
    p.lineTo(x+r,y+h)
    p.cubicTo(x+b,y+h,x,y+h-b,x,y+h-r)
    p.lineTo(x,y+r)
    p.cubicTo(x,y+b,x+b,y,x+r,y)
    p.close()
    return p


PANEL=continuous(0,0,750,475,31)
RIM=continuous(.55,.55,748.9,473.9,30.5)


@lru_cache(4)
def glass(illum=0,shadow=True):
    # The reflected panel and soft exterior penumbra do not change between
    # keystrokes. Composite this translucent material once at the measured 2x size.
    surface_cache=skia.Surface(1632,1082)
    c=surface_cache.getCanvas()
    c.clear(0)
    c.scale(2,2)
    c.translate(33,33)
    if shadow:
        rect(c,-1,8,751,483,ink(0,.29,blur=9),27)
        rect(c,0,2,750,477,ink(0,.20,blur=2.2),27)
    lit_panel(c,PANEL,illum)
    return surface_cache.makeImageSnapshot()


def begin(c,p,illum=0,shadow=True):
    p.enter(c)
    c.save()
    c.scale(.5,.5)
    c.drawImage(glass(illum,shadow),-66,-66,skia.SamplingOptions(skia.FilterMode.kLinear))
    c.restore()
    c.drawPath(PANEL,ink(0,.87,.96))
    c.save()


def finish(c):
    c.restore()
    gleam=linear((15,0),(456,381),[(0,WHITE,.26),(.12,WHITE,.14),(.31,WHITE,.135),
         (.51,WHITE,.04),(.78,WHITE,.11),(1,WHITE,.09)],.81)
    c.drawPath(RIM,gleam)
    c.restore()


def caret(c,x,y,size,weight=1.44,a=1,col=WHITE):
    line(c,x,y-size*.57,x,y+size*.57,col,weight,a)


def icon_bg(c,top,bottom):
    p=continuous(-11,-11,22,22,5.6)
    c.drawPath(p,linear((-4,-11),(4,11),[(0,top),(1,bottom)]))
    c.drawPath(continuous(-10.72,-10.72,21.44,21.44,5.3),linear((0,-11),(0,10),[(0,WHITE,.23),(.22,WHITE,.07),(1,WHITE,0)],.48))


def paper_icon(c,a=1,back=True):
    if back:rect(c,-11,-11,11,11,ink(WHITE,.095*a),5.4)
    p=svg("M 5.2 -1.6 V 4.1 Q 5.2 6.05 3.2 6.05 H -3.2 Q -5.2 6.05 -5.2 4.1 V -4.1 Q -5.2 -6.05 -3.2 -6.05 H .65 L 5.2 -1.6 Z M .6 -5.7 V -3.2 Q .6 -1.46 2.45 -1.46 H 4.9")
    c.drawPath(p,ink(WHITE,a,1.53))


def app_icon(c,name,x,y,size=22):
    at(c,x,y,size/22)
    if name=="Mail":
        # A plain drawn envelope in place of third-party app art.
        icon_bg(c,0x1775E8,0x55C6FB)
        rect(c,-8,-5.75,8,5.75,ink(WHITE),1.9)
        stroke(c,[(-8,-4.58),(-1.3,1.04),(0,1.60),(1.3,1.04),(8,-4.58)],0x338FF1,.86)
        line(c,-7.55,5.26,-2.53,.1,0x399AF2,.69)
        line(c,7.55,5.26,2.53,.1,0x399AF2,.69)
    elif name=="Clipboard History":
        icon_bg(c,0xFF9A1E,0xEE5C00)
        rect(c,-8,-7.7,8,8,ink(WHITE),3.1)
        rect(c,-4,-7.9,4,-5.4,ink(0xB0ACAA),1.25)
        for k in range(3):
            y1=-2.62+3.01*k
            line(c,-2,y1,4.78,y1,0xC6C6C6,1.28)
            c.drawCircle(-4.37,y1,.73,ink(0xC4C4C4))
    elif "Snippet" in name:
        icon_bg(c,0x58C3FC,0x4292F4)
        rect(c,-8,-8,8,8,ink(0xFCFCFC),2.5)
        for u,v,r,d in ((-4.68,-4.58,-.28,0x949494),(-4.68,-1.53,-4.32,0xC8C8C8),
                        (-1.64,-1.53,4.7,0x49A3FD),(-4.68,1.53,-.28,0xB1B1B1),
                        (2.67,1.53,4.68,0xC6C6C6),(-4.68,4.58,-2.67,0x49A3FD)):
            line(c,u,v,r,v,d,1.70)
    elif name in ("Left Half","Move Left","Top Left Quarter","Bottom Left Quarter","Right Half"):
        icon_bg(c,0x6C9FFF,0x2958E9)
        rect(c,-8,-6.5,8,6.5,ink(WHITE,.95,1.15),1.58)
        if name=="Move Left":
            stroke(c,[(-1,-3.3),(-4.2,0),(-1,3.3)],WHITE,1.25)
            line(c,-4.2,0,4.2,0,WHITE,1.22)
        else:
            l,r=(-6.55,-.45) if name!="Right Half" else (.45,6.55)
            t,b=(-5.04,5.04) if not "Quarter" in name else ((-5.04,-.35) if "Top" in name else (.35,5.04))
            rect(c,l,t,r,b,ink(WHITE),.84)
    elif name=="Search Files":
        icon_bg(c,0x55B1FF,0x216CF8)
        c.drawCircle(-1.6,-1.6,4.55,ink(WHITE,1,1.77))
        line(c,1.9,1.75,6,5.85,WHITE,1.77)
    elif name=="document":
        paper_icon(c)
    else:
        raise ValueError(name)
    c.restore()


def key(c,x,y,code,a=.60,size=18):
    """Only the native in-app hints. They never substitute for editorial copy."""
    at(c,x,y,size/18)
    rect(c,-8.5,-8.5,8.5,8.5,ink(WHITE,.33*a,1.0),5.05)
    if code=="return":
        arrow=path([(-4.2,.72),(-1.72,-1.69),(-1.72,.24),(2.92,.24),(2.92,-3.35),
                    (3.91,-3.35),(3.91,1.2),(-1.72,1.2),(-1.72,3.13)])
        c.drawPath(arrow,ink(WHITE,a))
    elif code=="tab":
        arrow=path([(-4.5,-.51),(-.21,-.51),(-.21,-2.61),(2.57,0),(-.21,2.61),
                    (-.21,.51),(-4.5,.51)])
        c.drawPath(arrow,ink(WHITE,a))
        line(c,3.68,-2.75,3.68,2.75,WHITE,1.02,a,True)
    elif code=="cmd":
        # One continuous contour, with all four turns using the same sense.
        p=svg("M -1.20 -2.40 V 2.40 A 1.20 1.20 0 1 1 -2.40 1.20 H 2.40 A 1.20 1.20 0 1 1 1.20 2.40 V -2.40 A 1.20 1.20 0 1 1 2.40 -1.20 H -2.40 A 1.20 1.20 0 1 1 -1.20 -2.40 Z")
        c.drawPath(p,ink(WHITE,a,.84))
    else:label(c,code,10.05,0,0,WHITE,UI_MEDIUM,a,.5)
    c.restore()


def back(c):
    stroke(c,[(29,26.2),(23,32),(29,37.8)],WHITE,2.08,.61)


def bar_button(c,x0,x1,down=0):
    y0,y1=431,467
    p=linear((x0,431),(x1,467),[(0,0x404040),(.3,0x343435),(1,0x2A2A2C)])
    rect(c,x0,y0,x1,y1,p,18)
    if down:rect(c,x0,y0,x1,y1,ink(WHITE,.19*down),18)
    edge=linear((0,431),(0,467),[(0,WHITE,.29),(.12,WHITE,.08),(.44,WHITE,.04),(.97,WHITE,.08),(1,WHITE,.20)],.65)
    rect(c,x0+.4,y0+.4,x1-.4,y1-.4,edge,17.4)


def actions(c,primary,subject=None,press=0):
    if subject:
        w=width(subject,12.85,UI)+53
        bar_button(c,8,8+w)
        app_icon(c,subject,27,449,18)
        ui(c,subject,12.7,45,449,WHITE,UI,.62)
    else:
        bar_button(c,8,44)
        line(c,19.5,446.6,32.5,446.6,WHITE,1.4,.69)
        line(c,19.5,451.4,27.2,451.4,WHITE,1.4,.69)
    start=598-width(primary,12.62,UI)
    bar_button(c,start-14,742,press)
    ui(c,primary,12.62,start,449,WHITE,UI)
    key(c,618,449,"return")
    ui(c,"Actions",12.62,642,449,WHITE,UI,.60)
    key(c,703,449,"cmd")
    key(c,723,449,"K")


def ui_run(text,size,x,y,style=UI,align=0):
    """Native labels keep one baseline even when the selection has no descenders."""
    return words(text,size,x,y+.355*size,style,align=align,base=True)


def ui(c,text,size,x,y,col=WHITE,style=UI,a=1,align=0):
    q=ui_run(text,size,x,y,style,align)
    q.draw(c,col,a)
    return q


def search(c,entry,hint="Search for apps or commands...",focus=1,history=False):
    if history:
        back(c)
        for y in (27,32,37):
            c.drawCircle(555,y,.94,ink(WHITE,.59))
            line(c,559,y,567,y,WHITE,1.46,.60)
        ui(c,"All Types",13.9,577,32,WHITE,UI,.61)
        stroke(c,[(646,29.8),(650,34),(654,29.8)],WHITE,1.55,.60)
        p=svg("M 687 30.6 L 692.8 25.55 H 698.5 Q 700 25.55 700 27 V 32.5 L 694.5 38 Q 693.1 39.5 691.65 38 L 687 33.4 Q 685.5 32 687 30.6 Z")
        c.drawPath(p,ink(WHITE,.62,1.45))
        c.drawCircle(696.9,28.8,.78,ink(WHITE,.62))
        stroke(c,[(714,29.8),(718,34),(722,29.8)],WHITE,1.55,.60)
    else:
        symbol(c,27,32,22,.39,True)
        ui(c,"Quick AI",13.9,701,32,WHITE,UI,.4,1)
        key(c,720,32,"tab",.45,20)
    if entry:
        q=origin(entry,18.37,50.56,38.48,QUERY)
        q.draw(c)
        caret(c,q.end+1.5,32,19.2,1.48,focus)
    else:ui(c,hint,18.37,50.82,32,WHITE,QUERY,.40)


def row(c,y,title,source="",kind="Command",a=1,selection=0,dx=0,mute=False,lift=False):
    if selection:rect(c,8,y-19,742,y+19,ink(WHITE,.092*selection),9.8)
    if a<.99:c.saveLayerAlpha(skia.Rect.MakeLTRB(12,y-18,742,y+18),round(255*clamp(a)))
    if not lift:app_icon(c,title,27+dx,y)
    q=ui(c,title,13.83,50+dx,y,WHITE,UI,0 if mute else 1)
    if source:ui(c,source,13.83,q.end+11.8,y,WHITE,UI,.61)
    if kind:ui(c,kind,13.83,734,y,WHITE,UI,.60,1)
    if a<.99:c.restore()


def command(c,p,entry,kind,travel=1,selected=1,press=0,illum=0,shadow=True,mute_first=False,lift_icon=False,top_alpha=1,next_alpha=1):
    begin(c,p,illum,shadow)
    group="Results" if entry else "Suggestions"
    if top_alpha>.001:
        if top_alpha<1:c.saveLayerAlpha(skia.Rect.MakeLTRB(0,0,746,90),round(255*top_alpha))
        search(c,entry)
        ui(c,group,11.67,16,75,WHITE,UI_CAPTION,.60)
        if top_alpha<1:c.restore()
    if kind=="mail":
        results=[("Mail","","Application")]
        action="Open Application"
    elif kind=="left":
        results=[(name,"Window Management","Command") for name in ("Left Half","Move Left","Top Left Quarter","Bottom Left Quarter")]
        action="Open Command"
    elif kind=="snippet":
        results=[(name,"Snippets","Command") for name in ("Create Snippet","Search Snippets")]
        action="Open Command"
    elif kind=="copy":
        results=[("Clipboard History","Raycast","Command")]
        action="Open Command"
    else:raise ValueError(kind)
    for i,(name,source,badge) in enumerate(results):
        a=clamp(travel*1.35-i*.11)*(next_alpha if i else 1)
        if a<.01:continue
        row(c,107+38*i,name,source,badge,a,(selected+1.4*press)*a if not i else 0,7*(1-a),mute_first and i==0,lift_icon and i==0)
    actions(c,action,press=press)
    finish(c)



def history_label(text,y):
    # Constant baseline lets Today entries move without jumping on descenders.
    return origin(text,13.83,50,y+4.8,UI)


def history(c,p,entry="",filtered=0,ink_times=(1,1),reveal_preview=1,illum=0,documents=(True,True),selection=True,headings=(1,1)):
    begin(c,p,illum)
    top,day=headings
    if top>.002:
        if top<1:c.saveLayerAlpha(skia.Rect.MakeLTRB(0,0,750,62),round(top*255))
        c.save()
        c.translate(0,4*(1-top))
        search(c,entry,"Type to filter entries...",1,True)
        c.restore()
        if top<1:c.restore()
    y0,y1=107,mix(145,107,filtered)
    alpha=1-smooth(filtered,.04,.82)
    if day>.002:ui(c,"Today",11.67,16,75+3*(1-day),WHITE,UI_CAPTION,.60*day)
    c.save()
    clip(c,8,86,278,415)
    if selection:rect(c,8,y0-19,277,y0+19,ink(WHITE,.095),9.7)
    if alpha>.005:
        c.saveLayerAlpha(skia.Rect.MakeLTRB(12,86,277,125),round(255*alpha))
        c.translate(0,y1-145)
        if documents[0]:app_icon(c,"document",27,y0)
        history_label("East Hall",y0).draw(c,WHITE,ink_times[0],dx=-2.4*filtered)
        c.restore()
    if documents[1]:app_icon(c,"document",27,y1)
    history_label("Friday at 6",y1).draw(c,WHITE,ink_times[1])
    c.restore()
    rect(c,284,64,285,475,linear((0,64),(0,475),[(0,WHITE,0),(.07,WHITE,.125),(.87,WHITE,.11),(1,WHITE,0)]))
    if reveal_preview>.002:
        q="Friday at 6" if filtered>.36 else "East Hall"
        ui(c,q,14.1,309,83,WHITE,UI_TEXT,reveal_preview)
        ui(c,"Information",11.7,309,302,WHITE,UI_CAPTION,.60*reveal_preview)
        for i,(tag,value) in enumerate((("Type","Text"),("Characters",str(len(q))),("Words",str(len(q.split()))))):
            y=330+28*i
            if i%2==0:rect(c,301,y-14,734,y+14,ink(WHITE,.03*reveal_preview),6)
            ui(c,tag,11.8,309,y,WHITE,UI,.61*reveal_preview)
            ui(c,value,11.8,726,y,WHITE,UI,reveal_preview,1)
    actions(c,"Paste to Mail","Clipboard History")
    finish(c)


def chevron(c,x,y,alpha=.64):
    stroke(c,[(x-2.2,y-1.08),(x,y+1.1),(x+2.2,y-1.08)],WHITE,1.42,alpha)


def input_field(c,x,y,w,height,active):
    rect(c,x,y,x+w,y+height,ink(WHITE,.058),11.5)
    rect(c,x+.5,y+.5,x+w-.5,y+height-.5,ink(WHITE,.93 if active else .21,1.0),11.2)


def text_run(c,s,x,y,em,style,col=WHITE,a=1):
    q=origin(s,em,x,y,style)
    if c is not None:q.draw(c,col,a)
    return q.end


SNIPPET_LINES=("Join us at {clipboard}","this {clipboard offset=1}.")
SNIPPET="\n".join(SNIPPET_LINES)
BAND="Gig invite"


def markup(c,text,x,y,size,style=UI_TEXT,alpha=1,live=False):
    """Style only the braces of a complete valid token, as in the actual editor."""
    if "{" not in text or "}" not in text:
        x=text_run(c,text,x,y,size,style,WHITE,alpha)
    else:
        first,last=text.index("{"),text.rindex("}")
        q=origin(text,size,x,y,style)
        for start,end,col in ((0,first,WHITE),(first,first+1,BLUE),(first+1,last,WHITE),(last,last+1,BLUE),(last+1,len(text),WHITE)):
            if c is not None:q.span(start,end).draw(c,col,alpha)
        x=q.end
    if live and c is not None:
        caret(c,x+.9,y-size*.34,size,1.24,alpha)
    return x


def toolbar(c):
    gray=0x777777
    # Drawn as format symbols with the same cap geometry as their underline.
    b=svg("M 72 319.5 V 330.5 H 76.6 C 81.1 330.5 81.6 324.6 76.6 324.6 H 72.3 M 72 319.5 H 76.2 C 80.4 319.5 80.7 324.6 76.4 324.6")
    c.drawPath(b,ink(gray,1,1.94))
    stroke(c,[(110.3,319.7),(114.9,319.7)],gray,1.5)
    stroke(c,[(108.6,330.2),(113.3,330.2)],gray,1.5)
    line(c,112.6,319.7,110.95,330.2,gray,1.78)
    u=svg("M 144.7 319.9 V 324.5 C 144.7 329.7 151.3 329.7 151.3 324.5 V 319.9")
    c.drawPath(u,ink(gray,1,1.62))
    line(c,142,331.4,154,331.4,gray,1.26)
    ess=svg("M 188.1 320.7 C 185.7 319.2 179.85 319 179.85 322.2 C 179.85 325 185 323.9 187.4 325.6 M 179.8 329 C 182.2 330.5 187.25 330.9 187.9 328.5")
    c.drawPath(ess,ink(gray,1,1.61))
    line(c,177.7,324.8,190.4,324.8,gray,1.25)
    chain=svg("M 220.1 321.8 L 222.4 319.5 Q 224 317.9 225.5 319.4 Q 226.9 320.8 225.5 322.2 L 223.1 324.6 M 220 328 L 217.8 330.1 Q 216 331.95 214.44 330.4 Q 212.8 328.9 214.1 327.4 L 216.5 325.1 M 218.5 326.3 L 221.8 323.0")
    c.drawPath(chain,ink(gray,1,1.58))
    line(c,240.5,313,240.5,337,WHITE,.75,.14)
    stroke(c,[(255.6,321.3),(255.6,319.2),(266.1,319.2),(266.1,321.3)],gray,1.3)
    line(c,260.75,319.25,260.75,330.4,gray,1.38)
    line(c,258.7,330.4,262.8,330.4,gray,1.36)
    line(c,255.7,319.1,266.4,330.8,gray,1.4)
    rect(c,337.2,319.2,348.8,330.8,ink(gray,1,1.36),2.56)
    line(c,343,322,343,328,gray,1.34)
    line(c,341.8,322,344.2,322,gray,1.34)
    line(c,341.8,328,344.2,328,gray,1.34)


def snippet(c,p,body=SNIPPET,name=BAND,keyword="ggg",focus="keyword",save=0,illum=0,
            body_alpha=1,key_alpha=1,shadow=True,isolate_key=False):
    begin(c,p,illum,shadow)
    back(c)
    link=ui(c,"Snippets Guide",11.75,734,32,WHITE,UI,.61,1)
    line(c,link.box[0],38.4,734,38.4,WHITE,.80,.62,True)
    ui(c,"Snippet",11.45,56.74,71,WHITE,UI,.61)
    input_field(c,56,92,307,253,focus=="body")
    values=body.split("\n")
    for j,value in enumerate(values):
        markup(c,value,68,113.1+18.5*j,13.73,UI_TEXT,body_alpha,j==len(values)-1 and focus=="body")
    toolbar(c)
    a=text_run(c,"Include ",56,364.0,11.42,UI_TEXT,WHITE,.58)
    a=text_run(c,"{Dynamic Placeholders}",a,364,11.42,UI_TEXT,BLUE,1)
    text_run(c," for context like the copied",a,364,11.42,UI_TEXT,WHITE,.58)
    text_run(c,"text or the current date",56,378,11.42,UI_TEXT,WHITE,.58)
    for i,tag in enumerate(("Name & Icon","Organization","Keyword","Tags")):
        if i==2 and isolate_key:continue
        y=92+84*i
        ui(c,tag,11.45,387.74,y-21,WHITE,UI,.61)
        input_field(c,387,y,307,32,focus==("name","org","keyword","tags")[i])
    x=text_run(c,name if name else "Snippet name",399,113.04,13.76,UI_TEXT,WHITE,1 if name else .4)
    if focus=="name":caret(c,x+1 if name else 399,108,13.9,1.55)
    line(c,634.5,93,634.5,123,WHITE,.86,.21,True)
    at(c,654,108)
    paper_icon(c,1,False)
    c.restore()
    for y in (108,192,360):chevron(c,678,y)
    c.drawCircle(407,188.4,2.64,ink(WHITE,1,1.4))
    c.drawPath(svg("M 401.8 197.6 V 196.8 Q 401.8 193.1 407 193.1 Q 412.2 193.1 412.2 196.8 V197.6 Z"),ink(WHITE,.97,1.36))
    text_run(c,"Personal",423,197.08,13.77,UI)
    if not isolate_key:
        x=text_run(c,keyword,399,281.10,13.79,UI_TEXT,WHITE,key_alpha)
        if focus=="keyword":caret(c,x+1.17,276,13.9,1.47,key_alpha)
    rect(c,8.5,431.5,142.5,466.5,ink(WHITE,.12,.87),17.5)
    app_icon(c,"Create Snippet",27,449,18)
    ui(c,"Create Snippet",12.25,44.82,449,WHITE,UI_TEXT,.62)
    rect(c,597.5,431.5,741.5,466.5,ink(WHITE,.03+save*.2),17.5)
    rect(c,597.5,431.5,741.5,466.5,ink(WHITE,.13+save*.31,.87),17.5)
    ui(c,"Save Snippet",12.23,611.79,449,WHITE,UI_TEXT)
    key(c,703,449,"cmd")
    key(c,723,449,"return")
    finish(c)


def study(c,f):
    p=Place(120,8,2.24)
    if f<3:
        command(c,p,("mai","left","sni")[f],("mail","left","snippet")[f])
    elif f<5:
        history(c,p,"Fri" if f==4 else "",int(f==4))
    else:
        snippet(c,p)
