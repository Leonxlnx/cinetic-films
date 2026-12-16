"""Textured calligraphic strokes in the plane of the sentence.

Each cubic carries position, *diameter* and optional shear. The bristle mat
can be exposed left-to-right or carried by the growing end of a new stroke.
"""
from point import *
import random
SAMPLE=sk.SamplingOptions(sk.FilterMode.kLinear)
@memo(15)
def medium(name):
    pigment=image('assets/'+name+'.png').makeRasterImage()
    if not pigment:raise FileNotFoundError(name)
    return pigment,pigment.makeShader(sk.TileMode.kClamp,sk.TileMode.kClamp,SAMPLE)
def dd(a,b,c,d,p):
    t=1.-p
    return 3.*((b-a)*t*t+2.*(c-b)*p*t+(d-c)*p*p)
def strip_point(track,t):
    x,y,r=zip(*track)
    X,Y,W=cubic(*x,t),cubic(*y,t),.5*cubic(*r,t)
    dx,dy=dd(*x,t),dd(*y,t)
    mag=hypot(dx,dy)
    if mag<1.e-5:return X,Y,0.,W
    return X,Y,-dy*W/mag,dx*W/mag
@memo(170)
def coords(steps):
    return [k/steps for k in range(steps+1)]
@memo(128)
def triangles(nx,ny):
    """Split across the brush as well as along it. A two-edge ruled strip
    produces a visible change of tangent at every triangle on a tapered hit."""
    idx=[]
    for i in range(nx):
        for j in range(ny):
            a=i*(ny+1)+j
            b=a+ny+1
            idx.extend([a,a+1,b,b,a+1,b+1])
    return idx
def mesh(c,points,uv,nx,ny,shader,opacity=1.,cells=None):
    geom=sk.Vertices.MakeCopy(sk.Vertices.VertexMode.kTriangles_VertexMode,
                              points,uv,None,triangles(nx,ny) if cells is None else cells)
    pen=sk.Paint(Shader=shader,Alphaf=sat(opacity),AntiAlias=True)
    c.drawVertices(geom,pen)
def swipe(c,name,track,b=1.,a=0.,opacity=1.,steps=36,
          pressure=1.,tangent=0.,slide=0.,taper=0.,flip=False,roll=False,bands=0):
    a,b=sat(a),sat(b)
    if b-a<=.0001 or opacity<.002 or pressure<.001:return
    img,shader=medium(name)
    w,h=img.width()-1,img.height()-1
    vtx=[]
    uv=[]
    if not bands:bands=5 if steps<20 else 11
    for u in coords(steps):
        t=lerp(a,b,u)
        x,y,vx,vy=strip_point(track,t)
        force=pressure
        if taper>0.:force*=1.-.978*smoothed(u,1.-taper,1.)
        v1,v2=(vx+vy*tangent)*force,(vy-vx*tangent)*force
        xtex=lerp(u,t,slide)
        xtex=.5+w*(1.-xtex if flip else xtex)
        for v in coords(bands):
            vtx.append((x+v1*(2.*v-1.),y+v2*(2.*v-1.)))
            uv.append((xtex,.5+h*(1.-v if roll else v)))
    mesh(c,vtx,uv,steps,bands,shader,opacity)
smoothed=smooth
def pcurve(a,b,c,d):return (a,b,c,d)
def peak(x,y,w,h,ang=0.):
    """Studio flat with pressure on the approach and dry lift."""
    u,v=cos(radians(ang)),sin(radians(ang))
    return tuple((x+u*dx*w-v*dy*h,y+v*dx*w+u*dy*h,h*stroke) for dx,dy,stroke in (
        (-.5,.04,.65),(-.32,-.03,1.3),(.25,-.06,1.17),(.5,.018,.82)))
def front(path,t):
    return strip_point(path,sat(t* .89+.038))[:2]
def inked(c,title,sz,pos,path,pigment='oxide',amount=1.,field=DARK):
    title.stamp(c,pos,sz,field)
    c.save()
    c.translate(*pos)
    c.scale(sz,sz)
    c.clipPath(title.whole.path,doAntiAlias=True)
    c.scale(1./sz,1./sz)
    c.translate(-pos[0],-pos[1])
    swipe(c,pigment,path,amount)
    c.restore()
def compare():
    b=Board(1460,ratio=1480/1920)
    c=b.c
    title=shape('In Cursor,')
    for j in range(3):
        y=248+j*478
        pos=title.locate(153,X,y)
        path=peak(X,y,921,239,-1.7)
        if j==0:
            swipe(c,'cinder',peak(X-33,y+18,840,193,1.5),tangent=-.08)
            swipe(c,'oxide',path,tangent=-.18)
            title.stamp(c,pos,153,INK)
        elif j==1:
            swipe(c,'straw',peak(X+31,y+48,924,170,-4.5),tangent=.12)
            swipe(c,'lapis',path,tangent=-.17)
            title.stamp(c,pos,153,PAPER)
        else:
            title.stamp(c,pos,153,DARK)
            inked(c,title,153,pos,peak(X+210,y,600,263,-6.7))
            swipe(c,'oxide',peak(X+53,y+86,530,16,-2.5),taper=.24)
        arrow(c,Spot(1334.,y+40,-5.,1.32))
    b.save('proofs/ink-reserves.jpg')
if __name__=="__main__":compare()
