"""Reconstruction of the documented web composer. Design coordinates follow
the published 2664 by 888 Study example. The conversation is fictional.
"""
from paper import *
import zipfile
WEB=0xFBFBFB
TYPE=0x0D0D0D
PEN=0x006AD4
GRAY=0x909090
SEND=0x2F64BE
STANDBY=0x94B2E2
HEADER='What’s on the agenda today?'
PROMPT='Legs 3 and 4. Why is the hypotenuse 5?'
FIRST='Fit four copies in a 7 × 7 square.'
ASK='How much space is left?'
THINK='Can you make one square instead?'
REPLY='9 + 16 = 25.'
SOLVE='I see it. The hypotenuse is 5.'
@lru_cache(None)
def blossom(tone):
    path=f'OpenAI-logos/SVGs/OAI_OpenAI-Blossom_{tone}.svg'
    with zipfile.ZipFile(D/'logos.zip') as archive:data=archive.read(path)
    svg=sk.SVGDOM.MakeFromStream(sk.MemoryStream(data))
    return svg
def symbol(c,x,y,side,tone='Black'):
    pic=blossom(tone)
    k=pic.containerSize().width()
    xf(c,x,y,side/k)
    c.translate(-.5*k,-.5*k)
    pic.render(c);c.restore()
def plus(c,x=192.,y=472.,scale=1.):
    line(c,x-27.*scale,y,x+27.*scale,y,7.*scale,TYPE)
    line(c,x,y-27.*scale,x,y+27.*scale,7.*scale,TYPE)
def page_icon(c,x=336.,y=472.,scale=1.,i=PEN,open_=1.):
    xf(c,x,y,scale)
    p=sk.Path()
    p.moveTo(0,32).lineTo(0,-14)
    p.cubicTo(5,-18,17,-21,25,-21)
    p.quadTo(28,-21,28,-17).lineTo(28,21)
    p.quadTo(28,25,24,25)
    p.cubicTo(14,25,6,29,0,32)
    p.cubicTo(-9,27,-16,25,-25,25)
    p.quadTo(-28,25,-28,21).lineTo(-28,-17)
    p.quadTo(-28,-21,-25,-21).lineTo(-17,-20)
    p.moveTo(0,-14).cubicTo(0,-21,-8,-28,-14,-31)
    p.quadTo(-17,-32,-17,-28).lineTo(-17,16)
    p.cubicTo(-12,17,-5,21,0,29)
    c.drawPath(p,paint(i,1.,5.2))
    c.restore()
def brain(c,x=1940,y=472):
    for sign in (-1,1):
        xf(c,x,y,float(sign),0.,1.)
        p=sk.Path().moveTo(0,-20).cubicTo(0,-34,19,-34,19,-21)
        p.cubicTo(31,-19,33,-7,27,0)
        p.cubicTo(33,7,30,18,22,20)
        p.cubicTo(22,33,1,34,0,20).close()
        c.drawPath(p,paint(GRAY,1.,6.7))
        c.restore()
def mic(c,x=2292.,y=472.):
    xf(c,x,y)
    rr(c,-13.,-32.,26.,42.,13.,TYPE,1.,5.1)
    p=sk.Path().moveTo(-25.,6.).cubicTo(-18.,29.,18.,29.,25.,6.)
    c.drawPath(p,paint(TYPE,1.,5.1))
    line(c,0.,23.,0.,34.,5.,TYPE)
    c.restore()
def arrow(c,x=2468.,y=472.,s=1.,value=2,press=0.):
    xf(c,x,y,s*(1.-.073*press))
    disk(c,0.,0.,72.,STANDBY if value==1 else SEND)
    if value==0:
        for i,k in enumerate([8.,19.,33.,19.,8.]):line(c,14.*(i-2),-k,14.*(i-2),k,6.,WHITE)
    else:
        path(c,[(-23.,-3.),(.0,-26.),(23.,-3.)],5.2,WHITE)
        line(c,0.,-23.,0.,27.,5.2,WHITE)
    c.restore()
