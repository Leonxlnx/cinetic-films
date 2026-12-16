"""Inspect the two 320 x 180 channels, including their common moving parts."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
BASE=EX.parent
sys.path[:0]=[str(BASE),str(BASE.parent)]
import guard
guard.gentle()
guard.budget(BASE,10)

import numpy as np
from PIL import Image,ImageDraw
import subprocess

PAIRED=EX/'paired.mp4'
FIRST=2048
COUNT=352
SETS={
    '01-passing':(2087,2117,2138,2151,2165,2184),
    '02-release':(2209,2238,2266,2275,2280,2284),
    '03-print':(2288,2292,2295,2298,2302,2311,2334,2377)
}
GAP=21
BG=(38,22,44)
TYPE=(248,245,236)

def boards():
    names={f:name for name,group in SETS.items() for f in group}
    layouts={name:Image.new('RGB',(640,(180+GAP)*len(group)),BG) for name,group in SETS.items()}
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-threads','2','-filter_threads','1',
        '-i',str(PAIRED),'-map','0:v:0','-an','-vf',
        'scale=640:180:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp:in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24',
        '-fps_mode','passthrough','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    bytesper=640*180*3
    d=[]
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=bytesper*2)
    try:
        for i in range(COUNT):
            f=FIRST+i
            data=proc.stdout.read(bytesper)
            a=np.frombuffer(data,'u1').reshape(180,640,3)
            diff=np.abs(a[:,:320,:].astype(np.int16)-a[:,320:,:])
            d.append([f,float(diff[:55].mean()),float(diff.mean())])
            if f in names:
                name=names[f]
                row=SETS[name].index(f)
                y=(180+GAP)*row
                page=layouts[name]
                page.paste(Image.fromarray(a),(0,y+GAP))
                draw=ImageDraw.Draw(page)
                draw.text((6,y+4),f'Approved   /   {f}   /   {f/60:.3f} s',TYPE)
                draw.text((326,y+4),f'Freehand   /   {f}   /   excerpt {i/60:.3f} s',TYPE)
        assert not proc.stdout.read(1)
    finally:
        proc.stdout.close()
        if proc.wait()!=0:raise subprocess.CalledProcessError(proc.returncode,cmd)
    for name,pic in layouts.items():pic.save(EX/(name+'.png'),compress_level=3)
    # The upper scene and native action timing are the same in both columns.
    # A misplaced comparison frame causes a large difference on the edits.
    top=max(d,key=lambda r:r[1])
    outside=max((r for r in d if r[0]<2133 or r[0]>=2315),key=lambda r:r[2])
    report=dict(first_frame=FIRST,frames=COUNT,
        max_top_mean_abs=[top[0],round(top[1],5)],
        max_other_scene_mean_abs=[outside[0],round(outside[2],5)],
        layouts={k+'.png':v for k,v in SETS.items()})
    print(report,flush=True)
    assert top[1]<4. and outside[2]<4.,'Compare alignment at '+str((top,outside))
    return report

if __name__=='__main__':boards()
