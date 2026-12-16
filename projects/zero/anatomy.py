"""Inspect natural openings, projected shadow edges and inter-petal joins.

This is an isolated mechanical study, not a second version of the model.
The diagnostic program has a uniform that substitutes surface IDs or
local illumination for the radiance. All buffers use the same camera.
"""
from pathlib import Path
import math,sys,io,json
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
import garden
from studio import FULL_BOX,before_edit
from experience import finished_pose
from pack import pose_for

W,H=1920,1080
SPOTS=[(875,1154,629,102,92),(2078,917,579,102,92),(2307,923,476,102,92)]
def source():
    generate=garden.shader
    def study(name,*args,**kwargs):
        out=generate(name,*args,**kwargs)
        if name=='plant.frag':
            out=out.replace('uniform int organ;','uniform int organ;\nuniform float instrument;')
            out=out.replace('fragColor=vec4(max(c,vec3(0.))*opacity,opacity);',
                '''fragColor=vec4(max(c,vec3(0.))*opacity,opacity);
    if(instrument>.5)fragColor=vec4((float(organ)+.5)/8.,(species.x+.5)/256.,st);
    if(instrument>1.5)fragColor=vec4(occ,sat(dot(n,eye)),.5+.5*dot(n,l),1.);
''')
        return out
    return study

def read_box(g,roi,mode):
    x,y,w,h=roi
    area=(x,H-y-h,w,h)
    if mode=='display':
        text=g.final.read(viewport=area,components=3,alignment=1)
        return cv.cvtColor(np.frombuffer(text,np.uint8).reshape((h,w,3))[::-1],cv.COLOR_RGB2BGR)
    depth=mode=='depth'
    parts=1 if depth else 4
    raw=g.resolved.read(viewport=area,attachment=-1 if depth else 0,components=parts,dtype='f4',alignment=1)
    return np.frombuffer(raw,'<f4').reshape((h,w,parts))[::-1].copy()

def palette(probe):
    ids=np.rint(probe[...,1]*256.-.5).astype(np.int32)
    org=np.rint(probe[...,0]*8.-.5).astype(np.int32)
    hues=(ids*79+org*13)%180
    hsv=np.stack((hues,np.clip(probe[...,2]*127.+80,0,255),np.clip(probe[...,3]*154.+98,0,255)),axis=2)
    result=cv.cvtColor(hsv.astype(np.uint8),cv.COLOR_HSV2BGR)
    result[probe[...,0]<.001]=0
    return result

def panel(image,label):
    if image.ndim==2:image=cv.cvtColor(image,cv.COLOR_GRAY2BGR)
    p=cv.resize(image,None,fx=3,fy=3,interpolation=cv.INTER_NEAREST)
    p=cv.copyMakeBorder(p,2,24,2,2,cv.BORDER_CONSTANT,value=(31,31,31))
    cv.putText(p,label,(7,p.shape[0]-7),cv.FONT_HERSHEY_SIMPLEX,.45,(239,237,236),1,cv.LINE_AA)
    return p

def run(tag='optics1'):
    guard.budget(Z,10)
    garden.shader=source()
    instrument=garden.Garden(W,H,3,cached=True)
    records=[]
    sheet=[]
    try:
        for index,x,y,w,h in SPOTS:
            roi=x,y,w,h
            if index==875:p,view=before_edit(index),FULL_BOX
            else:p,view=finished_pose(index),None
            p.dusk=1.
            probe=instrument.plant['instrument']
            probe.value=0.
            instrument.show(p,view)
            observed=read_box(instrument,roi,'display')
            depth=read_box(instrument,roi,'depth')[...,0]
            raw=read_box(instrument,roi,'color')
            alpha=raw[...,3]
            probe.value=1.
            instrument.show(p,view)
            identity=read_box(instrument,roi,'color')
            probe.value=2.
            instrument.show(p,view)
            lighting=read_box(instrument,roi,'color')
            black=cv.cvtColor(observed,cv.COLOR_BGR2GRAY)
            row,col=np.unravel_index(black.argmin(),black.shape)
            ids=np.rint(identity[...,1]*256.-.5).astype(np.int32)
            info=dict(frame=index,area=list(roi),uncovered=int((alpha<.05).sum()),edge=int((alpha<.98).sum()),
                      lowest_alpha=float(alpha.min()),unmapped=int((depth>=1.-1e-6).sum()),
                      darkest=[int(col)+x,int(row)+y,int(black[row,col]),float(alpha[row,col])],
                      st=identity[row,col,2:].tolist(),blade=int(ids[row,col]),
                      organ=round(float(identity[row,col,0])*8.-.5),
                      depth=float(depth[row,col]),lit=lighting[row,col,:3].tolist())
            print(info,flush=True)
            records.append(info)
            sheet.append(np.hstack((
                panel(observed,f'{index}    {x} x {y}'),
                panel((alpha*255.).clip(0,255).astype(np.uint8),'coverage'),
                panel(np.clip((depth-.344)*1000,0,255).astype(np.uint8),'perspective depth'),
                panel(palette(identity),'surface ID and coordinate'),
                panel((lighting[...,0]*255.).clip(0,255).astype(np.uint8),'light visibility'))))
    finally:instrument.close()
    cv.imwrite(str(Z/'review'/(tag+'-sheet.png')),np.vstack(sheet))
    (Z/'review'/(tag+'.json')).write_text(json.dumps(records,indent=2))
if __name__=='__main__':run(*sys.argv[1:])
