"""The cut itself, shared by the picker, timeline, waveform and full-screen playback."""
from select_day import ORDER
from control import *
import optics

MUSIC=1284
DEVICE=1366
PREVIEW=1414
ACCEPT=1481
MATCH=1596
TRIM=1644
LOCK=1677
ROLL=1707
IN=F(167)
DROP=F(168)
END=F(184)

# Beat positions relative to entry. The burner is a deliberate eighth-note insert.
TIMES=(0,1,3,3.5,5,7,8,10,11,14,17)
OLD=(0,1.32,2.50,3.73,5.20,7.44,8.52,10.36,11.50,14.57,17.)
FENCES=tuple(F(167+b) for b in TIMES)
assert len(FENCES)==len(ORDER)+1
def clip_at(f):
    return int(np.clip(np.searchsorted(FENCES,f,side='right')-1,0,len(ORDER)-1))

@lru_cache(maxsize=8)
def contour(nbars=408):
    """Amplitude of the actual imported section, sampled by the recorder head."""
    import soundfile as sf
    with sf.SoundFile(ROOT/'proof'/'score-first.wav') as a:
        assert a.samplerate==SR
        a.seek(IN*800)
        src=a.read((END-IN)*800,dtype='float32')
    edges=np.rint(np.linspace(0,len(src),nbars+1)).astype(int)
    peak=np.array([np.sqrt(np.mean(src[u:v]**2)) for u,v in zip(edges,edges[1:])])
    return np.clip(peak/np.percentile(peak,99),.02,1)
def teardrop(p,x,y,r,a=1):
    if r<.02 or a<.002:return
    q=sk.Path().moveTo(0,-1.47)
    q.cubicTo(.48,-1.18,1.,-.51,1.,.04)
    q.cubicTo(1.,.62,.56,1.,0.,1.)
    q.cubicTo(-.56,1.,-1.,.62,-1.,.04)
    q.cubicTo(-1.,-.51,-.47,-1.18,0.,-1.47)
    with p.scope(x,y,r):
        p.c.drawPath(q,paint(0x0f5223,a))
def audio_track(p,x,y,w,h,clock,show=1):
    if show<.002:return
    r=h*.147
    p.box(x,y,w,h,r,0xc4eed0,show)
    energy=contour()
    dx=w/len(energy)
    with p.scope():
        p.clip(x,y,w,h,r)
        for j,m in enumerate(energy):
            cx=x+(j+.53)*dx
            if cx<0 or cx>1921:continue
            hh=h*(.035+.67*float(m))*show
            p.line(cx,y+(h-hh)*.5,cx,y+(h+hh)*.5,dx*.48,0x146c2e,show)
    for k in range(1,17):
        cx=x+w*k/17
        a=show*out(clock,1609+k*1.65,1625+k*1.65,2.1)
        if -40<cx<1960:teardrop(p,cx,y,h*.066*a,a)

def cut_lengths(f):
    b=[]
    for j,(orig,target) in enumerate(zip(OLD,TIMES)):
        t=ease(f,1607+1.6*j,1636+1.6*j)
        if j==2:
            # Release the cut under the finger exactly onto the beat marker.
            t=.35*ease(f,1615,1635)+.65*glide(f,1646,1677,1.56)
        b.append(lerp(orig,target,t))
    return b
def guide(p,x,y,h,opacity):
    if opacity<.002:return
    count=9
    for i in range(count):
        yp=y+h*(i+.01)/count
        p.line(x,yp,x,yp+h*.58/count,h*.012,BLUE,opacity)

