"""Direct the handoff from two words to two adjacent syllables. The second
gesture changes the *duration* of a stress, leaving its onset untouched.
"""
from editor import *
from sentence import *
from exchange import trade
from weave import part,fabric
from song import bar,silky,half_beat
import sustain as stretch

def wide_tip(c,t):
    # The earlier clap puts the two strips in motion. They meet at
    # their full width and the new line can enter immediately behind.
    travel=u(t,1019,1048)
    if travel>0:
        l=lerp(-8,1000,travel)
        r=lerp(1930,914,travel)
        z=540
        for pad,col in [(88,LILAC),(27,CLAY),(0,YOLK)]:
            if travel>.002:
                delta=pad*hop(travel,0,1)
                paint(c,stripe_gate(-680,l+delta,-30,1120,z),col)
                paint(c,stripe_gate(r-delta,2660,-30,1120,z),col)

def split_line():
    return phrase('Split a word into syllables.',117,471,-.035)

def suffix(c,t):
    ph=split_line()
    tf=[1047,1052,1056,1061,1067]
    s=tween(t,1048,1069,1.27,1)
    left,_=ph.origin(t,tf,x=0,y=0,early=11,tail=3)
    gaps=(18*u(t,1091,1104),18*u(t,1106,1119))
    # Divide the word at two actual side bearings. Length grows equally
    # on the two sides. The marked vowel returns to its very first x.
    with local(c,960,540,s):
        with local(c,left-.5*sum(gaps),-ph.cy):
            for i,(piece,k)in enumerate(zip(ph.am,tf)):
                if i==4 and t>1082:
                    start=ph.L.text.index('syllables')
                    for j,(a,b) in enumerate([(0,3),(3,5),(5,10)]):
                        z=ph.L.slice(start+a,start+b)
                        p=[1104,1119,1133][j]
                        hit=beat(t,p,9,13)
                        x=sum(gaps[:j])
                        r=ph.L.slice(start+a,start+min(9,b)).computeTightBounds()
                        tension=plateau(t,p-8,p,1141,1152)
                        length=(r.width()-2)*tension
                        y=r.bottom()+13-9*hit
                        with local(c,x,0):
                            mod(c,z,0,-19*hit,1-.024*hit,1+.085*hit,col=blend(INK,PURPLE,hit))
                            segment(c,r.centerX()-length/2,y,r.centerX()+length/2,y,PURPLE,6,tension)
                else:breath(c,piece.path,t,k,INK,PURPLE,(1,4,0,2,0)[i])

def stress_tabs(c,t,focus,approach=False):
    # The content is just one selected word. No generated line or
    # automatically inferred pronunciations are implied by this editor.
    x=960
    y=468
    L=shape('again',77,502,-.032)
    a=L.slice(0,1);g=L.slice(1)
    cut=g.computeTightBounds().left()+x-L.cx-5
    with local(c,*L.origin(x,y)):
        lift=beat(t,1220,11,26)
        press=beat(t,1335,8,22)
        shade=blend(INK,HONEY,1-focus)
        if not approach:
            mod(c,a,-15-18*lift,-9*lift,1+.065*lift,col=shade)
            mod(c,g,13,0,1+press*.035,col=blend(INK,PURPLE,focus))
        elif t>1162:
            q=land(t,1162,1167,1.9)
            mod(c,g,13+17*(1-q),0,col=INK,alpha=q)
    line(c,curve((cut+9,y-31),(cut-9,y+33)),GRAY,2.6,u(t,1162,1167))
    if approach:return
    # A low segment echoes the two controls below.
    v0=a.computeTightBounds();v1=g.computeTightBounds()
    l=lerp(v0.left()-19,v1.left()+10,focus)
    r=lerp(v0.right()-11,v1.right()+17,focus)
    segment(c,x-L.cx+l,y+55,x-L.cx+r,y+55,blend(HONEY,PURPLE,focus),4.6)

