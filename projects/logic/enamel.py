"""Stationary macro lens. Ray-intersect the spun shell, rubber grip and chrome handlebar.
The separate plates let the real striker rotate on its pivot at display frame rate.
Run only through the render queue. Exports individual material assets, never a movie.
"""
from draw import *
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
ANGLE=radians(12.)
S,C=sin(ANGLE),cos(ANGLE)
R=284.
H=214.
BAR_Y=203.
BAR_R=68.
PLATES={'cap':(-298,-246,596,354),'rod':(-1050,76,2100,252),'ball':(-40,-40,80,80),'drum':(-90,-90,180,180)}
def unit(v):return np.clip(v,0.,1.)
def sm(x,a,b):
    v=unit((x-a)/(b-a))
    return v*v*(3.-2*v)
def window(v,lo,hi,f=.02):
    return sm(v,lo-f,lo+f)*sm(v,hi+f,hi-f)
def color(r,g,b):return np.stack(np.broadcast_arrays(r,g,b),axis=-1).astype('f')
def mix(x,y,k):
    if isinstance(k,np.ndarray)and k.ndim==2:k=k[:,:,None]
    return x+(np.asarray(y,dtype='f')-x)*k
def norm(x,y,z):
    inv=1/np.maximum(np.sqrt(x*x+y*y+z*z),.0001)
    return x*inv,y*inv,z*inv
def studios(nx,ny,nz,gloss=.055):
    # Softboxes and black flags in a spherical studio. The equations sample the
    # direction of the reflected camera ray, rather than a gradient on the image.
    rx,ry,rz=2*nz*nx,2*nz*ny,2*nz*nz-1
    az=np.arctan2(rx,rz)
    elev=ry-.045*rx
    sky=sm(elev,.15,-.93)
    floor=sm(elev,.08,.54)
    a=.082+.61*sky+.49*floor
    a*=1-.76*window(az-.24*elev,-1.64,-.51,gloss*2)
    a*=1-.5*window(az+.27*elev,.05,.97,gloss*2)*sm(elev,.62,-.25)
    a+=.18*window(elev,-.34,-.03,.22)
    a+=.93*window(az-.2*elev,-1.40,-.68,gloss)*window(elev,-.93,-.33,gloss*1.35)
    a+=.82*window(az+.035*elev,-1.82,-1.70,gloss*.66)*window(elev,-.88,.5,gloss)
    a+=.78*window(az+.18*elev,-.58,.44,gloss)*window(elev,-.92,-.76,gloss*.66)
    a+=.74*window(az-.48*elev,.93,1.56,gloss*.85)*window(elev,-.72,.57,gloss)
    a+=.42*window(az+.12*elev,1.79,1.83,gloss)*window(elev,-.76,.63,gloss)
    a*=1-.93*window(elev-.11*rx,.10,.26,gloss*.74)
    a*=1-.82*sm(elev,.78,.97)
    a+=.64*window(elev-.17*rx,.29,.34,gloss*.68)*sm(rx,.65,.0)
    a+=.30*window(elev-.08*rx,.43,.70,gloss)
    a+=.36*sm(np.abs(az),2.6,3.14)
    return a,az,elev
def chrome(nx,ny,nz,rough=.045,tint=(1.,1.,1.)):
    a,az,h=studios(nx,ny,nz,rough)
    a=np.minimum(a,1.)
    a=a*(.98-.19*sm(h,.54,1))
    v=6+244*a
    return color(v+7*h,v*.992+2,v*.97+12-14*h)*np.asarray(tint,dtype='f')
def black(nx,ny,nz):
    a,az,h=studios(nx,ny,nz,.17)
    w=unit(-.57*nx-.74*ny+.31*nz)
    v=3+16*a*a+16*w+16*(1-nz)**2
    return color(v*.92,v+1.1,v*1.083+4)
