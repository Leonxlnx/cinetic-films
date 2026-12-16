"""Short 368px spoke exposure alternatives at the fastest rim traverse."""
from inspection import *
from render import clock_time
from fast import Fast
from microcheck import luminance
def proof():
    e=Fast(368,quality=1,variant=7)
    cv.setNumThreads(1)
    cols=[]
    rows=[]
    for angle in (194.56,286.,348.):
        planes=[]
        cells=[]
        for k in range(78,90):
            budget(ROOT)
            t=clock_time(k)[0]
            e.exposure=angle/(360.*60.*(286./152.))
            e.shutter_center=t
            rgb=e.frame(t)
            planes.append(luminance(rgb))
            cells.append(rgb[:69,44:316])
        data=np.array(planes)
        d=data[1:-1]-(data[2:]+data[:-2])*.5
        y=d[:,5:33,118:167]
        record={'angle':angle,'p95':round(float(np.percentile(abs(y),95)),3),
                'above_28':int((abs(y)>28.).sum()),'contrast':round(float(data[:,5:33,118:167].std()),3)}
        print(record,flush=True)
        rows.append(record)
        cols.append(np.vstack([bar(272,f'{angle:.1f} degrees'),*cells]))
    save(np.hstack(cols),V/'wheelphase.png')
    (V/'wheelphase.json').write_text(json.dumps(rows,indent=2),'utf8')
if __name__=='__main__':proof()
