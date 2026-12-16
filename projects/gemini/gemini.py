"""The prompt and the text-only table in the Gemini web app's dark appearance."""
from typecase import *
BACK=0x131314
PANEL=0x1E1F20
LIGHT=0xE3E3E3
INK=0xC4C7C5
LINE=0x444746
PRIMARY=0xA8C7FA
BLUETINT=0xD3E3FD
TONE=0x252A31
PROMPT='Make a table, earliest first.'
def source_line(i):
    h,name,place=ROWS[i]
    return f'{h}   {name}   {place}'
def export_symbol(c,x,y,sz=18.,ink=LIGHT,o=1.):
    # Outlined Material table with a narrow first column and shallow header.
    xf(c,x,y,sz/18.)
    rr(c,-7.42,-7.42,14.84,14.84,1.56,ink,o,stroke=1.46)
    line(c,-7.2,-2.61,7.2,-2.61,1.38,ink,o)
    line(c,-2.48,-7.1,-2.48,7.1,1.38,ink,o)
    c.restore()
def pointer(c,x,y,s=1.,angle=-4.,o=1.):
    xf(c,x,y,s,angle)
    path(c,[(-1.,1.),(-.31,23.),(5.47,17.4),(9.46,26.14),(13.28,24.34),(9.37,15.46),(17.65,14.52)],
         4.1,K,o*.58,True)
    p=path(c,[(0.,.0),(.38,22.),(5.37,16.35),(9.47,25.44),(13.34,23.71),(9.3,14.89),(17.43,14.37)],
         2.44,0xF9FAFE,o,True)
    c.drawPath(p,paint(0x171719,o))
    c.restore()
def prompt(c,lines,submit=0.,cursor=False,hover=.0,bg=True,sent=.0):
    # The value in the input may vary in length. Anchor Tools and Send to its foot.
    if bg:rr(c,-366,-110,732,220,30,PANEL)
    for i,text in enumerate(lines):
        label(c,text,-339.,-78.+31.*i,19.,430,LIGHT,track=.003)
    if cursor:
        x=-337.+measure(lines[-1],19.,430,.003)
        y=-78.+31.*(len(lines)-1)
        rr(c,x,y-11.,1.4,22.,.7,LIGHT)
    c.save();c.translate(297.*sent,-56.*sent)
    icon(c,'add',-337.,74.,22.,LIGHT)
    icon(c,'tune',-289.,74.,19.,LIGHT)
    label(c,'Tools',-272.,74.,14.,535,LIGHT)
    c.restore()
    c.save();c.translate(-134.*sent,-56.*sent)
    label(c,'Fast',247.,74.,14.,490,INK,align=.5)
    icon(c,'keyboard_arrow_down',277.,74.,17.,INK)
    icon(c,'fullscreen',338.,-78.+63.*sent,17.,INK)
    if submit+hover>0:disk(c,334.,74.,21.,W,.087*hover+.096*submit)
    icon(c,'send',334.,74.,22.-3.*submit,LIGHT)
    c.restore()
HEADER=(-316.,-84.,151.)
COL_W=(230.,232.,170.)
LINES=(-101.,-46.,9.,64.)
TOP=-126.
BUTTON=(-243.,108.)
REPLY_SIZE=19.5
REPLY_WEIGHT=454
def result(c,visible=4.,over=0.,click=0.,title=1.,rule=LINE,withText=True,extents=None):
    blit(c,emblem('gemini'),-367.,-208.,32.,o=title)
    label(c,'Here’s the lineup in showtime order.',-316.,-193.,19.,437,LIGHT,o=title,track=.002)
    for j,row in enumerate(DATA):
        y=TOP+j*55.
        o=step(j-.16,j+.39,visible)
        if withText:
            for k,txt in enumerate(row):
                label(c,txt,HEADER[k],y+3.*(1.-o),REPLY_SIZE,563 if j==0 else REPLY_WEIGHT,LIGHT if j==0 else 0xDADCE0,
                       o=o,track=.003)
        extent=step(j+.05,j+.75,visible) if extents is None else extents[j]
        if extent:rr(c,-316.,LINES[j],637.*extent,1.,.0,rule)
    foot=step(3.21,3.8,visible)
    if foot>.0:
        rr(c,-326.,86.,168.,45.,24.,0x424548,foot*over*(.58+click*.28))
        export_symbol(c,-303.,109.,19.,tint(INK,LIGHT,foot),foot)
        label(c,'Export to Sheets',-283.,109.,15.4,512,LIGHT,o=foot,track=.0)
        icon(c,'content_copy',307.,108.,20.5,INK,foot)
if __name__=='__main__':
    for i in range(3):
        page,c=sheet(n=.5,bg=BACK)
        xf(c,960.,558.,2.34 if i==0 else 2.28 if i==1 else 5.61)
        if i==0:
            blit(c,emblem('gemini'),-345.,-192.,31.)
            label(c,'What should we do today?',-344.,-144.,32.,438,LIGHT)
            prompt(c,[PROMPT,*[source_line(k) for k in ORDER]],.0,True)
        else:
            if i==2:c.translate(222.,-73.)
            result(c,over=float(i==2))
            if i==2:pointer(c,-204.,116.,.738)
        c.restore()
        save(page,f'gemini-{i}.png')

