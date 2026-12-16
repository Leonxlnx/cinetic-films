"""Check sub-pixel coverage of adjacent leaves after the physical turnover."""
from film import *
from masterplan import save
import press
from fit import gather
OUT=ROOT/'research/seam-check'
ANCHOR='        q=axle+swivel;'
LOCK=ANCHOR+"""
        // The same point can belong to two neighboring prints. At rest
        // take both from the shared texture grid so the last fraction of
        // a pixel agrees on both sides, independent of the rotation.
        if(progress>=1. && seamStyle>=3){
            q=vec3(center+(verso.xy-.5)*pressSheet,wall*7.6);
            // A guard of one hundredth of a unit keeps the quarter-
            // resolution reverse mesh against its adjoining surface.
            if(e==0.) q.x+=.01;
            if(e==1.) q.x-=.01;
        }"""
def alt(name):
    value=source(name)
    return value.replace(ANCHOR,LOCK) if name=='press.vert' else value
TRAP=ANCHOR+"""
        // At rest let the reverse ink extend by one hundredth of a
        // sheet unit onto its shared seam to cover sample rounding.
        if(progress>=1. && seamStyle>=3)
            q.x+=.010*(1.-2.*e);"""
def trap(name):
    value=source(name)
    return value.replace(ANCHOR,TRAP) if name=='press.vert' else value
def check(sample,mask):
    roi=sample[316:756]
    img=cv.cvtColor(roi,cv.COLOR_RGB2GRAY)
    smooth=cv.medianBlur(img,5)
    excess=cv.subtract(smooth,img)
    for label in ('GitHub Copilot','Next edit suggestions'):
        x,y,r,b=mask[label]['box']
        img[max(0,floor(y)-336):ceil(b)-296, floor(x)-20:ceil(r)+20]=245
        excess[max(0,floor(y)-336):ceil(b)-296, floor(x)-20:ceil(r)+20]=0
    # A thin uncovered pixel in cream stock. Exclude smooth shadows
    # and residual motion in the material.
    min_value=int(img.min())
    peak=int(excess.max())
    xy=np.unravel_index(excess.argmax(),excess.shape)
    return dict(minimum=min_value,peak=peak,over12=int((excess>12).sum()),
                over40=int((excess>40).sum()),xy=[int(xy[1]),int(xy[0])+316])
def run():
    OUT.mkdir(exist_ok=True,parents=True)
    records=gather().by_time
    a=Film(1920,2.)
    baseline=a.stage.press
    press.source=alt
    exact=press.Press(a.lens)
    press.source=trap
    minimal=press.Press(a.lens)
    press.source=source
    rows=[]
    pics=[]
    start=time.monotonic()
    keys=[2477,2476,2478,2348,2356,2365,2398,2418,2451,2555,2615,2047,35,737]+list(range(2364,2616,5))
    assert source('press.vert').count(ANCHOR)==1 and alt('press.vert')!=source('press.vert')
    for k in keys:
        budget(ROOT)
        a.stage.press=baseline
        v=a.frame(k,6)
        a.stage.press=exact
        w=a.frame(k,6)
        a.stage.press=minimal
        u=a.frame(k,6)
        rec=dict(frame=k,changed=int((v!=w).any(2).sum()),mae=round(float(cv.absdiff(v,w).mean()),6))
        rec['trap_mae']=round(float(cv.absdiff(v,u).mean()),6)
        if k in (2477,2478,2615):
            Image.fromarray(v).save(OUT/f'{k}-before.png',compress_level=1)
            Image.fromarray(w).save(OUT/f'{k}-after.png',compress_level=1)
            Image.fromarray(u).save(OUT/f'{k}-trap.png',compress_level=1)
        if k>=2364:
            rec.update(before=check(v,records[k]),after=check(w,records[k]),trap=check(u,records[k]))
            if len(pics)<5 and rec['before']['peak']>20:
                x,y=rec['before']['xy']
                if k==2477:x,y=614,344
                x=max(26,min(1894,x));y=max(24,min(1056,y))
                pics.append((k,x,y,[Image.fromarray(p[y-20:y+20,x-26:x+26]).resize((364,280),Image.Resampling.NEAREST) for p in (v,w)]))
        if len(rows)<14:print(rec,flush=True)
        rows.append(rec)
        if time.monotonic()-start>48:break
    if pics:
        c=Image.new('RGB',(740,len(pics)*300),(16,21,26));pen=ImageDraw.Draw(c)
        for i,(k,x,y,pair) in enumerate(pics):
            for j,p in enumerate(pair):c.paste(p,(j*370,i*300))
            pen.text((2,i*300+281),f'{k}    x{x} y{y}',(211,222,244))
        c.save(OUT/'seam.png')
    save(OUT/'coverage.json',rows)
    for version in ('before','after','trap'):
        data=[r[version] for r in rows if version in r]
        print(version,len(data),'frames',sum(r['over12'] for r in data),sum(r['over40'] for r in data),'peak',max(r['peak'] for r in data),flush=True)
    from viewport import clearance,crease
    clear=clearance(records)
    sample={key:crease(np.asarray(Image.open(OUT/f'2477-{key}.png')),records[2477]) for key in ('before','after','trap')}
    save(OUT/'screen.json',dict(clearance=clear,print=sample))
if __name__=='__main__':run()
