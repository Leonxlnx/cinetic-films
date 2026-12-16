"""Spotify mobile UI reconstructions, composed from a single set of measurements."""
from ui import *
WID=390
HGT=844
# Artist names, recording titles and publisher tempos. Keys are measured estimates,
# not readouts from accounts. The covers and playlist are original to this study.
TRACK={
    'pool':('Pool','KV',129,'8A','2:15',0x85eefe),
    'arena':('Arena','KV',128,'9A','1:48',0x94d8ff),
    'jam':('Jam','KV',100,'','2:36',0),
    'breath':('Breath','KV',126,'','2:03',0),
}
PLAYLIST='Night Swim'
def bg(c,k=INK):
    c.clear(rgba(k))
def player_controls(c,record,elapsed,mixed=0.,check=0.,playing=True,spin=0.,a=1.,pulse=1.,actionscale=1.,bar_tint=WHITE,metadata=True,transport=True):
    """Measured Now Playing positions. The title baseline is y=-3 in this component."""
    title,artist,_,_,clock,_=TRACK[record]
    total=sum(int(t)*v for t,v in zip(clock.split(':'),(60,1)))
    if metadata:
        art(c,record,24,-24,48,4.7,a)
        label(c,title,84,-2.4,23.5,WHITE,TITLE,a,track=-.035)
        label(c,artist,84,17.6,16.3,0xeaeaea,BODY,a)
        mark(c,350,0,29*pulse,check,a)
    head=24+342*clamp(elapsed/total)
    box(c,24,55.25,342,3.8,WHITE,.38*a,1.9)
    box(c,24,55.25,head-24,3.8,bar_tint,a,1.9)
    dot(c,head,57.15,5.75,bar_tint,a)
    label(c,shuffle_time(elapsed),24,75,11.3,WHITE,BODY,a*.89)
    label(c,'-'+shuffle_time(total-int(elapsed)),366,75,11.3,WHITE,BODY,a*.89,1.)
    glyph(c,'shuffle',36,125,23.6,WHITE,a)
    skip(c,111,125,22.7,WHITE,a,True)
    with about(c,195,125,actionscale if transport else 1.):
        if not transport:pass
        elif mixed>0:mixplay(c,195,125,78,mixed,playing,spin,a)
        else:
            dot(c,195,125,36.3,WHITE,a)
            if playing:pause(c,195,125,22.5,0,a)
            else:triangle(c,195.6,125,23.,0,a)
    skip(c,279,125,22.7,WHITE,a)
    glyph(c,'repeat',354,125,24,WHITE,a)
    glyph(c,'devices',34.5,189,20,WHITE,a)
    glyph(c,'share',315,189,20,WHITE,a)
    glyph(c,'queue',357,189,20,WHITE,a)
def paint_canvas(c,record,scale=1.,dy=0.,dx=0.,shade=1.,a=1.,image=None):
    if image is None:image=src(record+'_wide.jpg')
    w,h=1920*scale,1080*scale
    photo(c,image,960-w/2+dx,540-h/2+dy,w,h,a)
    box(c,0,0,1920,1080,linear((0,220),(0,1060),[(0x030615,0.),(0x020817,.25),(0x040712,.7),(0x050511,.91)],[0,.35,.72,1]),shade*a)
def player(c,record='arena',elapsed=18.,mixed=1.,check=1.,spin=0.,scale=1.0,amount=1.,image=None):
    bg(c,0)
    paint_canvas(c,record,scale=scale,dy=-42*(scale-1),image=image)
    with stage(c,195,0,2.1,960,619):
        player_controls(c,record,elapsed,mixed,check,spin=spin,a=amount)
