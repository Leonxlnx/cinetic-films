"""Piplet’s graphic instrument. The semicircle is a voice. One dot plays it."""
from brand import *
from sources import *
def tri(c,x,y,r,i=INK,a=1.,direction=1):
    if a<.002:return
    loc(c,x,y,r*direction,0,r)
    path(c,[(-.54,-.74),(-.54,-1.03,-.27,-.88),(.83,-.18), (1.12,0,.83,.18),(-.27,.88),(-.54,1.03,-.54,.74)],0,i,a)
    c.restore()
def pause(c,x,y,r,i=INK,a=1.):
    for k in [-.47,.47]:rr(c,x+r*k-r*.2,y-r*.8,r*.4,r*1.6,r*.12,i,a)
def menu(c,t,active,slide=1.,bg=PAPER,fg=INK,col=RED,top=111,sub=True):
    if slide<.002:return
    a=slide
    opacity(c,a)
    loc(c,0,top-46*(1-a))
    signature(c,284,-1,.49,0,bg,col,fg)
    centers=[710,873,1036,1210]
    for j,s in enumerate(['Sample','Play','Arrange','Cover']):
        v=1-sat(abs(active-j))
        chips(c,s,centers[j],0,27,fg,560,.43+.57*v)
    dotx=np.interp(active,[0,1,2,3],centers)
    disc(c,dotx,27,4.4,col)
    chips(c,'95 bpm',1526,-1,26,fg,490,num=True)
    loc(c,1448,-1)
    path(c,[(-8,9),(-4,-10),(4,-10),(8,9),(-8,9)],1.9,fg,1.,True)
    line(c,0,5,10,-10,2.,fg)
    line(c,4,-3,8,-.4,3.8,fg)
    c.restore()
    disc(c,1668,-.5,31,fg)
    if t<180:tri(c,1666,-.5,13,bg)
    else:pause(c,1668,-.5,13,bg)
    if sub:
        line(c,196,63,1724,63,1.3,fg,.16)
    c.restore()
    c.restore()
def modes(c,active,y=912,fg=IVORY,alpha=1.):
    # The same three controls live under every Play view.
    if alpha<.002:return
    tabs=['Notes','Chords','Hold']
    xs=[806.,960.,1114.]
    lengths=[widths(name,29,490,-.017)[0]for name in tabs]
    for j,(name,x)in enumerate(zip(tabs,xs)):
        on=1.-sat(abs(active-j))
        chips(c,name,x,y,29,fg,490,(.50+.50*on)*alpha)
    x=np.interp(active,[0,1,2],xs)
    r=np.interp(active,[0,1,2],lengths)*.50
    line(c,x-r,y+34,x+r,y+34,3.8,RED,alpha)
def ruler(c,x0,x1,y,n,fg,i=4,fine=8,alpha=1.):
    for j in range(n+1):
        x=between(x0,x1,j/n)
        line(c,x,y,x,y+(fine*2 if j%i==0 else fine),1.8 if j%i==0 else 1.15,fg,alpha*(.8 if j%i==0 else .44))
def pair(c,x,y,txt,size=26,i=INK,a=1.):
    w=widths(txt,size,490,-.017)[0]
    cx=x-w/2
    chips(c,txt,x+18,y,size,i,490,a)
    line(c,cx-15,y-1,cx+2,y-1,2,i,a)
    chevron(c,cx-16,y-1,4,180,2,i,a)
    chevron(c,cx+3,y-1,4,0,2,i,a)
@memo(64)
def trace(n=1320,lo=0.,hi=REC_SEC):
    pk=wavepeaks(n,lo,hi)
    x=np.arange(len(pk))/(len(pk)-1)
    p=sk.Path()
    seq=np.column_stack((np.r_[x,x[::-1]],np.r_[-pk,pk[::-1]]))
    p.addPoly([sk.Point(*v)for v in seq.tolist()],True)
    return p
