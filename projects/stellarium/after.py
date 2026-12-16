"""The reverse arrow becomes the end caps of a three-faced city sign."""
from design import *
from state import Screen,REWIND,track
from prism import project
W=64.
N=48
ROOF=-842.
def art(edition=0):
    dest=C/f'after-3-{edition}.npz'
    if not dest.exists():
        def setting(which):
            s,c=paper(1920,1080,1.63)
            if which==0:
                label(c,'The sky,',916.,425.,1272.,'Italic' if edition!=1 else 'Roman',-.017)
            else:
                label(c,'on your time.',960.,376.,1549.,'DM575' if edition!=1 else 'DM692',.003)
            a=rgba(s)[:,:,3].copy()
            return np.stack([a,sdf(a)],-1)
        np.savez(dest,sky=setting(0),time=setting(1))
    return np.load(dest)
mount=track(
    (35.98,0.,ROOF,16.,8.18,0.,90.,.0,2120.),
    (36.14,0.,ROOF,16.,9.67,0.,90.,.0,2100.),
    (36.364,-.4,ROOF+1.,16.,7.14,-9.6,79.7,-8.67,1735.),
    (36.593,-28.,ROOF+46.,12.,3.787,-22.3,57.4,-13.6,1380.),
    (36.874,-164.,-518.,6.,1.776,-29.4,32.6,-7.2,1375.),
    (37.21,-93.,-106.,.0,.997,-11.6,7.3,-2.,1555.),
    (37.463,-47.,-6.,.0,1.052,-3.3,1.13,-.73,1777.),
    (38.235,-18.,4.,.0,1.076,2.4,-.92,.52,1869.),
    (38.518,17.,-23.,.0,1.113,13.83,-5.7,2.17,1613.),
    (38.866,46.,-56.,.0,.956,11.72,-4.9,1.48,1586.),
    (39.154,14.,-17.,.0,1.025,3.8,-1.7,.67,1720.),
    (39.747,-9.,17.,.0,1.066,-1.24,.32,-.32,1815.),
    (40.132,-18.,9.,.0,1.071,-3.2,.87,-.57,1815.),
    (40.533,-53.,-69.,.0,1.377,-19.35,7.6,-3.31,1418.),
    (40.932,-9.,5.,.0,1.037,-6.8,1.4,-1.23,1700.),
    (41.261,4.,1.,.0,.992,1.38,-.46,.21,1912.),
    (41.943,-1.,-.8,.0,1.036,.43,-.14,.074,1972.),
    (44.03,0.,0.,.0,1.051,0.,0.,0.,2024.),log=3)
def assembly(t):
    x,y,z,zoom,yaw,pitch,roll,lens=mount(t)
    out=max(0.,1.-g.ramp(t,36.174,36.326))
    anchor=np.zeros(2)
    if out>.0001:
        state=Screen(t)
        anchor=(project(state,(REWIND[0]+2.375,REWIND[1]))-[960.,540.])*out
        zoom=g.mix(zoom,state.camera[2]*52.25/W,out)
    f=np.array([sin(radians(yaw))*cos(radians(pitch)),sin(radians(pitch)),cos(radians(yaw))*cos(radians(pitch))])
    pos=np.array([x,y,z])-f*lens/zoom
    right=np.array([cos(radians(yaw)),0.,-sin(radians(yaw))])
    down=np.cross(f,right)
    c=cos(radians(roll));s=sin(radians(roll))
    return dict(eyeOrigin=pos,eyeRay=f,eyeRight=c*right+s*down,eyeDown=c*down-s*right,
        eyeLens=lens,anchor=anchor)
def cycle(t,j):
    k=(j+.5-N/2)*W/1920.
    # The first wave runs from the direction of the arrow. The final one
    # swings back across the name in reading order.
    home=g.ramp(t,36.461+.31*abs(k),37.174+.156*k)
    first=g.ramp(t,38.388-.362*k,38.887-.362*k)
    last=g.ramp(t,40.347+.484*k,40.976+.484*k)
    return (1.-home)*pi*.5+(first+last)*tau/3.
def units(t):
    values=[]
    ages=[]
    angles=[cycle(t,j)for j in range(N)]
    enter=g.ramp(t,36.182,36.469)
    rise=g.ramp(t,36.114,36.577)
    lean=g.ramp(t,36.206,36.554)
    for j,a in enumerate(angles):
        index=j-N//2
        n=index if index<0 else index+1
        left=index<0
        i=index+1 if left else index
        k=abs(i)
        offset=g.mix(-1/6 if left else .36363*2/3,-.5 if left else .5,enter)
        centre=W*(offset+i*g.mix(1.505,1.0,enter))
        r=W*g.mix(1. if left else .72727,1.,enter)
        area=max(abs(sin(3*q))for q in angles[max(0,j-1):j+2])
        compress=(1.+.158*area)**-1
        compress=g.mix(1./sqrt(3.),compress,enter)
        lower=ROOF+(1.-rise)*(k*22.+11.)*int(i!=0)
        glow=g.ramp(t,36.089+.013*k,36.33+.003*k)if i!=0 else 1.
        values.extend((centre,r*compress,r,float(a)))
        ages.extend((lower,glow,cos(a),sin(a)))
    return np.array(values,'float32'),np.array(ages,'float32')

