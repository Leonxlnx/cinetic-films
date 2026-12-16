"""Static lighting and routing studies for the two messages. No standalone image outputs."""
from stills import sheet,HERE
from constellation.depth import *
import constellation.filament as motion
ORIGINAL=motion.final_link

def arch(t,piece,route='arc'):
    lip,under,out=ORIGINAL(t,piece)
    c=under[-1]
    end=GOAL.world(68.,68.)
    if route=='arc':
        if piece==DAY_PICK:
            mid=camera(842.).world(1350.,247.,1840.)
            start=A([558.,30.,394.])
            tangent=A([-206.,-296.,-305.])
            arrival=A([-510.,-421.,-790.])
            counts=60,85
        else:
            mid=camera(849.).world(1480.,859.,1397.)
            start=A([352.,24.,153.])
            tangent=A([-305.,137.,-179.])
            arrival=A([-666.,390.,-577.])
            counts=53,88
    elif route=='lift':
        if piece==DAY_PICK:
            mid=camera(839.).world(1238.,264.,1470.)
            start=A([526.,41.,254.])
            tangent=A([-517.,-200.,-238.])
            arrival=A([-574.,-338.,-495.])
            counts=57,87
        else:
            mid=camera(851.).world(1553.,865.,1785.)
            start=A([407.,6.,219.])
            tangent=A([-317.,136.,-108.])
            arrival=A([-617.,403.,-721.])
            counts=61,85
    elif route=='cross':
        if piece==DAY_PICK:
            mid=camera(842.).world(1521.,861.,1211.)
            start=A([561.,32.,366.])
            tangent=A([-406.,131.,-203.])
            arrival=A([-475.,465.,-689.])
            counts=70,76
        else:
            mid=camera(851.).world(1359.,329.,1523.)
            start=A([418.,7.,449.])
            tangent=A([-450.,-287.,-203.])
            arrival=A([-468.,-361.,-428.])
            counts=68,76
    elif route=='sweep':
        if piece==DAY_PICK:
            mid=camera(846.).world(1590.,578.,1548.)
            start=A([667.,17.,160.])
            tangent=A([122.,319.,-313.])
            arrival=A([-867.,581.,-550.])
            counts=51,93
        else:
            mid=camera(849.).world(1616.,388.,1421.)
            start=A([433.,4.,301.])
            tangent=A([-119.,-293.,-258.])
            arrival=A([-501.,-440.,-735.])
            counts=58,95
    else:raise ValueError(route)
    a=cubic(c,c+start,mid-tangent,mid,counts[0])
    b=cubic(mid,mid+tangent,end+arrival,end,counts[1])
    return lip,under,connect(a,b)

ROUTES=('arc','lift','cross','sweep')
def poses():
    def art(pg,item):
        route,t=item
        motion.final_link=lambda u,p:arch(u,p,route)
        draw(pg,t)
    try:sheet('arches.jpg',art,[(a,b) for a in ROUTES for b in (835,852,874,900)],4,427,.35)
    finally:motion.final_link=ORIGINAL

def describe():
    for a in ROUTES:
        print(a)
        for t in (815.,824.,831.,841.,849.,856.,864.,872.,880.,890.,898.):
            pts=[]
            for j,p in enumerate(PICKS):
                q=(t-799.-8.*j)/(94.-j)
                w=arch(t,p,a)[-1]
                target=interpolate_path(w,np.array([q]))[0]
                pts.append(camera(t).pixels(target))
            print(int(t),np.rint(pts).astype(int).tolist())

if __name__=='__main__':
    guard.budget(HERE.parent,10)
    describe()
    poses()
