"""A gallery of independently composed material tests. No animation timeline."""
from pathlib import Path
import math,sys,time
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from garden import *
from pack import pose_for

def mounted(exhibit,aperture=7.,field=1.,time=1.,focal=.167,ink=(0.,0.,0.,0.),*args,**kwargs):
    return Pose(open=1.,yaw=0,elev=0,time=time,target=0.,field=field,cy=.5,focal=focal,aperture=aperture,
                exhibit=exhibit,paper=1.,ink=ink,*args,**kwargs)
def statements():
    return dict(
      shell=pose_for(0.,2.83,.41),
      tips=Pose(.49,.13,.33,1.,1.088,.27,aperture=3.1),
      face=pose_for(.87,3.8,.44),
      overhead=Pose(1.,3.2,1.255,5.,1.365,.143,aperture=5.),
      pollen=Pose(.99,.52,.52,3.8,.432,.25,focal=.149,aperture=15.),
      day=Pose(.71,-.9,.26,6.,1.039,.263),
      couple=mounted((2.,.452,.06,math.pi/4),11.),
      scroll=mounted((1.,.876,-.25,.331),7.),
      type=mounted((1.,.902,-.16,.192),6.,field=1.09,ink=(1.,-.12,0.,0.)),
      wash=mounted((1.,.624,-.214,.437),8.,field=.89,ink=(1.,.516,0.,0.)),
      atlas=Pose(.546,.204,.48,2.4,.899,.341,ink=(0.,0.,1.,0.),paper=1.,aperture=0.),
      page=Pose(.998,.437,.64,2.8,1.049,.243,window=(.136,0.,0.,0.)),
    )
def take(label,poses,width=1440,quality=2,thumb=520):
    out=P/'review';guard.budget(P,10)
    r=Garden(width,round(width*9/16),quality)
    sheet=[]
    for name,sp in poses.items():
        st=time.monotonic()
        result=r.render(sp)
        cv.imwrite(str(out/(label+'-'+name+'.jpg')),result,[cv.IMWRITE_JPEG_QUALITY,97])
        print(name,round(time.monotonic()-st,3),r.ctx.error,flush=True)
        s=cv.resize(result,(thumb,round(thumb*9/16)),interpolation=cv.INTER_AREA)
        sheet.append(cv.copyMakeBorder(s,2,2,2,2,cv.BORDER_CONSTANT,value=(210,210,210)))
    r.close()
    if len(sheet)%2:sheet.append(np.full_like(sheet[0],210))
    result=np.vstack([np.hstack(sheet[i:i+2]) for i in range(0,len(sheet),2)])
    cv.imwrite(str(out/(label+'-sheet.jpg')),result,[cv.IMWRITE_JPEG_QUALITY,96])
    print(guard.report(P),flush=True)

if __name__=='__main__':
    take(sys.argv[1] if len(sys.argv)>1 else 'botany',statements(),*(int(arg) for arg in sys.argv[2:]))
