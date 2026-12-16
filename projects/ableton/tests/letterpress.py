"""Study a small region of the moving type at actual master pixel density."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cut
import repetitions as rep
from clockwork import FPS,T
from paths import guard,ROOT,C,F,np,cv
import skia as sk

W,H=488,161
X,Y=716,135
VARIANTS=[('uniform',.49,False),('rotoscope',.49,True),('short lock',.165,True),('meter',.49,2)]
def render(c,data,b,n,angle,lock,background=False):
    a=rep.title;d=rep.rr
    skip=lambda *args:None
    results=[]
    summed=np.zeros_like(data,'f')
    try:
        if lock or background:rep.title=skip
        c.save()
        for j in range(n):
            t=b+((j+.5)/n-.5)*angle/(FPS*T)
            c.clear(0);c.save();rep.stamps(c,t);c.restore()
            cv.accumulate(data,summed)
        cv.convertScaleAbs(summed,data,alpha=1./n)
        if lock and not background:
            rep.title=a
            rep.rr=skip
            if lock==2:
                # Supply the exact production meter the middle column of the
                # native gate. The drawing canvas already has the crop offset.
                gate=np.zeros((1080,1920,4),'u1')
                gate[Y:Y+H,960]=data[:,W//2]
                rep.stamp_mask(c,gate)
            else:rep.stamps(c,b)
        c.restore()
    finally:rep.title=a;rep.rr=d
    return data[:,:,:3].copy()

if __name__=='__main__':
    data=np.zeros((H,W,4),'u1')
    info=sk.ImageInfo.Make(W,H,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,data,W*4)
    c=surface.getCanvas();c.translate(-X,-Y)
    c.clear(0)
    rep.title(c,'Repeat',960.,207.,135.,rep.PAPER,'Jost620',-.013,.5,1.)
    mask=data[:,:,3]>225
    rows=[];report=[]
    for f in range(1388,1394):
        guard.budget(ROOT)
        b=f/(T*FPS)
        samples=cut.shutter(b)
        group=[];record=dict(frame=f,beat=round(b,5),samples=samples)
        for label,exposure,special in VARIANTS:
            with_title=render(c,data,b,samples,exposure,special)
            without_title=render(c,data,b,samples,exposure,special,True)
            dif=np.abs(cv.cvtColor(with_title,cv.COLOR_BGR2GRAY).astype('f')-cv.cvtColor(without_title,cv.COLOR_BGR2GRAY))
            weak=mask&(dif<77)
            dangerous=(weak.sum(1)>9)
            missing=100.*weak.sum()/mask.sum()
            record[label]=dict(rows=int(dangerous.sum()),weak=round(float(missing),3))
            foot=np.full((22,W,3),23,'u1')
            note=f'{f}   /  {label}   /   {missing:.1f}%  /  {dangerous.sum()} rows'
            cv.putText(foot,note,(9,16),cv.FONT_HERSHEY_DUPLEX,.46,(168,188,221),1,cv.LINE_AA)
            group.append(np.vstack([with_title,foot]))
        rows.append(np.hstack(group))
        report.append(record)
    final=np.vstack(rows)
    cv.imwrite(str(F/'meter.png'),final)
    cv.imwrite(str(F/'meter-focus.png'),np.hstack([final[366:915,:W],final[366:915,-W:]]))
    (C/'meter.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    for name in VARIANTS:
        print(name[0],sum(d[name[0]]['rows'] for d in report),max(d[name[0]]['weak'] for d in report))
    assert max(d['meter']['weak'] for d in report)<.1

