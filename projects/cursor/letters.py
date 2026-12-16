"""Contour studies for the two letters with square terminals and the double bowl.
Coordinates are local outline points read from IBM Plex Mono Regular and Onest
460, measured in thousandths with y positive upwards. Both faces are OFL 1.1.
This is animated lettering. There is no output font.
"""
from ink import *

def shoulders(c,key,a,b,w,x,y,col,opacity,x0=128.,x1=158.):
    # Both feet retract in their own plane. Resampling just by arc length
    # would send a corner of the foot around the contour to the ascender.
    sx=lerp(x0,x1,w)/1000.
    t=x1*w/(1000.*sx)
    xleft,ybottom,xright,ytop=b.ink
    pt=(xleft-b.x)*1000.
    rt=(xright-b.x)*1000.
    top=-ytop*1000.
    if key=='i':
        # The global ink box includes the dot.
        pt,rt,top=65.,161.,527.
        s0,s1,cap_l,foot_r,cap_h=292.,372.,106.,546.,516.
    else:
        top=-ybottom*1000.
        s0,s1,cap_l,foot_r,cap_h=260.,340.,80.,520.,740.
    L=lerp(s0,pt,t)
    R=lerp(s1,rt,t)
    H=lerp(cap_h,top,t)
    A=L-(s0-cap_l)*(1.-smooth(t,.0,.82))
    B=L-(s0-cap_l)*(1.-smooth(t,.12,.92))
    C=R+(foot_r-s1)*(1.-smooth(t,.07,.87))
    foot=lerp(68.,92.,t)
    cap=lerp(68.,92.,t)
    p=polygon(((A,H),(R,H),(R,foot),(C,foot),(C,0.),(B,0.),
               (B,foot),(L,foot),(L,H-cap),(A,H-cap)))
    paint(c,p,x,y,col,opacity,-sx,sx)
    if key=='i':
        # Bring the two vertical sides of the dot in before their length
        # closes. Keep its axis above the center of the stem.
        C=lerp(332.,112.4,t)
        D=lerp(689.,662.4,t)
        wd=lerp(63.,63.4,t)
        ht=lerp(59.,62.6,t)
        d=lerp(8.,0.,t)
        B=lerp(35.,27.5,t)
        V=lerp(30.,27.5,t)
        Q=lerp(49.,45.5,t)
        p=sk.Path().moveTo(C,D-ht)
        p.quadTo(C-B,D-ht,C-Q,D-ht+lerp(15.,18.,t))
        p.quadTo(C-wd,D-V,C-wd,D-d)
        p.lineTo(C-wd,D+d)
        p.quadTo(C-wd,D+V,C-Q,D+ht-lerp(15.,18.,t))
        p.quadTo(C-B,D+ht,C,D+ht)
        p.quadTo(C+B,D+ht,C+Q,D+ht-lerp(15.,18.,t))
        p.quadTo(C+wd,D+V,C+wd,D+d)
        p.lineTo(C+wd,D-d)
        p.quadTo(C+wd,D-V,C+Q,D-ht+lerp(15.,18.,t))
        p.quadTo(C+B,D-ht,C,D-ht)
        paint(c,p.close(),x,y,col,opacity,-sx,sx)

