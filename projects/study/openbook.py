"""The active Study tool becomes the feature title."""
from edge import STUDENT,MID,U_A,BASE,school
from ledger import rectclip
from paper import *
import chat
SEND=39.615
FINAL=42.19
RELEASE=39.919
BEGIN=(960.+U_A*(336.-MID),540.,U_A)
END=(333.,422.,3.509)
def book(t):
    return hermite(t,[
        (SEND,*BEGIN),
        (39.775,204.,535.,1.868),
        (40.016,266.,515.,2.709),
        (40.342,375.,478.,4.157),
        (40.816,357.,435.,3.818),
        (41.634,*END)])
def composer(c,t):
    c.clear(color(chat.WEB if t<39.997 else WHITE))
    if t<40.123:
        k=mix(U_A,6.476,ease(t,39.671,40.099,1.791))
        frame(c,BEGIN[0],540.,k,(336.,472.))
        chat.field(c,'',True,.0,.0,False,False,1.-ramp(k,2.526,3.26))
        c.restore()
    move=ease(t,SEND,39.972,1.487)
    if move<1.:
        frame(c,960.+26.*move,540.-740.*move,U_A,BASE)
        w=width(STUDENT,63.,'Text',-.017)+118.
        rr(c,532.,408.,w,129.,63.,0xEFEFEF,ramp(move,.03,.454))
        chat.word(c,STUDENT,591.,472.,False)
        c.restore()
@lru_cache(None)
def final_words():
    key='Semibold'
    spacing=-.025
    mark=textshape('Study mode',key,spacing)
    x,y,a,b=boxshape(mark)
    k=217./b
    u=515.-k*x;v=330.-k*y
    p=transform(textshape('Study',key,spacing),u,v,k)
    step=width('Study ',2048.,key,spacing)+spacing*2048.
    q=transform(textshape('mode',key,spacing),u+step*k,v,k)
    r=fitted('in ChatGPT',960.,599.,h=167.,k='Text',ls=-.025,ax=.5)
    return p,q,r
def token(x,y,z):
    return transform(textshape('Study','Book',-.017),x+54.*z,y+.367*63.*z,z*63./2048.)
def lettering(c,t,reverse=False):
    x,y,z=book(t)
    blue=WHITE if reverse else chat.PEN
    black=WHITE if reverse else BLACK
    p,q,r=final_words()
    a=ease(t,40.021,40.748,1.763)
    first=token(x,y,z)
    if a>0.:
        shape=sk.Path()
        if not first.interpolate(p,1.-a,shape):raise ValueError('Study')
        first=shape
    chat.page_icon(c,x,y,z,blue)
    c.drawPath(first,paint(blue))
    if t>(40.201 if reverse else 40.742):
        rest=transform(textshape('mode','Book',-.017),
                       x+(54.+width('Study ',63.,'Book',-.017)-.017*63.)*z,y+.367*63.*z,z*63./2048.)
        shape=sk.Path()
        if not rest.interpolate(q,1.-a,shape):raise ValueError('mode')
        c.drawPath(shape,paint(blue))
    if t>40.742 and not reverse:
        d=arrival(t,40.769,FINAL,2.527)
        translated(c,r,0.,69.*(1.-d),paint(black))
def sheet_pose(t):
    # Outer edges of the page, then the turn of the leading and trailing
    # edge. Beginning and ending positions are outside the printed line.
    path=hermite(t,[
        (RELEASE,196.,455.,103.,196.,455.,103.,0.,.0),
        (40.083,153.,312.,282.,335.,363.,265.,44.,.0),
        (40.298,-16.,73.,693.,889.,128.,757.,112.,-26.),
        (40.533,-153.,-164.,1512.,1616.,-343.,1437.,193.,-127.),
        (40.733,-73.,-417.,1913.,2388.,-539.,1882.,271.,-223.),
        (40.985,663.,-422.,1771.,2778.,-312.,1661.,183.,-179.),
        (41.296,1672.,-218.,1578.,3081.,-145.,1376.,117.,-119.),
        (41.529,2391.,-165.,1494.,3124.,-108.,1298.,86.,-78.)])
    if t>=40.061:return path
    # Take the position and velocity of the straight, already lifted page
    # from the real book outline in chat.page_icon. Release its two edges
    # only as the leading one starts to describe the much larger sheet.
    x,y,z=book(t)
    factor=1.-ramp(t,RELEASE,40.061)
    correction=(x-17.*z-196.,y-28.*z-455.,44.*z-103.)
    return tuple(value+factor*shift for value,shift in zip(path,correction*2+(.0,.0)))
def leaf(t):
    x0,y0,h,x1,y1,H,d,lean=sheet_pose(t)
    u=x1-x0
    return polygon([
        (x0,y0),
        (x0+.337*u,y0-d,x1-.233*u,y1-.65*d,x1,y1),
        (x1+lean,y1+H),
        (x1+lean-.327*u,y1+H-.66*d,x0+lean+.341*u,y0+h-.87*d,x0+lean,y0+h)])
def flutes(c,t):
    x0,y0,h,x1,y1,H,d,lean=sheet_pose(t)
    f=ramp(t,39.999,40.261)
    if f<.01:return
    for j in range(1,8):
        offset=j*min(28.,(x1-x0)/25.)
        a=min(.3,.070+.15*pulse(j,4,1.76))*f
        line0(c,(x1-offset,y1-364.),(x1+lean-offset,y1+H+364.),4.+2.*f,WHITE,a)
def colophon(c,t,style=0):
    if t<SEND:school(c,t);return
    composer(c,t)
    if RELEASE<t<41.529 and style!=2:
        mask=leaf(t)
        if style==0:
            lettering(c,t)
            setclip(c,mask)
            c.drawRect(rect(0.,0.,1920.,1080.),paint(chat.PEN))
            flutes(c,t)
            # The first fold takes the blue of the rising book. Hold back
            # the white lettering until the paper clears its own spine.
            if t<40.04:
                x,y,z=book(t)
                q=ease(t,39.937,40.04,1.56)
                rectclip(c,0.,0.,x-31.*z+120.*z*q,1080.)
                lettering(c,t,True)
                c.restore()
            else:lettering(c,t,True)
            c.restore()
        else:
            c.drawPath(mask,paint(WHITE))
            c.drawPath(mask,paint(chat.PEN,1.,9.2))
            lettering(c,t)
    else:lettering(c,t)