def red(nx,ny,nz):
    a,az,e=studios(nx,ny,nz,.089)
    key=unit(-.58*nx-.55*ny+.52*nz)
    warm=unit(.53*nx-.45*ny+.73*nz)
    bounce=unit(.90*nx+.28*ny-.15*nz)
    rim=(1-nz)**2
    r=136+98*key**.66+52*warm+50*bounce+8*rim
    g=7+32*key+18*warm+17*bounce
    b=5+16*key+14*warm+10*bounce
    base=color(r,g,b)
    # Large overhead diffuser, two slender cards and a hard strip of ceiling.
    softbox=window(az-.36*e,-1.36,-.18,.19)*window(e,-.87,-.57,.14)
    sweep=window(e-.20*nx,-.715,-.696,.026)*window(az,-1.35,-.34,.07)
    white=window(az-.18*e,-1.58,-1.25,.04)*window(e,-.81,-.32,.08)
    right=window(az-.38*e,1.74,2.09,.08)*window(e,-.73,.27,.11)
    right+=window(az-.38*e,2.16,2.26,.048)*window(e,-.74,.34,.08)
    reflection=unit(.035+.22*rim)*a+.33*softbox+.15*sweep+.235*white+.40*right
    out=mix(base,(255,239,210),unit(reflection))
    out+=color(4,4,10)*rim[...,None]
    out*=1-.26*window(e-.18*nx,.35,.67,.26)[:,:,None]
    return out
def cap(x,v,rnd,pitch):
    # Orthographic ray through the true surface of revolution x^2/r^2+y^2/h^2+z^2/r^2=1.
    # Rotate first to put the handlebar twelve degrees below the viewer.
    alpha=1./H**2;beta=1./R**2
    a=alpha*S*S+beta*C*C
    b=(beta-alpha)*v*C*S
    d=(alpha*C*C+beta*S*S)*v*v+x*x*beta-1
    disc=b*b-a*d
    w=(np.sqrt(np.maximum(0.,disc))-b)/a
    y=v*C-w*S
    z=v*S+w*C
    ny=alpha*y
    nx,nvy,nz=norm(x*beta,ny*C+beta*z*S,beta*z*C-ny*S)
    # Rolled bead and steel lip below the truncated dome.
    dx=np.minimum(abs(x)/R,1.)
    root=np.sqrt(1.-dx*dx)
    vv=(v-S*R*root)/C
    height=(disc>=0)&(y<=0)
    walls=(vv>=0)&(vv<16)&(abs(x)<R)
    m=np.where(walls,1.,0.)
    nx=nx*(1-m)+(x/R)*m
    nvy=nvy*(1-m)+S*root*m
    nz=nz*(1-m)+C*root*m
    body=red(nx,nvy,nz)
    # Recess and a thin taper at the edge catch the side light.
    hem=window(vv,-.45,4,.65)
    body*=1.-.28*hem[:,:,None]
    highlight=window(vv,4,6,.68)
    body=mix(body,(255,165,101),highlight*.38)
    h=(vv-12.)/5.15
    radius=R+1.4
    bx=np.clip(x/radius,-1.,1.)
    bz=np.sqrt(1.-bx**2)
    hr=unit(1.-h*h)**.5
    bh=np.clip(h,-1.,1.)
    edge=red(bx*hr,bh*C+bz*hr*S,bz*hr*C-bh*S)
    edge*=.93
    m=(abs(h)<1.)&(abs(x)<radius)
    body=np.where(m[:,:,None],edge,body)
    body*=.88+.12*sm(vv[:,:,None],17,14)
    m=height|walls|m
    ai=unit(.5+(1.-np.sqrt((x/R)**2+(v/np.hypot(H*C,R*S))**2))*H/pitch)
    fill=unit(.5+(R-abs(x))/pitch)*unit(.5+(vv+8)/pitch)*unit(.5+(16.-vv)/pitch)
    bead=unit(.5+(radius-abs(x))/pitch)*unit(.5+(1.-abs(h))*5.15/pitch)
    m=np.maximum.reduce([np.where(vv<=0,ai,0),fill,bead])
    # Machined shell texture follows polar angle. Suppress subpixel widths.
    rough=rnd.normal(0,1.12,x.shape).astype('f')
    body+=rough[:,:,None]
    body+=np.sin(2.84*v+np.cos(.071*x)*2)[:,:,None]*.215
    return body,m