def traction(c,tag,x,y,width,active,col,signal=0):
    # The same bevel that separates the two strokes of the symbol now
    # separates timing slots. Handles stay fixed in device pixels.
    tint=blend(INK,col,.72+.28*active)
    with local(c,x,y):
        width=max(51,width)
        # Exact left edge marks the beat.
        p=square(0,-48,width,48,12)
        paint(c,p,tint)
        if active>.001:line(c,square(-6,-54,width+6,54,17),col,2.5,active)
        if signal>.002:
            with mask(c,p):
                rect(c,-2,-50,width*signal,50,SNOW,0,.14)
        if tag=='a':
            say(c,'a',width*.5,0,60,INK,511,-.035)
            for s in (16,width-16):
                for i in range(-1,2):dot(c,s,8*i,1.75,INK,.65)
        else:
            say(c,'gain',58,0,53,INK,500,-.03,1,'left')
            for s in (width-22,width-15):segment(c,s,-15,s,15,INK,3,.54)
            # Stretching the handle creates a drawn line of duration
            # whose little crest travels with the active end.
            v=max(0,width-238)
            y0=0
            if v>3:
                trail=curve((188,y0),(188+.53*v,0),(188+.67*v,0,188+.72*v,-13,188+.8*v,-13),
                            (188+.87*v,-13,188+.84*v,0,188+v,0))
                line(c,trail,PURPLE,3.8,clamp(v/18))

def nudge(c,x,y,col,half):
    # Hand-set fraction for the two states of this control.
    say(c,'Shift',x,y-29,35,'decfe2',465,-.015,align='left')
    with crop(c,x-4,y-6,x+248,y+57,True):
        say(c,'On beat',x,y+25-66*half,46,SNOW,487,-.023,1,'left')
        say(c,'−½ beat',x,y+25+66*(1-half),46,col,514,-.023,1,'left')

def hold(c,x,y,col,t):
    say(c,'Hold',x,y-29,35,'decfe2',465,-.015,align='left')
    # Discrete half-beat stops are latched at actual frame positions.
    stages=['1 beat','1½ beats','2 beats']
    q=u(t,1316,1320)+u(t,1332,1336)
    with crop(c,x-4,y-6,x+248,y+57,True):
        for j,s in enumerate(stages):
            if abs(q-j)<1.02:
                say(c,s,x,y+25+66*(j-q),46,col,514,-.023,1,'left')