def row(c,n,y,mixed=1.,edit=0.,a=1.,x=0,mode='plain',playing=0.,dy=0.,icons=True,selected=0.,t=0,extra_width=0.,icon_opacity=1.):
    title,artist,bpm,key,time,k=TRACK[n]
    m=1. if mode=='songs' else 0
    px=16+x+edit*28
    art(c,n,px,y-24,48,4,a)
    if edit:
        glyph(c,'minus',24+x,y,18,0x939393,a*edit)
        glyph(c,'edit',366+x,y,16,0x939393,a*edit)
    if icons and edit<1:
        glyph(c,'more',363+x,y,19,GRAY,a*(1.-edit)*icon_opacity)
    if m:mark(c,326+x,y,23,selected,a,GRAY)
    namex=px+60+18*playing
    if playing>0:
        for i in range(3):
            amp=(4.8+3.1*sin(t*.252+i*2.9)+1.4*cos(t*.19+i*2.6))*playing
            box(c,px+60+i*4,y-2-amp,2.4,amp,GREEN,a,.4)
    label(c,title,namex,y-3.1,16.65,mix(WHITE,GREEN,playing),BODY,a)
    label(c,artist,px+60,y+14.9,13.4,GRAY,BODY,a)
    if mixed and key:
        ex=341+x+extra_width
        label(c,f'{bpm} bpm',ex,y-3,13.12,WHITE,BODY,a*mixed,1.)
        label(c,time,ex,y+14.9,12.9,GRAY,BODY,a*mixed,1.)
        ax=ex-measure(time,12.9)-16.
        box(c,ax-11.45,y+3.2,22.9,13.8,k,a*mixed,3.5)
        centered(c,key,ax,y+10.2,10.45,0x090909,550,a*mixed)
def transition_row(c,y,mixed=1.,edit=0.,name='Auto',a=1.,press=1.,x=0):
    a*=mixed
    with save(c):
        c.translate(x+28*edit,y);c.scale(1,mixed)
        line(c,40,-24,40,24,0x3c3c3c,1.85,a*.77)
        width=lerp(81,80,edit)
        with about(c,63,0,press):
            box(c,24,-16,width,32,mix(PILL,0x353535,edit),a,7.2)
            glyph(c,'autostar' if name=='Auto' else 'bars',40+4*edit,0,16,GREEN if name=='Auto' else GRAY,a)
            label(c,name,55+4*edit,4.65,13.2,WHITE,BODY,a)
            if edit<1:chevron(c,94.1,0,6.6,GRAY,a*(1.-edit),sw=1.5)
def pill(c,x,y,icon,title,w,active=0.,a=1.,press=1.,light=0.):
    with about(c,x+w*.5,y,press):
        if active>0:
            with save(c):
                p=ink(WHITE,.28*active*a)
                p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,4.,True))
                c.drawRoundRect(R(x+1.5,y-15.,w-3,30),15.,15.,p)
        box(c,x,y-16.2,w,32.4,0x2a2a2a,a,16.2)
        if active>0:
            # The brushed silver edge in the source is specific to the selected Mix pill.
            silver=linear((x,y),(x+w,y),[0x333333,0xe0e0e0,0x747474,0xf9f9f9,0x797979,0x494949],[0,.16,.34,.54,.79,1])
            box(c,x+2,y-14.4,w-4,28.8,silver,a*active,14.4,2.5)
            if light>0:
                x0=x-10+light*(w+20)
                spec=linear((x0-18,y+3),(x0+18,y-3),[(WHITE,0),(WHITE,1),(WHITE,0)])
                box(c,x+2,y-14.4,w-4,28.8,spec,a*active,14.4,2.8)
        glyph(c,icon,x+19.,y-.08,17,WHITE,a)
        label(c,title,x+33.,y+4.4,13.25,WHITE,TITLE,a)
def playlist_tools(c,y,mixed=0.,a=1.,spin=0.,play=False,click=1.,shine=0.,turn=1.,edit_click=1.,first='arena'):
    box(c,16,y-20,32,40,0x151515,a,7)
    box(c,15.9,y-20,32.2,40,GRAY,a,7,1.96)
    # The thumbnail stays within its fixed portrait preview outline.
    with save(c):
        c.clipRRect(sk.RRect.MakeRectXY(R(17,y-18.7,30,37.4),6.,6.),doAntiAlias=True)
        art(c,first,11,y-20,40,0.,a)
    glyph(c,'download',92,y,24,GRAY,a)
    glyph(c,'share',147,y,24,GRAY,a)
    glyph(c,'more',202,y,21,GRAY,a)
    glyph(c,'shuffle',294,y,24,GRAY,a)
    mixplay(c,350,y,48*turn,mixed,play,spin,a)
    pill(c,16,y+56,'plus','Add',77.6,a=a)
    pill(c,99.6,y+56,'mix','Mix',80,mixed,a,click,shine)
    pill(c,185.6,y+56,'edit','Edit',78,a=a,press=edit_click)
    pill(c,269.6,y+56,'sort','Sort',80,a=a)
