"""Inspect the same summit cover across a few frames at native spatial sampling."""
from cover import *
from dataclasses import replace
from inspection import metadata,decode
import json
def exact_gate(cam,left,top,w):
    # Display a native-detail region by narrowing the terrain camera.
    h=w*9//16
    x,y,z=cam.frame_crop
    x+=((left+w*.5)/1920.-.5)/z
    y+=(.5-(top+h*.5)/1080.)/z
    return replace(cam,frame_crop=(x,y,z*1920./w))
def counts(img):
    r,g,b=img.transpose(2,0,1).astype('int32')
    mask=((r>169)&(r-g>69)&(b<108)).astype('uint8')
    n,labels,metrics,points=cv.connectedComponentsWithStats(mask,connectivity=8)
    return sorted([(int(area),int(x),int(y)) for x,y,w,h,area in metrics[1:] if area>=4],reverse=True)
def pose(e,b):
    COVERS[0]=(b,None,None,None)
    return camera(0,e)[1]
def compare():
    budget(ROOT)
    a=Alps(432,n=820,samples=4)
    e=dry()
    e.use(7)
    rows=[];report=[]
    for j in range(-1,5):
        budget(ROOT)
        b=81.78+j*132./3600.
        cam=exact_gate(pose(e,b),1060,598,432)
        rgb=a.frame(cam,b*BEAT)
        coords=counts(rgb)
        frame={'relative':j,'beat':b,'regions':coords}
        print(frame,flush=True)
        report.append(frame)
        rows.append(np.vstack([bar(432,f'Frame  {j:+}'),rgb]))
    save(np.vstack([np.hstack(rows[k:k+2]) for k in range(0,len(rows),2)]),V/'cover-highlight.png')
    (V/'cover-highlight.json').write_text(json.dumps(report,indent=2),'utf8')
def candidate(j,out):
    COVERS[0]=(81.78+j*132./3600.,None,None,None)
    finish(0,6,out)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--offset',type=int)
    p.add_argument('--file',default='review/cover-release-b.jpg')
    o=p.parse_args()
    if o.offset is None:compare()
    else:candidate(o.offset,o.file)
