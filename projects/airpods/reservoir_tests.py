from reservoir import *
from light import Filaments
a=Lens(800)
p=Pods(a)
fluid=Reservoir(a)
lines=Filaments(a)
poses={0:ear(0,-1.34,.04,-.2,8.,146.,-27.),1:ear(1,1.39,.19,.22,-10.,45.,32.)}
for i,(angle,k,amp) in enumerate([(18,0,.62),(23,1,.95),(34,2,1.07),(48,3,.74),(79,2,.81),(12,1,1.36)]):
    budget(HERE)
    d=14;h=6.55
    view=T(0,0,-d)@Rx(angle)@T(0,.78,0.)
    t=.81
    a.begin(.97,.47)
    def pair(v):
        p.draw(poses,h,d,v,t=t,key=1.28,cool=.78,contrast=1.65,rig=-14.)
    fluid.mirror(view,pair)
    fluid.draw(t,h,d,view,mode=k,amplitude=amp,source=(0,0,0,0))
    pair(view)
    if i==5:lines.draw(t,1,h,d,view,pose=T(0.,0.,-2.5),power=.86,focus=d,width=1.47,spread=.44)
    a.save(f'reservoir{i}.png',bloom=.176)
