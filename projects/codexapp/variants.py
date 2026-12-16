from paper import *
def vary(scene,f):
    unit,step=divmod(f,100.)
    unit=int(unit)
    k=step/100.
    q=scene.ui
    scene.clear()
    proof(q,light=.72)
    scene.keep()
    if unit==1:
        info=pose(.98,723.,x=872.,y=651.,rot=(-22.,23.,-2.),model=8,finish=4,gesture=(.44,.0,.284,.45),wave=.4)
        weight=.41;view=(-331.,-141.,2582.,1452.)
    elif unit==2:
        info=pose(1.,588.,x=1020.,y=573.,rot=(17.,-19.,12.),model=8,finish=4,gesture=(.29,.0,.218,.76),wave=.2)
        weight=.86;view=(-186.,-91.,2292.,1290.)
    elif unit==3:
        info=pose(1.,1012.,x=766.,y=748.,rot=(-43.,-4.,-7.),model=8,finish=3,gesture=(.26,.0,.318,.04),wave=.28)
        weight=.47;view=(-520.,-141.,2920.,1592.)
    elif unit==4:
        info=pose(1.,539.,x=984.,y=542.,rot=(4.,-26.,-3.),model=8,finish=4,gesture=(.33,.0,.19,.07),wave=.11)
        weight=.23;view=(-382.,-184.,2684.,1510.)
    else:
        info=pose(1.,480.,rot=(-15.,-12.,-11.),model=8,finish=4,gesture=(.54,.0,.06,.24),wave=.24)
        weight=.91;view=(-140.,-72.,2200.,1237.)
    paper(scene,info,k,weight,view=view)
def run():
    units=[]
    for i in [1,2,3,4,0]:units.append([100*i+k for k in [23,34,41,46,51,58]])
    posebook(vary,'iris',units,width=384)
if __name__=='__main__':run()
