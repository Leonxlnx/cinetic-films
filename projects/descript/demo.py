"""Play, remove the last spoken word and give the remaining take a new purpose."""
from words import *
import intro,script_ui as ui,splice
from cut import *

HEAD_A='Take this count-in.'
HEAD_B='Delete a word'
HEAD_C='and you cut the video.'
THOUGHT_1='Now turn that count-in'
THOUGHT_2='into a countdown.'
MARGIN=118.
CUT_SIZE=122
CUT_LINE=run(HEAD_C,CUT_SIZE)
SEAM=CX+(CUT_LINE.select('cut').ink[2]+CUT_LINE.select('the').ink[0])*.5

def title(c,f,col):
    if f<400:
        stack(c,f,379,399,intro.SPOKEN,HEAD_A,CX,CY,128,col=col,next_col=col)
    elif f<600:
        q=ease(f,400,431)
        pos=mix(CY,112,q)
        vv=velocity(lambda z:mix(CY,112,ease(z,400,431)),f)
        with posed(c,CX,pos,1-q*18/128):
            move(c,run(HEAD_A,128),0,0,col,vy=vv)
    else:
        if f<=723:
            if f<710:stack(c,f,598,622,HEAD_A,HEAD_B,CX,112,110,col=col,next_col=col)
            else:
                h=114
                progress=ease(f,710,726)
                with clipped(c,center(CX,112,W,h)):
                    move(c,run(HEAD_B,110),CX,112-progress*h,col,
                         vy=-velocity(lambda z:ease(z,710,726)*h,f),a=1-ease(f,714,721))

def opening(c,f):
    """The warm paper rises through the old field as the action takes over."""
    if f<433:
        fill(c,PLUM)
        title(c,f,CANVAS)
        if f>=398:
            y=mix(H+12,-12,ease(f,398,429))
            with clipped(c,rect(0,y,W,H-y)):
                fill(c,CANVAS)
                title(c,f,PLUM)
        if f>=411:ui.playback(c,f)
    else:
        fill(c,CANVAS)
        ui.playback(c,f)
        title(c,f,PLUM)

def second_title(c,f):
    p=ease(f,744,790)
    y=mix(112,CY,p)
    scale=mix(110/CUT_SIZE,1,p)
    vy=velocity(lambda g:mix(112,CY,ease(g,744,790)),f)/scale
    with posed(c,CX,y,scale):
        sentence(c,f,('and you','cut','the video.'),CUT_SIZE,(716,736,758),x=0,y=0,
                 mode=('slit','split','wipe'),duration=(16,14,20),lead=7,slot=20,
                 active=CORAL,alpha=out(f,716,734),drift=(0,vy))
    return SEAM

def trim_line(f,anchor):
    # Keep the trailing end attached to the edit for nine more frames.
    # The leading tip gets into the space after 'cut' before it rises.
    top=(mix(anchor,SEAM,ease(f,769,802))+9.108*ease(f,810,835),
         mix(771,660,ease(f,769,801))-212*ease(f,797,821))
    tail=(mix(anchor,SEAM,ease(f,778,812))-9.108*ease(f,809,835),
          mix(997,860,ease(f,778,809))-228*ease(f,803,826))
    return top,tail
def pass_trim(c,f,anchor):
    a,b=trim_line(f,anchor)
    points=[trim_line(f+shift,anchor) for shift in (-.5,.5)]
    travel=max(math.dist(u,v) for u,v in zip(*points))
    ext=bounds(min(a[0],b[0])-12,min(a[1],b[1])-12,
               max(a[0],b[0])+12,max(a[1],b[1])+12)
    def at(d,t):
        rise=ease(t,743,777)
        p,q=trim_line(t,anchor)
        seg(d,*p,*q,PLUM,3+1.5*rise,rise)
    sample_change(c,f,ext,at,travel,.29)

