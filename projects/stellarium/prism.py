"""An optician's year. Solid glyphs cut from absorbing glass.
A signed-distance volume is traced from the current camera through each
letter, with a second interior path for the back face.
"""
from design import *
from state import Screen
from desktop import YEAR
from scipy.interpolate import PchipInterpolator
SDF_N=1032
CAP=780
WIDTH=SDF_N/CAP
GATE=(1920,1080)
YEAR_STYLE='DM638'
VIEW=2180.
def mask(text):
    s,c=paper(SDF_N,SDF_N)
    path=g.shape(text,YEAR_STYLE,0.)[0]
    h=g.shape('H',YEAR_STYLE,0.)[0].getBounds().height()
    if text=='0':
        g.disk(c,SDF_N/2,SDF_N/2,CAP*.4335,g.W,1.,CAP*.165)
    else:glyph(c,path,SDF_N/2,SDF_N/2,CAP/h)
    return (rgba(s)[:,:,3]>127).astype('uint8')
def distance():
    p=C/'prism-3.npy'
    if not p.exists():
        a=[]
        for ch in '204':
            m=mask(ch)
            inside=cv.distanceTransform(m,cv.DIST_L2,5)
            outside=cv.distanceTransform(1-m,cv.DIST_L2,5)
            d=np.where(m>0,.5-inside,outside-.5).astype('float32')
            d=cv.GaussianBlur(d,(17,17),2.72)
            a.append(np.float16(d/CAP))
        np.save(p,np.concatenate(a,axis=1))
    return np.load(p)
def project(st,p):
    x,y,z,yaw,pitch,roll=st.camera
    h,v,r=map(radians,(yaw,pitch,roll))
    ray=np.array([sin(h)*cos(v),sin(v),cos(h)*cos(v)])
    right=np.array([cos(h),0.,-sin(h)])
    down=np.cross(ray,right)
    origin=np.array([x,y,0.])-ray*1841./z
    point=np.array([*p,0.])-origin
    a,b=1841.*np.array([np.dot(point,right),np.dot(point,down)])/np.dot(point,ray)
    return np.array([960.+cos(r)*a+sin(r)*b,540.-sin(r)*a+cos(r)*b])
def widths():
    h=g.shape('H',YEAR_STYLE,0.)[0].getBounds().height()
    return [1.032 if s=='0' else g.shape(s,YEAR_STYLE,0.)[0].getBounds().width()/h for s in '2024']
def offsets():
    w=widths();gap=.056
    x=[0.,0.,0.,0.]
    x[0]=-gap-.5*(w[0]+w[1])
    x[2]=-x[0]
    x[3]=x[2]+gap+.5*(w[2]+w[3])
    return np.array(x)
def moving_data(t,st):
    sun=project(st,(960.,540.))
    shutter=Screen(11.031)
    centre=g.mix(np.array([712.,546.]),sun,g.ramp(t,11.239,11.574))
    flight=g.step(t,12.221,13.03)
    pupil=g.ramp(t,12.07,12.86)
    swing=(t-11.98)
    height=(459.-14.*swing)*exp(flight**2.36*log(10.27))
    coords={}
    for i,dx in enumerate(offsets()):
        onset=11.043+.031*i
        actual=g.step(t,onset,onset+.577)
        u=g.arrival(t,onset,onset+.587,2.38)
        k=g.ease(t,onset,onset+.47,1.71)
        v=sin(pi*actual)
        origin=project(shutter,(YEAR[0]+18.9*(i-1.5),302.))
        x=centre[0]+dx*height
        y=centre[1]-dx*(8.1-9.*swing)
        x=g.mix(origin[0],x,k)-67.*v*(.99-i*.61)
        y=g.mix(origin[1],y,k)-v*(175.-i*26.)
        projected=g.mix(22.7*st.camera[2],height,k)*(1.+.083*v)
        depth=g.mix(2180.,1410.+48.*i-60.*swing,k)
        depth/=1.+flight*1.21
        rx=.022-.081*swing-v*(1.046-.112*i)
        ry=-.05-.065*dx+.102*swing+.27*flight+v*(.761-.37*i)
        rz=-.017+.023*swing-.089*v
        if i==1:
            rx*=.69;ry*=.5
        a=g.ramp(t,onset,onset+.074)
        coords['centre'+str(i)]=(x-960.,y-540.,projected,depth)
        coords['turn'+str(i)]=(rx,ry,rz,a)
    coords['lamp']=(*sun,st.sun[3]*st.camera[2])
    return coords
def preview():
    print(offsets())
    for t in (11.,11.25,11.45,11.68,12.,12.32,12.5,12.8):
        s=Screen(t)
        info=moving_data(t,s)
        print(t,' '.join(str(tuple(round(y)for y in info[k][:3]))for k in ('centre0','centre1','centre2','centre3','lamp')))
if __name__=='__main__':
    preview();distance()
