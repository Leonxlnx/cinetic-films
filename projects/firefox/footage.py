"""Restore the two true fields per NOAA frame; discard all slates, audio and logos.

Although the source container says progressive, the camera motion and pulled
filament edges are interleaved upper field first. The checked ID field test
and strip are retained beside the edit. The cache is private to this project.
"""
from paint import *
import subprocess as sp
import json
from PIL import Image,ImageDraw

start=295
stop=937
DIR=ROOT/'work'/'film'
SRC=ROOT/'files'/'cross.mp4'
def idet():
    cmd=['ffmpeg','-hide_banner','-nostdin','-threads','2','-ss','20','-i',str(SRC),'-t','3.2','-filter_threads','1','-vf','idet','-an','-f','null','-']
    log=sp.run(cmd,stderr=sp.PIPE,check=True).stderr.decode('utf-8','replace')
    (ROOT/'refs'/'idet.txt').write_text(log,encoding='utf-8')
    print('\n'.join(l for l in log.splitlines() if 'detection:' in l)[-370:],flush=True)
def cache(a=start,b=stop):
    DIR.mkdir(exist_ok=True,parents=True)
    guard.budget(ROOT,10)
    path=str(DIR/'%04d.jpg')
    n0=a*2
    # Seek two frames early so that bwdif sees the true neighbors on both sides.
    # Convert the Rec.709 source into full-range JPEG coefficients explicitly.
    vf='bwdif=mode=send_field:parity=tff:deint=all,trim=start_frame=4,scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=full'
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-threads','2','-ss',str((a-2.33)*1001/30000),'-i',str(SRC),'-an','-filter_threads','2','-vf',vf,'-pix_fmt','yuvj444p','-fps_mode','passthrough','-frames:v',str((b-a)*2),'-threads','2','-q:v','1','-start_number',str(n0),path]
    sp.run(cmd,check=True)
    for i in [n0,2*b-1]:
        assert (DIR/f'{i:04d}.jpg').exists(),i
    print('Restored',n0,'to',2*b-1,flush=True)
def inspect(start=765):
    w,h=320,410
    board=Image.new('RGB',(3*w,h*2),'#141223')
    for j in range(6):
        if j==0:im=Image.open(ROOT/'files'/f'f{start}.png')
        else:im=Image.open(DIR/f'{2*start+j-1:04d}.jpg')
        x=580;y=215
        board.paste(im.crop((x,y,x+w,y+h)),(j%3*w,j//3*h))
    board.save(ROOT/'refs'/'fields.jpg',quality=97)
    print(sum(f.stat().st_size for f in DIR.glob('*.jpg'))//(1024**2),'MiB jpg cache')
def record(a=start,b=stop,step=1):
    import cv2
    cv2.setNumThreads(1)
    report=[]
    for i in range(a*2,b*2,step):
        im=cv2.imread(str(DIR/f'{i:04d}.jpg'),cv2.IMREAD_REDUCED_COLOR_4)
        if im is None:continue
        y,x=np.where((im[:,:,2]>=160)&(im[:,:,1]>=40)&(im[:,:,0]<180))
        if not len(x):continue
        report.append([i,round(4*x.mean()+1.5,2),round(4*y.mean()+1.5,2),len(x)])
    (ROOT/'refs'/'bell-track.json').write_text(json.dumps(report),encoding='utf-8')
if __name__=='__main__':
    if 'full' in sys.argv:
        cache()
        inspect()
        record()
    else:
        idet()
        cache(754,775)
        inspect()