def ink_wave(c,x,y,w,h,i=INK,alpha=1.,lo=0.,hi=REC_SEC):
    if alpha<.01 or min(w,h)<1.e-3:return
    loc(c,x,y,w,0,h)
    c.drawPath(trace(1320,lo,hi),pen(i,alpha))
    c.restore()
def trimpos(t):
    x=START/REC_SEC*pwr(t,156,177,1.65)
    y=1.-(1.-END/REC_SEC)*pwr(t,160,179,1.7)
    return x,y
def handle(c,x,y,h,s,col=RED,active=0.,a=1.):
    if a<.005:return
    loc(c,x,y,s,0,1.)
    line(c,0,-h,0,h,4.,col,a)
    k=1+.1*active
    for pos in (-1,1):
        cy=pos*h
        loc(c,0,cy,k)
        disc(c,0,0,14,col,a)
        line(c,0,-5,0,5,2.1,PAPER,a)
        c.restore()
    c.restore()
def capture(c,t,a=1.,drawtitle=True,fg=IVORY,bg=INK,cc=RED,nav=True):
    if a<.002:return
    c.save()
    if nav:menu(c,t,pwr(t,201,218),a,bg,fg,cc)
    x0=240;x1=1680;w=x1-x0;y=533
    lo,hi=trimpos(t)
    L=x0+w*lo;U=x0+w*hi
    start=pwr(t,146,157)
    narrow=pwr(t,196,217)
    show=1-soft(t,193,206)
    h=165.
    c.save()
    # The display originates in the actual second attack, then opens both ways.
    mask(c,between(960,175,start),y-331,1570*start,735)
    if drawtitle:copy(c,'Bike bell',960,275,54,fg,490,a)
    line(c,x0,y,x1,y,2,fg,a*.26)
    ink_wave(c,x0,y,w,h,fg,a*.28)
    c.save();mask(c,L,288,U-L,488)
    rr(c,L,y-201,U-L,402,0,cc,.061*a)
    ink_wave(c,x0,y,w,h,cc,a)
    c.restore()
    for x,s,on,off in [(L,1,156,177),(U,-1,160,179)]:
        handle(c,x,y,201,s,cc,fade(t,on-3,on+2,off,off+5),a)
    ruler(c,x0,x1,763,64,fg,8,7,a*.78)
    dur=round((hi-lo)*REC_SEC*1000)
    pair(c,960,852,f'{dur} ms',34,fg,a)
    chips(c,'Trim',281,852,29,fg,490,a)
    chips(c,'One shot',1584,852,29,fg,490,a)
    if t>=180:
        d=u(t,180,180+FPS*(END-START)/.66)
        loc(c,L+(U-L)*d,0)
        line(c,0,326,0,740,2.6,IVORY,(1-d)*a)
        c.restore()
    c.restore()
    c.restore()
def arch(c,x,y,w,h,i,col=INK,r=.066,depth=0.,dot=1.,ring=0,excite=0.,symbol=None,txt=None):
    if w<.04 or h<.04:return
    c.save()
    # A thin offset shows the key seat. No drop shadow under the art.
    if depth>0:dome(c,x,y+depth,w,h+depth,col)
    dome(c,x,y,w,h,i)
    if ring>0:
        c.save();c.translate(x,y)
        c.clipPath(dome_path(w,h))
        for k in range(1,4):
            q=max(.01,ring-.14*(k-1))
            oval(c,0,0,q*w*.57,q*h*1.18,IVORY,.41*(1-q),w*.009)
        c.restore()
    if symbol:
        loc(c,x,y-h*.39,w/320)
        symbol(c)
        c.restore()
    if txt:
        tone(c,txt,x,y-h*.385,min(56,w*.16),col)
    if dot>0:disc(c,x,y+depth+(r+.055)*w+excite,r*w*dot,i)
    c.restore()
