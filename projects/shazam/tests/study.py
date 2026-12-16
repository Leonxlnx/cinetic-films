"""Reference viewing at the cut. Only miniature private study strips are written."""
from pathlib import Path
import os
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import subprocess as sp,numpy as np
from PIL import Image,ImageDraw,ImageFont
import json
cuts={10:[2.8,11.9,22.0],11:[5.5,15.,27.7,36.4],23:[0.,8.5,18.3],24:[4.6,8.52,20.0],26:[0.,6.05,29.3,36.3],34:[20.9,35.,47.4],38:[3.1,10.65,19.65],99:[6.5,14.8,31.8]}
references=sorted(Path(os.environ["CINETIC_REFERENCE_DIR"]).iterdir())
font=ImageFont.truetype(str(ROOT.parent/'assets'/'Text.ttf'),12)
def frames(movie,start,width=256,hz=4,n=15):
    height=width*9//16
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','2','-ss',str(start),'-i',str(movie),'-an','-filter_threads','1','-vf',f'fps={hz},scale={width}:{height}','-frames:v',str(n),'-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    raw=sp.check_output(cmd)
    if len(raw)!=width*height*n*3:raise ValueError((movie,start,len(raw)))
    return np.frombuffer(raw,'u1').reshape(n,height,width,3)
def print_study(i,starts):
    p=references[i] if i!=99 else ROOT.parents[1]/'delivery'/'Codex-Persistent-1080p.mp4'
    print(i,p.name,flush=True)
    board=Image.new("RGB",(5*260,166*len(starts)*3+24),(19,19,21))
    draw=ImageDraw.Draw(board)
    draw.text((3,4),p.name,font=font,fill=(229,187,115))
    for k,start in enumerate(starts):
        guard.budget(ROOT)
        for j,rgb in enumerate(frames(p,start)):
            x=2+j%5*260;y=24+k*498+j//5*166
            board.paste(Image.fromarray(rgb),(x,y))
            draw.text((x+1,y+146),f'{start+j*.25:.2f} s',font=font,fill=(225,223,221))
    board.save(ROOT/'refs'/f'cuts{i}.jpg',quality=91,subsampling=0)
if __name__=='__main__':
    for i,starts in cuts.items():
        print_study(i,starts)

