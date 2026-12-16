"""Contact and ridge comparison under the exact edit's native exposure."""
from pathlib import Path
from dataclasses import replace
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import direction as D
from PIL import Image,ImageDraw
D.load()

out=P/'proofs'/'workbench'
out.mkdir(exist_ok=True,parents=True)
frames_=[(148,484,531),(250,535,575),(426,992,482),(522,990,555),(552,812,524),
         (561,848,450),(568,1000,470),(587,912,276),(612,985,355)]
w,h=592,265
sheet=Image.new('RGB',(3*w+8,len(frames_)*(h+21)),(12,12,12))
labels=ImageDraw.Draw(sheet)
with D.Director(1920) as d:
    for row,(f,x,y) in enumerate(frames_):
        guard.budget(P,10)
        scene=D.find(f)
        for col,(ridge,cavity) in enumerate([(0.,1.),(.83,1.44),(1.60,1.78)]):
            def modified(f,t):
                plan=scene.fn(f,t)
                p=plan.p
                return replace(plan,p=replace(p,ridge=ridge,cavity=p.cavity*cavity))
            D.REGISTRY[scene.start]=replace(scene,fn=modified)
            try:
                frame=Image.fromarray(d.shoot(f,force_n=5)).convert('RGB')
            finally:
                D.REGISTRY[scene.start]=scene
            if f in (561,587):frame.save(out/f'{f}-{col}.jpg',quality=97,subsampling=0)
            left=int(x-w/2);top=int(y-h/2)
            pic=frame.crop((left,top,left+w,top+h))
            u,v=col*(w+4),row*(h+21)
            sheet.paste(pic,(u,v))
            labels.text((u+2,v+h+3),f'{f:04d} / '+('A. baseline','B. contact','C. contour')[col],fill=(215,215,215))
        print(f,flush=True)
sheet.save(out/'sheet.jpg',quality=96,subsampling=0)
