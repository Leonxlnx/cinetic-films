"""Movement IV. A keyword and a saved phrase."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from memory import *
from positions import KEYS


EDIT=Place(262,201,1.86)
KEY=Place(-1499,-585,4.52)
SAVE=Place(-1968,-1402,4.52)


def key_count(t):
    return sum(t>=j for j in KEYS[0])


def editor_content(t):
    # The author enters a template in a private collection, not an automatically sent email.
    body=SNIPPET[:min(len(SNIPPET),int(8+phase(t,1295,1333)*len(SNIPPET)))]
    name=BAND[:int(release(t,1334,1350,1.25)*len(BAND))]
    keyword="ggg"[:key_count(t)]
    focus="body" if t<1335 else ("name" if t<1356 else "keyword")
    return body,name,keyword,focus


def slogan(t):
    return words("with a three-letter keyword.",110,960,103,REGULAR,1660)


def title(c,t):
    q=slogan(t)
    for j,key in enumerate(("with a","three-letter","keyword.")):
        a=q.part(key)
        color0=RED if j==1 else WHITE
        reveal(c,a,t,1295+4*j,1316+4*j,color0,1,1.17,-.1)


def field_only(c,p,keyword):
    p.enter(c)
    ui(c,"Keyword",11.45,387.74,239,WHITE,UI,.61)
    input_field(c,387,260,307,32,1)
    x=text_run(c,keyword,399,281.10,13.79,UI_TEXT)
    caret(c,x+1.17,276,13.9,1.47,1)
    c.restore()


def save_corner(c,t):
    hit=math.sin(PI*phase(t,1488,1509))**2
    snippet(c,SAVE,save=hit)


def editorial(c,t,p):
    body,name,key,focus=editor_content(t)
    if t<1357:
        snippet(c,EDIT,body,name,key,focus)
        title(c,t)
        return
    if t<1451:
        s=spine(t,1357,1395,.46)
        if p=="A":
            # Use two exact framings. All query and form geometry remain vector.
            if t<1379:
                snippet(c,EDIT,body,name,key,focus)
                title(c,t)
            else:
                snippet(c,KEY,body,name,key,focus)
        else:
            # Isolate the real field, opening room for the line above.
            q=EDIT.between(KEY,s)
            if t<1389:
                shift=spine(t,1357,1389,.55)
                c.save()
                clip(c,0,EDIT.y+shift*424,W,H-shift*457)
                snippet(c,EDIT,body,name,key,"body",key_alpha=0)
                c.restore()
            if s>.01:field_only(c,q,key)
            c.save()
            c.translate(0,158*s)
            title(c,t)
            c.restore()
        return
    if t<1509:
        if p=="A":
            s=spine(t,1452,1490,.56)
            q=KEY.between(SAVE,s)
            hit=math.sin(PI*phase(t,1488,1509))**2
            snippet(c,q,save=hit)
        else:save_corner(c,t)


FORM=Place(287,189,1.793)
BOX=Place(960-540.5*4.52,662-276*4.52,4.52)
BUTTON=Place(960-669.5*5.96,662-449*5.96,5.96)


def announced(c,t,variant="C"):
    if variant=="C" or t<1450:
        q=slogan(t)
        p=spine(t,1358,1393,.53)
        q=q.moved(0,164*p)
        if t>=1487:
            s=push(t,1488,1508,2.4)
            c.save()
            clip(c,0,161,W,361)
            q.draw(c,WHITE,dy=-186*s)
            c.restore()
            return
        q.part("with a").draw(c)
        q.part("three-letter").draw(c,color(RED,WHITE,smooth(t,1441,1467)))
        q.part("keyword.").draw(c)
    else:
        p=spine(t,1450,1476,.58)
        c.save()
        clip(c,0,160,W,377)
        if p<1:
            q=slogan(t).moved(0,164-202*p)
            q.part("with a").draw(c)
            q.part("three-letter").draw(c,RED)
            q.part("keyword.").draw(c)
        if p>0:
            q=words("Let Clipboard History",126,960,267,TITLE,1618)
            q.draw(c,WHITE,dy=218*(1-p))
        c.restore()


def shift(c,t):
    # Re-cut only these two control outlines. The keyword keeps its actual width and tracking.
    p=spine(t,1445,1476,.48,2.74,2.8)
    if p<=.001:
        return field_only(c,BOX,"ggg")
    hit=math.sin(PI*phase(t,1490,1506))**2
    k=BOX.k
    k1=BUTTON.k
    w=mix(k*307,144*k1,p)
    h=mix(k*32,35*k1,p)
    l,r=960-w/2,960+w/2
    y=662-h/2
    radius=mix(k*11.5,k1*17.5,p)
    rect(c,l,y,r,y+h,ink(WHITE,.058-.028*p+.2*hit),radius)
    sw=mix(k,k1*.87,p)
    rect(c,l+sw*.5*(1-p),y+sw*.5*(1-p),r-sw*.5*(1-p),y+h-sw*.5*(1-p),
         ink(WHITE,.93-.8*p+.31*hit,sw),radius-.3*k*(1-p))
    if p<1:
        BOX.enter(c)
        c.save()
        clip(c,369,217,694,254)
        ui(c,"Keyword",11.45,387.74,239-48*p,WHITE,UI,.61)
        c.restore()
        c.restore()
        c.save()
        clip(c,l+4,y+4,r-4,y+h-4,radius-4)
        BOX.enter(c)
        clear=spine(t,1448,1459,.60,2.1,2.1)
        x=text_run(c,"ggg",399+23*p,281.10-38*clear,13.79,UI_TEXT)
        caret(c,x+1.17,276-38*clear,13.9,1.47,1-smooth(t,1448,1456))
        c.restore()
        c.restore()
    if p>.001:
        c.save()
        clip(c,l+4,y+4,r-4,y+h-4,radius-4)
        BUTTON.enter(c)
        c.translate(0,42*(1-p))
        ui(c,"Save Snippet",12.23,611.79,449,WHITE,UI_TEXT)
        key(c,703,449,"cmd")
        key(c,723,449,"return")
        c.restore()
        c.restore()


def detach(c,t,p):
    body,name,value,focus=editor_content(t)
    if t<1357:
        snippet(c,FORM,body,name,value,focus)
        title(c,t)
        return
    move=spine(t,1358,1393,.47)
    if p=="anchor-fold":
        if t<1379:
            from aperture import withdrawal
            withdrawal(c,t)
    elif t<1384:
        # The original field can be lifted only once. There is no copy below it.
        left,top=FORM.point(387,222)
        right,bottom=FORM.point(694,293)
        trim=spine(t,1357,1384,.54)
        x=FORM.x+FORM.k*750*trim
        c.save()
        c.clipPath(path([(0,H+80),(0,top-577+1100*trim),(W,top-920+1640*trim),(W,H+80)]),
                   skia.ClipOp.kIntersect,True)
        clip(c,-1,-1,W+1,1082-384*trim)
        snippet(c,FORM,body,name,value,focus,isolate_key=True)
        c.restore()
    if "-" in p:
        from keymotion import keys_in
        return keys_in(c,t,move,value,p)
    if t<1445:
        field_only(c,FORM.between(BOX,move),value)
    else:shift(c,t)
    announced(c,t,p)


def assignment(c,t,p="C"):
    if t<1295:memory(c,t)
    else:
        c.clear(argb(BLACK))
        if p in ("A","B"):editorial(c,t,p)
        else:detach(c,t,p)
