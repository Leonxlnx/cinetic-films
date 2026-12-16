"""Compare projected material and white seam coordinates with the decoded picture."""
from pathlib import Path
import sys
import json,csv
from dataclasses import replace
from argparse import ArgumentParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from common import *
import verify_frames as witness
import native_qc as material
from volley import spin

GROUPS={
    'macro':(2,14),'first contact':(53,64),'selection':(109,117),
    'hotspot':(1178,1188),'ace':(1228,1239),'launch':(1262,1271),
    'first wipe':(1344,1356),'net':(1410,1421),'line call':(1517,1527),
    'print cut':(1572,1579),'game':(1629,1637),'set':(1714,1722),'match':(1822,1830),
    'racquet':(1975,1982),'backswing':(2011,2018),'return':(2027,2050),
    'release':(2050,2058),'last wipe':(2093,2107),'period':(2199,2211),
}
INDEX={i:name for name,(a,b) in GROUPS.items() for i in range(a,b)}

def seam_sites():
    # Project an explicit parametric seam independently of the shader's
    # implicit-distance test. Roll the two lobes 45 degrees about local y.
    t=np.linspace(0,2.*pi,1536,endpoint=False)
    a=.86;b=.14
    x=a*np.cos(t)+b*np.cos(3*t)
    z=a*np.sin(t)-b*np.sin(3*t)
    y=2*sqrt(a*b)*np.sin(2*t)
    n=np.column_stack(((x+z)/sqrt(2),y,(z-x)/sqrt(2)))
    tangent=np.roll(n,-1,axis=0)-np.roll(n,1,axis=0)
    across=np.cross(n,tangent)
    across/=np.linalg.norm(across,axis=1,keepdims=True)
    margin=.109
    edge=n*cos(margin);span=across*sin(margin)
    return np.stack((edge-span,n,edge+span),axis=1).reshape((-1,3))
SITES=seam_sites()

def seam(sphere,image):
    xy,front=material.projection(sphere,SITES)
    q=xy.reshape((-1,3,2))
    valid=front.reshape((-1,3)).all(axis=1)
    valid&=np.linalg.norm(q[:,2]-q[:,0],axis=1)>13.
    if valid.sum()<12:return
    loc=(q[valid]-.5).astype('f')
    px=cv.remap(image,loc,None,cv.INTER_LINEAR).astype('f')
    golden=.5*(px[:,:,0]+px[:,:,1])-px[:,:,2]
    contrast=.5*(golden[:,0]+golden[:,2])-golden[:,1]
    return int(valid.sum()),round(float(np.median(contrast)),3),round(float((contrast>15.).mean()),4)

def angular_motion(i):
    r0=mat(*spin((i-1)/(B*FPS)))
    r1=mat(*spin(i/(B*FPS)))
    delta=r1@r0.T
    angle=acos(np.clip((np.trace(delta)-1.)*.5,-1.,1.))
    axis=np.array([delta[2,1]-delta[1,2],delta[0,2]-delta[2,0],delta[1,0]-delta[0,1]])/(2.*sin(angle))
    return {'degrees_per_frame':round(degrees(angle),4),'axis':np.round(axis,4).tolist()}

def estimate(i,sphere,image):
    result=seam(sphere,image)
    if not result:return
    n,value,coverage=result
    row={'frame':i,'region':INDEX[i],'probes':n,'median_seam_contrast':value,'visible_fraction':coverage}
    if 2011<=i<2058:
        samples={0:value}
        for offset in (-4,-2,-1,1,2,4):
            ax,ay,az=spin((i+offset)/(B*FPS))
            test=seam(replace(sphere,ax=ax,ay=ay,az=az),image)
            if test:samples[offset]=test[1]
        order=sorted(samples,key=samples.get,reverse=True)
        if len(order)>1:
            gap=round(samples[order[0]]-samples[order[1]],3)
            # At maximum compression rotation nearly stops. A seam wide
            # enough to contain adjacent centerlines cannot time that frame.
            status='weak' if samples[order[0]]<24. else 'ambiguous' if gap<8. else ('match' if order[0]==0 else 'inspect')
            row.update(orientation_tests=samples,best_frame_shift=order[0],margin=gap,evidence=status,
                       programmed_rotation=angular_motion(i))
    return row

class Tracker:
    def __init__(self):
        self.previous=None
        self.texture=[];self.seam=[]
    def feed(self,i,img):
        if i not in INDEX:return
        sphere=material.g.trace(i)
        if sphere is None:return
        surface=estimate(i,sphere,img)
        if surface:self.seam.append(surface)
        state=(i,*material.projection(sphere),cv.transform(img,witness.Y))
        if self.previous is not None and self.previous[0]+1==i:
            measurements=material.compare(self.previous,state)
            if measurements:self.texture.append(measurements)
        self.previous=state
    def write(self,out):
        with (out/'material.csv').open('w',newline='',encoding='utf-8') as fp:
            wr=csv.writer(fp)
            wr.writerow(['frame','median_motion_px','visible_sites','tracked_correlation',
                         'stationary_correlation','mean_detail_2px','mean_detail_8px'])
            wr.writerows(self.texture)
        summary={}
        for name,(a,b) in GROUPS.items():
            tex=[r for r in self.texture if a<r[0]<b]
            seam=[r for r in self.seam if a<=r['frame']<b]
            if not tex and not seam:continue
            row={'surface_pairs':len(tex),'seam_frames':len(seam)}
            if tex:
                m=np.median(np.asarray(tex)[:,1:],axis=0)
                row.update(median_motion_px=round(float(m[0]),2),tracked=round(float(m[2]),4),
                           static=round(float(m[3]),4))
            if seam:
                row.update(seam_contrast=round(float(np.median([r['median_seam_contrast'] for r in seam])),3))
            tests=[r for r in seam if 'orientation_tests' in r]
            if tests:
                row['orientation_evidence']={k:sum(r['evidence']==k for r in tests)
                                             for k in ('match','ambiguous','weak','inspect')}
            summary[name]=row
        measurements={
            'method':'Parametric seam and moving material sites projected through the actual squash, spin and camera.',
            'contrast':'Average yellow-channel separation (R+G)/2−B from both felt flanks minus the groove color at the center.',
            'orientation':'Compare programmed rotation with poses one, two or four frames earlier and later, retaining position and deformation.',
            'evidence':'Below 24 chroma levels is weak. Within 8 levels of another orientation is ambiguous. Other offsets require inspection.',
            'texture':'High-pass luma correlation at adjacent projections of the same visible surface versus fixed pixel coordinates. Moving samples only.',
            'ranges_exclusive_end':GROUPS,'summary':summary,'seam_samples':self.seam}
        (out/'material.json').write_text(json.dumps(measurements,indent=2),encoding='utf-8')
        for key in ('macro','first wipe','line call','return','release','last wipe'):
            if key in summary:print(key,summary[key],flush=True)

if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('folder',type=Path);a.add_argument('movie',type=Path);a.add_argument('out',type=Path)
    p=a.parse_args()
    receipt=witness.verify_receipt(p.folder,p.movie)
    tracker=Tracker()
    witness.process(p.movie,p.folder,receipt['sections'],p.out,INDEX,tracker.feed)
    tracker.write(p.out)
