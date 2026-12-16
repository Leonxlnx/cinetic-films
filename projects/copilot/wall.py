"""Identify closure flecks at every sample of the last shot, unchanged camera."""
from film import *
from masterplan import save
from fit import gather
from register_edge import check
import press,hashlib
PATTERN='        if(kind>0&&kind!=5)matte*=.45;'
CORRECTION="""        // Once the last page is closed there is no exposed cut wall.
        // Shared subpixels take the printed stock of their two neighbors.
        if(kind>0&&kind!=5 && time*60.<2364.5)matte*=.45;"""
OUT=ROOT/'research/closed-stock'
def revised(name):
    value=source(name)
    return value.replace(PATTERN,CORRECTION) if name=='press.frag' else value
def test():
    start=time.monotonic()
    OUT.mkdir(exist_ok=True,parents=True)
    records=gather().by_time
    a=Film(1920,2.)
    baseline=a.stage.press
    assert source('press.frag').count(PATTERN)==1
    press.source=revised
    alternate=press.Press(a.lens)
    press.source=source
    rows=[]
    samples={2521:(271,452),2542:(99,540),2610:(786,396),2477:(96,743)}
    sheet=Image.new('RGB',(1164,4*256),(12,17,26))
    pen=ImageDraw.Draw(sheet)
    keys=[35,737,2047,2264,2356,2364]+list(range(2365,2616))
    for k in keys:
        budget(ROOT)
        a.stage.press=baseline
        v=a.frame(k,6)
        a.stage.press=alternate
        w=a.frame(k,6)
        diff=cv.absdiff(v,w)
        record=dict(frame=k,changed=int((diff.max(2)>0).sum()),maximum=int(diff.max()),
             mae=round(float(diff.mean()),7),before_sha256=hashlib.sha256(v).hexdigest(),
             after_sha256=hashlib.sha256(w).hexdigest())
        if k<2365:
            print('Hold',k,record['changed'],flush=True)
            assert record['changed']==0
        else:
            record.update(before=check(v,records[k]),after=check(w,records[k]))
            if k in samples:
                x,y=samples[k]
                left=max(0,x-190)
                ypos=list(samples).index(k)*256
                for j,(p,caption) in enumerate(((v,'Before'),(w,'Closed paper'),(diff,'Difference'))):
                    cut=Image.fromarray(p[y-118:y+118,left:left+380])
                    sheet.paste(cut,(388*j,ypos))
                    pen.text((388*j+4,ypos+237),f'{k}    {caption}    center {x}, {y}',(170,200,234))
        if k%45==0:print(k,round(time.monotonic()-start,1),flush=True)
        rows.append(record)
    save(OUT/'coverage.json',rows)
    sheet.save(OUT/'comparison.png',compress_level=2)
    for name in ('before','after'):
        data=[v[name] for v in rows if name in v]
        print(name,len(data),'frames',sum(r['over12'] for r in data),sum(r['over40'] for r in data),'peak',max(r['peak'] for r in data),flush=True)
    changed=[x for x in rows if x['maximum']]
    print('Changed',len(changed),'of',len(rows),'max mean',max(x['mae'] for x in changed),flush=True)
if __name__=='__main__':test()
