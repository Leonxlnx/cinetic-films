"""Compare the legato title with the two versions of its answer.

A four-frame stride approximates a proof sheet at 15 samples per second.
'Clean' is a **color-coverage** measurement. It asks for an isolated field
of yellow on near-black. 'Hold' is a separate **image-change** measure.
Both are for comparing cuts of this exact artwork, not scoring readability.
"""
from pathlib import Path
import subprocess as sp,json
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from space import *
W,H=320,180
STEP=4
SAMPLES={
    'call':(0,120,0,(0,20,40,56,68,76,88,100,112)),
    'answer':(2022,2342,2010,(2030,2062,2102,2158,2198,2234,2266,2294,2314)),
}
def longest(frames):
    best=0;run=0;left=None
    for f,yes in frames:
        run=run+1 if yes else 0
        if run>best:
            best=run;left=f-(best-1)*STEP
    return (left,round(best*STEP/60.,3))
def decode(path,l,r,offset):
    n=(r-l+STEP-1)//STEP
    filter=(f'select=not(mod(n\\,{STEP})),scale={W}:{H}:flags=area+accurate_rnd+full_chroma_int+full_chroma_inp:'
            'in_color_matrix=bt709:in_range=tv:out_range=full,format=bgr24')
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','1',
         '-ss',f'{(l-offset)/60.:.9f}','-i',str(path),'-an','-vf',filter,
         '-threads:v','1','-frames:v',str(n),'-fps_mode','passthrough','-f','rawvideo','-']
    raw=sp.check_output(cmd)
    data=np.frombuffer(raw,'u1').reshape(n,H,W,3)
    return dict(zip(range(l,r,STEP),data))
def measure(data):
    previous=None;raw=[]
    for f,im in data.items():
        b,g,r=cv.split(im)
        # Exclude lens frames filled with one color and the red/green pillars.
        lit=(np.maximum(g,r)>77)
        yellow=((r>187)&(g>171)&(b<108)).sum()
        coverage=yellow/(H*W)
        clear=yellow/max(1,lit.sum())
        fixed=False
        if previous is not None:
            diff=np.max(cv.absdiff(im,previous),axis=2)
            fixed=(diff>16).mean()<.018 and diff.mean()<1.25
        previous=im
        raw.append(dict(frame=f,clean=bool(.10<coverage<.36 and clear>.91),
                        near=bool(.10<coverage<.36 and clear>.74),
                        hold=bool(fixed),yellow=round(float(coverage),3),
                        purity=round(float(clear),3)))
    stats={k:longest((x['frame'],x[k]) for x in raw) for k in ('clean','near','hold')}
    return stats,raw
def compare():
    folder=C/'release'
    for label,(l,r,offset,picks) in SAMPLES.items():
        stats={};out=[];columns=[]
        for title,path,bias in [('before',C/'prism-D.mp4',0),
                                 ('new',C/'preview.mp4',0),
                                 ('alt',folder/('wave.mp4' if label=='call' else 'echo.mp4'),offset)]:
            if not path.is_file():continue
            columns.append(title)
            guard.budget(C,10)
            data=decode(path,l,r,bias)
            summary,rows=measure(data)
            stats[title]=dict(metrics=summary,frames=rows)
            print(label,title,'first frame, duration',summary,flush=True)
            out.append(np.vstack([data[f] for f in picks]))
        if out:
            board=np.hstack(out)
            cv.imwrite(str(F/f'hold-{label}.png'),board,[cv.IMWRITE_PNG_COMPRESSION,2])
            info=dict(columns=columns,picks=picks,step=STEP,plots=stats)
            (folder/f'hold-{label}.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
if __name__=='__main__':compare()
