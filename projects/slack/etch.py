"""The chosen blue plate is transferred into the word spoken by the editors."""
from studio import *
from voice import say,ORANGE,AZURE,foil
from duet import FELT,edition,CW,CH,paper_stock,plate_title
from team import avatar,CHIPS
from opening import PULP,VIOLET
from sharedview import art_center,PW,STROKE,samples,AMBER
from sharing import zoom,share
from membrane import WORD,WIDTH,HEIGHT,texture,grid,precision,print_word,art_array,clamp,RGB,BYTE,cv2

GET=say('Pick a cover together.',139.)
PICK=GET.parts('Pick a cover','together.')
CUT=1196.
A0=zoom(CUT)
BEGIN=A0.p(*art_center(1))
INITIAL=PW*A0.z
GROUND=645.
RELIEF=12
RAV=1230.
MAE=1260.

@lru_cache(maxsize=4)
def clean_plate(level):
    # The ink geometry is stationary on its own plate. The small lettering
    # rolls away on a separate vector layer, so it can never redraw twice.
    return cv2.cvtColor(paper_stock(1).levels[level],cv2.COLOR_BGRA2RGB)

def sample_print(x,y,pitch):
    level=sat((log2(pitch*2.)-.63)/3.)*3.
    a=int(level)
    def remap(i):
        m=clean_plate(i)
        ix=m.shape[1]/CW
        iy=m.shape[0]/CH
        return cv2.remap(m,x*ix-.5,y*iy-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    p=remap(a)
    k=level-a
    if k<.007:return p
    return cv2.addWeighted(p,1.-k,remap(a+1),k,0.)

def closing_mast(c,t,source_w,source_h):
    if t>=1212.:return
    p=ease(t,1203.6,1212.)
    fold=1.-.72*p
    reach=ease(p,.37,1.)*56.
    with save(c):
        crop(c,-WIDTH*.5,-HEIGHT*.5,WIDTH,HEIGHT,0.,False)
        with save(c,-300.*WIDTH/source_w,-HEIGHT*.5-HEIGHT*reach/source_h,
                  WIDTH/source_w,zy=HEIGHT/source_h*fold):
            plate_title(c,1,800.)

def contact_light(film,depth,amount,pulse,precision,scale_x,scale_y,style):
    # A raking light runs along the moving shoulder. The changing outer
    # edge is separate from the stationary relief on the finished letter.
    if not style:
        band=clamp(1.-np.abs(depth)*.15)*pulse
        return film+band[:,:,None]*np.array([86.,58.,26.],RGB)
    q=pulse*ease(amount,.055,.34)*ease(amount,.982,.795)
    if q<.005:return film
    ramp=cv2.GaussianBlur(depth,(0,0),1.16*precision)
    gx=cv2.Sobel(ramp,cv2.CV_32F,1,0,ksize=3,scale=.125*precision/scale_x)
    gy=cv2.Sobel(ramp,cv2.CV_32F,0,1,ksize=3,scale=.125*precision/scale_y)
    key=(-.66*gx+.83*gy)/np.sqrt(gx*gx+gy*gy+.14)
    d=np.maximum(depth,0.)
    gleam=clamp(1.-np.abs(d-1.6)*.28)**1.4
    wall=clamp(1.-d/18.)**1.25
    light=.51+.49*key
    shadow=(1.-light)*q*wall
    if style==1:
        sharp=gleam*(.48+.52*light)*q
        glow=wall*light*q
        val=film*(1.-shadow[:,:,None]*.44)
        val+=sharp[:,:,None]*np.array([116.,103.,72.],RGB)
        val+=glow[:,:,None]*np.array([34.,38.,41.],RGB)
    else:
        sharp=gleam*(.57+.43*light)*q
        bounce=clamp(1.-np.abs(d-7.1)*.52)*q
        val=film*(1.-shadow[:,:,None]*.38)
        val+=sharp[:,:,None]*np.array([124.,94.,37.],RGB)
        val+=bounce[:,:,None]*np.array([42.,37.,32.],RGB)
    return val

def crop_plate(c,t,transfer,zx,zy,variant=RELIEF,light=1):
    # At contact, the rectangle is the original artwork. The pressure closes
    # the outer contours at different depths before opening up the counters.
    if transfer<=.003:
        with save(c,0.,0.,WIDTH/CW,origin=(CW*.5,CH*.5),zy=HEIGHT/CH):
            paper_stock(1).paint(c)
        closing_mast(c,t,CW,CH)
        return
    if transfer>=.997:
        print_word(c,t,variant)
        return
    amount=transfer
    dpi=abs(c.getTotalMatrix().getScaleY()/zy)
    p=1.12 if dpi>.7 else .55
    state=grid(p)
    halfw=WIDTH*.5;halfh=HEIGHT*.5
    x=state.X;y=state.Y
    ratio=(HEIGHT*zy)/(WIDTH*zx)
    srcwx=600.-53.*amount
    srchy=srcwx*ratio
    cy=mix(396.,488.,amount)
    # A horizontal refraction rolls over the ridge as the stock is inked.
    pulse=sin(pi*amount)**1.21
    wave=pulse*7.*np.sin(y*.025+amount*6.7)
    px=300.+x*srcwx/WIDTH+wave
    py=cy+y*srchy/HEIGHT+pulse*5.2*np.sin(x*.024+amount*3.)
    base=sample_print(px,py,srcwx/(WIDTH*zx*dpi))
    # The closest edge of the moving stock and the spreading ink are intersected.
    outer=state.cutoff*(1.-amount)**1.57
    edge=outer+pulse*(4.4*np.sin(x*.024-amount*1.6)+3.27*np.cos(y*.037))
    threshold=state.depth+edge
    region=np.minimum(state.edgefield,threshold)
    film=contact_light(base.astype(RGB),threshold,amount,pulse,p,zx,zy,light)
    if amount>.66:
        v=ease(amount,.66,1.)
        word=state.relief(t,variant).astype(RGB)
        film[state.active]=film[state.active]*(1.-v)+v*word
    out=state.stock.copy()
    out[:,:,:3]=BYTE(np.clip(film,0.,255.))
    out[:,:,3]=BYTE(255.*clamp(.5+region*p)+.5)
    texture(c,state,out)
    closing_mast(c,t,srcwx,srchy)

def block_position(t):
    begin=swing(t,CUT+2.,1228.,.45,2.,2.85)
    q=swing(t,1206.,1236.,.47,1.88,2.1)
    x,y=vblend(BEGIN,(CX,GROUND),begin)
    z=1.173
    zx=mix(INITIAL/WIDTH,z,q)
    zy=mix(INITIAL*CH/CW/HEIGHT,z,q)
    x+=-21.*sin(pi*begin)
    y+=-36.*sin(pi*begin)
    return x,y,zx,zy,q

def arc_position(t,side,take=0):
    # Follow the annotation until the two handles are free. The endpoints
    # continue to the screen positions of the speakers.
    px0,py0=BEGIN
    p0,d=samples()
    i=int(np.argmax(p0[:,0]) if side else np.argmin(p0[:,0]))
    x,y=A0.p(*p0[i])
    sign=1 if side else -1
    k=swing(t,CUT+1.,1227.+4.*(not side),.46,2.58,2.53)
    finish=(CX+sign*789.,GROUND)
    if take:
        px,py=cubic((x,y),(x+31*sign,y-196),(finish[0]-128*sign,GROUND-88.),finish,k)
    else:
        px,py=cubic((x,y),(x-146.,y+35.*sign),(finish[0]-161.*sign,GROUND-sign*31.),finish,k)
    return (px,py),k

def paper_ribbon(c,t,id,take=0):
    if t<1196. or t>=1224.5:return
    q=swing(t,CUT,1224.5,.41,1.82,2.47)
    sign=1 if id else -1
    base,d=samples()
    v=np.argmax(base[:,0]) if id else np.argmin(base[:,0])
    i=int(v)
    # Split the closed stroke at its low and high returns.
    low=int(np.argmax(base[:,1]))
    if id:rng=range(0,low+1)
    else:rng=range(low,len(base))
    f=ease(q,.12,.87)
    desired,k=arc_position(t,id,take)
    x,y=A0.p(*base[i])
    dx=desired[0]-x;dy=desired[1]-y
    pts=base[list(rng)]
    u=d[list(rng)]-d[i]
    foreshorten=(1.-f)
    measure=(1.+.54*sin(q*pi))
    start=pts*A0.z+[A0.x,A0.y]
    center=np.array([x,y])
    soft=np.zeros_like(start)
    soft[:,0]=x+135.*u*sign*sin(pi*f)
    soft[:,1]=y+sign*145.*u*measure
    pathpts=start*foreshorten+soft*f+[dx,dy]
    # Keep a softly curled end with a taper as the line returns.
    op=ease(q,1.,.88)
    tone=blend(AMBER,0x68C4FF if id else 0xFF7050,ease(q,.3,.81))
    p=sk.Path()
    p.moveTo(*pathpts[0])
    for xy in pathpts[1:]:p.lineTo(*xy)
    mark(c,p,tone,(5.52*A0.z+7.*sin(q*pi))*op,.984)
def talking(c,t,id,zoom=1.,take=0):
    start=1214.+(not id)*2.5
    if t<=start:return
    (x,y),value=arc_position(t,id,take)
    sign=1 if id else -1
    enter=out(t,start,start+16.,2.47)
    elapsed=t-(RAV if id else MAE)
    half=2.76
    energy=.64*bump((elapsed+2.)/6.7)+.77*bump((elapsed-7.5)/4.7)+.39*bump((elapsed-15.)/4.2)
    d=(157.+energy*18.6)*enter*zoom
    if d>0:
        avatar(c,id,x-d*.5,y-d*.5,d,.178)
        if energy>.09:
            band=blend(CHIPS[id],WHITE,.22)
            box(c,x-d*.5,y-d*.5,d,d,band,d*.178,energy*.56,s=4.81*energy)
    if t>1219.:reply(c,t,id,x,y,d,zoom)

def reach(t):
    return 1.-swing(t,1324.8,1334.1,.548,1.78,1.67)

def reply(c,t,id,x,y,d,zoom=1.):
    # The strips retract toward their speakers as the type flattens outward.
    space=reach(t)
    if space<.025:return
    elapsed=t-(RAV if id else MAE)
    sign=1 if id else -1
    response=out(t,1219.+4.*(not id),1231.+4.*(not id))
    breath=.24+.4*sin(2.6*t/60.+id*1.9)**2
    palette=AZURE if id else ORANGE
    step=13.78*zoom*space
    for j in range(10):
        f=(j+1)/11.
        fx=x-sign*(d*.5+14.+step*(j+.45))
        env=.18*breath+.87*bump((elapsed-8.*f)/6.)+.61*bump((elapsed-9.-9.*f)/5.)
        hz=(.621+.51*sin(t*.31-j*.71)**2)*sin(f*pi)**.47
        amplitude=(6.3+env*106.*hz)*response*zoom*sqrt(space)
        if amplitude>.33:
            col=stops(.51+.31*cos(.36*j+t*.22)+.114*hz,palette)
            foil(c,fx,y,amplitude,8.35*zoom*space,col,sign,min(1.,env*1.53),FELT)

def heading(c,t):
    # The two pieces momentarily share one wide aperture.
    if not 1199.<t<1341.:return
    v=swing(t,1203.6,1223.6,.393,2.12,2.38)
    h=GET
    a,b=PICK
    wid=a.w+(b.r-a.r)*v
    align=CX-a.l-wid*.5
    dy=176.-h.cy
    for j,g in enumerate(PICK):
        s=1199.+j*11.7
        first=out(t,s,s+15.2,2.38)
        cut=ease(t,1323.+j*2.7,1337.+j*2.55)
        q=min(first,1.-cut)
        if q<.001:continue
        ox=align+g.cx
        # The two light catches correspond to the same artists as the voices.
        # Rotate the halves in opposite directions and keep their original ink.
        lead=0x9FE5FF if j else 0xFFBD6D
        sign=1. if j else -1.
        amount=1.-q
        if amount<.002:
            g.draw(c,ox,dy,PULP,'center','baseline')
            continue
        ly=dy+g.cy+.41*sign*g.h*amount
        with save(c,ox,ly,1.,0,zy=sin(q*pi*.5),origin=(g.cx,g.cy)):
            tint=linear((g.cx,g.cy-.51*g.h*sign),(g.cx,g.cy+.51*g.h*sign),
                        [blend(PULP,lead,.13*amount),blend(PULP,lead,.73*amount),
                         blend(PULP,lead,amount**.76)])
            mark(c,g.path,tint)

def exchange(c,t,variant=RELIEF,take=0):
    if t<CUT:
        share(c,t);return
    box(c,0,0,W,H,FELT)
    heading(c,t)
    x,y,zx,zy,q=block_position(t)
    # The paper lifts through the pencil loop. Only the ink receives the
    # paper's warm reflected shadow, which disappears as the ends pull away.
    force=ease(t,1201.,1204.)*ease(t,1213.,1209.)
    if force>.001:c.saveLayer(None,None)
    for id in (0,1):paper_ribbon(c,t,id,take)
    if force>.001:
        sh=draw_style(0x23182E,.47*force,0,9.1)
        sh.setBlendMode(sk.BlendMode.kSrcATop)
        cast=sk.Rect.MakeXYWH(x-.5*zx*WIDTH+6.,y-.5*zy*HEIGHT+10.,zx*WIDTH,zy*HEIGHT)
        c.drawRect(cast,sh)
        c.restore()
    with save(c,x,y,zx,zy=zy):
        crop_plate(c,t,q,zx,zy,variant)
    for id in (0,1):talking(c,t,id,take=take)

def test():
    moments=(1194.,1196.,1204.,1210.,1215.,1219.,1223.,1228.,1234.,1242.,1263.,1311.)
    s,c=page(W*3,4*H,.248,FELT)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            exchange(c,t)
    export(s,D/'cache'/'exchange-A.png')
if __name__=='__main__':test()
