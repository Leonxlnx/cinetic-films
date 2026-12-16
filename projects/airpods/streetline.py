"""One uninterrupted cut into the selector, plus the revised material handoff."""
from render import *
from dailies import Strip,decoded
from build import info
from refrain import comparison
import json,cv2 as cv
cv.setNumThreads(2)

def test(film,folder,stem,first,stop,plates,stills):
    path=folder/(stem+'.mp4')
    args=argparse.Namespace(out=str(path),first=first,stop=stop,
         crf=14,temporal=7,sound='monitor.wav',stride=1)
    render(film,args)
    print(info(path),flush=True)
    comparison(path,folder/(stem+'-ab.mp4'),first,stop-first)
    stability=[];last=None
    for i,a in decoded(path):
        k=first+i
        for plate in plates:plate.add(k,a)
        if k in stills:Image.fromarray(a).save(folder/f'f{k}.png',compress_level=2)
        gray=cv.cvtColor(a,cv.COLOR_RGB2GRAY)
        if last is not None:
            v=cv.absdiff(gray,last)
            reduction=cv.resize(v,(48,27),interpolation=cv.INTER_AREA)
            row=dict(frame=k,average=round(float(v.mean()),3),strongest=int(reduction.max()),
                     count=int((v>38).sum()))
            if 426<=k<=434:
                row['center']=int(np.median(gray[190:352,820:944]))
            stability.append(row)
        last=gray
    for plate in plates:plate.save(folder)
    (folder/(stem+'-delta.json')).write_text(json.dumps(stability,indent=2),'utf8')
    print(stem,sorted(stability,key=lambda v:v['average'],reverse=True)[:5],flush=True)

def opening(film,folder):
    strips=[Strip('ride',[0,33,64,96,123,124,145,167,210,232,248,270,303,337,358,383,407,422,430,431,441,459,469,482],354,4),
            Strip('handoff',range(401,449,3),344,4),
            Strip('adjacent',range(423,439),350,4),
            Strip('contact',[425,428,430,431,432,435],498,3,(641,0,1139,502)),
            Strip('glints',[0,13,16,19,23,29,39,50,67,81,91,99],352,4,(0,307,352,592)),
            Strip('stop',range(335,351),304,4,(613,300,917,557))]
    test(film,folder,'ride',0,484,strips,[7,17,40,81,112,123,124,152,195,247,301,329,337,368,405,413,420,430,431,452])
def music(film,folder):
    strips=[Strip('release',[1714,1736,1766,1787,1803,1815,1826,1835,1846,1858,1867,1875,1883,1897,1904,1916,1927,1939,1945,1956],354,4),
            Strip('hinges',range(1786,1866,5),304,4,(1221,464,1525,756)),
            Strip('unwind',range(1867,1947,4),326,4),
            Strip('lamp',range(1903,1935,2),390,4,(1243,557,1633,889))]
    test(film,folder,'release',1708,1972,strips,[1716,1739,1766,1791,1814,1835,1850,1860,1873,1880,1898,1903,1916,1929,1942])
if __name__=='__main__':
    folder=HERE/'street-g';folder.mkdir(exist_ok=True,parents=True)
    master=Film(1920,4)
    music(master,folder)
    opening(master,folder)