def owner(c,y,mixed=0.,a=1.,name='Sol'):
    dot(c,50.5,y,12,0xff884e,a)
    centered(c,'S',50.5,y,11.2,0x43192a,550,a)
    dot(c,28.5,y,13.2,0x141414,a)
    dot(c,28.5,y,12,0x303030,a)
    plus(c,28.5,y,5.3,WHITE,a,1.15)
    # Keep one physical copy of the listener's name as the prefix docks before it.
    prefix='Mixed by'
    advance=measure(prefix+' ',13.4,TITLE)
    dx=advance*out(0.,.66,mixed,1.42)
    label(c,name,70+dx,y+4.7,13.4,WHITE,TITLE,a)
    label(c,prefix,70,y+4.7,13.4,WHITE,TITLE,a*smooth(.625,.85,mixed))
def playlist(c,mixed=1.,spin=15.,press=1.,activity=1.,shine=.0):
    bg(c)
    with stage(c,195,16,3.54,960,540,-1.4,-7.,4.):
        box(c,-350,-350,1100,340,linear((0,-290),(0,-10),[0x114673,0x102234,INK]))
        label(c,PLAYLIST,16,-94,23.2,WHITE,TITLE,track=-.038)
        owner(c,-68,mixed)
        label(c,'Private • 4m',16,-34,13,GRAY)
        playlist_tools(c,0,mixed,spin=spin,click=press,shine=shine)
        row(c,'arena',116,mixed)
        if mixed>0:transition_row(c,172,mixed)
        row(c,'pool',180+48*mixed,mixed)
@lru_cache(maxsize=1)
def waves():
    return json.loads((H/'media/waves.json').read_text())
@lru_cache(maxsize=16)
def wavepath(name,w=270.,h=51.):
    data=waves()[name]['amp']
    sample=np.asarray(data,dtype=np.float32).reshape(-1,4)
    arr=sample.max(1)*.86+sample.mean(1)*.14
    n=len(arr)
    xx=np.linspace(-w*.75,w*.75,n)
    # Filled min/max trace sampled from the actual vocals, rhythm and release.
    pts=[(x,float(-h*y)) for x,y in zip(xx,arr)]
    pts.extend((x,float(h*y)) for x,y in zip(xx[::-1],arr[::-1]))
    return path(pts,True)
def trace(c,n,x,y,k=GRAY,a=1.,w=270.,h=51.):
    with save(c):
        c.translate(x,y)
        c.drawPath(wavepath(n,w,h),ink(k,a))
def mixer_header(c,record,y,a=1.,x=0):
    title,artist,bpm,key,time,k=TRACK[record]
    art(c,record,16+x,y-24,48,4,a)
    label(c,title,76+x,y-3,16.5,WHITE,BODY,a)
    label(c,artist,76+x,y+15,13,GRAY,BODY,a)
    ex=374+x
    label(c,f'{bpm} bpm',ex,y-3,13.12,WHITE,BODY,a,1.)
    label(c,time,ex,y+14.9,12.9,GRAY,BODY,a,1.)
    ax=ex-measure(time,12.9)-16.
    box(c,ax-11.45,y+3.2,22.9,13.8,k,a,3.5)
    centered(c,key,ax,y+10.2,10.45,0x090909,550,a)
@lru_cache(maxsize=32)
def curves(q,rise,d):
    def curve(i,j,t):
        x=60+t*d
        # The Rise preset has retiring yellow and cyan knees and a purple filter curve.
        if rise:
            if j==0:
                v=smooth(.92,1.,t) if i==0 else 1.-smooth(.0,.08,t)
            elif j==1:
                v=.10+.78*smooth(.93,.994,t) if i==0 else .9-.82*smooth(.94,1.,t)
            elif j==2:
                v=1.-t**6.2 if i==0 else 1.-t*t*(2.85-1.85*t)
        else:v=t if i==0 else 1.-t
        if j==0:v=lerp(t if i==0 else 1.-t,v,q)
        h=127.; y=v*h-137+148*i
        return (x,y)
    return [(path([curve(i,j,r*.005) for r in range(201)]),k,1. if j==0 else q) for i in (0,1)
            for j,k in enumerate([0x67d2fc,0xffc72a,0xff9af5] if rise else [0x67d2fc])]
def mix_curves(c,q=1.,a=1.,rise=True,d=270):
    if a<=0:return
    for pts,col,mix_alpha in curves(round(clamp(q),3),rise,d):
        c.drawPath(pts,ink(col,a*mix_alpha,1.25))
