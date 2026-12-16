"""Optically aligned glyphs, distance fields and measured handoffs."""
from typework import *
from machine import LCD
from dataclasses import dataclass

def sdf(sf,k,factor=5.):
    # Positive in the paper. Coverage in partially filled pixels corrects
    # subpixel position near the exact outline.
    a=pixels(sf)[:,:,3].copy()
    mask=np.uint8(a>127)
    plus=cv2.distanceTransform(1-mask,cv2.DIST_L2,5)
    minus=cv2.distanceTransform(mask,cv2.DIST_L2,5)
    dist=plus-minus
    dist=np.sign(dist)*(np.abs(dist)-.50)
    fringe=(a>0)&(a<255)
    dist[fringe]=.5-a[fringe]/255.
    return np.uint8(np.clip(np.round(128.+dist*factor/k),.0,255.))

@dataclass
class TypeTile:
    x:float
    y:float
    w:float
    h:float
    cluster:int
    image:object

def glyphs(string,size,weight=475,space=-.016,k=3,square=104):
    txt=word(string,weight,spacing=space)
    u=size/txt.units
    tiles=[]
    for gl,gx,gy,cl,_ in txt.chars:
        if gl.isEmpty():continue
        box=gl.computeTightBounds()
        x=(gx+box.centerX()-txt.mid[0])*u
        y=(txt.mid[1]-gy-box.centerY())*u
        w=box.width()*u;h=box.height()*u
        assert w<square-10 and h<square-10
        sf=surface(square*k,square*k)
        can=sf.getCanvas();can.clear(0)
        can.translate(square*k*.5,square*k*.5)
        can.scale(u*k,-u*k);can.translate(-box.centerX(),-box.centerY())
        can.drawPath(gl,fill('#ffffff'))
        tiles.append(TypeTile(x,y,w,h,cl,sdf(sf,k)))
    return tiles

def tile_buffer(c,tiles):
    arr=np.stack([q.image for q in tiles])
    layers,h,w=arr.shape
    image=c.texture_array((w,h,layers),1,arr.tobytes())
    image.repeat_x=image.repeat_y=False
    return image

def line_map(c,string,size,width=900,height=146,k=3,weight=480,space=-.022):
    sf=surface(width*k,height*k)
    can=sf.getCanvas();can.clear(0);can.scale(k,k)
    text(can,string,width/2.,height/2.,size,'#ffffff',weight,spacing=space)
    a=sdf(sf,k)
    return tex(c,a,False)

def project_review(i):
    # Exact same raster location as press.frag's rear strip at the splice.
    return rear_home().point((-(LCD[0]+(i-5.5)*3.29),LCD[1]-18.04,-13.126))
def rear_home():
    return Pose(a=(0.,.0,-13.126),xy=(960.,548.),s=11.42,yaw=180.,pitch=.0,roll=.0,lamp=-.139)

def strip_attr(t,i,tile,carry_stop=True):
    # Early introduction allows the next event to occupy the settled letter.
    cue=(.0,3.,5.,8.,9.1,10.3,14.4,15.9,17.7,19.1,20.,21.8,24.)[i]
    cut=power(393.+cue*1.3,430.+cue,t,2.)
    gather=power(429.+.37*cue,480.+.24*cue,t,2.)
    tight=power(464.+.82*cue,513.+.94*cue,t,2.11)
    spell=soft(477.+cue,499.+cue,t)
    exit1=soft(574.+.74*cue,612.+.43*cue,t)
    norm=1.-soft(601.+.4*cue,621.+.03*cue,t)
    spin=sin(.68*i-.037*(t-472.))
    h1=(.77,.91,.98,1.,.85,.69,.52,.73,.88,.77,.71,.56,.4)[i]
    g=tile
    baseX=(i+.5)*160.
    clumpX=960.+(i-5.5)*82.41
    finalX=960.+g.x
    x=mix(mix(baseX,clumpX,gather),finalX,tight)
    y=mix(540.+gather*(spin*68.+(i-5.5)*5.72),540.+g.y,tight)
    w=mix(mix(80.16,38.425,gather),g.w*.5+2.,tight)
    h=mix(mix(558.,277.*h1+12.*spin,gather),g.h*.5+3.,tight)
    if i<12:
        q=project_review(i)
        x=mix(x,q[0],exit1);y=mix(y,q[1],exit1)
        w=mix(w,2.59 if i else 4.15,exit1)
        h=mix(h,11.89 if i else 16.36,exit1)
        ink=soft(479.+cue,500.+cue,t)
        shape=spell*(1.-soft(575.+.70*cue,602.+.43*cue,t))
        cover=1.
        if i==0 and carry_stop:
            cover=1.-soft(615.,620.,t)
    else:
        x=finalX
        y=540.+tile.y-123.*(1.-out(504.,530.,t))
        w=tile.w*.5+2.;h=tile.h*.5+2.
        ink=1.;shape=1.
        cover=soft(506.,516.,t)*(1.-soft(585.,597.,t))
        if carry_stop and t>=571.:
            # The punctuation is the selector. It sweeps underneath the
            # collapsing baseline and stands on end in the first position.
            point=project_review(0)
            travel=soft(574.,614.,t)
            lift=soft(571.,603.,t)
            arc=57.3*bump(580.,615.,t)
            entry=soft(572.,583.,t)
            landing=soft(606.,618.,t)
            x=mix(finalX,point[0],travel)
            y=mix(540.+tile.y,point[1],lift)+arc
            w=mix(w,4.15,entry)+9.34*sin(pi*travel)
            h=mix(h,3.54,entry)+12.82*landing
            shape=1.-entry
            cover=1.
            exit1=landing
    refocus=smooth_trace(i,gather,tight)
    return [x,y,w,h,cut,gather,shape,ink,refocus[0],refocus[1],cover,exit1]