def arrange(c,t,focus):
    rect(c,-24,586,1944,1920,INK)
    sx=131
    # The bars begin together. The pickup moves first, then the stress
    # extends from one to two beats without shifting its left edge.
    slip=u(t,1198,1220)
    held=stretch.handle(t)
    y1=784
    y2=932
    g0=timeline_x(2)
    a0=timeline_x(2-.5*slip)
    width=DX*(1+held)-12
    voice_sign(c,'Split',sx+18,664,45,LILAC)
    say(c,'Syllables',sx+60,664,37,SNOW,514,-.017,align='left')
    for n in range(9):
        x=timeline_x(n/2)
        major=n%2==0
        level=1-focus if n==3 else 0
        if n<8 and major:
            say(c,str(n//2+1),x,660,33,LILAC if n==4 else 'cfbfd3',490,-.017)
        if n==3:
            say(c,'½',x,660,38,YOLK,516,-.02,level*slip)
        segment(c,x,698 if major else 711,x,1012,EDGE if major else LOW,1.65 if major else 1.4)
        if level*slip>.001:
            segment(c,x,690,x,844,YOLK,2.3,level*slip)
            dot(c,x,690,4.6,YOLK,level*slip)
    for y in (y1,y2):
        segment(c,TLEFT,y,TRIGHT,y,LOW,2.2)
    # The active handle is the action. Hold and Shift are the dependent values.
    nudge(c,sx,y1,YOLK, u(t,1213,1220))
    hold(c,sx,y2,blend(SNOW,LILAC,focus),t)
    if 1191<t<1244:
        line(c,square(g0,y1-48,g0+DX*.5-12,y1+48,12),YOLK,2.5,.38*plateau(t,1191,1200,1223,1244))
    if 1290<t<1355:
        line(c,square(g0,y2-48,g0+DX-12,y2+48,12),LILAC,2.5,.38*plateau(t,1290,1302,1332,1355))
    traction(c,'a',a0,y1,DX*.5-12,1-focus,YOLK,plateau(t,1214,1220,1227,1239))
    traction(c,'gain',g0,y2,width,focus,LILAC,unit(t,1302,1342))
    if focus>.001:
        dot(c,g0+width,y2,12,LILAC,focus)
        dot(c,g0+width,y2,6,INK,focus)

def upper(c,t):
    if t<1259:
        ph=phrase('Slip one between beats.',117,471,-.036)
        with local(c,*ph.origin(x=960,y=304)):
            for i,(piece,k)in enumerate(zip(ph.am,[1162,1167,1173,1180])):
                if t<1200:
                    breath(c,piece.path,t,k,INK,PURPLE,(0,3,4,0)[i])
                elif t<1247:
                    if i==1:
                        half_beat(c,piece.path,t,1220,INK,HONEY,.7)
                    elif i==2:strips(c,piece.path,t,1224,INK,HONEY,15)
                    else:paint(c,piece.path,INK)
                else:
                    a=u(t,1247+i,1255+i)
                    mod(c,piece.path,0,-122*a,col=INK,alpha=1-a)
    else:
        ph=stretch.message()
        with local(c,*ph.origin(x=960,y=304)):
            if 1301<=t<1355:
                stretch.render(c,t)
                return
            for i,piece in enumerate(ph.am):
                k=[1263,1267,1273,1278,1284][i]
                if t<1301:
                    breath(c,piece.path,t,k,INK,PURPLE,[1,4,0,2,0][i])
                else:
                    a=u(t,1354+i,1369+i)
                    silk_gate(c,piece.path,1-a,INK,PURPLE,1,65,True)

def timing(c,t):
    # Keep header and phrase legible while the duration changes below.
    focus=u(t,1252,1274)
    if t<1160:
        wash(c,YOLK)
        suffix(c,min(t,1139))
        # The moving line is born exactly at the middle syllable.
        h=lerp(1240,-910,u(t,1136,1158))
        p=stripe_gate(-920,2910,h,1450,540)
        paint(c,p,LIGHTBG)
        with local(c,0,-154*(1-u(t,1148,1160))):header(c,1)
    else:
        wash(c,LIGHTBG)
        with local(c,0,-680*u(t,1362,1390)):
            header(c,1)
    sy=lerp(610,0,u(t,1139,1165))
    v=lerp(0,-680,u(t,1362,1390))
    under=u(t,1374,1390)
    if t>1140:
        with local(c,0,sy+v):
            arrange(c,t,focus)
            if under>.0001:rect(c,-20,586,1940,1600,INK,0,under)
    # The a in 'syllables' is carried bodily to the split editor.
    # It is one glyph, drawn once over the changing field.
    if 1144<=t<1168:
        ph=split_line()
        k=ph.L.text.index('syllables')+4
        elem=tx(ph.L.slice(k,k+1),*ph.origin())
        z=elem.computeTightBounds()
        la=tx(ph.L.slice(k-1,k+1),*ph.origin()).computeTightBounds()
        q=u(t,1144.4,1165.8)
        S=shape('again',77,502,-.032)
        dest=tx(S.slice(0,1),*S.origin(945,468))
        a=dest.computeTightBounds()
        x=lerp(z.centerX(),a.centerX(),q)
        leap=hop(t,1144,1166)**1.45
        y=lerp(z.centerY(),a.centerY(),q)-37*leap
        # Hold the marked vowel above its actual underline. It takes
        # a short breath before landing in the half-beat editor.
        ss=lerp(1,a.width()/z.width(),q)+1.04*leap
        shade=blend(INK,HONEY,q)
        with local(c,x,y,ss):paint(c,place(elem),shade)
        w=lerp(la.width()-2,8+a.width(),q)+31*leap
        ux=lerp(la.centerX(),a.centerX(),q)
        uy=lerp(la.bottom()+13,523,q)-8*leap
        segment(c,ux-w/2,uy,ux+w/2,uy,blend(PURPLE,HONEY,q),lerp(6,4.6,q)+2*leap)
        if t>1162:stress_tabs(c,t,focus,True)
    elif t>=1168 and t<1380:
        with local(c,0,v):stress_tabs(c,t,focus)
    if 1152<t<1378:
        with local(c,0,v):
            with crop(c,35,162,1885,412):upper(c,t)
    if t>=1380:
        # The end of both lengths now returns to the actual live line.
        wash(c,INK,u(t,1380,1390))

def middle(c,t):
    if t<1048:
        trade(c,t)
        wide_tip(c,t)
    elif t<1140:wash(c,YOLK)
    if 1038<t<1140:suffix(c,t)
    if t>=1140:timing(c,t)
if __name__=='__main__':still(lambda c:middle(c,int(sys.argv[1])),f'nudge-{sys.argv[1]}.png')
