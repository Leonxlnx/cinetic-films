"""A D5 in the score becomes the vowel in a sentence. Its counter is the loop.
The second loop's width and the rendered waveforms come from the sound engine.
"""
from sequence import *
from geometry import center,TIRE,BIKE_Z,AXLE_Y
HOLD='Hold that note.'
H_SIZE=76
X0=215.
STEP=298.
TY=557.
@memo(None)
def phrase():
    # Keep real kerning, bearings and dot weight when the second o opens.
    s=HOLD
    weight=490
    tracking=-.035
    font,em,face=fontkey(weight)
    b=hb.Buffer();b.add_str(s);b.guess_segment_properties()
    hb.shape(face,b,{'kern':True,'liga':True})
    glyphs=font.getPaths([g.codepoint for g in b.glyph_infos])
    assert len(glyphs)==len(s) and s[-4]=='o'
    a,m,x,z=dimensions(s,weight,tracking)
    left=960-H_SIZE*(a+x)*.5
    base=540-H_SIZE*(m+z)*.5
    scale=H_SIZE/em
    u0=0.
    records=[]
    for j,(g,p) in enumerate(zip(glyphs,b.glyph_positions)):
        x=left+(u0+p.x_offset)*scale
        y=base-p.y_offset*scale
        u0+=p.x_advance+tracking*em
        if not g:continue
        bx,by,bw,bh=g.computeTightBounds()
        bounds=(x+scale*bx,y+scale*by,x+scale*bw,y+scale*bh)
        records.append((j,g,x,y,bounds))
        if j==len(s)-4:
            l,r,q,p=bounds
            hole=((l+q)*.5,(r+p)*.5,q-l,p-r)
    return scale,records,hole
def note_away(c,t):
    # The half-bar change clears the apparatus row by row. One note remains in register.
    if t<1233:
        c.save()
        reveal=sk.Path()
        for j,(lo,hi) in enumerate(((0,197),(197,484),(484,618),(618,762),(762,902),(902,1080))):
            start=[1207,1215,1208,1203,1206,1204][j]
            k=pwr(t,start,start+18,1.58)
            dx=1920*k
            reveal.addRect(rect(0 if j%2==0 else dx,lo,1920-dx,hi-lo))
        c.clipPath(reveal,doAntiAlias=False)
        session(c,t)
        c.restore()
    move=pwr(t,1207,1241,1.80)
    alpha=soft(t,1211,1233)
    x,y,w,h=mapslot(5,1)
    _,_,(tx,ty,tw,th)=phrase()
    cx,cy=curve((x,y),(1440,506),(tx+165,ty+18),(tx,ty),move)
    stretch=1.+.38*sin(pi*move)
    ww=between(w,tw,move)*stretch
    hh=between(h,th*.5,move)*stretch
    dome(c,cx,cy,ww,hh,BLUSH,1.,between(4.,.02,move))
    if alpha:
        dome(c,cx,cy-.56,ww,hh*alpha+.56,BLUSH,1.,.04,180)
        oval(c,cx,cy,(ww*.5-6.64)*alpha,(hh-6.8)*alpha,INK)
    disc(c,cx,cy+9*(1.-alpha),4.6*(1.-alpha),BLUSH)
def lippos(t):
    return pwr(t,1287,1329,1.76)
def dial(j,t):
    if j:
        # F5 spans the following two beats.
        k=pwr(t,1334,1354,1.65)
        width=2*STEP*k
        return (X0+STEP*3+width*.5,400,max(2.,width),126*k,4.1)
    _,_,(x,y,w,h)=phrase()
    k=lippos(t)
    lerp=pwr(t,1300,1344,1.63)
    width=between(w,STEP*2.50,k)
    height=between(h,126,k)
    return (between(x,X0+STEP*1.25,lerp),between(y,650,lerp),width,height,between(6.7,4.1,k))
def consonants(c,t):
    scale,records,(cx,cy,w,h)=phrase()
    x,y,width,height,_=dial(0,t)
    if t<1225 or t>=1318:return
    q=soft(t,1300,1316)
    hi=len(HOLD)-4
    for j,g,x0,y0,(l,v,r,z)in records:
        if j==hi:continue
        left=j<hi
        side=-1 if left else 1
        reach=0 if j<4 else 4 if j<9 else 7
        a=lift(t,1225+reach,1246+reach,2.1)
        if a<.002:continue
        offset=x-cx+side*((width-w)*.5)+side*22*(1.-a)
        shift=42*(1.-a)
        c.save()
        mask(c,x0+offset-12,v-3,104,z-v+7)
        loc(c,x0+offset,y0+shift,scale)
        c.drawPath(g,pen(IVORY,a*(1-q)))
        c.restore();c.restore()