def trim(c,f):
    """The physical right trim becomes the split in the editorial sentence."""
    end=ui.X+ui.TAPE_W*duration(TRIM)/duration(FULL)
    seam=SEAM
    q=ease(f,738,774)
    fill(c,CANVAS)
    if f<774:
        edge=mix(204,774,q)
        l=mix(-4,end,q)
        r=mix(W+4,end,q)
        with save(c):
            c.clipPath(poly([(l,edge),(r,edge),(r,H+2),(l,H+2)]),True)
            ui.playback(c,f)
    if f<840:second_title(c,f)
    if f<740:return
    x=seam
    height=184
    shear=.099
    # The moving line is never a pointer and has no cap or blinking state.
    if f<840:
        pass_trim(c,f,end)
        return
    gap=mix(2,1215,cubic(f,841,873))
    full=out(f,840,855,2.4)
    h=height*.5+(H-height)*full
    dx=gap
    speed=velocity(lambda z:mix(2,1215,cubic(z,841,873)),f)
    if gap<1186:
        # Draw once on each side so the cut actually separates the ink.
        w=run(HEAD_C,CUT_SIZE)
        for side in (-1,1):
            with posed(c,dx*side,side*gap*.124):
                p=poly([(x+540*shear,0),(x-540*shear,H),(x+side*2*W,H),(x+side*2*W,0)])
                def part(d):
                    with save(d):
                        d.clipPath(p,True)
                        with posed(d,CX,CY):draw(d,w.path,PLUM)
                l,r=(CX+w.ink[0]-7,x+12) if side<0 else (x-12,CX+w.ink[2]+7)
                splice.motion(c,bounds(l,CY-68,r,CY+68),part,speed,speed*.124,.28)
    if h>H*.5 and speed>3.1:
        # A finite shutter on the opening itself, independent of the sharp
        # next words. The moving boundary carries the direction of the cut.
        n=min(dx*.45,abs(speed)*.14)
        with posed(c,x,CY):
            c.concat(sk.Matrix.MakeAll(1,-shear,0,0,1,0,0,0,1))
            e=dx+n
            edge=tint(PLUM,0)
            box(c,rect(-e,-H,e*2,H*2),PLUM,shader=linear(-e,0,e,0,
                  [edge,PLUM,PLUM,edge],[0,n/e,1-n/e,1]))
        dx-=n
    shutter=poly([(x+h*shear-dx,CY-h),(x+h*shear+dx,CY-h),
                  (x-h*shear+dx,CY+h),(x-h*shear-dx,CY+h)])
    with save(c):
        c.clipPath(shutter,True)
        retitle(c,f)

SIZE=119
OLD=run(THOUGHT_1,SIZE,445)
NEW=run(THOUGHT_2,SIZE,445)
OLD_COUNT=OLD.select('count')
NEW_COUNT=NEW.select('count')
BEFORE=OLD.select('Now turn that')
AFTER=NEW.select('into a')
END1=OLD.select('-in')
END2=NEW.select('down.')

def pivot(c,old,new,previous,current,phase,col,contrast,reverse=False):
    """Adjacent faces of a rolling line of text. Their shared edge is exact."""
    if phase<=0:
        with posed(c,*previous):draw(c,old.path,col)
        return
    if phase>=1:
        with posed(c,*current):draw(c,new.path,contrast)
        return
    angle=pi*.5*phase
    d=SIZE*.74
    direction=-1 if reverse else 1
    for part,xy,rot,depth,mid,color in (
      (old,previous,-angle,1-cos(angle),-sin(angle),col),
      (new,current,pi*.5-angle,1-sin(angle),cos(angle),contrast)):
        ca=cos(rot)
        if ca<.02:continue
        xa,ya=part.anchor(0 if reverse else 1,.5)
        with save(c):
            fl=1110
            c.concat(fold_matrix(xy[0]+xa,xy[1]+ya+mid*d*direction,depth*d,
                      pitch=degrees(rot)*direction,fl=fl))
            c.translate(-xa,-ya)
            draw(c,part.path,blend(PLUM,color,ca**.55),a=ease(ca,.15,.55),soft=1.6*(1-ca))

