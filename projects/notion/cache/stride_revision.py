"""Calibrate the planted toe in a level, constant-speed pass through the paper set."""
from taro_revision import *
import json

def toes(phase,theta=-6.,pace=323.):
    y=floor_offset(phase,theta,pace)
    a=radians(theta)
    out=[]
    for fore in (True,False):
        for far in (False,True):
            x0,y0,r=stride_point(fore,far,phase,theta,pace)
            q=a+radians(float(r))
            sx=x0*cos(a)-y0*sin(a)+8.*cos(q)-15.*sin(q)
            sy=x0*sin(a)+y0*cos(a)+8.*sin(q)+15.*cos(q)
            out.append((sx+(0. if isinstance(pace,tuple) else pace*phase),y-sy))
    return np.array(out)
def measure():
    n=360
    v0=np.stack([toes(i/n) for i in range(n)])
    distances=np.linalg.norm(v0[:,::2,:]-v0[:,1::2,:],axis=-1)
    result={'minimum_fore_separation':round(float(distances[:,0].min()),3),
            'minimum_hind_separation':round(float(distances[:,1].min()),3)}
    for j,key in enumerate(('near fore','far fore','near hind','far hind')):
        ok=v0[:,j,1]<.5
        a=np.flatnonzero(ok)
        result[key]=dict(planted=[round(float(a[0]/n),3),round(float(a[-1]/n),3)],travel_error=round(float(np.ptp(v0[ok,j,0])),3))
    print(result,flush=True)
    (HERE/'prev/gait.json').write_text(json.dumps(result,indent=2),'utf8')
def board():
    s=Press(320)
    rows=[]
    for i in range(16):
        guard.budget(HERE)
        f=i/16
        s.start();s.cam(0,-51.,0.,span=901.,aperture=.025,focus=0.)
        s.card(None,0.,0.,-210.,1850.,1070.,color=0x9BD7E7,lit=.16)
        s.card(None,0.,205.,-12.,1040.,136.,color=0x9AC36A,lit=.18)
        for k in range(-4,7):
            s.card(None,99.*k-f*323.,146.,-4.,3.,15.,color=0xFEFFE1,cast=False)
        run(s,f*4/7.,0.,0.,0.,1.,angle=-6.,phase=f,floor=137.,travel=323.)
        s.expose()
        image=s.read()[:,:,::-1].copy()
        rows.append(cv.copyMakeBorder(image,3,3,3,3,cv.BORDER_CONSTANT,value=(32,32,32)))
    s.release()
    img=np.vstack([np.hstack(rows[j:j+4]) for j in range(0,16,4)])
    cv.imwrite(str(HERE/'prev'/'gait.jpg'),img,[cv.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':
    measure();board()
