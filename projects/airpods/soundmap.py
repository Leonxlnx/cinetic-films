"""Confirm cue alignment and stereo perspective on the delivered AAC program."""
from pathlib import Path
import argparse,sys,subprocess as sp,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
from scipy.signal import correlate
import soundfile as sf
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from retrieve import existing

RATE=48000
N=2646*800
def digest(path):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(path),'-map','0:a:0','-c:a','copy',
         '-f','hash','-hash','sha256','pipe:1']
    return sp.check_output(cmd).decode().strip().split('=')[-1]
def decoded(path):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2','-i',str(path),'-vn',
         '-ac','2','-ar',str(RATE),'-threads','2','-f','f32le','pipe:1']
    raw=np.frombuffer(sp.check_output(cmd),np.float32).reshape(-1,2)
    if len(raw)<N:raise ValueError((len(raw),N))
    return raw[:N]
def db(x):return float(10.*np.log10(1.e-13+np.mean(x*x)))
def summary(x,a,b):
    v=x[round(RATE*a):round(RATE*b)]
    mono=v.mean(1);side=.5*(v[:,0]-v[:,1])
    return dict(start=a,end=b,rms=round(db(v),2),peak=round(float(20.*np.log10(1.e-8+np.max(abs(v)))),2),
                side_over_mid=round(db(side)-db(mono),2))
def align(source,encoded,frame):
    center=round(frame*800)
    n=4608
    margin=1000
    a=source[center-n:center+n].mean(1)
    b=encoded[center-n-margin:center+n+margin].mean(1)
    y=correlate(b,a,mode='valid',method='fft')
    k=int(y.argmax())
    region=b[k:k+len(a)]
    rho=float(y[k]/np.sqrt(np.dot(a,a)*np.dot(region,region)))
    return dict(frame=frame,offset=k-margin,correlation=round(rho,6),reference=round(db(a),2),difference=round(db(region-a),2))
def paint(x,folder):
    image=Image.new('RGB',(1400,832),(10,13,19));p=ImageDraw.Draw(image)
    header=ImageFont.truetype(str(existing('Semibold.ttf')),27)
    regular=ImageFont.truetype(str(existing('Text.ttf')),18)
    p.text((40,27),'After Hours     /     Stereo master',fill=(248,249,250),font=header)
    p.text((1366,36),'48 kHz     ·     60 fps     ·     800 samples per frame',fill=(195,202,210),font=regular,anchor='ra')
    def panel(top,length,start,end,name,marks):
        x0=53;x1=1355;h=length-55;y0=top+48
        p.text((40,top),name,fill=(229,232,239),font=regular)
        p.text((1353,top),f'{start/60:.3f}–{end/60:.3f} s',fill=(174,183,196),font=regular,anchor='ra')
        fs=np.linspace(int(start*800),int(end*800),x1-x0+1,dtype=int)
        for channel in [0,1]:
            center=y0+(channel+.5)*h*.5
            p.text((24,center),'LR'[channel],font=regular,fill=(161,171,180),anchor='lm')
            p.line((x0,center,x1,center),fill=(43,55,72))
            for j in range(len(fs)-1):
                k=fs[j]/800.
                col=(242,159,102) if k<615.38 else (97,191,243)
                data=x[fs[j]:fs[j+1],channel]
                lo,hi=np.percentile(data,[.75,99.25])
                # Logarithmic display keeps the room tail and chime visible.
                def amount(v):return np.sign(v)*np.log(1.+abs(v)*48.)/np.log(49.)
                p.line((x0+j,center-amount(hi)*h*.24,x0+j,center-amount(lo)*h*.24),fill=col)
        for frame,text in marks:
            j=round(x0+(frame-start)*(x1-x0)/(end-start))
            p.line((j,y0,j,y0+h),fill=(191,209,221))
            p.text((j,y0-2),text,fill=(192,211,224),font=regular,anchor='ms')
    panel(92,246,0,2646,'Program',[(615,'Contact'),(985,'Full band'),(1391,'Water'),(2216,'Case')])
    panel(350,211,583,784,'Listening mode',[(615,'615'),(622,'622'),(738,'738')])
    panel(578,213,2288,2504,'Magnetic capture',[(2326,'2326'),(2342,'2342'),(2405,'2405'),(2462,'Mark')])
    image.save(folder/'sound.png',compress_level=2)
def main(name,proof):
    folder=HERE/proof;folder.mkdir(exist_ok=True,parents=True)
    file=HERE/(name+'.mp4')
    wave,sr=sf.read(HERE/'monitor.wav',dtype='float32')
    assert sr==RATE and len(wave)==N
    master=decoded(file);needle=digest(file)
    sources={}
    for other in ['draft-b','draft-c','draft-d','final']:
        if (HERE/(other+'.mp4')).is_file():sources[other]=digest(HERE/(other+'.mp4'))==needle
    checks=[align(wave,master,f) for f in [91,123,406,431,615,623,677,820,985,1086,1391,1745,1927,2216,2326,2342,2405,2462]]
    regions=[summary(master,a,b) for a,b in [(0.,1.9),(5.,7.),(9.8,10.2),(10.2,10.33),(10.33,10.73),
              (10.73,11.38),(11.38,11.93),(12.08,12.31),(12.31,12.91),(13.,15.),(15.75,16.33),
              (16.4,16.66),(17.,21.),(34.,38.),(38.75,38.85),(39.,39.1),(40.02,40.18),(40.2,41.1),(41.1,42.),(42.,43.),(43.,44.1)]]
    result=dict(stream_sha256=needle,identical=sources,alignment=checks,levels=regions)
    (folder/'sound.json').write_text(json.dumps(result,indent=2),'utf8')
    print('Mix comparison',sources,'peak sample offset',max(abs(c['offset']) for c in checks),flush=True)
    budget(HERE)
    paint(master,folder)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='draft-d')
    p.add_argument('--proof',default='audit-d')
    a=p.parse_args()
    main(a.name,a.proof)
