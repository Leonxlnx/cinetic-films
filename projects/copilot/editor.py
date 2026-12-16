"""VS Code code crops from the live pleat.py lines and the confirmed NES states."""
from letter import *
from official import codicon
DOC=['']+(ROOT/'pleat.py').read_text('utf8').splitlines()
TOP=DOC.index('top = fan(12)')
BOTTOM=DOC.index('bottom = fan(12)')
PANEL=0x1F1F1F
FG=0xD4D4D4
Cyan=0x9CDCFE
Number=0xB5CEA8
STRING=0xCE9178
FUNC=0xDCDCAA
KW=0xC586C0
BRACE=0xFFD700
SEL=0x2677CE
GUT=0x898989
Z=106.
ROW=152.
PAD=406.
TAB=367.
GAP=8.

def icon(c,x,y,style='down',color=0xFFFFFF,o=1.,z=1.):
    if style=='return':
        xf(c,x,y,z)
        path(c,[(-36,-49),(-36,7),(-36,19,-22,19),(31,19)],7,color,o)
        path(c,[(3,-4),(32,19),(3,42)],7,color,o)
        c.restore()
    else:
        name={'arrow':'keyboard-tab','check':'check','down':'arrow-down'}[style]
        codicon(c,name,x,y,132.*z,color,o)
def gutter(c,n,y,hot=False,flag='',alpha=1.,u=0.):
    if flag:
        i=tint(SEL,0x297453,u)
        rr(c,34,y-ROW*.495,355,ROW*.99,31,i,alpha)
        icon(c,316,y,flag,o=alpha,z=.93)
    text(c,str(n),222,y,97,0xffffff if flag else FG if hot else GUT,align=1.)
def tokens(n,top='12',bottom='6'):
    s=DOC[n] if 0<n<len(DOC) else ''
    if n in [TOP,BOTTOM]:
        name='top' if n==TOP else 'bottom'
        num=top if n==TOP else bottom
        return [(name,Cyan),(' = ',FG),('fan',FUNC),('(',BRACE),(num,Number),(')',BRACE)]
    if n in (9,16):return [(s.split(' ')[0],Cyan),(' = ',FG),('(',BRACE)]
    if n in (14,21):return [(')',BRACE)]
    if s.startswith('    "#'):return [('    ',FG),(s.strip()[:-1],STRING),(',',FG)]
    keys={'from':KW,'if':KW,'import':KW,'Path':0x4EC9B0,'__name__':Cyan,'fan':FUNC,
          'print_svg':FUNC,'pathlib':0x4EC9B0,'paper':0x4EC9B0,'(' :BRACE,')':BRACE,
          'with_suffix':FUNC,'write_text':FUNC,'__file__':Cyan,'encoding':Cyan,'drawing':Cyan,
          'top':Cyan,'leaf':Cyan,'bottom':Cyan,'iris':Cyan}
    return [(v,STRING if '"' in v else keys.get(v,FG)) for v in re.findall(r'"[^"]*"|\s+|\w+|.',s)]
def caret(n,number='12'):
    x=PAD
    for j,(s,col) in enumerate(tokens(n,number,number)):
        if j==4:return x+GAP,width(number,Z)
        x+=width(s,Z)
def suggestion(c,x,y,num='6',green='12',state=1.,alpha=1.):
    w=width(num,Z)
    layer(c,alpha)
    rr(c,x-8,y-72,w+16,147,22,0x481C1B)
    rr(c,x-8,y-72,w+16,147,22,0x6E2525,1.,4)
    text(c,num,x,y,Z,Number)
    yy=y+ROW
    xf(c,x,yy,.84+.16*state)
    icon(c,54,0,'return',0xCCCCCC)
    wn=width(green,Z)
    rr(c,108,-72,wn+16,147,22,0x32391F)
    rr(c,108,-72,wn+16,147,22,0x46531F,1.,4)
    text(c,green,116,0,Z,Number)
    c.restore()
    c.restore()

def compose(c,row=TOP,top='6',bottom='6',mode='before',hot=TOP,blink=1.,insert=0.,pointer=0.,flagAlpha=1.,suggest=1.,fade=1.,hint=0.,width_gate=1920):
    c.clear(0xff000000|PANEL)
    for n in range(1,len(DOC)):
        shift=ROW*insert if n>BOTTOM else 0.
        y=(n-row)*ROW+540.+shift
        if n==hot:rr(c,PAD,y-ROW*.5,6900,ROW,0,0x2C2C2C,1.,7)
        flag=''
        if n==BOTTOM and mode=='review':flag='arrow'
        gutter(c,n,y,n==hot,flag,flagAlpha,u=hint)
        if n in [TOP,BOTTOM] and (n==TOP and top=='12' or n==BOTTOM and bottom=='12'):
            rr(c,11,y-ROW*.5,11,ROW,0,0x1B81BC)
        if n in range(10,14) or n in range(17,21):
            line(c,PAD+2,y-ROW*.5,PAD+2,y+ROW*.5,4,0x404040)
        x=PAD
        for j,(s,col) in enumerate(tokens(n,top,bottom)):
            sel=n in [TOP,BOTTOM] and j==4
            if sel and n==TOP and mode=='select':rr(c,x+GAP-3.,y-ROW*.5,width(s,Z)+6.,ROW,0,0x264F78)
            hidden = sel and (mode=='blank' and n==BOTTOM or mode=='blank-top' and n==TOP)
            if sel:x+=GAP
            end=text(c,s,x,y,Z,col,alpha=0. if hidden else 1.)
            if sel and n==BOTTOM and mode=='review':suggestion(c,x,y,state=insert,alpha=suggest)
            if sel and n==hot and blink>0. and mode!='select':
                at=x if mode=='review' else end
                rr(c,at-2.5,y-62,6,126,0,0xE2E2E2,blink)
            x=end+(GAP if sel else 0.)
    if mode in ('down','landing','hover-arrow'):
        y=ROW*.5+min(1060.-ROW,max(0.,(BOTTOM-row)*ROW+540.-ROW*.5))
        rr(c,242.,y-ROW*.495,148.,ROW*.99,31,SEL,flagAlpha)
        if abs(BOTTOM-row)<3.05:text(c,str(BOTTOM),222,y,97,align=1.)
        if mode!='landing':icon(c,316,y,'check' if mode=='hover-arrow' else 'down',o=flagAlpha,z=.93)

def render(s=1.,**opts):
    surf=sk.Surface(round(1920*s),round(1080*s))
    c=surf.getCanvas();c.scale(s,s)
    compose(c,**opts)
    return surf.makeImageSnapshot().toarray()[:,:,[2,1,0]]
STEPS=[dict(),dict(mode='select'),dict(top='12',mode='down'),dict(top='12',row=BOTTOM-.38,mode='review',hot=BOTTOM,insert=1.,hint=1.),dict(top='12',bottom='12',row=BOTTOM,hot=BOTTOM)]
if __name__=='__main__':
    for i,opts in enumerate(STEPS):
        budget(ROOT)
        Image.fromarray(render(.5,**opts)).save(OUT/('ui-a-%d.png'%i))
    print(caret(TOP),caret(BOTTOM,'6'))
