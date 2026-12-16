"""Small axisymmetric waves in the hot broth.
The initial depression and its displaced rim have zero net volume.
For wavenumber k the dispersion relation is
    omega² = (g k + surface_tension/density k³) tanh(k depth).
The input radius and the depth are in millimetres. Gravity and viscosity
are scaled to the camera's high-speed clock. The crest seen in the bowl
is an inverse Hankel sum, not a series of painted rings.
"""
from light import *
from scipy.special import j0
IMPACT=30.622
CENTER=v(-38.,-39.,.0)
G=2870.
DEPTH=80.
SIGMA=18.41
MU=3.28
RADIUS=320.
DURATION=3.1

@cache
def waves():
    k=np.linspace(.00001,1.34,404,dtype=np.float64)
    r=np.linspace(.0,RADIUS,801,dtype=np.float64)
    t=np.linspace(.0,DURATION,471,dtype=np.float64)
    a=9.1;b=2.03*a
    spread=.5*a*a*(np.exp(-.25*(k*a)**2)-np.exp(-.25*(k*b)**2))
    basis=j0(k[:,None]*r[None,:])*(k*(k[1]-k[0]))[:,None]
    omega=np.sqrt((G*k+SIGMA*k**3)*np.tanh(k*DEPTH))
    time=t[:,None]
    phase=omega*time
    damp=np.exp(-2.*MU*time*k*k)
    value=-spread*(2.436*np.cos(phase)+242.*np.sin(phase)/omega)*damp
    height=(value@basis)
    # The crown takes up most of the initial volume in the first few frames.
    onset=np.clip(time/.036,.0,1.)
    height*=sm(onset)
    slope=np.gradient(height,axis=1)/(r[1]-r[0])
    return np.ascontiguousarray(np.dstack((height,slope)),dtype='f4')
def texture(s):
    if 'wave' not in s.bank:
        s.bank['wave']=s.texture(waves(),mip=False)
    return s.bank['wave']
def sample(radius,age):
    field=waves()
    row=np.clip(age/DURATION,.0,1.)*(len(field)-1.001)
    k=int(row)
    data=mix(field[k],field[k+1],row-k)
    u=np.clip(radius/RADIUS,.0,1.)*(len(data)-1.001)
    x=np.int32(u)
    return mix(data[x],data[x+1],(u-x)[...,None])
def path(time):
    # Continuation of the falling drop in the rotated plane of the second lens.
    age=time-IMPACT
    return CENTER+v(13.*age,16.*age,7.37-483.*age-412.3*age*age)
if __name__=='__main__':
    data=waves()
    R=np.linspace(0.,RADIUS,data.shape[1])
    for t in (0.,.033,.056,.091,.143,.208,.322,.566,.811,1.032,1.488,2.0):
        k=round(t/DURATION*len(data))
        x,y=data[k].T
        print(t,'depth/peak/slopes',round(float(x.min()),3),round(float(x.max()),3),round(float(np.max(abs(y))),3),
              'front', round(float(R[abs(x)>.058].max()),2) if np.max(abs(x))>.058 else '-')

