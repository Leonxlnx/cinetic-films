"""Quick proof for the 6–10 frames where green crosses illuminated cells.

All versions retain the exact note times, trajectories and final light. The
experiments only differ while background apertures meet the active glyphs.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from preview import *
import contrast

OLD='        up=max(up,.57*soft(-49.,36.,reach));'
SOFT='''        // Tuck lit cells behind the actual live glyphs as the white lifts.
        float under=soft(-177.,-96.,reach)*soft(128.,56.,reach);
        float hold=soft(-41.,-4.,distance*z);
        color=mix(color,ink,under*hold*.947);
        up=max(up,.713*soft(-154.,-99.,reach));'''
BAND='''        // Front row of cells shuts down early behind each active word.
        vec2 radius=vec2(i==0?83.:122.,38.);
        float dFrame=rectDist(uv,radius,15.)*z;
        float hold=soft(37.,-9.,dFrame);
        float under=soft(-188.,-142.,reach)*soft(122.,58.,reach);
        color=mix(color,ink,under*hold*.963);
        up=max(up,.674*soft(-179.,-139.,reach));'''
HARD='''        // Preserve the paper, then extinguish the subpixels in a narrow lane.
        float shield=soft(-174.,-132.,reach)*soft(163.,47.,reach);
        float clear=soft(-78.,-57.,reach);
        float hold=soft(-24.,-2.,distance*z);
        color=mix(color,mix(vec3(.995),ink,clear),shield*hold);
        up=max(up,.656*clear);'''
VARIANTS={'before':OLD,'tuck':SOFT,'band':BAND,'lane':HARD}
def alter(shader,key):
    found=[v for v in VARIANTS.values() if v in shader]
    if len(found)!=1:raise ValueError('Identify the production aperture mask before comparing.')
    return shader.replace(found[0],VARIANTS[key])
class Study(Native):
    variant='before'
    def load(self,name,blocks):
        if name!='respond':return super().load(name,blocks)
        key=name+self.variant
        if key not in self.passes:
            original='\n'.join(source(f) for f in blocks)
            changed=alter(original,self.variant)
            self.passes[key]=self.pipeline(changed)
        return self.passes[key]
def study(folder,short=False):
    stage=Study(960)
    metrics={};pics={}
    for name in VARIANTS:
        if short and name=='lane':continue
        stage.variant=name
        measurements=[]
        for f in range(1762,1798):
            if f%15==0:guard.budget(C,10)
            raw=stage.frame(f,.61)
            bgr=np.frombuffer(raw,'u1').reshape(stage.h,stage.w,3)[:,:,::-1]
            phone=cv.resize(bgr,(384,216),interpolation=cv.INTER_AREA)
            measurements.extend(contrast.measure(phone,f))
            pics[name,f]=phone
        rows=[]
        for i in [0,1]:
            sel=measurements[i::2]
            weakest=min(sel,key=lambda a:a['p25'])
            rows.append(dict(word=weakest['word'],weakest=weakest,
                low_pixel_frames=sum(round(a['low']*a['count']) for a in sel),
                count=sum(a['count'] for a in sel)))
        metrics[name]=dict(data=measurements,score=rows)
        print(name,[(r['word'],r['weakest']['frame'],r['weakest']['p25'],r['low_pixel_frames']) for r in rows],flush=True)
    order=list(metrics)
    frames=[1765,1767,1768,1769,1770,1773,1775,1776,1777,1778,1779,1780,1781,1783,1785,1787,1791,1795]
    plate=[pics[k,f][40:109,9:208] for f in frames for k in order]
    board(F/'switch.png',plate,len(order))
    board(F/'switch-whole.png',[pics[k,f] for f in (1768,1776,1779,1783) for k in order],len(order))
    master.write(folder/'switch.json',dict(order=order,frames=frames,results=metrics))
if __name__=='__main__':
    folder=C/'read'
    folder.mkdir(exist_ok=True)
    study(folder)
