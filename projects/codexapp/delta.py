"""A drawn-through change: the actual Submit arrow becomes the plus in the file tally."""
from comments import *
STATUSX,STATUSY=126.,354.
COUNT='2 files changed'
def segment(g,x0,y0,x1,y1,w,ink,a=1.):
    x=(x0+x1)*.5
    y=(y0+y1)*.5
    angle=atan2(y1-y0,x1-x0)
    width=hypot(x0-x1,y0-y1)+w
    g.tile(x-width*.5,y-w*.5,width,w,w*.5,ink,a,fx=(angle,0.,0.,0.))
def shoulders(g,x,y,h,c,k,d=.107,a=1.):
    # The measured centreline from arrow-up.svg. The stem stays upright.
    z=h/13.33333
    sep=mix(5.83336,6.66666,k)*z
    top=y-6.66666*z
    stem=y+6.66666*z
    side=y-.83366*z*(1.-k)
    join=mix(top,y,k)
    t=h*d
    segment(g,x,top,x,stem,t,c,a)
    segment(g,x-sep,side,x,join,t,c,a)
    segment(g,x,join,x+sep,side,t,c,a)

def status_pos(q,plus=16):
    lineheight=15.65
    a,b=q.press.measure(COUNT,15.7,'display',-.011)
    width,ht=q.press.measure('+'+str(plus),lineheight,'text',-.013)
    bounds=q.press.layout('text','+'+str(plus),-.013)[1]
    add=q.press.layout('text','+',-.013)[1]
    x0=STATUSX+20.
    x1=x0+a+9.
    y0=STATUSY+23.5
    cx=x1+(add[2]+add[0]-2*bounds[0])*.5*lineheight
    cy=y0+(add[3]+add[1]-bounds[1]-bounds[3])*.5*lineheight
    return (cx,cy),((x0+x1+width)*.5,y0),((add[2]-add[0])*lineheight,(add[3]-add[1])*lineheight)

def status_camera(q,f):
    plus,centre,_=status_pos(q)
    v=coast(f,651.,707.)
    fine=fit(*centre,mix(7.46,6.54,v),960.,mix(352.,312.,v))
    start=fit(*plus,18.3,962.,537.)
    k=ease(f,641.,664.,1.97)
    return lenslock(start,fine,k,*plus,16.,-18.)
def status(scene,cam,hide=False):
    desktop(scene,Session(cam=cam,chat=3))
    if hide:
        q=scene.draw.group(cam)
        (x,y),_,(w,h)=status_pos(q)
        q.tile(x-w*.5-.72,y-h*.5-.7,w+1.42,h+1.4,.0,0xf4f4f5)
        scene.flush()
def throw(scene,f):
    q=scene.ui
    cam=status_camera(q,f)
    plus,_,(w,h)=status_pos(q)
    x,y=point(cam,*plus)
    pulse=punch(f,647.,10.,12.)
    press=punch(f,635.,5.,9.)
    size=8.35*(1.-.121*press)
    rise=smooth(f,638.,649.)
    r=18.3*size
    key=coast(f,641.,660.)
    reveal=coast(f,646.,651.)
    cover=r+82.*punch(f,646.,8.,12.)+1594.*key**1.7
    if f<660.:
        c=send_cam(f)
        data=replace(sendview(f,c),collapse=1.,hideSend=True)
        desktop(scene,data)
        if f>637.:
            scene.keep('back')
            status(scene,cam,True)
            scene.optics(6,(x,y,2.*cover,2.*cover),(cover,.84+.5*rise,.0,1.),
                         (23.*rise,.0,.032*rise,.13*rise),NEUTRAL,
                         (pulse,reveal,1.7*(1.-reveal),.0),strength=1.-smooth(f,657.,660.))
        else:q.disc(x,y,cover,ARROW,1.)
    else:
        status(scene,cam,f<662.)
    if f<=638.:
        q.symbol('arrow-up',x,y,size*21.2,SURFACE)
    elif f<662.:
        stroke=coast(f,640.,648.)
        height=mix(21.2*size*(2./3.),.895*h*cam[2],coast(f,640.,655.))
        height*=1.+pulse*.468*coast(f,638.,640.)
        shade=blend(0xffffff,EDIT_G,smooth(f,648.,649.))
        if f<=648.:
            shoulders(q,x,y,height,shade,stroke,mix(.09996,.119,rise))
        else:
            # At the midpoint the two shoulders form one straight bar.
            # Inter's plus is optically square with 16-unit stems on an 89-unit body.
            register=coast(f,648.,658.)
            wd=mix(height*1.119,w*cam[2],register)
            ht=mix(height*1.119,h*cam[2],register)
            tx=mix(height*.119,wd*(15.976/88.863),register)
            ty=mix(height*.119,ht*(15.976/89.036),register)
            corner=.5*min(tx,ty)*(1.-register)
            q.tile(x-wd*.5,y-ty*.5,wd,ty,corner,shade)
            q.tile(x-tx*.5,y-ht*.5,tx,ht,corner,shade)
    if f<649.:
        p=coast(f,635.,648.)
        q.pointer(1015.+159.*p,612.+70.*p,141.,False,press,1.-p)
    scene.flush()
def tally(scene,f):
    if f<635.:
        actions(scene,f)
    elif f<662.:
        throw(scene,f)
    else:status(scene,status_camera(scene.ui,f))
if __name__=='__main__':
    posebook(tally,'shoulder',[
        [634,637,640,643,645,647,649,651,653],
        [655,657,659,661,663,667,675,689,707]])
