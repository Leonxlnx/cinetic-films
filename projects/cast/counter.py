"""Counter choreography for the expansion.

A g supplies the o in Join. A physical half turn converts each of the
other two bowls into the a in a different clipboard value. This only works
for this face and this sentence. Index pairs refer to real Inter contour
landmarks. The output is always the exact original shaped text.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from message import *
from leaf import draw_grid
import numpy as np


@lru_cache(40)
def contours(q):
    acc=[]
    for verb,points in q.screenpath():
        n=int(verb)
        if n==0:
            local=[[points[0].x(),points[0].y()]]
            indices=[0]
        elif n==5:
            acc.append((np.array(local,np.float64),indices))
        elif n in (1,2):
            ps=np.array([[p.x(),p.y()] for p in points])
            d=float(np.linalg.norm(ps[1:]-ps[:-1],axis=1).sum())
            t=np.linspace(0,1,max(4,math.ceil(d/1.125))+1)[1:,None]
            a,b=ps[:2]
            if n==1:s=a+t*(b-a)
            else:s=a*(1-t)**2+2*b*t*(1-t)+ps[2]*t*t
            local.extend(s.tolist())
            indices.append(len(local)-1)
        else:
            raise ValueError(f"Unexpected contour segment {n} in {q.text}")
    return tuple(acc)


def site(q):
    c=contours(q)[1][0]
    return (c.min(0)+c.max(0))*.5


def arc_segment(data,f,g):
    v,indices=data
    size=len(indices)-1
    loops=math.ceil(max(f,g,1)/size)+1
    v=np.concatenate([v[:-1]]*loops+[v[:1]])
    ix=[a+k*indices[-1] for k in range(loops) for a in indices[:-1]]
    i,j=ix[f],ix[g]
    if i<=j:return v[i:j+1]
    return v[j:i+1][::-1]


def equal_path(z,n):
    run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(z,axis=0),axis=1))]
    a=np.linspace(0,run[-1],n,endpoint=False)
    return np.stack((np.interp(a,run,z[:,0]),np.interp(a,run,z[:,1])),axis=1)


def marked(a,b,pairs):
    first=[]
    last=[]
    for (s,m),(t,n) in zip(pairs,pairs[1:]):
        x=arc_segment(a,s,t)
        y=arc_segment(b,m,n)
        length=max(len(x),len(y))
        first.append(equal_path(x,length))
        last.append(equal_path(y,length))
    return np.concatenate(first),np.concatenate(last)


G_TO_A_OUT=((0,53),(3,50),(4,49),(7,46),(9,43),(10,42),(11,41),(14,39),
            (17,35),(20,32),(23,29),(24,28),(25,27),(26,26),(27,25),(30,21))
G_TO_A_BOWL=((0,22),(3,17),(6,14),(9,11),(12,8))
G_TO_O_OUT=((0,12),(3,12),(4,12),(9,12),(11,12),(14,12),(17,15),(20,18),
            (23,20),(26,20),(27,22),(30,24))
G_TO_O_BOWL=((0,0),(3,3),(6,6),(9,9),(12,12))


@lru_cache(12)
def matched(a,b):
    if (a.text,b.text) not in (("g","a"),("g","o")):raise ValueError((a.text,b.text))
    ca,cb=contours(a),contours(b)
    expected=([31,13],[33,15] if b.text=="a" else [13,13])
    counts=tuple([len(l) for v,l in z] for z in (ca,cb))
    if counts!=expected:raise ValueError((counts,expected,"Changed variable master"))
    mx,my=site(a),site(b)
    axes=(G_TO_A_OUT,G_TO_A_BOWL) if b.text=="a" else (G_TO_O_OUT,G_TO_O_BOWL)
    spans=[]
    for first,last,pairs in zip(ca,cb,axes):
        u,v=marked(first,last,pairs)
        if np.linalg.norm(u[0]-u[-1])>2.0 or np.linalg.norm(v[0]-v[-1])>2.0:
            raise ValueError("Broken contour registration")
        spans.append((u-mx,(v-my)*np.array([1,-1 if b.text=="a" else 1])))
    return mx,my,spans


def travel(i,p):
    # Vertical acceleration allows two anchors to exchange sides in flight.
    lift=math.sin(PI*p)
    dx=(-49,-21,92)[i]*lift
    dy=(-48,-42,48)[i]*lift
    return np.array([dx,dy])


def path_at(src,dst,i,p):
    m0,m1,morph=matched(src,dst)
    center=mix(m0,m1,p)+travel(i,p)
    phi=math.sin(PI*p)
    yaw=(-.24,.22,-.27)[i]*phi
    pitch=(-.47,PI,-PI)[i]*(phi if i==0 else p)
    roll=(.11,-.22,.14)[i]*phi
    cr,sr,cy,sy=math.cos(roll),math.sin(roll),math.cos(yaw),math.sin(yaw)
    shape=skia.Path()
    shape.setFillType(skia.PathFillType.kWinding)
    for u,v in morph:
        pp=smooth(p,.0,.76) if i==0 else p
        m=mix(u,v,pp)
        x,y=m[:,0],m[:,1]
        a=pitch+phi*x*(.0045 if i==1 else -.0038)
        yp,zp=y*np.cos(a),y*np.sin(a)
        xp,z=cy*x-sy*zp,sy*x+cy*zp
        mag=1634/(1634-z-82*phi)
        out=np.stack((cr*xp-sr*yp,sr*xp+cr*yp),axis=1)
        pts=(out*mag[:,None]+center).tolist()
        shape.addPoly([skia.Point(*q) for q in pts],True)
    return shape,center-m1,phi


def turn(c,src,dst,i,p):
    if p<=.001:
        src.draw(c,INK)
        return site(src)-site(dst)
    if p>=.999:
        dst.draw(c,INK)
        return np.zeros(2)
    face,offset,heat=path_at(src,dst,i,p)
    l,u,r,d=bounds(face)
    if d-u<.1:return offset
    red=color(INK,REDINK,heat*(.07 if i==0 else 1))
    base=color(red,0x56211C,heat*.31)
    light=color(red,0xFFD8B8,heat**3*.36)
    tint=linear((l,u),(r,d),[(0,base),(.29,red),(.53,light),(.79,red),(1,base)])
    c.save()
    c.translate(1.0*heat,2.25*heat)
    c.drawPath(face,ink(0x501818,.79*heat))
    c.restore()
    c.drawPath(face,tint)
    return offset


@lru_cache(2)
def contact(second=False):
    a,b=out_text(second)
    fixed,venue,*_=parts(second)
    trigger=key_run()
    result=[]
    sources=tuple(trigger.letters())
    for i,full in enumerate((fixed,venue,b)):
        x=full.text.index("o" if not i else "a")
        point=full.span(x,x+1)
        result.append((sources[i],point,full.span(0,x),full.span(x+1)))
    return tuple(result)


@lru_cache(28)
def sleeve(q):
    # Use the subrange from the original full HarfBuzz run, preserving kerning at the edge.
    resolution=2.2
    l,t,r,d=q.box
    w=math.ceil((r-l)*resolution)+8
    h=math.ceil((d-t)*resolution)+8
    raster=skia.Surface(w,h)
    c=raster.getCanvas()
    c.clear(0)
    x=l-4/resolution
    y=t-4/resolution
    c.scale(resolution,resolution)
    c.translate(-x,-y)
    q.draw(c)
    image=raster.makeImageSnapshot()
    shader=image.makeShader(skia.TileMode.kDecal,skia.TileMode.kDecal,skia.SamplingOptions(skia.FilterMode.kLinear))
    return w,h,x,y,resolution,skia.Paint(Shader=shader,AntiAlias=True)


def unroll(c,q,from_x,offset,sign,reached,tone,p):
    x0,t0,x1,t1=q.box
    l,r=sorted(((x0-from_x)*sign,(x1-from_x)*sign))
    cx,cy=q.center
    if reached<l-75 or l>=r:return
    if p>=.999 or reached>r+6:
        return q.draw(c,tone,dx=float(offset[0]),dy=float(offset[1]))
    a=max(0.,reached)
    w,h,x,y,k,shader=sleeve(q)
    nx=3+math.ceil(q.w/4.15)
    ny=3
    x_axis=np.linspace(x,x+w/k,nx,dtype=np.float32)
    y_axis=np.linspace(y,y+h/k,ny,dtype=np.float32)
    distances=sign*(x_axis-from_x)
    radius=16+96*math.sin(PI*p)
    theta=np.clip((distances-a)/radius,0,PI*.5)
    sn,cs=np.sin(theta),np.cos(theta)
    z=radius*(1.-cs)
    flat=np.minimum(distances,a)
    x_axis=from_x+sign*(flat+radius*sn)
    xy=np.empty((ny,nx,2),np.float32)
    xy[:,:,0]=x_axis[None,:]+offset[0]
    amp=math.sin(PI*p)
    y_axis=cy+(y_axis[:,None]-cy)*(1+z*.00082)
    xy[:,:,1]=y_axis+offset[1]+z*(sign*.11-.225)
    xy[:,:,1]+=amp*np.minimum(distances,abs(t1-t0)*5)*(.068*sign-.091)
    # Front light follows the cylinder tangent, including the oblique highlight.
    lamp=.13*np.sin(2*theta)**5+.09*sn
    palette=np.array(split(tone),dtype=np.float32)
    edge=np.array(split(REDINK),dtype=np.float32)
    albedo=palette+(edge-palette)*np.minimum(sn[:,None]*1.3,1)
    rgb8=np.clip(albedo*(.54+.46*cs[:,None])+249*lamp[:,None],0,255).astype(np.uint32)
    aa=np.rint(np.clip(cs*8,0,1)*255).astype(np.uint32)
    col=((aa<<24)|(rgb8[:,0]<<16)|(rgb8[:,1]<<8)|rgb8[:,2]).tolist()
    draw_grid(c,xy,shader,col*ny,w,h)


def bend(c,q,from_x,offset,sign,reached,tone,p):
    """The actual run opens from an anchor along a centerline of constant arclength."""
    if p<.006:return
    if p>.995:return q.draw(c,tone,dx=float(offset[0]),dy=float(offset[1]))
    w,h,x,y,k,shader=sleeve(q)
    nx=3+math.ceil(q.w/6.75)
    ny=5
    dist=(np.linspace(x,x+w/k,nx,dtype=np.float32)-from_x)*sign
    if sign<0:dist=dist[::-1]
    travel=np.maximum(0,dist)
    u=travel/max(24,travel[-1])
    # Free edge releases later. It is still turning when the inner part has flattened.
    delay=.3*np.power(u,1.85)
    local=np.clip((p-delay)/(1-delay),0,1)
    angle=(1-local)*(PI*.5-.007)
    arc=np.sin(PI*local)
    pitch=.19*np.sin(u*PI)*arc+.18*sign*u*arc
    twist=sign*(.39-.66*u)*arc
    cb,sb=np.cos(angle),np.sin(angle)
    cp,sp=np.cos(pitch),np.sin(pitch)
    ct,st=np.cos(twist),np.sin(twist)
    tangent=np.stack((sign*cb*cp,sp,-sb*cp),axis=1)
    side=np.stack((-sign*cb*sp,cp,sb*sp),axis=1)
    norm=np.stack((sign*sb,np.zeros_like(sb),cb),axis=1)
    side=side*ct[:,None]+norm*st[:,None]
    normal=norm*ct[:,None]-side*st[:,None]
    center=np.empty_like(tangent)
    # Anchor the optical spacing at the original counter.
    center[0]=[sign*travel[0],0,0]
    center[1:]=center[0]+np.cumsum((tangent[:-1]+tangent[1:])*.5*np.diff(travel)[:,None],axis=0)
    cy=q.baseline-q.size*.31
    cross=np.linspace(y,y+h/k,ny,dtype=np.float32)[:,None,None]-cy
    points=center[None,:,:]+side[None,:,:]*cross
    lens=1650.
    m=lens/(lens-points[:,:,2:3])
    xy=m*points[:,:,:2]
    xy+=np.array((from_x+offset[0],cy+offset[1]),np.float32)
    base=np.array(split(tone),dtype=np.float32)
    spec=np.clip((-.27*normal[:,1]+.63*normal[:,0]*sign+.715*normal[:,2]),0,1)**24
    nz=np.maximum(0,normal[:,2])
    red=np.array(split(REDINK),dtype=np.float32)
    col=(base+(red-base)*sn_curve(sb))*(.67+.34*nz[:,None])
    col+=.42*247*spec[:,None]
    rgb8=np.clip(col,0,255).astype(np.uint32)
    vis=np.clip((nz-.024)*9,0,1)
    aa=np.rint(vis*255).astype(np.uint32)
    packed=(aa<<24)|(rgb8[:,0]<<16)|(rgb8[:,1]<<8)|rgb8[:,2]
    if sign<0:
        xy=xy[:,::-1]
        packed=packed[::-1]
    draw_grid(c,xy,shader,packed.tolist()*ny,w,h)


def sn_curve(x):
    return np.sin(x*.5*PI)[:,None]**1.48


def pressure_plate(c,t,second,end,style):
    # The paper picks up a faint reversed pressure before the three punches touch it.
    f=(t-when(second))*21/(end-when(second))
    for j,q in enumerate(out_text(second)):
        k=f-j*.59
        if not (1.<k<19.):continue
        show=spine(k,1.1,10.8,.43,2.1,3.8)
        gain=release(k,1.1,7.8,2.25)*(1-smooth(k,10.4,18.55))
        c.save()
        radius=93+q.w*.62*show
        clip(c,960-radius,365,960+radius,945)
        if style=="soft":
            q.draw(c,0x44332F,.16*gain,dx=-1.24,dy=-1.87)
            q.draw(c,SNOW,1)
            q.draw(c,0xA9A2A0,.162*gain)
        elif style=="ink":
            q.draw(c,0x390C08,.27*gain,dx=-.9,dy=-1.85)
            q.draw(c,SNOW,1,dx=0,dy=.2)
            q.draw(c,0xC6BFBC,.50*gain)
        else:
            q.draw(c,0x5C4B49,.30*gain,dx=-1.42,dy=-2.51)
            q.draw(c,SNOW,1,dy=-.02)
            q.draw(c,0xA9A2A0,.34*gain)
        c.restore()


def develop(c,q,from_x,offset,sign,reached,tone,p):
    # A monotone cylindrical front. The panel under the letters would be invisible,
    # so keep only the actual strokes and the small shadow that their height casts.
    if p<=.001:return
    l,t,r,d=q.box
    lo,hi=sorted(((l-from_x)*sign,(r-from_x)*sign))
    cx,cy=q.center
    if reached>hi+4 or p>.996:
        q.draw(c,tone,dx=float(offset[0]),dy=float(offset[1]))
        return
    w,h,x,y,k,shader=sleeve(q)
    nx=5+math.ceil(q.w/4.5)
    ny=3
    x_axis=np.linspace(x,x+w/k,nx,dtype=np.float32)
    y_axis=np.linspace(y,y+h/k,ny,dtype=np.float32)
    distances=sign*(x_axis-from_x)
    shiver=math.sin(PI*p)
    radius=13+158*shiver**.79
    front=reached-radius*.73
    if front+radius*(PI*.5)<lo:return
    theta=np.clip((distances-front)/radius,0,PI*.5)
    sn,cs=np.sin(theta),np.cos(theta)
    z=radius*(1.-cs)
    flat=np.minimum(distances,front)
    x_axis=from_x+sign*(flat+radius*sn)
    xy=np.empty((ny,nx,2),np.float32)
    xy[:,:,0]=x_axis[None,:]+offset[0]
    y_axis=cy+(y_axis[:,None]-cy)*(1+z*.00089)
    side=1 if cy>640 else -1
    pos=distances/max(40,hi)
    y0=z*(.048*sign+.073*side)
    xy[:,:,1]=y_axis+offset[1]+y0+side*.052*shiver*distances
    # Limit the surface to its actual facing side.
    lamp=.24*np.sin(2*theta+.22)**13+.095*sn
    palette=np.array(split(tone),dtype=np.float32)
    edge=np.array(split(REDINK),dtype=np.float32)
    albedo=palette+(edge-palette)*np.minimum(sn[:,None]*1.67,1)
    rgb8=np.clip(albedo*(.75+.25*cs[:,None])+249*lamp[:,None],0,255).astype(np.uint32)
    face=np.clip((cs-.027)*4.62,0,1)
    aa=np.rint(face*255).astype(np.uint32)
    col=((aa<<24)|(rgb8[:,0]<<16)|(rgb8[:,1]<<8)|rgb8[:,2]).tolist()
    shadow=xy.copy()
    shadow[:,:,0]+=z*.079
    shadow[:,:,1]+=z*.149
    darkness=np.rint(47*face*sn).astype(np.uint32)
    draw_grid(c,shadow,shader,((darkness<<24)|np.uint32(0x291F1D)).tolist()*ny,w,h)
    draw_grid(c,xy,shader,col*ny,w,h)


def printed(c,q,from_x,offset,sign,reached,tone,p):
    if p<.004:return
    at(c,*offset)
    x=from_x+sign*reached
    if p<.999:
        c.save()
        facet(c,-3900 if sign>0 else x,x if sign>0 else 3900,-.52,q.center[1])
        q.draw(c,tone)
        c.restore()
        c.save()
        facet(c,x-11,x+11,-.52,q.center[1])
        q.draw(c,REDINK)
        c.restore()
    else:q.draw(c,tone)
    c.restore()


def counter(c,t,second=False,option="unroll"):
    if option in ("imprint","rush","leaflet","spool"):
        from letterpress import press_response
        return press_response(c,t,second,option)
    anchor=when(second)
    end=2388 if second else 1943
    if t<anchor+1:return arc_insert(c,t,second)
    if t>=end:return destination(c,t,second)
    if option in ('ink','pressed','soft'):
        pressure_plate(c,t,second,end,option)
    # The important strokes run at the same rate on each repeat. A new venue has different widths.
    for i,(src,dst,left,right) in enumerate(contact(second)):
        k=(end-anchor)/21
        p=spine((t-anchor)/k,(.00,1.04,1.7)[i],(14.1,14.8,15.2)[i],.52,2.1,2.81)
        shift=turn(c,src,dst,i,p)
        x=dst.center[0]
        goal=max(abs(left.box[0]-x),abs(right.box[2]-x))
        r=spine((t-anchor)/k,4.76+.5*i,(20.2,20.7,21.)[i],.36,2.25,2.95)
        if r>.0001:
            edge=(goal+26)*r
            heat=math.sin(PI*p)
            col=color(INK,REDINK,heat*(.07 if i==0 else .87))
            fn={"unroll":unroll,"print":printed,"bend":bend,"ink":bend,"pressed":develop,"curve":develop,"soft":develop}[option]
            for sign,row in ((-1,left),(1,right)):fn(c,row,x,shift,sign,edge,col,r)
    marker(c,out_text(second)[1],smooth(t,end-5,end))


def study(c,t,second=False,option="unroll"):
    c.clear(argb(SNOW))
    compose(c,0,0,W,H,0,1.30)
    counter(c,t,second,option)
