"""A rolling tennis ball with one continuous seam on the sphere.

Each band edge is a small geodesic offset of the same spherical curve.
Only the portions on the visible hemisphere are projected. Spin around the
view axis and real tumble can be mixed independently of squash on contact.
"""
from paint import *
from brand import CREAM,CLOUD,PEN,FLAME,TAPE,LILAC
import random

@memo(64)
def seam_points(n,thickness=.051):
 out=[]
 for i in range(n):
  a=i/n*tau
  # A closed third-harmonic seam. Because b=1-a the sum of the
  # squared coordinates is 1. Its waist has no corner at the equator.
  m=.66;b=1-m;f=2*sqrt(m*b)
  x=m*cos(a)-b*cos(3*a)
  y=m*sin(a)+b*sin(3*a)
  z=f*cos(2*a)
  vx=-m*sin(a)+3*b*sin(3*a)
  vy=m*cos(a)+3*b*cos(3*a)
  vz=-2*f*sin(2*a)
  nrm=sqrt(vx*vx+vy*vy+vz*vz)
  ux=(y*vz-z*vy)/nrm
  uy=(z*vx-x*vz)/nrm
  uz=(x*vy-y*vx)/nrm
  out.append((x,y,z,ux,uy,uz))
 return out

def strip(c,spin,n,pitch,yaw,tint,thickness=.05,o=1):
 sa,ca=sin(yaw),cos(yaw)
 sb,cb=sin(pitch),cos(pitch)
 norm=sin(thickness)
 offset=cos(thickness)
 def turn(x,y,z):
  return ca*x+sa*z,cb*y+sb*(sa*x-ca*z),sb*y+cb*(ca*z-sa*x)
 series=[]
 for x,y,z,u,v,w in seam_points(n):
  xc,yc,zc=turn(x,y,z)
  dx,dy,_=turn(u,v,w)
  series.append((xc*offset+dx*norm,yc*offset+dy*norm,
                 xc*offset-dx*norm,yc*offset-dy*norm,zc))
 # Begin on the hidden half. Make one path per contiguous visible arc.
 seed=next((i for i,p in enumerate(series)if p[4]<0),0)
 data=series[seed:]+series[:seed+1]
 left=[];right=[]
 with move(c,0,0,1,spin):
  before=data[0]
  for now in data[1:]:
   if (before[4]<0)!=(now[4]<0):
    t=-before[4]/(now[4]-before[4])
    a,b,d,e=(lerp(before[j],now[j],t)for j in range(4))
    left.append((a*1.007,b*1.007));right.append((d*1.007,e*1.007))
   if now[4]>=0:
    left.append(now[:2]);right.append(now[2:4])
   elif left:
    shape(c,path(left+right[::-1],True),tint,o)
    left=[];right=[]
   before=now
@memo(8)
def flecks(n):
 r=random.Random(8261)
 return [(r.random()*tau,math.asin(2*r.random()-1),r.random()*.025+.015,
          r.randrange(2))for _ in range(n)]

def ball(c,x,y,r,k=FLAME,spin=0,tumble=0,pitch=.038,bounce=0,seam=1,texture=1,light=.72,paint=CREAM,seam_width=.051):
 if r<=.001:return
 q=1-.138*bounce
 with move(c,x,y,r/sqrt(q),zy=r*q):
  p=P().addCircle(0,0,1)
  shape(c,p,k)
  with mask(c,p):
   if seam>.001:
    n=72 if r<28 else 128 if r<74 else 208
    strip(c,spin,n,pitch,tumble,paint,seam_width,seam)
   if texture>0 and r>=32:
    # Printed flecks are surface samples. They stay attached during spin.
    sa,ca=sin(tumble),cos(tumble)
    sb,cb=sin(pitch),cos(pitch)
    with move(c,0,0,1,spin):
     for a,b,w,q0 in flecks(42):
      vx,vy,vz=cos(a)*cos(b),sin(a)*cos(b),sin(b)
      z=sb*vy+cb*(ca*vz-sa*vx)
      if z<=.16:continue
      x1=ca*vx+sa*vz;y1=cb*vy+sb*(sa*vx-ca*vz)
      line(c,x1,y1,x1+w,y1-w*.51,.013,0x542a22 if q0 else WHITE,
           .2*texture*sat(z*2))
   if light>0:
    dot(c,0,0,1,radial(-.45,-.58,1.73,[(WHITE,.18*light),(WHITE,0),(0x7d2315,0),(0x762210,.23*light)],[0,.49,.59,1]))
def board():
 s,c=dest(W//2,H//2,LILAC)
 c.scale(.5,.5)
 for i in range(12):
  r,k=divmod(i,4)
  ball(c,240+480*k,185+355*r,130,FLAME if r!=2 else TAPE,
      -28+18*k,(.13*r+.29*k),.04+.113*r,texture=r/2,light=.5*r)
 write_snapshot(s,D/'proof/ball.png')
if __name__=='__main__':board()