def mixer_wave(c,p=-1.,dx=(0,0),prog=1.,rise=True,a=1.,hit=1.,curve_op=1.,temporal=1.,controls=True,head=True):
    # The blend handles on the press screen span 270 of 390 design points.
    box(c,60,-152,270,308,0x343434,a,11.5)
    for i in [1,2,3]:
        x=60+i*67.5
        box(c,x-1.,-152,2.3,308,0x3d3d3d,a)
    for i,n in enumerate(['Pool','Arena']):
        y=-73.5+148*i
        x=195+dx[i]
        trace(c,n,x,y,0x343434,a)
        with save(c):
            left=60 if i==1 else -100
            right=330 if i==0 else 500
            c.clipRect(R(left,-144,right-left,288))
            trace(c,n,x,y,0xb6b6b6,a)
            if p>=0:
                c.clipRect(R(-100,-144,160+p*270,288))
                trace(c,n,x,y,0xe2e2e2,a)
    mix_curves(c,prog,a*curve_op,rise)
    if p>=0 and head:
        x=60+270*p
        line(c,x,-149,x,149,WHITE,1.9,a)
    if not controls:return
    wave_controls(c,p,a,hit)
def wave_controls(c,p,a=1.,hit=1.):
    with about(c,195,0,hit):
        box(c,170.8,-16.3,48.4,32.6,0x222222,a,16.3)
        if p<0 or p>=1:triangle(c,195.8,0,14.4,WHITE,a)
        else:pause(c,195,0,13,WHITE,a)
    bar_count(c,a)
def bar_count(c,a=1.):
    box(c,159,141,72,30,0x414141,a,7)
    box(c,159,141,72,30,0x161616,a,7,1.)
    label(c,'4 bars',171,161,13.6,WHITE,LABEL,a)
    chevron(c,220,157,6,WHITE,a,90,1.21)
def mixer_options(c,y,rise=1.,a=1.,touch=1.,auto=None):
    box(c,16,y,358,60,0x666666,a,7,1.)
    # Small callout edge on the settings group in Spotify's Rise press view.
    box(c,53.35,y+58.9,17.3,2.1,SURFACE,a)
    poly(c,[(53.2,y+60),(62,y+66.),(70.8,y+60.)],0x666666,a,1.)
    options=[('Volume','Overlap',0x67d2fc),('EQ','End bass swap',0xffc72a),('Effects','Low pass…',0xff9af5)]
    initial=['Crossfade','None','None']
    for i,(name,desc,k) in enumerate(options):
        x=[70,193,311][i]
        centered(c,name,x,y+20.4,10.8,k,LABEL,a)
        size=12.4
        # Clear one value before its replacement and keep the chevron on the same baseline.
        # The new settings answer in reading order with a very small stagger.
        p=clamp((rise-.095*i)/.81)
        for value,step in ((initial[i],-p),(desc,1.-p)):
            if abs(step)>=.5:continue
            y0=y+38.5+6.*step
            opacity=a*(1.-smooth(.24,.5,abs(step)))
            centered(c,value,x-4,y0,size,WHITE,LABEL,opacity)
            w=measure(value,size,LABEL)
            chevron(c,x+w/2.+3,y0,6.4,WHITE,opacity,90,1.1)
    for j,(txt,x) in enumerate(zip(['Auto','Fade','Rise','Blend'],[16,120,224,328])):
        sel=[1.-rise if auto is None else auto,0,rise,0][j]
        with about(c,x+48,y+100,touch if j==2 else 1):
            box(c,x,y+76,96,48,mix(0x353535,WHITE,sel),a,7.)
            fg=0 if sel>.22 else WHITE
            if j==0:glyph(c,'autostar',x+27,y+100,15,fg,a)
            centered(c,txt,x+48+(8 if j==0 else 0),y+100,13,fg,LABEL,a)
def mixer(c,p=.57,q=1.,rise=True):
    bg(c,SURFACE)
    with stage(c,195,0,2.13,960,536):
        mixer_header(c,'pool',-206)
        mixer_wave(c,p,prog=q,rise=rise)
        mixer_header(c,'arena',224)