def rod(x,v,rnd,pitch):
    # Rubber grip, stop collar, turned collar and chrome tube.
    r=np.full_like(x,BAR_R)
    # The handlebar enters from the left. The grip has an outer bead at its inner end.
    q=x+460
    body=sm(q,6,-8)
    ridge=np.exp(-((q+14.)/9.5)**2)
    base=r+19.5*body+9*ridge+6*window(q,8,66,2)
    base+=2*window(q,11,15,2)+2*window(q,58,62,2)
    phase=(q+31.+.092*(v-BAR_Y))*tau/9.8
    fold=sm(q,-25,-31)*sm(q,-470,-464)
    base+=fold*(.97*np.cos(phase)-1.33)
    slope=np.gradient(base,axis=1)/pitch
    a=(v-BAR_Y)/base
    alpha=unit(.5+(base-abs(v-BAR_Y))/pitch)
    a=np.clip(a,-1.,1.)
    nx,ny,nz=norm(-slope,a,np.sqrt(1-a*a))
    surface=chrome(nx,ny,nz,.080)
    knurl=unit(.47+.49*np.cos(phase))*fold
    rubber=black(nx,ny,nz)
    rubber*=.67+knurl[:,:,None]*.45
    rubber+=color(2.1,2.9,5.6)
    # Fine rubbed texture on the high crests.
    noise=rnd.standard_normal(x.shape).astype('f')
    rubber+=noise[:,:,None]*(1.6+knurl[:,:,None]*1.35)
    surface+=noise[:,:,None]*.9
    f=sm(q,8,6)
    surface=mix(surface,rubber,f)
    collar=window(q,16,57,1.75)
    surface=mix(surface,black(nx,ny,nz),collar*.95)
    mask=sm(abs(x),62,162)
    surface*=.23+.77*mask[:,:,None]
    return surface,alpha
def ball(x,v,rnd,pitch):
    nx=x/36.;ny=v/36.
    r=1.-nx*nx-ny*ny
    nz=np.sqrt(np.maximum(0.,r))
    col=black(nx,ny,nz)*1.5
    col+=color(5,5,8)
    col+=rnd.normal(0,.84,nx.shape).astype('f')[:,:,None]
    return col,unit(.5+r*18./pitch)
def drum(x,v,rnd,pitch):
    radius=86.
    nx=x/radius;ny=v/radius
    r=1.-nx*nx-ny*ny
    nz=np.sqrt(np.maximum(0.,r))
    col=red(nx,ny,nz)
    return col,r>=0
def plate(name,scale=2):
    guard.budget(D,10)
    x,y,w,h=PLATES[name]
    a=np.arange(w*scale,dtype='f')/scale+x+.5/scale
    b=np.arange(h*scale,dtype='f')/scale+y+.5/scale
    out=np.zeros((len(b),len(a),4),dtype=np.uint8)
    rand=np.random.default_rng(535635)
    for k in range(0,len(b),96):
        X,Y=np.meshgrid(a,b[k:k+96])
        col,mask=globals()[name](X,Y,rand,1/scale)
        out[k:k+96,:,:3]=np.clip(col[:,:,::-1]+.5,0,255).astype('uint8')
        out[k:k+96,:,3]=mask*255
    assert cv2.imwrite(str(CACHE/f'{name}.png'),out,[cv2.IMWRITE_PNG_COMPRESSION,2])
    print(f'{name} {w*scale} x {h*scale}',flush=True)
if __name__=='__main__':
    for name in sys.argv[1:] or PLATES:plate(name,3 if name=='ball' else 2)
