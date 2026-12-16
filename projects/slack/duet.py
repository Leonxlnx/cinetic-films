"""The two voices take the shape of the proposed covers.

A blue bar has four control arcs. A coral one has three. Those exact arcs
also describe the final raised print. Each design keeps one set of vertices
from the first spoken pulse to the final, stationary cover.
"""
from studio import *
from voice import say,ORANGE,AZURE,MULBERRY
from journal import ruffle,flower,CW,CH,NAVY,FIREINK,BLUE_STOCK,RED_STOCK,print_edition
from opening import PULP,VIOLET

PLATE=((276.,616.,1.14,16.),(292.,501.,1.19,-10.))
SHEETS=(RED_STOCK,BLUE_STOCK)
EDGES=(FIREINK,NAVY)
FELT=0x311134

def inverse(x,y,base):
    ox,oy,z,angle=base
    x=(x-ox)/z;y=(y-oy)/z
    a=radians(-angle)
    return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)

def interpolate(p0,p1,v):
    return [vblend(i,j,v) for i,j in zip(p0,p1)]

def bar(r,w,blue):
    corner=min(w*.76,r*.2)
    if not blue:
        edge=r-corner
        return [(0.,0.),(.0,-w,.31*r,-w,edge,-w),
                (r+.22*corner,-w,r+.22*corner,w,edge,w),
                (.29*r,w,.0,w,.0,.0)]
    return [(0.,0.),(0.,-w,corner*.58,-w,corner*1.3,-w),
            (.72*r,-w,r,-w,r,.0),
            (r,w,.72*r,w,r*.3,w),
            (corner,w,0.,w,0.,0.)]

class Curve:
    def __init__(self,id,t,take=0):
        self.id=id
        self.t=t
        self.take=take
        self.base=PLATE[id]
    def flutter(self,i,n,blue,r,width,pivot):
        t=self.t
        u=i/(n-1.)
        clock=t-.56*i if not blue else t-.38*(n-1-i)
        if self.take:
            s=688.+13.*u if not blue else 700.+13.*(1.-u)
            link=1 if not blue else -1
        else:
            s=687.+12.*(1.-u) if not blue else 701.+14.*u
            link=-1 if not blue else 1
        sweep=swing(t,s,s+44.,.431,2.,2.74)
        if sweep>=.999975:return pivot,None,1
        p=ease(u,0.,1.)
        onset=630.+15.7*(1.-p) if not blue else 644.+17.5*p
        pressure=swing(t,onset,onset+14.,.3,1.52,2.2)
        if pressure<.001:return
        beat=sin(.59*i-.18*t)**2
        k=sin(pi*(u*.88+.06))**1.14
        if blue:
            env=.36*beat+.46*bump((u-.32+.12*cos(t*.19))/.188)
            env+=.58*bump((u-.78-.09*sin(t*.17))/.142)
        else:
            env=.26*beat+.42*bump((u-.23+.12*sin(t*.149))/.194)
            env+=.52*bump((u-.68-.14*cos(t*.201))/.219)
        carry=ease(t,656.,677.)*ease(t,709.,689.)
        bias=sin(5.*p+t*.101)
        length=(62.+533.*k*env)*pressure*(1+.11*carry)
        thick=(10.9 if blue else 16.9)*(.78+.18*k+.18*beat)*min(1.,pressure*3)
        sx=300.+(u-.5)*842.
        cy=396.+carry*31*bias
        sy=cy+length*.5
        ox,oy,scale,alpha=self.base
        px,py=inverse(sx,sy,self.base)
        # The base point starts at the lower end of each standing wave.
        # Wind in opposite directions, with the short surfaces closing last.
        theta=pivot[3]+alpha
        if self.take:
            a2=theta-360.*(not blue)-alpha
            # One additional full revolution is too much in the outer leaves.
            if blue:a2-=360.
        else:
            a2=theta-alpha-(360. if not blue else 0.)
            if blue:a2-=360.*(theta>370)
        a0=-90.-alpha
        angle=mix(a0,a2,sweep)
        align=mix(.0,.17,sin(pi*sweep))
        stretch=1+align*sin(4*u-.34*t)
        zx=mix(length/(scale*r),pivot[2],sweep)
        zy=mix(1./scale,pivot[4],sweep)
        x=mix(px,pivot[0],sweep)
        y=mix(py,pivot[1],sweep)
        swingby=sin(pi*sweep)
        x+=link*(62+46*sin(t*.19+2*u))*swingby
        y+=(-74+35*cos(3*u+t*.131))*swingby
        deform=ease(sweep,.067,.916)
        final_pivot=(x,y,zx*stretch,angle,zy)
        pattern=AZURE if blue else ORANGE
        ink=stops(.51+.31*cos(.36*i+t*.2)+.18*bias,pattern)
        if blue:
            start=[blend(ink,0x3074B3,.4),ink,ink,blend(ink,WHITE,.33),blend(ink,WHITE,.52),ink]
        else:
            start=[blend(ink,0xC9223D,.36),ink,ink,blend(ink,WHITE,.24),blend(ink,WHITE,.45),ink]
        def bend(points,planes,tones):
            npts=interpolate(bar(r,thick,blue),points,deform)
            v0=[(.35*r,-thick),(.35*r,thick)]
            np=interpolate(v0,planes,deform)
            ns=[blend(a,b,ease(sweep,.14,.945)) for a,b in zip(start,tones)]
            return npts,np,ns
        return final_pivot,bend,ease(sweep,.32,.985)
    def center(self,c):
        rad=19*ease(self.t,719.,736.)
        disc(c,0,0,rad,0x7A0930)

