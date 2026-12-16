"""Two original covers for hum, an imaginary journal of sound."""
from studio import *

CW,CH=600,792
CYAN=0x70D4FC
CYAN_LIGHT=0xC0F2FB
SIGNAL=0x0052D3
PRUSSIAN=0x102663
NAVY=0x101341
FIRE=0xF95235
MANGO=0xFFC22C
RASPBERRY=0xD91435
FIREINK=0x351537
SCARLET=0xFE423A
SALMON=0xFF8477
ROSE=0xFFD8B6
AQUA=0x8BDAEE
OCEAN=0x006BB9

def crest(c,phase=0,count=42):
    '''Thin curvilinear impressions fan out from a note.'''
    for j in range(count):
        u=j/count
        phi=u*tau+.11
        openx=.77+.24*sin(phi*3+.9+phase)+.043*sin(7*phi)
        rt=1+.64*cos(phi*.92-.16)+.27*cos(3*phi+.18)
        amp=1+.095*sin(phi*6+phase)
        a=phi+amp*phase*.1
        with save(c,0,0,.79+.21*amp,a*180/pi):
            q=path([(2,-21),(42,-112,132,-214*openx,227,-200*openx),
                   (322,-187*openx,345,-102,334,-59),(319,0,226,39,158,43),
                   (100,49,56,36,2,16)],True)
            brush=linear((196,-173*openx),(219,21),[0x053085,0x001B70,0x0058DD,0x67D7FF,0xE2FBFF],
                         [0,.16,.46,.86,1])
            mark(c,q,brush)
            mark(c,[(333,-52),(326,-8,235,38,151,43),(83,47,45,34,11,18)],0xC2F3FF,1.3,.48)
            if j%2==0:
                mark(c,[(327,-44),(303,-2,217,27,162,28),(91,30,51,29,25,16)],0x2BB5FF,1.5,.75)

def corona(c,phase=0,count=19):
    '''Large red notes with a printed second tone as a shared center.'''
    for j in range(count):
        phi=j*tau/count-.24
        z=.86+.16*cos(3*phi-.3)+.09*sin(7*phi+phase)
        r=310*z
        rr=98*(.91+.22*sin(phi*5+phase))
        with save(c,0,0,1,degrees(phi)):
            q=path([(-16,-28),(66,4,126,-rr*1.17,r-100,-rr),
                    (r-19,-rr*.85,r+58,16,r-35,65),
                    (r-109,103,111,59,12,25)],True)
            shade=linear((r*.47,-120),(r*.82,42),[0x710633,0xDE182D,0xFF552F,0xFFC826,0xFFF9B2],[0,.32,.61,.82,1])
            mark(c,q,shade)
            mark(c,[(0,17),(131,57,199,82,r-37,65)],0xFFF3AE,2,.77)
            with save(c):
                c.clipPath(q,doAntiAlias=True)
                for k in range(7):
                    y=50-k*8
                    mark(c,[(35,y*.56),(143,y*1.05,r-111,y*.8,r-14,y-5-k*3.2)],0xFFC953,1.6,.56-k*.03)

def sea(c,phase=0,count=27):
    '''An oblique stack of petals winding around a central crease.'''
    for j in range(count):
        p=j/(count-1)
        alpha=mix(-.83,1.62,p)*pi
        radius=mix(355,74,p)**1.018
        k=1+.17*sin(alpha*2+phase)
        center=132*(1-p)
        with save(c,-37+102*p,32-78*p,1,degrees(alpha)):
            r=radius*k
            q=path([(-26,-6),(0,-93,53,-r*.73,r*.48,-r*.63),
                   (r*.84,-r*.56,r*1.17,-98,r*.93,-22),
                   (r*.69,38,r*.36,47,31,42),(-21,39,-27,11,-26,-6)],True)
            dark=blend(0x05134D,0x290E50,p*.6)
            grad=linear((r*.58,-r*.56),(r*.35,42),[0x011857,0x031E93,0x0C47DA,0x12AEF2,0x9FE5FF,0xE8FDFF],
                        [0,.25,.58,.77,.95,1.])
            mark(c,q,grad)
            with save(c):
                c.clipPath(q,doAntiAlias=True)
                for row in range(5):
                    a=r*.021*row
                    mark(c,[(r*.13,1-a),(r*.39,28-a,r*.91,-12-a,r*.94,-80-a)],0x96E4FD,1.32,.56-row*.085)

