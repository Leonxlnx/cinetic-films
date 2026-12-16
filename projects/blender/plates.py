"""Development angles for the mechanism, lit set and editor staging."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
guard.budget(P,10)
from optics import *
import optics

S=P/'proofs'
def list_plates():
    a,e=factory()
    return dict(
        hero=Pose(span=204,aim=(0,-6,-2)),
        right=Pose(az=23,el=11,span=190,aim=(0,-6,0),dist=310),
        high=Pose(az=19,el=34,span=192,aim=(0,-7,0),dist=280),
        warm=Pose(az=-33,el=11,roll=-5,aim=(0,-6,-3),dist=279,span=204).focus_on((8,-34,3),23),
        straight=Pose(az=0,el=0,aim=(0,-5,1),dist=1200,span=160),
        iris=Pose(az=13,el=14,roll=-18,span=57,dist=157,aim=(8.5,-39.,-.6),iris=8).focus_on((8.5,-39.,0),70),
        dial=Pose(az=19,el=47,roll=17,span=52,dist=113,aim=(28,0,35),dial=30).focus_on((32,-1,38),105),
        button=Pose(az=-23,el=25,roll=-13,span=56,dist=128,aim=(-41,-5,31)).focus_on((-44.8,-1.5,35.),55),
        side=Pose(az=65,el=8,roll=0,span=190,dist=242,aim=(6,-6,0)),
        top=Pose(az=0,el=84,roll=0,span=157,dist=452,aim=(0,-9,4)),
        clay=Pose(shade=0,chosen=5,span=196,az=28,el=20,stage=8.9,cavity=.36,glow=0),
        topo=Pose(shade=0,chosen=5,span=82,az=-21,el=27,stage=6.30,aim=(6,-33,1),lensEdit=1,edit=1,cavity=.21,glow=0),
        start=Pose(shade=0,chosen=1,stage=0,span=839,dist=587,az=a,el=e,bevel=0,size=(32,32,32),
                   cavity=0,glow=0,grain=0,vignette=0),
    )

if __name__=='__main__':
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path('look')
    d=S/dest;d.mkdir(exist_ok=True,parents=True)
    plates=list_plates()
    keys=sys.argv[4:] or list(plates)
    with Eye(int(sys.argv[2]) if len(sys.argv)>2 else 1056) as eye:
        for i,k in enumerate(keys):
            if i%4==0:guard.budget(P,10)
            eye.save(plates[k],d/(k+'.png'),int(sys.argv[3]) if len(sys.argv)>3 else 3)
        print(guard.report(P),flush=True)

