from boulevard import *
from light import Filaments
import runpy
if not (HERE/'bands.npy').exists():runpy.run_path(str(HERE/'spectrum.py'),run_name='__main__')
a=Lens(800,2)
city=Boulevard(a)
p=Pods(a)
lines=Filaments(a)
poses={0:ear(0,-1.34,.04,-.2,8.,146.,-27.),1:ear(1,1.39,.19,.22,-10.,45.,32.)}
for i,(angle,color,morph,yaw,xz,ht) in enumerate([(9,0.,0.,0.,(0.,1.9,0.),5.4),(9,1.,.0,0.,(0.,1.9,0.),5.4),(16,1.,.36,5.,(0.,1.9,0.),5.8),(32,1.,.71,12.,(0.,1.9,0.),6.5),(48,1.,1.,24.,(0.,1.5,0.),6.4),(81,1.,1.,29.,(0.,1.81,0.),5.4),(15,1.,1.,0.,(0.,2.15,0.),5.45)]):
    budget(HERE)
    d=14;h=ht
    view=T(0,0,-d)@Rx(angle)@Ry(yaw)@T(*(-np.array(xz)))
    t=20.73
    a.begin(.97,.47)
    city.draw(t,view,h,d,color=color,shrink=morph,pulse=.16)
    a.rack(radius=4.,distance=d,boost=1.1)
    a.save(f'boulevard{i}.png',bloom=.213)
    a.ms.use()
    p.draw(poses,4.96,d,t=t,key=1.21,cool=.78*color,warm=(1.-color)*1.07,contrast=1.65,rig=-14.)
    a.save(f'orchestra{i}.png',bloom=.174)
