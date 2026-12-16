from core import *
a=Lens(800)
p=Pods(a)
for j,(xrot,yrot,zrot,h) in enumerate([(10,147,-34,3.8),(9,131,32,4.2),(-9,-47,-15,4.1),(8,-76,23,4.1),(-6,172,-58,1.52),(25,-27,-38,1.62)]):
    budget(HERE)
    a.begin(-1,.34)
    p.draw({0:ear(0,y=min(0,(h-3)*.51),rx=xrot,ry=yrot,rz=zrot)},h,d=10.,key=.67,warm=1.44,contrast=2.35,rig=-31)
    a.save(f'portrait{j}.png',bloom=.13)
a.begin();p.draw(case(T(0,.95,0)@R(18,9,0),0),7.2,contrast=1.6,key=1.3,rig=23)
a.save('lid.png')