@memo(2)
def soundprint(j):
    from score import stretched
    note,dur=[(74,2.5),(77,2.)][j]
    data=stretched(note,dur)[:stamp_s(dur*60/TEMPO)]
    n=630
    starts=np.int32(np.arange(n)*len(data)/n)
    val=np.maximum.reduceat(abs(data),starts)
    # A gentle square-root display law exposes diminishing parts of each grain.
    contour=np.sqrt(val/np.max(val))
    x=np.arange(len(val))/(len(val)-1)
    p=sk.Path()
    seq=np.column_stack((np.r_[x,x[::-1]],np.r_[-contour,contour[::-1]]))
    p.addPoly([sk.Point(*v)for v in seq.tolist()],True)
    return p
def surface_controls(c,t,a):
    if a<.002:return
    slide=pwr(t,1447,1491)
    menu(c,t,1+2*slide,a,INK,IVORY,RED)
    line(c,X0,856,X0+5*STEP,856,1.55,IVORY,.38*a)
    ruler(c,X0,X0+5*STEP,856,20,IVORY,4,8,a)
    for k in range(6):
        x=X0+k*STEP
        line(c,x,298,x,856,1.2,IVORY,.125*a)
    if t<1450:
        q=u(t,fr(9),fr(9,5))
        x=X0+q*STEP*5
        line(c,x,289,x,856,1.8,IVORY,.62*a*(1.-soft(t,1425,1450)))
        disc(c,x,856,8.35,IVORY,a*(1.-soft(t,1425,1450)))
    modes(c,2.,946,IVORY,a)
def inside(c,j,t,pose,growth,col,a):
    x,y,w,h,s=pose
    wheeling=soft(t,1450,1519)
    shrink=1.-wheeling
    if a<.005 or w<2 or h<2:return
    c.save()
    mask(c,x-w*.5+4,y-h*.5+5,w-8,h-10,min(w,h)*.5)
    loc(c,x-w*.5+16,y,max(1.,w-32),0,h*.38)
    c.drawPath(soundprint(j),pen(col,.91*a*shrink))
    c.restore()
    c.restore()
    # Vertical measurement brackets transfer the exact selected durations.
    for side in (-1,1):
        cx=x+w*.5*side
        v=51*a
        line(c,cx,y-v,cx,y+v,2.55,col,.96*a)
        for k in (-1,1):disc(c,cx,y+k*v,6.6,col,a)
    if t<1447:
        q=soft(t,1309+j*31,1337+j*29)
        q*=1.-soft(t,1424,1447)
        tone(c,['D5','F5'][j],x-w/2+21,y-h/2-46,41,IVORY,490,q)
        chips(c,['2.5 beats','2 beats'][j],x+w/2-58,y-h/2-46,29,IVORY,490,.82*q)
def wheeltarget(j):
    x,y=center(j)
    w=2*TIRE*BIKE_Z
    return (x,y,w,w,20.)
def form_pose(j,t):
    x,y,w,h,s=dial(j,t)
    if t<1439:return x,y,w,max(1.,h),s
    q=pwr(t,1441+j*8,1521+j*6,1.81)
    tx,ty,tw,th,ts=wheeltarget(j)
    # The high voice drops by the larger interval. Both rings touch the ground together.
    cast=lift(t,1474+j*9,1537,2.2)
    xx=between(x,tx,q)
    yy=between(y,ty,cast)-sin(q*pi)*(96 if j==0 else 34)
    return xx,yy,between(w,tw,q),between(h,th,q),between(s,ts,q)
def holdform(c,t,j):
    col=(BLUSH,0x5577ff)[j]
    form=form_pose(j,t)
    x,y,w,h,s=form
    shape=soft(t,1334,1347)if j else 1.
    if shape<=0 or h<=0:return
    pulse=flash(t,[when(9,j*3)],6.8)
    squeeze=1.-pulse*.125
    width=max(1.,w-s)
    hh=max(1.,h*squeeze-s)
    rr(c,x-width*.5,y-hh*.5,width,hh,hh*.5,col,shape,s)
    body=fade(t,1307+j*31,1330+j*30,1438+j*4,1484+j*5)
    inside(c,j,t,form,lippos(t),col,body)
def hold(c,t):
    c.clear(ink(INK))
    if t<1241:note_away(c,t)
    else:
        surface_controls(c,t,fade(t,1308,1339,1454,1506))
        holdform(c,t,0)
        if t>=1334:holdform(c,t,1)
    if t<1318:consonants(c,t)
def legato(c,t):
    if t<1207:score_pass(c,t)
    else:hold(c,t)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:legato(c,f),f'hold-{f}.png')
