"""Warm-light, sensor seam, case and full-production portal tests in one queue job."""
from render import *
from dailies import Strip
from through_port import test as port
from shimmer import metrics
import argparse,cv2 as cv,json
cv.setNumThreads(2)
FRAMES=[17,93,266,303,337,376,396,419,2349,2403]
LABELS=['Baseline','Bevel','Low','High']
def comparison(film,folder):
    current=film.pods
    joined=Pods(film.lens,joined_edges=True)
    contact=Strip('body',list(range(4*len(FRAMES))),364,4)
    sensor=Strip('sensor',list(range(8)),328,4,h=423)
    edge=Strip('road',list(range(12)),372,3,h=312)
    controls=[(current,False,.0,.0),(joined,True,1.,.0),(joined,True,1.,1.24),(joined,True,1.,2.85)]
    frames=sorted(set(FRAMES+list(range(14,32))+list(range(324,342))))
    results=[]
    for j,(pods,focus,edge_filter,lamps) in enumerate(controls):
        film.pods=pods;film.scorestage.pods=pods
        film.lens.bokeh_depth=focus
        film.pods.vehicle_gain=lamps
        film.pods.edge_filter=edge_filter
        subsets=[];seam=[]
        for f in frames:
            if j in (1,3) and f not in FRAMES:continue
            budget(HERE)
            a=film.frame(f/FPS,7)
            if f in FRAMES:
                i=FRAMES.index(f)
                contact.add(4*i+j,a)
                x=6+j*(contact.width+6);y=6+i*(contact.h+24)+contact.h
                contact.pen.rectangle((x,y,x+contact.width,y+22),(12,13,16))
                contact.pen.text((x,y+3),f'{LABELS[j]}     f{f}',(204,207,212))
                if f in (17,337,376,2349) and j in (0,1,2,3):
                    Image.fromarray(np.ascontiguousarray(a)).save(folder/f'f{f}-{j}.png',compress_level=2)
                if f==17:sensor.add(j,a[320:743,0:328])
                if f==2349:sensor.add(4+j,a[178:601,1011:1339])
                if f==337:
                    edge.add(j*3,a[348:660,582:954])
                    edge.add(j*3+1,a[401:713,1024:1396])
                    edge.add(j*3+2,a[451:763,1512:1884])
            if j in (0,2):
                if 14<=f<32 or 324<=f<342:
                    window=a[380:681,39:230] if f<32 else a[308:625,561:968]
                    gray=cv.cvtColor(np.ascontiguousarray(window),cv.COLOR_RGB2GRAY)
                    subsets.append(gray)
                    med=cv.medianBlur(gray,3)
                    flash=cv.subtract(gray,med)
                    seam.append((int((flash>26).sum()),int(flash.max())))
                    if f in (31,341):
                        record=dict(pass_name=LABELS[j],last=f,discrete_mean=round(float(np.mean([x[0] for x in seam])),3),
                                    strongest=max(x[1] for x in seam),**metrics(subsets))
                        print(record,flush=True)
                        results.append(record);subsets=[];seam=[]
        contact.save(folder);sensor.save(folder);edge.save(folder)
        (folder/'sensor.json').write_text(json.dumps(results,indent=2),'utf8')
    film.pods=joined
    film.scorestage.pods=joined
    film.pods.vehicle_gain=1.24
    film.lens.bokeh_depth=True

if __name__=='__main__':
    folder=HERE/'lens-e';folder.mkdir(exist_ok=True,parents=True)
    master=Film(1920,4)
    comparison(master,folder)
    port(master,folder)
