from city import *
a=Lens(800)
city=City(a)
pods=Pods(a)
for i,(eye,at,h,d) in enumerate([((0,2.1,14),(0,1.95,0),5,14),((-.5,3.98,12),(.04,1.7,0),5,12),((.2,5.95,8),(.2,2.,0),6,9),((2.3,9.7,7),(.35,2.,0),6.5,10),((0.,2.7,9),(.0,2.,0),7,9)]):
    budget(HERE)
    view=lookat(eye,at,-8. if i==2 else 0.)
    a.begin(-1)
    city.draw(.5,view,h,d,power=.9)
    a.rack(radius=23.,distance=d,boost=1.43)
    a.save(f'street{i}.png',bloom=.25)
    a.ms.use()
    pods.draw({0:ear(0,-1.16,2.,.7,9,147,-21),1:ear(1,1.37,2.,-.37,16,30,17)},h,d,view,key=.98,warm=1.1,contrast=1.44,rig=-14)
    a.save(f'rush{i}.png',bloom=.17)
