"""The back of the numeral is the sun-facing screen above the plaster."""
from state import *
from pages import data,FOCAL
PITCH=15.25
THROW=1300.
UNIT=7.
anchor=np.array([766.,442.])
F=np.array([960.-24.*PITCH,540.,0.])
S=np.array([.41,-.38,-1.])
P=F+THROW*S
phi=radians(28.55)
M=np.array([[-cos(phi),-sin(phi),0.],[-sin(phi),cos(phi),0.],[0.,0.,-1.]])
def euler(matrix):
    f=matrix[:,2]
    yaw=atan2(f[0],f[2])
    if yaw<0.:yaw+=2*pi
    pitch=asin(f[1])
    right=np.array([cos(yaw),0.,-sin(yaw)])
    down=np.cross(f,right)
    x=matrix[:,0]
    roll=atan2(x@down,x@right)
    return degrees(yaw),degrees(pitch),degrees(roll)
def joining(t):
    model=data(t,2)
    x,y,z,unit=model['models'][:4]
    r=model['axisX'][:3]
    b=model['axisY'][:3]
    matrix=M@np.stack([r,b,np.cross(r,b)])
    centre=P+M@np.r_[(np.array([960.,540.])-anchor)*UNIT,0.]
    origin=centre-matrix@np.array([x,y,z])*(1080.*UNIT/unit)
    direction=matrix[:,2]
    distance=(-THROW-origin[2])/direction[2]
    target=origin+direction*distance-P
    return (*target[:2],distance,*euler(matrix),FOCAL)
def leaving(t):
    k=t-25.
    scale=38.*exp(-.095*(k-.98))
    dist=1570./scale
    yaw=.58-.063*(k-1.3)
    pitch=-.27
    roll=-.43-.067*(k-1.27)
    f=np.array([sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch)])
    target=F+np.array([-1.5*.55,2.4*.65,0.])*(k-1.23)
    return (*(target-f*dist),degrees(yaw),degrees(pitch),degrees(roll),1570.)
# At first follow the back face. Once the sun glint crosses the lens the
# camera orbits to look along the shaft, accelerating toward the plaster.
dive=track(
    (21.5,-159.42,-4.54,2229.54,160.23,4.07,-17.55,2126.),
    (21.61,-32.76,-1.02,2090.06,152.96,4.53,-13.86,2126.),
    (21.68,-6.33,-.20,2051.60,149.40,4.97,-11.90,2126.),
    (21.89,37.,-121.,1109.,136.55,3.8,-11.33,1902.),
    (22.27,29.,-82.,351.,118.27,-4.6,-7.03,1570.),
    (22.71,-7.8,-31.,124.,136.32,-14.91,-8.92,1451.),
    (22.97,-5.1,-13.4,64.,150.6,-19.12,-17.04,1341.),
    (23.182,-2.14,-1.59,39.,158.21,-19.58,-24.76,1194.),
    (23.324,1.01,2.4,45.,161.22,-20.47,-31.44,1034.),log=2)
def backward(k):
    x,y,d,yaw,pitch,roll,lens=k
    a,b=radians(yaw),radians(pitch)
    f=np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)])
    return (*(P+np.array([x,y,0.])-f*d),yaw,pitch,roll,lens)
def along(depth,dx,dy):
    return (*(F+S*depth+[dx,dy,0.]),)
turn=track(
    (23.07,*backward(dive(23.07))),
    (23.24,*backward(dive(23.24))),
    (23.324,*backward(dive(23.324))),
    (23.55,*along(1218.,3.,5.),141.,-30.8,-39.4,897.),
    (23.81,*along(1105.,8.,1.),91.6,-38.3,-29.4,788.),
    (24.035,*along(817.,17.,-11.),22.1,-16.2,-4.1,793.),
    (24.27,*along(437.,27.,-8.),-23.19,19.73,1.7,1159.),
    (24.57,*along(151.,12.,16.),-20.2,15.4,-12.,1368.),
    (24.76,*along(66.,-37.,27.),9.45,-4.2,-20.1,1493.),
    (24.952,*leaving(24.952)),(25.08,*leaving(25.08)))
def transforms(t):
    if t<21.55:pos=backward(joining(t))
    elif t<23.24:
        pos=g.mix(np.array(backward(dive(t))),np.array(turn(t)),g.ramp(t,23.07,23.24))
    elif t<24.952:pos=turn(t)
    else:pos=leaving(t)
    x,y,z,yaw,pitch,roll,lens=pos
    a,b,c=radians(yaw),radians(pitch),radians(roll)
    view=np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)])
    right=np.array([cos(a),0.,-sin(a)])
    down=np.cross(view,right)
    return dict(eyeOrigin=(x,y,z),eyeRay=view,eyeRight=right*cos(c)+down*sin(c),
        eyeDown=down*cos(c)-right*sin(c),eyeLens=lens)
if __name__=='__main__':
    for t in (21.35,21.5,21.58,21.61,21.68,21.72,21.77,21.8,21.812,21.84):
        print(t,' '.join('%.2f'%v for v in joining(t)))
    print('end',leaving(25.))