UPPER=(
"""M297 528 Q355 528 399 507 Q423 496 440 481 Q468 457 483 424 Q498 391 498 350
Q498 311 484 278 Q469 245 443 222 Q417 198 379 185 Q342 172 297 172
Q284 172 272 173 Q260 174 248 176 Q221 182 198 192 Q150 213 123 254
Q97 295 97 350 Q97 389 111 422 Q125 455 152 479 Q178 502 215 515
Q252 528 297 528 Z
M297 234 Q357 234 386 262 Q414 290 414 336 Q414 343 414 350 Q414 358 414 365
Q414 411 386 439 Q357 466 297 466 Q237 466 209 439 Q181 411 181 365
Q181 357 181 350 Q181 343 181 336 Q181 290 209 262 Q237 234 297 234 Z""",
"""M281 533 Q328 533 373 517 Q418 500 448 464 Q469 445 485 415 Q499 361 499 270
Q499 176 482 133 Q467 106 447 76 Q430 46 402 28 Q374 10 342 2 Q310 -6 276 -6
Q236 -6 203 3 Q170 12 145 30 Q93 65 69 126 Q45 186 45 261 Q45 299 51 334
Q57 369 70 399 Q95 461 148 497 Q200 533 281 533 Z
M292 79 Q343 79 378 105 Q412 130 430 173 Q448 216 448 266 Q448 318 431 359
Q413 400 379 424 Q344 448 292 448 Q236 448 203 422 Q170 397 155 355
Q141 313 141 263 Q141 210 156 169 Q171 127 205 103 Q238 79 292 79 Z""")
EAR=(
"""M399 500 L399 516 Q399 546 413 566 Q427 586 461 586 L556 586 L556 516 L440 516 L440 459 Z""",
"""M448 464 L453 527 Q453 527 453 527 Q453 527 453 527 L544 527 L544 440 L447 440 L447 420 Z""")
LOWER=(
"""M561 -59 Q561 -98 545 -127 Q529 -156 496 -175 Q431 -212 301 -212 Q176 -212 122 -179
Q94 -162 81 -139 Q67 -116 67 -84 L143 -65 Q143 -99 170 -124 Q197 -148 260 -148
Q280 -148 299 -148 Q318 -148 338 -148 Q408 -148 447 -127 Q486 -105 486 -63 Z""",
"""M544 17 Q544 -62 517 -119 Q491 -176 437 -207 Q383 -238 299 -238 Q243 -238 196 -220
Q149 -203 116 -167 Q83 -131 72 -74 L171 -74 Q178 -102 199 -119 Q220 -137 247 -144
Q275 -151 303 -151 Q355 -151 387 -130 Q419 -109 433 -73 Q447 -36 447 10 Z""")
NECK=(
"""M561 -66 Q561 4 516 42 Q471 79 371 79 L257 79 Q220 79 197 87 Q174 94 174 117
Q174 130 181 140 Q188 150 199 158 Q210 165 223 170 Q236 174 248 176
L248 184 L198 200 L198 188 Q158 178 131 158 Q105 138 105 98 Q105 72 117 55
Q129 38 151 27 L151 15 Q111 4 89 -19 Q67 -42 67 -90 L143 -70 Q143 -16 195 5
L374 5 Q436 5 461 -14 Q486 -32 486 -69 Z""",
"""M544 10 Q544 44 516 64 Q476 93 380 93 L257 93 Q220 93 197 96 Q174 99 174 106
Q174 110 181 113 Q188 118 199 122 Q210 125 223 129 Q236 131 248 132
L248 140 L198 148 L198 136 Q158 130 131 124 Q105 118 105 92 Q105 72 117 60
Q129 43 151 29 L151 15 Q113 4 94 -16 Q72 -39 72 -80 L171 -79 Q171 -16 225 5
L374 5 Q424 5 433 5 Q447 5 447 4 Z""")
@memo(None)
def tables(pair):
    def source(seq):
        parts=re.findall(r'[MLQZ]|-?[0-9.]+',seq)
        cmds=[]
        while parts:
            v=parts.pop(0)
            n=dict(M=2,L=2,Q=4,Z=0)[v]
            cmds.append((v,tuple(map(float,parts[:n]))))
            del parts[:n]
        return cmds
    s0,s1=map(source,pair)
    assert [v for v,a in s0]==[v for v,a in s1]
    return tuple((v,a,b) for (v,a),(_,b) in zip(s0,s1))
def path_between(pair,t):
    p=sk.Path()
    p.setFillType(sk.PathFillType.kEvenOdd)
    methods={'M':p.moveTo,'L':p.lineTo,'Q':p.quadTo,'Z':p.close}
    for cmd,a,b in tables(pair):methods[cmd](*(lerp(k,j,t) for k,j in zip(a,b)))
    return p
def open_bowl(c,w,x,y,col,a,x0=128.,x1=158.):
    size=lerp(x0,x1,w)
    t=x1*w/size
    brush=pig(col,a)
    c.save()
    c.translate(x,y)
    c.scale(size/1000.,-size/1000.)
    # Release the aperture of the lower loop in the direction of reading.
    if t<.60:
        front=lerp(41.,536.,smooth(t,.26,.491))
        c.save()
        tip=sk.Path().moveTo(620.,-122.).lineTo(front+15.,-122.)
        tip.lineTo(front+21.,-55.).quadTo(front-22.,36.,front+14.,121.)
        tip.lineTo(front+38.,225.).lineTo(620.,225.).close()
        c.clipPath(tip,doAntiAlias=True)
        c.drawPath(path_between(NECK,t),brush)
        c.restore()
    # The right stem grows out of the heel of the lower loop before
    # the connection on the left disappears, protecting the silhouette.
    rise=smooth(t,.056,.299)
    if rise>0.:
        xa,xb=lerp(561.,544.,t),lerp(486.,447.,t)
        ya,yb=lerp(-59.,17.,t)-4.,lerp(-63.,10.,t)-4.
        y2=lerp(ya,525.,rise)
        lift=min(40.,(y2-ya)*.74)*(1.-rise**10)
        middle=(xa+xb)*.5
        stem=sk.Path().moveTo(xa,ya).lineTo(xa,y2-lift)
        stem.quadTo(xa,y2,middle,y2).quadTo(xb,y2,xb,y2-lift)
        stem.lineTo(xb,yb).close()
        c.drawPath(stem,brush)
        if y2>347.:
            ridge=lerp(426.,450.,t)
            bridge=polygon(((ridge,318.),(xb+15.,318.),(xb+15.,y2-2.),(ridge,min(493.,y2-8.))))
            c.drawPath(bridge,brush)
    for pair in (LOWER,UPPER,EAR):
        c.drawPath(path_between(pair,t),brush)
    c.restore()