def glow(c,phase=0,count=20):
    '''Two tone volume made from successive rotating profiles.'''
    for j in range(count):
        phi=j*tau/count
        a=.76+.28*sin(phi*3+phase)
        d=296*a
        with save(c,105*cos(phi),105*sin(phi),1,degrees(phi)-26):
            q=path([(-114,-26),(-74,-82,32,-136,112,-114),
                    (205,-91,d+49,-74,d,8),(d-55,97,46,99,-22,73),
                    (-98,45,-128,3,-114,-26)],True)
            shade=linear((80,-111),(118,43),
              [0x800D1B,0xD8122D,0xFF5736,MANGO,0xFFF099],[0,.35,.64,.85,1.])
            mark(c,q,shade)

def cover(c,blue=True,edition=0,phase=0,paper=False):
    base=(CYAN,LIGHTBLUE,0x092F97)[edition] if blue else (0xFF9A82,0xFFB63D,0xFF5029)[edition]
    fg=(NAVY,PRUSSIAN,PAPER)[edition] if blue else (FIREINK,0x531232,0xFFFCE6)[edition]
    with save(c):
        crop(c,0,0,CW,CH)
        box(c,0,0,CW,CH,base)
        if blue:
            if edition==0:
                with save(c,352,557,1.13,-13):crest(c,phase,38)
            elif edition==1:
                with save(c,250,522,1.15,11):sea(c,phase)
            else:
                with save(c,330,561,1.27,34):sea(c,phase,24)
        else:
            if edition==0:
                with save(c,296,582,1.31,-8):glow(c,phase)
            elif edition==1:
                with save(c,238,512,1.14,8):corona(c,phase,20)
            else:
                with save(c,322,512,1.32,7):corona(c,phase,25)
        if edition==0:
            mast=title('hum',174,527,'onest',-.067)
            mast.draw(c,30,36,fg,'left','top')
            title('Journal of sound',19,550,'onest',-.021).draw(c,31,188,fg,'left')
            title('Vol. 08',22,590,'onest',-.021).draw(c,566,52,fg,'right')
        elif edition==1:
            mast=title('hum',229,551,'hankengrotesk',-.071)
            mast.draw(c,29,34,fg,'left','top')
            label=title('Sound',21,560)
            label.draw(c,562,53,fg,'right')
            title('Journal',21,560).draw(c,562,77,fg,'right')
            title('Spring 08',17,574).draw(c,562,146,fg,'right')
        else:
            mast=title('hum',211,536,'plusjakartasans',-.072)
            mast.draw(c,31,35,fg,'left','top')
            title('The sound issue',19,520).draw(c,571,51,fg,'right')
            title('Vol. 08',19,520).draw(c,571,76,fg,'right')
        if paper:
            box(c,0,0,14,CH,linear((0,0),(14,0),[(0x1B101E,.36),(0x140F27,.01), (0xFBDCC0,.11),(0x100819,.07),(0x1B101E,0)],[0,.33,.41,.59,1.]))
            box(c,0,0,CW,1.5,WHITE,a=.32)

LIGHTBLUE=0x95DCF9

def study():
    scale=.617
    s,c=page(1980,1760,scale,PAPER)
    for i in range(3):
        for j in (0,1):
            with save(c,40+655*i,50+858*j):
                cover(c,blue=bool(j),edition=i)
    export(s,D/'cache'/'editions.png')

if __name__=='__main__':study()
