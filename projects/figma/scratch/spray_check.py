"""Audit the flight versus the actual compressed ball and compare contact crops."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from render import Stage
import court, court_before_spray as old
def clearance(impact):
    x,z,power,vx,vz,vy,initial,speed=court.scatter(impact)
    _,_,_,scale,_,lag,_,_,_,_=court.motes()
    small=1.
    counts=0;worst=0.
    for j,b in enumerate(np.linspace(0.,.70,503)):
        if j%100==0:guard.budget(ROOT)
        dt=np.maximum(0.,b-lag*.046)
        height=dt*(vy-7.9*dt)
        drag=(1.-np.exp(-3.44*dt))/3.44
        radius=initial+speed*drag
        p=np.column_stack((x+radius*vx+drag*.29,height,z+radius*vz))
        origin,shape=court.shell(*court.ball_state(impact,b)[:2])
        dist=(np.linalg.norm((p-origin)/shape,axis=1)-1.)
        check=height>.0001
        if check.any():
            d=dist[check].min()
            if d<small:small=d;worst=b
            counts+=np.count_nonzero(dist[check]<0.)
    print(impact,'launch radius',np.round(np.percentile(initial,[0,50,100]),3),
          'speed',np.round(np.percentile(speed,[0,50,100]),3),'worst',round(small,5),round(worst,4),'overlap',counts,
          'outside paint',np.count_nonzero(np.abs(initial*vz)>.78),flush=True)
def compare():
    stage=Stage(896,1,'gl')
    w,h=368,184
    sheet=np.full((4*(h+4)-4,4*(w+4)-4,3),34,np.uint8)
    try:
        for i,b in enumerate((2.077,2.13,2.20,2.28,54.077,54.13,54.20,54.28)):
            guard.budget(ROOT)
            for k,mod in enumerate((old,court)):
                row=2*(i//4)+k;col=i%4
                a=np.frombuffer(stage.photo(mod.court,b),np.uint8).reshape((504,896,3))
                cx=442 if i<4 else 476
                x=col*(w+4);y=row*(h+4)
                sheet[y:y+h,x:x+w]=a[303:303+h,cx-w//2:cx+w//2]
    finally:stage.close()
    cv.imwrite(str(S/'spray-test.png'),sheet[:,:,::-1])
if __name__=='__main__':
    clearance(2)
    clearance(54)
    compare()
