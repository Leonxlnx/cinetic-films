"""Calculated marine surface and soft scattering for the depth guide.
This is the illustrated backdrop of a fictional web feature. No generic
image or screen texture is used for the waves.
"""
from paint import *
import cv2
cv2.setNumThreads(1)
def spectral(x):
    return np.array(x,dtype='float32')
def fluence(w=1984,h=1680,seed=224):
    r=np.random.default_rng(seed)
    xx=np.linspace(-1,1,w,dtype=np.float32)[None,:]
    yy=np.linspace(0,1,h,dtype=np.float32)[:,None]
    def n(cols,rows):
        return cv2.resize(r.standard_normal((rows,cols),dtype=np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    # Perspective rays from under the surface. The scattering source sits high and off-axis.
    dx=xx+.33
    dy=yy+.11
    u=dx/(dy+.12)
    total=0.
    for j in (3,7,10,20,41,95,157,333):
        coeff=r.random(4,dtype=np.float32)
        total+=np.sin(j*u+coeff[0]*pi*2)*np.sin(.6*j*u+coeff[1]*pi*2)*(j/10)**-.33
    shaft=np.clip(.43+.15*total,.11,1.35)
    near=np.exp(-((xx+.41)*.8)**2-(yy*1.52)**2)
    haze=.11*n(7,7)+.037*n(17,17)+.019*n(42,40)+.008*n(132,137)
    energy=np.exp(-yy*6.8)*(1+haze)*(.72+.62*shaft)*near
    uplink=.76*np.exp(-yy*4.9)*(1+haze*.48)*np.exp(-(xx+.33)**2)
    # Integrate short bands of teal and cobalt through a column of water.
    rgb=(spectral([3.5,10,26])[None,None,:]+
         spectral([1.5,49,84])[None,None,:]*np.exp(-yy*2.7)[...,None]+
         spectral([.7,87,129])[None,None,:]*energy[...,None]+
         spectral([53,75,92])[None,None,:]*np.maximum(energy-.33,0)[...,None]+
         spectral([9,37,42])[None,None,:]*uplink[...,None])
    # Reflecting surface. Projected wavelengths compress toward the horizon.
    cap=int(h*.184)
    pre=np.arange(cap,dtype=np.float32)[:,None]/cap
    ux=xx*1.3/(1.27-pre)
    uy=pre/(1.3-pre)*.88
    phase=np.zeros((cap,w),np.float32)
    gx=phase.copy();gy=phase.copy()
    for j in range(24):
        theta=r.uniform(-.85,.85)
        k=17*2**(j*.24)
        wgt=1/(1+j*.062)
        amp=.47*wgt
        a,b=math.sin(theta),math.cos(theta)
        field=(ux*a+uy*b+.00086*phase)*k+r.uniform(0,pi*2)
        phase+=amp*np.cos(field)
        gx+=a*amp*np.sin(field);gy+=b*amp*np.sin(field)
    normal=gy+.67*gx
    sparkle=np.exp(-((normal-.35)*4)**2-.39*gx**2)
    tangent=np.exp(-((normal+.32)*1.62)**2)
    pool=(.25+.71*np.exp(-2.2*(dx/.94)**2))[:,:]
    ripples=((.79*sparkle+.31*tangent-.23*phase-.52)*(1-pre)**.72*pool)
    rgb[:cap]+=ripples[...,None]*spectral([64,100,93])
    # Subsurface scattered highlights, localized to the sun patch.
    window=np.exp(-6.1*(xx+.33)**2-(yy-.045)**2*68)
    rgb+=(window*(.49+.55*shaft))[...,None]*spectral([90,62,47])
    rgb+=np.exp(-(xx+.3)**2*113-(yy-.018)**2*275)[...,None]*spectral([29,26,17])
    # Fine marine snow at multiple distances.
    out=np.clip(rgb,0,254).astype(np.uint8)
    for i in range(3200):
        x,y=r.integers(0,w),r.integers(0,h)
        rad=float(min(.003,.00028*r.pareto(2.28)+.0001))*w
        if rad<.58:continue
        color=(spectral([120,203,222])*r.uniform(.13,1.1))
        if np.mean(color)<out[y,x].mean():continue
        cv2.circle(out,(int(x*4),int(y*4)),int(round(rad*4)),tuple(map(float,color)),thickness=-1,lineType=cv2.LINE_AA,shift=2)
    grain=r.standard_normal((h,w,1),dtype=np.float32)
    out=np.clip(out+grain*1.33,0,255).astype('uint8')
    return out
def render():
    arr=fluence()
    cv2.imwrite(str(ROOT/'files'/'ocean.jpg'),arr[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,97])
    cv2.imwrite(str(ROOT/'style'/'ocean.jpg'),cv2.resize(arr,(700,593),interpolation=cv2.INTER_AREA)[:,:,::-1])
    im=cv2.imread(str(ROOT/'files'/'gulf.jpg'))
    w=cv2.resize(im,(700,394),interpolation=cv2.INTER_AREA)
    pre=cv2.GaussianBlur(w,(0,0),22)
    cv2.imwrite(str(ROOT/'files'/'desk.jpg'),pre,[cv2.IMWRITE_JPEG_QUALITY,97])
if __name__=='__main__':render()