def brace(c,x1,y1,x2,y2,txt,i=INK,a=1.):
    if a<.01:return
    midx=(x1+x2)/2;midy=(y1+y2)/2
    v=pwr(a,0,1)
    line(c,x1,y1,between(x1,x2,v),between(y1,y2,v),1.5,i,a*.55)
    for x,y in [(x1,y1),(x2,y2)]:disc(c,x,y,3.7,i,a*.87)
    chips(c,txt,midx-14,midy-41,25,i,490,a)
DIMES=[(519.,719.,367.,225.),(960.,638.,311.,228.),(1401.,561.,274.,221.)]
ROW=[(509.,710.,370.,240.),(960.,710.,370.,240.),(1411.,710.,370.,240.)]
def keypos(t,j):
    x,y,w,h=DIMES[j]
    return blend((x,y,w,h),ROW[j],pwr(t,309+j*2,331,1.88))
def active_chord(t):
    active=0
    onset=331
    for f,idx in STACK:
        if f<=t:active=idx;onset=f
    return active,onset
def pitch_play(c,t,version=0,nobg=False,body_alpha=1.,transfer=False):
    idx,on=active_chord(t)
    bg=INK if version==0 else PAPER
    fg=IVORY if version==0 else INK
    if not nobg:c.clear(ink(bg))
    cc=RED
    if not nobg:menu(c,t,1,1,bg,fg,cc)
    swell=soft(t,308,329)
    if not transfer:
        # The three words arrive in order with the three settled terraced notes.
        c.save();mask(c,635,217,650,119)
        copy(c,'Bike bell',960,257-84*pwr(t,301,318),43,fg,490,1-swell)
        if t>=302:
            flat_parts(c,t,fg)
        c.restore()
    opacity(c,body_alpha)
    pos=[keypos(t,i)for i in range(3)]
    for j,(f,n) in enumerate(LEAD):
        x,y,w,h=pos[j]
        entered=lift(t,f-14,f+2)
        impact=f if t<331 else on
        velocity=flash(t,[impact],5.5)
        force=pressure(next(k for k,(f0,_)in enumerate(STACK) if f0==on)) if t>=331 else 1.
        degree=1.-velocity*.085*force
        col=[RED,BLUSH,BLUE][j]
        effect=sin(pi*sat((t-impact)/16))**1.25
        if transfer and j==0:
            entered=0.
        if entered<1 and not (transfer and j==0):
            line(c,x-w*.5,y,x+w*.5,y,1.4,fg,.26*(1-entered))
            loc(c,x,y)
            c.drawPath(dome_path(w,h),pen(fg,.27*(1-entered),1.6))
            c.restore()
        if entered>0:
            arch(c,x,y,w,entered*h*degree,col,bg,dot=0,ring=1.36*u(t,impact,impact+26))
        r=21
        flight=1-(1-u(t,f-12,f))**2
        doty=y+44+51*effect*force-24*velocity
        if t<f:doty=between(y+140,y+18,flight)
        if entered>0:disc(c,x,doty,r,col,entered)
        labely=y-h-49
        note=note_name(VOICINGS[idx][j])
        tone(c,note,x,labely,44,fg,490,.38+.62*entered)
    brace(c,732,702,778,658,'+5',fg,fade(t,241,253,301,317))
    brace(c,1145,621,1232,574,'+4',fg,fade(t,279,291,303,319))
    modes(c,swell,912,fg)
    c.restore()
def flat_parts(c,t,fg=IVORY):
    words=('Three','at','once.')
    sizes=[widths(s,65)[0]for s in words]
    x=960-(sum(sizes)+34)*.5
    for j,(s,w)in enumerate(zip(words,sizes)):
        k=lift(t,313+j*4,331+j*3,3.)
        copy(c,s,x,296,65,fg,490,k,align=0,base=318+83*(1-k))
        x+=w+17
def sample_proof(c,t):
    c.clear(ink(INK))
    if t<217:capture(c,t)
    else:pitch_play(c,t)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:sample_proof(c,f),f'app-{f}.png')