def plate_title(c,id,t):
    face=EDGES[id]
    a=714.+14.*id
    e1=out(t,a,a+21.,3.4)
    e2=out(t,a+7.,a+26.,2.7)
    mast=title('hum',200,536,'hankengrotesk',-.059)
    if e1:
        with save(c):
            crop(c,30.,22.,mast.w+14,mast.h+26,0,False)
            mast.draw(c,33,33+(1-e1)*(mast.h+26),face,'left','top')
    if e2:
        with save(c):
            crop(c,425.,31.,178.,61.,0,False)
            title('Journal of sound',19,530,'hankengrotesk',-.016).draw(c,565,48+(1-e2)*57,face,'right')
            title('Vol. 08',19,520,'hankengrotesk',-.018).draw(c,565,73+(1-e2)*57,face,'right')

def press(c,id,t,take=0):
    if t<629.:return
    if t>=759.:
        edition(c,id);return
    plate=PLATE[id]
    stock=SHEETS[id]
    r=t-id*14
    roll=swing(r,701.,729.,.38,1.94,2.9)
    with save(c):
        # At contact each rolled wave fits the paper before it unfurls.
        # The eventual print can bleed to the stock's actual edge.
        if r>=724.75:crop(c,0.,0.,CW,CH,0,True)
        if roll>0:
            h=CH*roll
            y=(CH-h)*.615
            box(c,0,y,CW,h,stock)
        p=swing(r,710.,723.6,.59,1.58,2.)*(1.-swing(r,724.3,739.4,.42,1.91,2.77))
        dx=(70. if id else 47.)*p
        dy=(21. if id else 16.)*p
        with save(c,300.+dx,396.+dy,1.-.273*p,origin=(300.,396.)),save(c,*plate):
            q=Curve(id,t,take)
            if id:ruffle(c,0.,0.,27,q)
            else:flower(c,0.,0.,17,q)
        if t>=711.:plate_title(c,id,t)

@lru_cache(maxsize=2)
def master(id):
    a=sk.PictureRecorder()
    cv=a.beginRecording(sk.Rect.MakeXYWH(0,0,CW,CH))
    print_edition(cv,'blue' if id else 'red',0 if id else 1)
    return a.finishRecordingAsPicture()
@lru_cache(maxsize=2)
def paper_stock(id):
    # The paper has stopped moving in its own coordinates. Expose one
    # large print from the original vector plate, then integrate its area
    # through the minification hierarchy as the screen changes size.
    s,c=page(CW,CH,2.,None)
    print_edition(c,'blue' if id else 'red',0 if id else 1,marks=False)
    from area import Stock
    return Stock(s.makeImageSnapshot(),CW,CH,4)

def edition(c,id):
    if c.getTotalMatrix().getMaxScale()>1.37:
        c.drawPicture(master(id))
    elif not paper_stock(id).paint(c):
        c.drawPicture(master(id))
    else:
        # Keep small cover typography as a live outline down to the last pixel.
        plate_title(c,id,800.)

def plate_position(t,id):
    sign=1 if id else -1
    settle=swing(t,686.+7*id,760.+6*id,.53,2.05,2.67)
    sep=442.-119.*settle+36.*bump((t-724.)/14.81)
    spread=swing(t,774.+id*1.7,804.+id*1.7,.485,2.8,2.78)
    sep+=spread*351.
    z=.896-.025*settle-.238*spread
    y=635.-95.*spread-38.*bump((t-729.)/16.23)
    return CX+sign*sep,y,z
def duet(c,t,take=None):
    for id in (0,1):
        with save(c,*plate_position(t,id),origin=(CW*.5,CH*.5)):
            press(c,id,t,id if take is None else take)

def test():
    moments=(660,685,704,714,725,738,754,768,813)
    s,c=page(W*3,3*H,.26,FELT)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            duet(c,t)
    export(s,D/'cache'/'duet-A.png')
if __name__=='__main__':test()
