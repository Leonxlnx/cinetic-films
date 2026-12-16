"""Edit video word by word. The first shot breaks into the first word."""
from words import *
import cut,lamps,signal_type as sound
from splice import motion

SIZE=163
WEIGHT=451
TRK=-.018
FIRST=run('Edit video',SIZE,WEIGHT,TRK)
NEXT=run('word by word.',SIZE,WEIGHT,TRK)
PRODUCT=run('In Descript,',148,444,-.018)
FST=FIRST.select('Edit')
VID=FIRST.select('video')
I_DOT=FIRST.select('i',1)
FILM_W=inkdim(VID)[0]+91
LENS=lamps.project(*lamps.angles('start',0)[0][1:4])
ITEM=NEXT.select('word')
LINK=NEXT.select('by')
LAST=NEXT.select('word.')
SPOKEN='your voice becomes text.'

def first_video(c,f):
    """The actual frame is exposed by the very word it belongs to."""
    press=out(f,4,36,2)
    height=136+113*press
    width=inkdim(VID)[0]+70+21*press
    # Reserve room for a moving frame, without compromising center.
    lead=out(f,-2,19,3)
    margin=12+26*lead
    pre=VID.anchor()
    item_x=ITEM.anchor()[0]
    opening=out(f,-2,27,2.4)
    edit_y=CY+.75
    # The outgoing verb and the image leave on different trajectories.
    press_out=ease(f,59,80)
    pull=ease(f,60,89)
    scene_x=CX+(pre[0]+margin+7)*(1-pull)
    scene_y=CY+pre[1]*(1-pull)
    edit_x=CX-margin-8-64*press_out
    edge=center(scene_x,scene_y,width,height)
    s=ease(f,58,84)
    def offset(g):
        l0=ITEM.ink[0]
        a,b,d=ITEM.ink[2],LINK.ink[2],LAST.ink[2]
        r0=a+(b-a)*ease(g,84,104)+(d-b)*ease(g,103,128)
        return -(r0+l0)/2
    vx=velocity(offset,f)
    if f<81:
        l,t,r,b=FST.ink
        with clipped(c,rect(edit_x+l-8,edit_y+t-5,r-l+16,b-t+10)):
            vy=velocity(lambda z:(b-t+16)*ease(z,59,80),f)
            move(c,FST,edit_x,edit_y+press_out*(b-t+16),
                 PLUM,vy=vy,soft=max(0,5*(1-out(f,-2,9))))
    # The replacement has exactly the same center as the selected word.
    if f>58:
        anchor_x=scene_x+offset(f)
        y=CY+ITEM.anchor()[1]*ease(f,84,104)
        if f<84:
            with clipped(c,center(scene_x,scene_y,width,max(0,height*s*1.16-28))):
                move(c,ITEM,scene_x-item_x,y-ITEM.anchor()[1],PLUM,
                     vx=velocity(lambda z:(pre[0]+margin+7)*(1-ease(z,60,89)),f))
        else:
            move(c,ITEM,anchor_x,y-ITEM.anchor()[1],PLUM,vx=vx)
    if f<87:
        frame=lamps.sample('start',min(41,max(0,(f-7)*.7)),496)
        # A small white lamp and the dot in "video" start on the same
        # optical point. Lift the take as the aperture opens, instead of
        # stretching the image to the line height of the text.
        height_16=FILM_W*9/16
        dot_y=I_DOT.ink[1]+inkdim(I_DOT)[0]*.5
        offset_y=dot_y-(LENS[1]/H-.5)*height_16
        take=center(scene_x,scene_y+(1-press)*offset_y,FILM_W,height_16)
        # One aperture splits into two different half-images. Translate the
        # clipping planes with the content so a letter can never be doubled.
        color=blend(PINK,CANVAS,opening)
        with clipped(c,edge,4):
            for d in ((-1,1) if s else (0,)):
                shift=d*s*(height*.58)
                top=scene_y-height*.5 if d<=0 else scene_y
                hr=height*(.5 if d else 1)
                def half(g):
                    with posed(g,0,shift):
                        with clipped(g,rect(edge.left()-2,top,width+4,hr+.15)):
                            image(g,frame,take)
                            box(g,edge,PLUM,0,.24)
                            with posed(g,scene_x-pre[0],scene_y-pre[1]):
                                draw(g,VID.path,color)
                vx0=velocity(lambda z:(pre[0]+margin+7)*(1-ease(z,60,89)),f)
                vy0=velocity(lambda z:d*ease(z,58,84)*(height*.58),f)
                motion(c,rect(edge.left()-3,top+shift-2,width+6,hr+4),half,vx0,vy0,.29)
    if f>86:
        # The next word is fitted around a fixed baseline. The middle term
        # comes through the narrow space between the two matching words.
        p=out(f,91,113,2.3)
        l,t,r,b=LINK.ink
        x=LINK.anchor()[0]
        if p>0:
            with clipped(c,center(CX+x+offset(f),CY+(t+b)*.5,(r-l+15)*p,b-t+19)):
                move(c,LINK,CX+offset(f),CY,blend(CORAL,PLUM,out(f,95,119)),vx=vx,
                     soft=(1-p)*3.2)
        q=out(f,113,143,2.5)
        l,t,r,b=LAST.ink
        x=LAST.anchor()[0]
        if q>0:
            with clipped(c,rect(CX+l-10+offset(f),CY+t-5,r-l+20,b-t+10)):
                vy=velocity(lambda z:(1-out(z,113,143,2.5))*(b-t+11),f)
                move(c,LAST,CX+offset(f),CY+(1-q)*(b-t+11),blend(CORAL,PLUM,ease(f,117,166)),vx=vx,vy=vy)
