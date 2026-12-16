"""Follow the opening magnifier with three exposure times.

Measure moving chroma on a 384-pixel display after a real 4:2:0 encode.
The aim is to keep the center of the magnification sharp while softening
reversals near its fast edges. The selected width never crosses a frame
boundary and does not change exposure centers.
"""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parents[1]))
import master,retina,motion
import exposure as tests
from preview import *
FIRST_F,LAST_F=137,179
MAXIMUM={'original':None,'wide':.834,'full':.982}
def shutter(f,name):
    n,w=proof_exposure(f)
    if MAXIMUM[name] is None:return w
    g=soft(f,138.,148.)*soft(f,175.,160.)
    return mix(w,MAXIMUM[name],g)
def sequence(folder,stage,name,buffer):
    path=folder/(name+'.mp4')
    pipe=encode(path,**AVC)
    try:
        taps=tests.reference_lattice(24)
        for f in range(FIRST_F,LAST_F):
            if f%8==0:guard.budget(folder,10)
            stage.base,stage.play=buffer
            stage.begin()
            for u,x,y in taps:
                stage.sample(beat(f+u*shutter(f,name)),(.69*x,.69*y),1./len(taps))
            pipe.stdin.write(stage.finish(f))
    finally:
        pipe.stdin.close()
        if pipe.wait():raise OSError('Opening shutter trial')
    master.check(path,LAST_F-FIRST_F)
    decoded={f+FIRST_F:pic for f,pic in retina.frames(path,0,LAST_F-FIRST_F)}
    return path,decoded

def report(folder,name,decoded):
    rows=[]
    for f in range(FIRST_F+1,LAST_F-1):
        row,_=retina.stats(f,decoded)
        x,y=retina.coordinates(retina.view(f-1))
        a,b=retina.coordinates(retina.view(f+1))
        speed=.5*np.maximum(np.abs((a-x)),.31*np.abs(b-y))
        red=decoded[f][:,:,2].astype('f')
        green=decoded[f][:,:,1].astype('f')
        hue=np.abs(red-green)/255.
        for key,area in [('stable',speed<.071),('motion',speed>.303)]:
            if np.count_nonzero(area)>90:
                row[key]=round(float(np.mean(hue[area]**2)),6)
        rows.append(row)
    events=motion.lens(decoded,folder,'turn-'+name)
    result={k:round(sum(r[k]**2 for r in rows),6) for k in ('motion_compensated','exposed_chroma','exposed_residual','fixed_pixel_residual')}
    for k in ('stable','motion'):
        samples=[r[k] for r in rows if k in r and 150<=r['frame']<=163]
        if samples:result[k]=round(float(np.mean(samples)),6)
    result.update(reversals=events)
    print('Opening trial',name,result.get('stable'),result.get('motion'),
          events['brightness1'],events['color1'],flush=True)
    master.write(folder/(name+'.json'),dict(rows=rows,summary=result))
    return result

def run(folder,timeout=80.):
    folder.mkdir(exist_ok=True,parents=True)
    start=time.monotonic()
    stage=Native()
    fp32=target(stage.ctx,stage.w,stage.h,'f4')
    results={};images={}
    for name in MAXIMUM:
        if time.monotonic()-start>timeout:break
        _,frames=sequence(folder,stage,name,fp32)
        results[name]=report(folder,name,frames)
        images[name]=frames
    picks=[145,149,152,155,158,161,164,168]
    if images:
        board(F/'shutter.png',[images[name][f] for f in picks for name in images],len(images))
        for tag,ab in [('center',(153,231)),('edge',(75,153))]:
            slits=[]
            for name in images:
                slits.append(np.hstack([images[name][f][42:174,ab[0]:ab[1]] for f in range(150,166)]))
            cv.imwrite(str(F/f'shutter-{tag}.png'),np.vstack(slits))
    master.write(folder/'summary.json',dict(comparison=results,frames=picks))
    print('Aperture variants in',round(time.monotonic()-start,1),'seconds',flush=True)
if __name__=='__main__':run(C/'shutter')