def retitle(c,f,curved=True):
    if 918<=f<1001:
        import exchange
        return exchange.paint_turn(c,f,curved)
    fill(c,PLUM)
    if f<915:
        sentence(c,f,('Now turn that','count-in'),SIZE,(853,878),weight=445,
                 duration=(20,15),mode=('cut','split'),active=IRIS,col=CANVAS,emphasized={1:MELON},lead=10,slot=24)
        return
    ox,oy=OLD_COUNT.anchor()
    nx,ny=NEW_COUNT.anchor()
    phase=ease(f,941,1001)
    x=CX+mix(ox,nx,phase)
    y=CY+mix(oy,ny,phase)
    old=(x-ox,y-oy)
    new=(x-nx,y-ny)
    a=ease(f,951,980)
    b=ease(f,956,985)
    # The counter's horizontal position is shared by the two arrangements.
    # Only the words around it rotate.
    if curved:
        import roller
        vx=velocity(lambda g:mix(ox,nx,ease(g,941,1001)),f)
        roller.run_pair(c,BEFORE,AFTER,old,new,a,CANVAS,CANVAS,vx=vx,
                        speed=velocity(lambda g:ease(g,951,980),f))
        roller.run_pair(c,END1,END2,old,new,b,MELON,MINT,True,vx=vx,
                        speed=velocity(lambda g:ease(g,956,985),f))
        move(c,OLD_COUNT,*old,blend(MELON,MINT,b),vx=vx)
    else:
        pivot(c,BEFORE,AFTER,old,new,a,CANVAS,CANVAS)
        pivot(c,END1,END2,old,new,b,MELON,MINT,True)
        with posed(c,*old):draw(c,OLD_COUNT.path,blend(MELON,MINT,b))
# The two leading pickups and the repeated one are physical takes. The
# interval before the last one belongs to that same camera, as it does
# on the playhead. Their true horizontal extents drive the shutter.
SOURCE_MAP=splice.coords(TRIM)
STRIP_EXTENTS=[]
for item in ('start','next','one','two','three'):
    sm,wide=SOURCE_MAP[item]
    start=sm-wide*.5
    if item=='one':start-=SOURCE_MAP['a'][1]
    STRIP_EXTENTS.append((start,sm+wide*.5))

def pickup_window(f,index):
    cue=1038+(4-index)*2.65
    height=52*out(f,cue,cue+18,2.1)
    center_y=mix(704,648,ease(f,cue,cue+18))
    top=mix(center_y-height,-8,ease(f,1056,1076))
    bottom=mix(center_y+height,H+8,ease(f,1051,1071))
    return top,bottom

def reveal_splice(c,f):
    """The five shots of the shortened count-in open on the downbeat.

    The light pools appear first, walking backward from the last shot.
    The band of film makes space for its own recording and script.
    """
    if f<1076:retitle(c,f)
    if f<=1038:return
    if f>=1076:return splice.draw_splice(c,f)
    c.saveLayer(FULLRECT,None)
    splice.draw_splice(c,f)
    for i,(l,r) in enumerate(STRIP_EXTENTS):
        if i==0:l=-2
        if i==4:r=W+2
        top,bottom=pickup_window(f,i)
        a,b=pickup_window(f-.5,i)
        d,e=pickup_window(f+.5,i)
        # Shared column boundaries may not leave fractional seams.
        with save(c):
            c.clipRect(bounds(l,-2,r,H+2),False)
            through(c,top,bottom,d-a,e-b)
    gutter=mix(splice.X0+1.5,-8,ease(f,1053,1072))
    velocity_x=velocity(lambda z:mix(splice.X0+1.5,-8,ease(z,1053,1072)),f)
    through(c,gutter,W-gutter,velocity_x,-velocity_x,False)
    c.restore()
def draw_demo(c,f):
    if f<716:opening(c,f)
    elif f<724:
        opening(c,f)
        second_title(c,f)
    elif f<873:trim(c,f)
    elif f<=1038:retitle(c,f)
    else:reveal_splice(c,f)

if __name__=='__main__':
    from stills import board
    board('demo',[388,411,430,452,484,497,525,555,582,612,679,702,722,749,778,812,852,891,945,954,967,981,1017,1065],416,4)
