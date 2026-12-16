"""Native crops and shutter convergence in the lake without a full encode."""
from lake import *
def widths(a):
    x=cv.cvtColor(a,cv.COLOR_RGB2GRAY).astype('f4')
    high=abs(np.diff(x,n=2,axis=0))*.25
    return dict(detail=round(float(high.mean()),4),edge99=round(float(np.percentile(high,99)),4),
                edge999=round(float(np.percentile(high,99.9)),4))
def compare(width=1920,keys=(40,111,132,169,211,255,318),variants=(0,1,2,3),tag='wetgrid'):
    lens=Device(width)
    lake=Lake(lens);rows=[]
    w=376;h=211
    report=ROOT/'research';folder=report/tag;folder.mkdir(exist_ok=True)
    full=Image.new('RGB',(len(variants)*(w+3)-3,len(keys)*(h+21)),(9,12,16));caption=ImageDraw.Draw(full)
    # Valley reflection, raised numerals, water edge, escaping wing.
    crop=Image.new('RGB',full.size,(9,12,16));pen=ImageDraw.Draw(crop)
    zones={40:(525,0),111:(422,127),132:(1173,277),169:(771,612),211:(601,541),255:(871,584),318:(734,571)}
    for i,rough in enumerate(variants):
        lake.rough=rough
        code='ABCDEF'[rough]
        start=time.monotonic()
        for j,k in enumerate(keys):
            budget(ROOT)
            samples=3
            frame=lens.output(lake.draw,k/60.,samples,.567)
            l,t=zones[k];r=l+w;b=t+h
            area=frame[t:b,l:r]
            row=dict(key=k+1800,test=code,**widths(area))
            if k in [111,132,169,255]:
                t0=time.monotonic()
                target=lens.output(lake.draw,k/60.,8,.567)
                seconds=time.monotonic()-t0
                error=cv.absdiff(frame,target).max(2)
                p=error[t:b,l:r]
                row.update(average=round(float(p.mean()),4),p999=round(float(np.percentile(p,99.9)),3),pixels_gt5=int((p>5).sum()),
                    global_gt5=int((error>5).sum()),seconds=round(seconds,3))
            rows.append(row)
            col=i*(w+3);top=j*(h+21)
            full.paste(Image.fromarray(cv.resize(frame,(w,h),interpolation=cv.INTER_AREA)),(col,top))
            crop.paste(Image.fromarray(area),(col,top))
            ratio=row.get('pixels_gt5','')
            for brush in [caption,pen]:brush.text((col+3,top+h+3),f"{code}   f{k+1800}    edge {row['edge999']}   d>5 {ratio}",(185,202,223))
            if k in [111,169,255]:
                Image.fromarray(frame).save(folder/f'{code}-{k}.png',compress_level=2)
        print(code,'time',round(time.monotonic()-start,2),'s',flush=True)
    (folder/'profile.json').write_text(json.dumps(rows,indent=2),'utf8')
    full.save(folder/'view.jpg',quality=97,subsampling=0)
    crop.save(folder/'crops.png')
if __name__=='__main__':compare()
