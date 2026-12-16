"""Locate the final R against the phone rail during the Flyover title entrance."""
from inspection import *
from render import clock_time,BEAT
from fast import Fast
from sequence import deviceCut
from microcheck import neutral
from device import hull
from art import paper,txt,rgba,W
HULL=np.unique(hull()[0][:,:3],axis=0)
def silhouette(pose,scale,h):
    p=(HULL-np.array(pose.anchor))@pose.turn().T*pose.zoom
    proj=(np.array(pose.focus)+p[:,:2]*(pose.focal/(pose.focal-p[:,2:])))*scale
    contour=cv.convexHull(proj.astype('float32')).reshape((-1,2))
    line=np.full(h,1.e5,'float32')
    for (x0,y0),(x1,y1) in zip(contour,np.roll(contour,-1,axis=0)):
        if abs(y1-y0)<.00001:continue
        low=max(0,int(np.ceil(min(y0,y1)-.5)))
        high=min(h,int(np.ceil(max(y0,y1)-.5)))
        if high<=low:continue
        ys=np.arange(low,high)+.5
        xs=x0+(x1-x0)*(ys-y0)/(y1-y0)
        line[low:high]=np.minimum(line[low:high],xs)
    return line
def clearance(frame,k):
    b=clock_time(k)[0]/BEAT
    pose=deviceCut(b)[0]
    h,w=frame.shape[:2]
    q=w/1920.
    top=int(355.*q)
    y,x=np.nonzero(neutral(frame[top:int(635.*q),:int(1066.*q)]))
    y+=top
    if len(x)<20:return None
    rail=silhouette(pose,q,h)[y]
    return round(float(np.min(rail-x-1.)/q),2)
def caption(width):
    scale=width/1920.
    surface,c=paper(1920,1080,scale,None)
    txt(c,'For Strava subscribers',579.,673.,47.,W,'Semibold',-.028)
    mask=rgba(surface)[:,:,3].copy()>200
    y,x=np.nonzero(mask)
    crop=np.s_[y.min()-6:y.max()+7,x.min()-8:x.max()+9]
    positive=mask[crop]
    outside=cv.dilate(positive.astype('uint8'),np.ones((7,7),'uint8'))==0
    return crop,positive,outside
def contrast(frame,cap):
    crop,positive,outside=cap
    rgb=frame[crop].astype('float32')/255.
    lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    lum=lin@np.array([.2126,.7152,.0722],dtype='float32')
    return round(float((np.median(lum[positive])+.05)/(np.median(lum[outside])+.05)),2)
def proof(path=None,key='entrance-b',origin=0):
    keys=list(range(1061,1095,3)) if path is None else [1057,1061,1064,1067,1071,1075,1079,1084,1092,1107,1122,1190,1246,1256,1265]
    if path is None:
        e=Fast(416,quality=1,variant=7)
        frames=((k,e.frame(clock_time(k)[0])) for k in keys)
    else:
        frames=((j+origin,img) for j,img in decode(path,min(keys)-origin,1274-origin,output=(960,540)))
        cap=caption(960)
    cells=[];report=[]
    for k,frame in frames:
        budget(ROOT)
        gap=clearance(frame,k)
        row=dict(frame=k,gap=gap)
        if path is not None and 1123<=k<=1236:row['caption_ratio']=contrast(frame,cap)
        report.append(row)
        if k not in keys:continue
        tile=cv.resize(frame,(368,207),interpolation=cv.INTER_AREA)
        cells.append(np.vstack([bar(368,'Frame  '+str(k)),tile]))
    print('Minimum width',min((v for v in report if v['gap'] is not None),key=lambda q:q['gap']))
    if path is not None:print('Caption median contrast minimum',min(v['caption_ratio'] for v in report if 'caption_ratio' in v))
    save(np.vstack([np.hstack(cells[i:i+3]) for i in range(0,len(cells),3)]),V/(key+'.jpg'))
    (V/(key+'.json')).write_text(json.dumps(report,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source')
    p.add_argument('--key')
    p.add_argument('--origin',type=int,default=0)
    o=p.parse_args()
    proof(ROOT/o.source if o.source else None,o.key or (Path(o.source).stem+'-flyover' if o.source else 'entrance-b'),o.origin)