def smooth_trace(i,gather,tight):
    # Centers of separate temporal fragments in the same captured image.
    k=min(11,i)/11.
    x=1024.+k*238.
    y=711.-388.*soft(.14,.875,k)
    qx=(-291.,-265.,-230.,-185.,-143.,-62.,-48.,-168.,-205.,-224.,-191.,-157.,.0)[i]
    qy=(-283.,-177.,-96.,-59.,-25.,8.,40.,162.,198.,119.,197.,353.,.0)[i]
    return (x+qx,y+qy)

def window_layout(t,tiles,carry_stop=True,separate=True):
    a=np.asarray([strip_attr(t,i,q,carry_stop) for i,q in enumerate(tiles)],'f8')
    if not separate or t<=429. or t>=528.:return a
    # Stagger the narrowing of the windows without letting a leading plate
    # hide its neighbor. Open the smallest necessary gaps, then restore the
    # group's original center of mass. Kerning takes over near the baseline.
    strength=soft(429.,447.,t)*(1.-soft(509.,528.,t))
    offsets=[0.]
    for i in range(11):
        x,_,w,_=a[i,:4]
        nx,_,nw,_=a[i+1,:4]
        g,h=tiles[i:i+2]
        phase=a[i,6];phase_next=a[i+1,6]
        letter=min(phase,phase_next)
        narrow=mix(w,g.w*.5,phase)
        wide=mix(nw,h.w*.5,phase_next)
        kern=max(.0,g.x-h.x+.5*(g.w+h.w))
        minimum=narrow+wide+2.35*(1.-letter)-kern*letter*letter
        shortfall=minimum-(nx-x)
        change=.5*(shortfall+sqrt(shortfall*shortfall+1.69))
        offsets.append(offsets[i]+strength*change)
    a[:12,0]+=np.asarray(offsets)-np.mean(offsets)
    return a

class Slats:
    def __init__(self,c):
        self.c=c
        self.tiles=glyphs('Twelve frames.',76.,weight=472,space=-.024)
        assert len(self.tiles)==13
        self.glyph=tile_buffer(c,self.tiles)
        self.p=program(c,'slats')
        self.alternative=False
        self.carry_stop=True
        self.separate=True
        self.obj=c.vertex_array(self.p,[])
        setval(self.p,live=0,letters=1,negative=2)
    def draw(self,dst,t,src,archive):
        paper=(.962,.956,.925,1.)
        dst.use(paper)
        self.c.enable(gl.BLEND)
        self.c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        attrs=window_layout(t,self.tiles,self.carry_stop,self.separate).astype('f4')
        self.p['packet'].write(attrs.tobytes())
        setval(self.p,frame=t,plan=float(self.alternative),carry=float(self.carry_stop))
        src.use(0);self.glyph.use(1);archive.bind(self.p,2)
        self.obj.render(gl.TRIANGLES,vertices=6,instances=len(self.tiles))
        self.c.disable(gl.BLEND)
        return dst.resolve()
    def release(self):
        for i in [self.obj,self.glyph,self.p]:i.release()