def word(c,s,x=390.,y=472.,active=True):
    txt(c,s,x,y,63.,PEN if active else TYPE,'Book' if active else 'Text',-.017,0.,1.,0.,.367)
def caret(c,x=563.,y=472.,o=1.):
    line0(c,(x,y-38.),(x,y+38.),5.,TYPE,o)
@lru_cache(140)
def after(string,mode=True):
    # Keep one optical space beyond W, y and t in the typed question.
    # A trailing blank retains the advance of the full text run.
    start=591. if mode else 295.
    if not string:return 565. if mode else start
    natural=width(string,63.,'Text',-.017)
    if not mode:return start+natural+5.715
    ink=shape(string,'Text',-.017)[0]
    border=ink.computeTightBounds().right()*63./2048.
    return start+max(natural+2.,border+6.6)
def shadow(y,z):
    # Carry the soft shadow beyond the edge with its caster. Nothing
    # should remain at the foot of the reply when the camera settles.
    border=y-108.*z
    return (1.-ramp(z,2.526,3.26))*(1.-ramp(border,1037.,1106.))
def field(c,string='',mode=True,cursor=1.,submit=0.,head=True,token=True,soft=1.):
    if head:text(c,HEADER,1332.,136.,90.,TYPE,'Text',-.022,.5,0.,1190.)
    rr(c,86.,380.,2488.,212.,106.,BLACK,.049*soft,0.,53.)
    rr(c,86.,367.,2488.,212.,106.,BLACK,.027*soft,0.,14.)
    rr(c,86.,366.,2488.,212.,106.,WHITE)
    rr(c,86.,366.,2488.,212.,106.,0xEDEDED,1.,4.)
    plus(c)
    if mode and token:
        page_icon(c)
        word(c,'Study')
    x=591. if mode else 295.
    if string:word(c,string,x,472.,False)
    arg=x+width(string,63.,'Text',-.017)
    if arg>=1875:raise ValueError((string,arg))
    if cursor:caret(c,after(string,mode),o=cursor)
    brain(c)
    txt(c,'Think',2004.,472.,64.,GRAY,'Text',-.022,0.,1.,0.,.367)
    mic(c)
    arrow(c,value=2 if string else (1 if mode else 0),press=submit)
def suggestion(c,w=1.,over=0.,head=0.):
    # A single matching result. The public guide shows the selected token
    # and describes the suggestion action. The popup is illustrative.
    xf(c,243.,337.+204.*head,w)
    rr(c,0.,-169.,681.,165.,56.,BLACK,.12,0.,34.)
    rr(c,0.,-174.,681.,165.,56.,WHITE)
    rr(c,0.,-174.,681.,165.,56.,0xE4E4E4,1.,3.)
    rr(c,18.,-156.,645.,129.,38.,0xEDEDED,over)
    page_icon(c,90.,-92.,.932,TYPE)
    word(c,'Study',144.,-92.,False)
    c.restore()
def sample(c,kind):
    c.clear(color(WEB))
    if kind==0:
        frame(c,960,540,.719,(1332,444))
        field(c,cursor=0.)
    elif kind==1:
        frame(c,960,625,1.3,(661,440))
        field(c,'@study',False,.9,head=False)
        suggestion(c,1.,1.)
        pointer(c,518,273,1.51,-4.)
    elif kind==2:
        frame(c,960,556,.706,(1332,415))
        field(c,PROMPT,True)
    elif kind==3:
        frame(c,960,783,.749,(1332,420))
        field(c,REPLY,True,head=False)
        symbol(c,176.,-92.,209.)
        txt(c,FIRST,291.,-130.,91.,TYPE,'Text',-.023,0.)
        txt(c,ASK,291.,-9.,91.,TYPE,'Text',-.023,0.)
    c.restore()
if __name__=='__main__':
    folder=S/'paper';folder.mkdir(exist_ok=True)
    for k in range(4):
        s,c=sheet(928)
        sample(c,k)
        encode(folder/f'{k}.png',pixels(s))