def register_window(f,i,x,y,w,h):
    """Transport a chosen cell from the actual day into its editing interval.

    On the day the most recent image is first. A movie proceeds in time.
    Reverse their order behind the moving foreground of the Create sheet.
    """
    a=quint(f,1154,1168)
    b=quint(f,1162+i*.11,1182+i*.11)
    j=9-i
    oldw=309*1.062
    oldx=922+(1594+(j%5-4)*317-960)*1.062
    oldy=525+(634+(j//5-1)*317-540)*1.062
    gap=h*.03
    left=x+w*OLD[i]/17+gap*.5
    wid=w*(OLD[i+1]-OLD[i])/17-gap
    match=left+wid*.5
    cx=lerp(oldx,960+(match-960)*(.665+.335*b),a)
    cy=lerp(oldy,y+h*.5+22*(1-b),a)
    # Gain clearance at the two visible outside corners before the rows
    # reverse. Their actual crossover stays under the opaque Make panel.
    clearance=109*sin(pi*a)*(1-a)
    ww=lerp(oldw,wid*(.665+.335*b),a)-clearance
    hh=lerp(oldw,h*(1.17-.17*b),a)-clearance
    return cx,cy,ww,hh

def register_day(p,f,x,y,w,h):
    for i,k in enumerate(ORDER):
        cx,cy,ww,hh=register_window(f,i,x,y,w,h)
        a=quint(f,1154,1168)
        mark=1-ease(f,1176+i*1.85,1192+i*1.85)
        border=.065*min(ww,hh)*mark
        radius=hh*.08
        if mark>.003:p.box(*C(cx,cy,ww,hh),radius*a,WASH,mark)
        iw=ww-2*border
        ih=hh-2*border
        with p.scope():
            p.clip(*C(cx,cy,iw,ih),radius)
            photo(p,k,*C(cx,cy,iw+.65,ih))
        if mark>.003:
            left=cx-ww*.5
            top=cy-hh*.5
            s=hh*lerp(1,1.22,a)
            if not i:
                # The moving photo retains its play mark until it becomes a clip.
                xx=cx+iw*.5-.108*s
                yy=cy-ih*.5+.108*s
                p.dot(xx,yy,s*.07,0x151820,.33*mark)
                p.glyph('play_arrow',xx+s*.006,yy,s*.115,WHITE,1,a=mark)
            check(p,left+.118*s,top+.118*s,.089*s,mark)

def strip(p,f,x,y,w,h,left,right,head,showaudio=False,select=0,flight=False):
    """Units follow the measured Android strip. A track spans 17 real beats."""
    if h<2:return
    gap=h*.03
    rr=h*.081
    times=cut_lengths(f)
    clx=x+head*w/17
    registering=flight and f<1210
    if registering:register_day(p,f,x,y,w,h)
    with p.scope():
        p.clip(left,y-.49*h,right-left,2.53*h,h*.042)
        audio=out(f,1487,1516,2.3) if showaudio else 0
        if showaudio:audio_track(p,x,y+h*1.061,w,h*.66,f,audio)
        if select>.002:
            # Dashed alignment guide lives under the selected handle.
            cx=x+w*times[2]/17
            guide(p,cx,y-h*.094,h*1.93,select*.85)
        for i,k in enumerate(() if registering else ORDER):
            # One exposure per thumb until the close view reveals the timeline's repeated frames.
            l=x+w*times[i]/17+gap*.5
            width=w*(times[i+1]-times[i])/17-gap
            if l+width<left or l>right or width<=.5:continue
            enter=1.
            top=y
            with p.scope():
                p.clip(l,top,width,h,rr)
                n=max(1,round(width/(h*.808))) if w>2850 else 1
                tilew=width/n
                for j in range(n):
                    photo(p,k,l+j*tilew,top,tilew+.65,h,a=enter)
        if select>.002:
            # The blue frame grows around the actual exposure. It never replaces its content.
            l=x+w*times[1]/17+gap*.5
            width=w*(times[2]-times[1])/17-gap
            ledge=h*.326*select
            t=h*.068*select
            p.box(l-ledge,y,width+2*ledge,h,rr,BLUE,select)
            yy=y+t
            with p.scope():
                p.clip(l,yy,width,h-2*t,rr)
                n=max(2,round(width/(h*.742)))
                for j in range(n):
                    photo(p,107,l+j*width/n,yy,width/n+.6,h-2*t,a=1)
            for c in (l-ledge*.5,l+width+ledge*.5):
                p.line(c,y+h*.33,c,y+h*.68,h*.065*select,WHITE,select)
            fx=l+width+ledge*.5
            p.tap(fx,y+.5*h,f,TRIM,28,h*.244,WHITE,.19*select)
        head_in=out(f,1175,1191,2.4) if registering else 1.
        if head_in<.002:return
        lineH=h*(1.31+.71*audio)*head_in
        lineW=clamp(h*.042,4,12)
        top=y-.145*h
        p.shadow(clx-lineW*.5,top,lineW,lineH,lineW*.5,.22*head_in,6,6)
        p.line(clx,top,clx,top+lineH,lineW,INK,head_in)

def toolbar(p,f,x=960,y=892,scale=1.):
    push=motion_press(f,MUSIC,5)
    with p.scope(x,y,scale):
        for i,(icon,title) in enumerate([
            ('aspect_ratio','Resize'),('palette','Templates'),('music_note','Music'),
            ('tune','Adjust'),('format_shapes','Text')]):
            k=i-2
            enter=out(f,1176+abs(k)*3,1210+abs(k)*3)
            cx=299*k
            if enter<.002:continue
            s=push if k==0 else 0
            with p.scope(cx,(1-enter)*61,1-.045*s):
                p.box(*C(0,0,281,223),54,mix(0xeff3fa,0xd3e3fd,s),enter)
                if i==3:
                    with p.scope(0,-33):
                        p.line(-27,-17,0,-17,7,0x3c4043,enter)
                        p.dot(20,-17,12,0x3c4043,enter,7)
                        p.dot(-22,16,12,0x3c4043,enter,7)
                        p.line(-1,16,28,16,7,0x3c4043,enter)
                else:p.glyph(icon,0,-33,81,0x3c4043,int(i==2),400,enter)
                p.label(title,0,57,40,0x5f6368,500,.5,enter)
        p.tap(0,-12,f,MUSIC,5,70,BLUE,.14)

def transport(p,x,y,w,f,current=0,total=9,run=False,a=1,beat=False):
    # The elapsed value is the same one used by the animated playhead.
    if a<.002:return
    with p.scope(x,y,w/1492):
        p.glyph('pause' if run else 'play_arrow',-651,0,74,INK,1,a=a)
        p.label(f'0:{current:02} ',-4,0,45,INK,510,1,a)
        p.label(f'/ 0:{total:02}',-4,0,45,SUB,455,0,a)
        p.glyph('volume_up' if beat else 'volume_off',651,0,65,INK,1,a=a)
        if beat:p.tap(-651,0,f,ROLL,4,59,BLUE,.16*a)

def editor(p,f,under=False):
    """Wide editor view before sound. Start from the last item touched and preview the next."""
    p.clear()
    d=out(f,1164,1202,2.4)
    lift=ease(f,1241,1297)
    previeww=1504+80*lift
    previewh=previeww*9/16
    lower=390*out(f,1155,1196,2.2)
    top=lower-previewh-23*lift
    xx=960-previeww/2
    k=107
    p.picture(k,xx,top,previeww,previewh,79,ax=.59 if k==107 else .50,ay=.265 if k==107 else .045,z=1+.09*linear(f,1185,1322))
    t=clamp(.82+(f-1176)/60,.82,1.32)
    if under:t=1.32
    transport(p,960,469-23*lift,1482,f,round(t),9,f<1207,d)
    beat=t*110/60
    strip(p,f,181,552-30*lift,1561,162,165,1755,beat,under,0,True)
    toolbar(p,f,960,895-15*lift,1.00+.075*lift)

def launch(p,f):
    """On the selection accent the right edge of the maker sheet closes on the editor."""
    editor(p,f)
    if f<1199:
        edge=out(f,1174,1199,2.4)
        top=lerp(0,-1084,edge)
        p.box(0,top,1920,1081,0,WHITE)

