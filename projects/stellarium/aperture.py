"""Optical comparison. Ray directions come from the same clock as the desktop.
A small pinhole has a finite spread, so a sliver of the photosphere remains
readable on the wall for a little longer than a vector arc would.
"""
from state import *
COUNT=32
START=23.65
END=27.35
SLOT=256
ROWS=4
RADIUS=83.
HOLE=1.42
THROW=1300.
SUN=np.array([.41,-.38,-1.])
def passage(t):
    x,y,d,w,el,az=position(2024,clock_value(t*60)[0])
    return hypot(x,y),atan2(y,x),d,tan(radians(.5*w))*THROW*np.linalg.norm(SUN)
def phase(t):return np.clip((t-START)/(END-START),0.,1.)*(COUNT-1)
def kernel(radius):
    k=int(ceil(radius+1.))
    y,x=np.mgrid[-k:k+1,-k:k+1].astype('float32')
    m=np.clip(radius+.5-np.hypot(x,y),0.,1.)
    return m/m.sum()
def atlas(variant=1):
    path=C/f'aperture-1-{variant}.npy'
    if path.exists():return np.load(path)
    y,x=(np.mgrid[:SLOT,:SLOT].astype('float32')+.5-SLOT*.5)/RADIUS
    d=np.hypot(x,y)
    limb=np.clip(.39+.61*np.sqrt(np.maximum(0.,1.-d*d)),.0,1.)
    sun=np.clip((1.-d)*RADIUS+.5,.0,1.)*limb
    reference=passage(END)[1]
    result=np.zeros((ROWS*SLOT,COUNT//ROWS*SLOT),'float32')
    for i,t in enumerate(np.linspace(START,END,COUNT)):
        s,a,k,projection=passage(t)
        axis=a-reference+atan2(.56,-.83)
        if variant==2:s*=1.87
        separation=np.hypot(x-s*cos(axis),y-s*sin(axis))-k
        exposed=sun*np.clip(separation*RADIUS+.5,.0,1.)
        w=(.59 if variant==3 else HOLE)*RADIUS/projection
        aperture=kernel(w)
        blurred=cv.filter2D(exposed,-1,aperture,borderType=cv.BORDER_CONSTANT)
        blurred=cv.GaussianBlur(blurred,(5,5),.86)
        j,b=divmod(i,COUNT//ROWS)
        result[j*SLOT:(j+1)*SLOT,b*SLOT:(b+1)*SLOT]=blurred
    # More exposure during the move to compensate the smaller solid angle.
    high=result.max()
    table=np.uint8(np.clip(result/high*255.+.5,.0,255.))
    np.save(path,table)
    return table
if __name__=='__main__':
    for t in (23.65,24.,25.,26.,27.,27.35):print(t,passage(t))
    for k in (1,2):
        data=atlas(k)
        print(k,data.shape,[(int(x.min()),x.mean(),int(x.max())) for x in np.split(data,4)])

