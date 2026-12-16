"""Close strips for reference study only. No picture elements enter the render."""
from pathlib import Path
import os
import sys,subprocess
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from PIL import Image,ImageDraw
src=sorted(Path(os.environ["CINETIC_REFERENCE_DIR"]).glob('*.mp4'))
src+=[Path('delivery/Codex-Persistent-1080p.mp4')]
def row(index,first=0.,speed=3.,count=24,tag=''):
    p=src[index];dest=ROOT/'research';dest.mkdir(exist_ok=True)
    x,y=240,135
    w,h=x+4,y+22
    im=Image.new('RGB',(w*6,h*((count+5)//6)),(19,22,25));pen=ImageDraw.Draw(im)
    filt=f'fps={speed},scale={x}:{y}:force_original_aspect_ratio=decrease,pad={x}:{y}:(ow-iw)/2:(oh-ih)/2,format=rgb24'
    proc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2','-ss',str(first),'-i',str(p),'-vf',filt,'-frames:v',str(count),'-threads','2','-f','rawvideo','-an','pipe:1'],stdout=subprocess.PIPE)
    for k in range(count):
        budget(ROOT)
        data=proc.stdout.read(x*y*3)
        if not data:break
        q=(k%6)*w;r=(k//6)*h
        im.paste(Image.frombytes('RGB',(x,y),data),(q,r))
        pen.text((q+3,r+y+2),f'{index}    /    {first+k/speed:.3f}s',fill=(223,230,232))
    proc.stdout.close()
    if proc.wait():raise ValueError(p)
    im.save(dest/f'{index}{tag}.jpg',quality=95,subsampling=0)
if __name__=='__main__':
    for i,t in [(11,6.8),(24,6.2),(34,33.2),(39,.1),(38,.05),(40,12.3)]:row(i,t)
