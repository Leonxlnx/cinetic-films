"""1846–2106. A reference to a single word is the condition in a real function.
The same numerical trace drives the higher flight and the instant of impact.
"""
from design import *
from wetland import wet, HERO, HEIGHT, pressure_arrow, print_word, SOURCE_Y
EDITS=shape('Cursor edits the code')
BEHIND=shape('behind that word.')
WORKSIZE=124.
THATSIZE=130.
TOP=313.
COND=INSERT.lstrip()
CSIZE=66.
CY=668.
CO=code(COND)
QUOTE0=COND.index("'")
QUOTE1=COND.index("'",QUOTE0+1)
LITERAL=CO.part(QUOTE0+1,QUOTE1)
TOKEN=CO.part(QUOTE0,QUOTE1+1)
YARG=CY+LITERAL.cy*CSIZE
CX=X-LITERAL.cx*CSIZE
SPL=COND.index('splash')
CALL=CO.part(SPL,SPL+6)
assert COND[QUOTE0+1:QUOTE1]=='jump'
assert COND=="if (word.id === 'jump') splash(word)"
def act_title(c,f):
    if f<1854.:return
    tone=DARK if f<1857. or f>=1984. else SHARP
    if f<1946.:
        pos=EDITS.locate(WORKSIZE,X,TOP)
        for i,p in enumerate(EDITS.words):
            t=ease(f,1852.+i*1.6,1861.+i*1.8)
            if t<.0001:continue
            EDITS.stamp(c,pos,WORKSIZE,tone,.3+.7*t,p,dy=(1.-t)*-37.)
    else:
        accent=BEHIND.words[-1]
        lift=ease(f,1988.,2011.,(.51,.012,.26,1.))
        out=fast(f,2013.,2026.)
        y=lerp(TOP,121.,lift)-out*198.
        sz=lerp(THATSIZE,105.,lift)
        org=BEHIND.locate(sz,X,y)
        for j,p in enumerate(BEHIND.words):
            ink=tone
            if j==2:
                ink=combine(tone,QUOTE,smooth(f,1946.,1957.)*(1.-smooth(f,1969.,1984.)))
            BEHIND.stamp(c,org,sz,ink,1.-out,p)
def shift_full_line(f):
    full_center=X-CO.advance*CSIZE*.5
    return (full_center-CX)*smooth(f,1862.,1886.)*(1.-smooth(f,1932.,1952.))
def element_becomes_id(c,f):
    move=ease(f,1845.,1866.,(.51,.009,.21,1.))
    y=lerp(296.,YARG,move)
    w=lerp(HERO.width*141.,LITERAL.w*CSIZE,move)
    sz=w/HERO.width
    if f<1857.:
        x0,y0,q,h=span_edges(D.words[JUMP],sz,X,y)
        rect(c,x0,y0,q,h,0x82BDD9,.144)
        rect(c,x0,y0,q,h,ACCENT,1.,pen=stroke(0x319BD7,4.7))

    else:
        sz=w/LITERAL.w
        rect(c,X-w*.5-11.,y-.615*sz,w+22.,sz*1.23,SELECT_BG,
              1.-smooth(f,1865.,1879.))
    exchange.word(c,1.-ease(f,1848.,1866.,(.55,.02,.26,1.)),X,y,w,DARK if f<1857. else QUOTE)
def actual_condition(c,f):
    if f<1861.:return
    # The source opens out around the selected span's identifier.
    u=ease(f,1861.,1887.,(.51,.02,.28,1.))
    v=ease(f,1880.,1912.,(.42,.01,.25,1.))
    departure=ease(f,1952.,1977.,(.59,.005,.24,1.))
    edge_l=CX+QUOTE0*.6*CSIZE
    edge_r=CX+(QUOTE1+1)*.6*CSIZE
    left=lerp(edge_l,CX-24.,u)
    right=lerp(edge_r,2.*X-CX+5.,v)
    if departure>=1.:return
    # Protect the real literal. The flanks can fold behind the word without
    # another copy of that word ever being visible on the screen.
    c.save()
    dx=(1.-u)*32.+840.*departure
    clip(c,left,CY-99.,edge_l-left,166.)
    js(c,COND,CX+dx,CY,CSIZE,1.-departure,remove=(QUOTE0,))
    c.restore()
    c.save()
    dx=(1.-v)*-21.-898.*departure
    clip(c,edge_r,CY-99.,right-edge_r,166.)
    js(c,COND,CX+dx,CY,CSIZE,1.-departure,remove=(QUOTE0,))
    c.restore()
    state=smooth(f,1863.,1873.)*(1.-smooth(f,1952.,1964.))
    for j in [QUOTE0,QUOTE1]:
        CO.stamp(c,(CX,CY),CSIZE,QUOTE,state,CO.glyph[j])
    # Commit the whole call in one release. Keep focus on the function name.
    if f>=1898. and f<=1950.:
        amount=smooth(f,1901.,1917.)*(1.-smooth(f,1931.,1950.))
        start=CX+CALL.x*CSIZE
        if amount>.001:
            rect(c,start-6.,CY-.975*CSIZE,CALL.adv*CSIZE+12.,1.32*CSIZE,SELECT_BG,amount*.65)
            CO.stamp(c,(CX,CY),CSIZE,combine(METHOD,SHARP,amount),amount,CALL)
def word_returns(c,f):
    release=ease(f,1957.,1983.,(.39,.012,.25,1.))
    y=lerp(YARG,Y,release)
    w=lerp(LITERAL.w*CSIZE,HERO.width*SIZE,release)
    if f<1999.:
        fnt=ease(f,1958.,1979.,(.51,.008,.28,1.))
        ink=combine(QUOTE,SHARP,fnt) if f<1984. else DARK
        exchange.word(c,fnt,X,y,w,ink)
        if f>1984.:
            q=ease(f,1984.,1999.,(.54,.005,.32,1.))
            p=pressure_arrow(-35.)
            x,py=curve((586.,765.),(726.,690.),(p.x-29.,p.y+98.),p.pair(),q)
            arrow(c,Spot(x,py,lerp(-17.,p.angle,q),lerp(1.37,p.scale,q)),smooth(f,1984.,1990.))
    else:
        # Keep the CSS trajectory. Only the editorial foreground size grows.
        sz=lerp(SIZE,HEIGHT,ease(f,1999.,2032.,(.46,.005,.24,1.)))
        print_word(c,f-IMPACT,sz)
        arrow(c,pressure_arrow(f-IMPACT))
def condition(c,f):
    if f<1857.:
        bubblefield(c,f)
        instruction(c,f)
    elif f<1984.:c.clear(color(BASE_EDITOR))
    act_title(c,f)
    c.save()
    c.translate(shift_full_line(f),0.)
    if f<1952.:element_becomes_id(c,f)
    else:word_returns(c,f)
    if 1861.<f<1977.:actual_condition(c,f)
    c.restore()
def volume(c,f):
    if f<IMPACT:condition(c,f)
    else:wet(c,f)
if __name__=="__main__":
    print(COND,QUOTE0,QUOTE1,SPL,CX,YARG)
    b=Board(1080)
    volume(b.c,1921.)
    b.save('proofs/conditional.jpg')