def copy_area(f):
    p=out(f,149,172,2.1)
    q=ease(f,175,201)
    l,t,r,b=LAST.ink
    hold=mix(CX+r+23,CX+l-12,p)
    right=CX+r+23
    return bounds(mix(hold,-42,q),mix(CY+t-28,-100,q),
                  mix(right,W+42,q),mix(CY+b+28,H+100,q))

def in_descript(c,f):
    """Expose the traveling edge of the selection. The type stays sharp."""
    if f<201:
        cover=copy_area(f)
        if cover.width()<.08:return
        a,b=copy_area(f-.5),copy_area(f+.5)
        dl,dt,dr,db=(q-p for p,q in zip(tuple(a),tuple(b)))
        speed=max(abs(z) for z in (dl,dt,dr,db))
        pad=[.14*abs(z) if speed>3 else 0 for z in (dl,dt,dr,db)]
        wide=bounds(cover.left()-pad[0],cover.top()-pad[1],
                    cover.right()+pad[2],cover.bottom()+pad[3])
        if speed>3:c.saveLayer(wide,None)
        with clipped(c,wide,6+.28*min(max(pad[::2]),max(pad[1::2]))):
            fill(c,PLUM)
            if f<190:
                with posed(c,CX,CY):draw(c,NEXT.path,CANVAS)
            else:
                q0=out(f,188,197,2.4)
                move(c,PRODUCT,CX,CY,CANVAS,a=.62+.38*q0,soft=4*(1-q0))
        if speed>3:
            if max(abs(dl),abs(dr))>3:
                through(c,cover.left(),cover.right(),dl,dr,False)
            if max(abs(dt),abs(db))>3:
                through(c,cover.top(),cover.bottom(),dt,db)
            c.restore()
    else:
        fill(c,PLUM)
        l,t,r,b=PRODUCT.ink
        q1=ease(f,246,266)
        with clipped(c,rect(0,CY+t-6,W,b-t+12)):
            y=CY-(b-t+15)*q1
            v=velocity(lambda z:-(b-t+15)*ease(z,246,266),f)
            move(c,PRODUCT,CX,y,CANVAS,vy=v,a=1-ease(f,256,263))

def voice_exchange(c,f):
    bottom=188.
    shift=cubic(f,252,282)
    y0=CY+bottom*(1-shift)
    w=1410.
    n=sound.segments(SPOKEN,128,460,-.018,5)[1]
    amp=sound.amplitudes(cut.FULL,n)
    pitch=w/n
    if f<282:
        path=sk.Path()
        for i,v in enumerate(amp):
            q=out(f,222+i/n*35,236+i/n*35,2.5)
            if q==0:continue
            x=CX-w/2+pitch*(i+.5)
            height=max(1.4,v*73)*q
            path.addRoundRect(bounds(x-pitch*.28,y0-height,x+pitch*.28,y0+height),1.6,1.6)
        draw(c,path,CANVAS)
    else:
        sound.transcribe(c,f,282,329,text=SPOKEN,size=128,initial_width=w,
                         initial_amp=73,pitch=5,source=CANVAS,detail=CORAL,
                         final=CANVAS,stagger=.49)
def draw_intro(c,f):
    if f<201:
        fill(c,CANVAS)
        first_video(c,f)
    if 149<=f<271:in_descript(c,f)
    if f>=271:fill(c,PLUM)
    if f>=222:
        if f<373:voice_exchange(c,f)
        else:
            q=ease(f,373,392)
            with clipped(c,rect(0,CY-88,W,180)):
                move(c,run(SPOKEN,128),CX,CY-q*184,CANVAS,
                     vy=-velocity(lambda v:184*ease(v,373,392),f))
if __name__=='__main__':
    from stills import board
    board('intro',[0,17,42,63,69,76,88,99,111,127,152,177,185,191,218,254,265,299,313,342],416,4)