def search_box(c,query,x=16,y=0,w=296,a=1.,cursor=1.,focused=1.):
    bg=mix(WHITE,0x353535,focused)
    fg=mix(INK,WHITE,focused)
    box(c,x,y-19,w,38,bg,a,5.8)
    glyph(c,'search',x+18,y,20,fg,a)
    if query:
        label(c,query,x+36,y+5.25,15.8,fg,LABEL,a)
        if cursor:
            q=x+36+measure(query,15.8,LABEL)+1.4
            line(c,q,y-9.3,q,y+9.3,GREEN,1.52,a*cursor)
        glyph(c,'x',x+w-18,y,21,fg,a)
    else:
        label(c,'Artists, songs, or podcasts',x+35.5,y+5.4,15.4,mix(INK,GRAY,focused),LABEL,a)
    if focused>.75:label(c,'Cancel',373.5,y+5.02,14.4,WHITE,LABEL,a*smooth(.75,1.,focused),1.)
def songs_filter(c,y=50,a=1.,active=True):
    if active:
        dot(c,32,y,15.7,PILL,a);glyph(c,'x',32,y,16,WHITE,a)
        box(c,54,y-16,65,32,GREEN,a,16)
        centered(c,'Songs',86.5,y,13.55,0x050505,LABEL,a)
    else:
        x=16
        for txt,w in [('All',45),('Songs',66),('Artists',69),('Albums',75),('Playlists',80)]:
            k=GREEN if txt=='All' else PILL
            box(c,x,y-16,w,32,k,a,16)
            centered(c,txt,x+w*.5,y,13.55,0 if txt=='All' else WHITE,LABEL,a)
            x+=w+7
def search(c):
    bg(c)
    with stage(c,195,109,3.08,960,512,-1.5,8,2):
        search_box(c,'KV')
        songs_filter(c,52)
        for i,k in enumerate(['pool','jam','breath']):
            row(c,k,113+i*66,0.,mode='songs')
def swipehint(c,x,y,a=1.,r=26):
    """Touch point as depicted on the official Plus demo."""
    if a>0: dot(c,x,y,r,WHITE,a*.22)
def add_art(c,n,x,y,s=48,a=1.):
    if n=='likes':
        box(c,x,y,s,s,linear((x,y),(x+s,y+s),[0x4a13ea,0x7667ea,0xbdf1d5]),a,3.5)
        with save(c):
            c.translate(x+s*.5,y+s*.5);c.scale(s,s)
            poly(c,[(0,.209),(-.272,.025,-.265,-.07,-.18,-.147),(-.13,-.199,-.058,-.197,0,-.139),(.077,-.203,.163,-.193,.205,-.116),(.255,-.016,.134,.125,0,.209)],WHITE,a)
    else:art(c,n,x,y,s,4.,a)
COLLECTION=[('likes','Liked Songs','42 songs'),('swim',PLAYLIST,'1 song'),('rain','Long weekend','21 songs'),('sun','In the car','12 songs'),('city','Last train','8 songs')]
def saved_row(c,name,y,checked=0.,a=1.,is_library=False):
    cover,title,subtitle=COLLECTION[name]
    add_art(c,cover,16,y-24,48,a)
    label(c,title,76,y-3.1,16.3,WHITE,BODY,a)
    desc=subtitle if not is_library else 'Playlist • '+('Sol' if name else subtitle)
    label(c,desc,76,y+14.5,13.45,GRAY,BODY,a)
    if not is_library:
        if checked<1.:dot(c,361,y,10.46,0x919191,a*(1-checked),1.2)
        if checked>0.:mark(c,361,y,23.1,progress=checked,a=a*checked,base=0x343434)
def added(c):
    bg(c,SURFACE)
    with stage(c,195,74,3.85,960,540,1.7,-12.1,-3.3):
        centered(c,'Add to playlist',195,-28,17,WHITE,TITLE)
        label(c,'New playlist',374,-22.4,13.8,GREEN,LABEL,1,1.)
        saved_row(c,0,31,1.)
        saved_row(c,1,99,1.)
        saved_row(c,2,167)
def scene_album(c):
    bg(c)
    box(c,-80,-80,2080,1260,linear((400,47),(1100,1132),[0x005466,0x062b36,0x0b161b]))
    with stage(c,195,0,2.38,960,518,-3.2,12,-4):
        rounded_shadow(c,23,-172,344,344,8,.55,10,20)
        art(c,'pool',23,-172,344,9)
def close_mix(c):
    bg(c,SURFACE)
    with stage(c,195,163,3.72,960,481,0.,-5.,1.4):
        mixer_wave(c,p=.925)
        mixer_header(c,'arena',224)
        mixer_options(c,294)
