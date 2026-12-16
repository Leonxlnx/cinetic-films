"""The Annotate corner turns into the exact opposite corners of the selected element."""
from entry import *
from optics import *
SELCAM=fit(MX,MY,2.057,973.,548.)
TOUCH=(MX-108.,MY-84.)
NOTE_LEFT=MX-219.
NOTE_TOP=MY-240.
NOTE_CAM=fit(NOTE_LEFT+125.,NOTE_TOP+22.,5.94,961.,536.)
NATURAL=(CUT+177.5,HEAD+28.)
def drift(f):
    r=coast(f,260.,339.)
    return lenslock(FULL,fit(DW*.5,DH*.5,1.027,936.,536.),r,MX,MY,.0,7.)
def control(cam,f):
    where=point(cam,*ANNOTATE)
    u=arrive(f,266.,310.,.024)
    depth=punch(f,326.,5.,9.)
    x,y=arc(where,(973.,521.),u,-19.,40.)
    s=(cam[2]+(7.84-cam[2])*u)*(1.-.058*depth)
    return (x,y,s),u,depth
def outline(g,f,heat,lit,inside,base=True):
    # Local origin at the control's center, button height and text match the toolbar.
    x,y,w,h,r=-62.,-17.75,124.,35.5,17.75
    p=coast(f,330.,340.)
    if base:
        g.shadow(x,y,w,h,r,.49,.59*heat)
        g.tile(x,y,w,h,r,0xffffff)
        g.tile(x,y,w,h,r,0x353942,.098,.9)
        g.tile(x,y,w,h,r,0xeaf2ff,lit)
        rr=(x-2.8,y-2.8,w+5.6,h+5.6,22.)
        g.tile(*rr,SELECTION,lit,1.52)
    c=blend(0x1f1f20,0x1767c1,lit)
    if inside>0.:
        g.symbol('2/3',-35.5,.0,20.,c,inside)
        g.text('Annotate',-19.,.0,15.,'display',c,inside,track=-.015)
def framing(f,x,y,s):
    # Canonical 448 unit symbol includes a 60 unit blank inset before the corner.
    start=coast(f,330.,339.)
    release=ease(f,335.,360.,1.98)
    origin=x-35.5*s
    slim=48.2*s
    cx=mix(mix(x,origin,start),point(SELCAM,MX,MY)[0],release)
    cy=mix(y,point(SELCAM,MX,MY)[1],release)
    w=mix(mix(129.6*s,slim,start),SELCAM[2]*472.,release)
    h=mix(41.1*s,SELCAM[2]*436.,release)
    rad=mix(20.55*s,1.7,coast(f,335.,355.))
    return (cx,cy,w,h,rad),release,start
def frameplate(scene,f,shape,k,collapse,hot,u,touch,alpha):
    d=scene.draw
    q=scene.ui
    x,y,s=hot
    cx,cy,w,h,r=shape
    press=smooth(f,325.,328.)
    c=blend(0x1767c1,SELECTION,k)
    tile=fit(.0,.0,s,x,y)
    button=d.group(tile)
    if f<=330.:
        outline(button,f,min(1.,u),press,1.)
        return
    if f<361.:
        white=1.-coast(f,333.,343.)
        # The brushed outline remains in register as the geometry changes.
        inset=mix(2.8*s,14.,collapse)
        q.shadow(cx-w*.5+inset,cy-h*.5+inset,w-2.*inset,h-2.*inset,max(.0,r-inset),mix(.49*s,2.6,collapse),mix(.59,.72,collapse)*white)
        q.tile(cx-w*.5+inset,cy-h*.5+inset,w-2.*inset,h-2.*inset,max(.0,r-inset),0xeaf2ff,white)
        pigment,width,tone=boundary()
        q.tile(cx-w*.5,cy-h*.5,w,h,r,blend(SELECTION,pigment,k),(1.-smooth(f,357.,360.)),mix(1.52*s,width*SELCAM[2],k))
        t=1.-smooth(f,330.,334.)
        button.text('Annotate',-19.,.0,15.,'display',0x1767c1,t,track=-.015)
        # Three actual corner contours fitted to the optical box of the selected element.
        if f<=356.:
            anchor=(x-35.5*s,y)
            z=mix(20.*s,256.,k)
            lo=-.368*z
            hi=.367*z
            amove=ease(f,334.,351.,2.)
            vis=1.-coast(f,346.,355.)
            for key,dx,dy in (('tl',-1,-1),('tr',1,-1),('bl',-1,1)):
                x1=cx+dx*(.5*w+lo)
                y1=cy+dy*(.5*h+lo)
                tx,ty=pair(anchor,(x1,y1),amove)
                q.symbol('corner-'+key,tx,ty,z,c,vis)
            q.symbol('corner-pointer',*anchor,20.*s,c,1.-coast(f,331.,342.))

def select_state(f):
    tap=coast(f,366.,400.)
    c=lenslock(SELCAM,fit(MX-9.,MY-16.,1.938,958.,530.),tap,MX,MY)
    k=1.-smooth(f,341.,354.)
    a=smooth(f,357.,360.)
    return Session(cam=c,active=1.,select=a,badge=.0,sky=.73,phase=.14,clipBrowser=False)

def annotate(scene,f):
    if f<260.:
        intro(scene,f)
        return
    a=drift(f)
    hot,u,depth=control(a,f)
    x,y,s=hot
    shape,k,shrink=framing(f,x,y,s)
    q=scene.ui
    if f<360.:
        toward=smooth(f,270.,295.)
        behind=Session(cam=a,sky=.726,phase=.23,button=smooth(f,267.,281.))
        desktop(scene,behind)
        if f>=357.:
            desktop(scene,select_state(f))
        elif f>=333.:
            scene.keep('back')
            p=select_state(f)
            desktop(scene,p)
            weight=smooth(f,346.,358.)
            region=(*shape[:2],shape[2]+1832.*weight,shape[3]+1352.*weight)
            lens=smooth(f,333.,344.)
            scene.optics(1,region,(shape[4]+93.*weight,1.3+110.*weight,.0,lens),
                         (19.*toward,5.13*toward,.086*toward,.216*toward),
                         (33.*(1.-weight)*lens,.33*punch(f,345.,8.,9.),0.,0.),
                         (6.*(1.-lens),.0,.0,.0),strength=1.-smooth(f,354.,357.))
        else:
            scene.soften(toward,rad=19.,fog=.086,wash=.216)
        frameplate(scene,f,shape,k,shrink,hot,u,depth,1.)
    else:
        p=select_state(f)
        desktop(scene,p)
    # The cursor's hotspot is the invariant, not its center.
    size=mix(59.,127.,u)*(1.-.083*depth)
    once=coast(f,260.,293.)
    where=arc(point(a,1042.,224.),(x+19.*s,y+19.*s),once,91.,62.)
    arrive_at=snap(f,284.,323.)
    pin=arc(where,(x-32.*s,y+3.45*s),arrive_at,-23.,11.)
    p=select_state(f)
    end=point(p.cam,*TOUCH)
    glide=ease(f,332.,390.,2.12)
    drop=arc(pin,end,glide,-73.,-107.)
    size=mix(size,91.,glide)
    q.pointer(*drop,size,False,punch(f,394.,5.,8.))
    scene.flush()

if __name__=='__main__':
    posebook(annotate,'target',[
       [254,266,273,278,285,302,314,322,326],
       [330,332,334,336,338,340,342,344,346],
       [348,350,353,356,359,364,376,391,394]])
