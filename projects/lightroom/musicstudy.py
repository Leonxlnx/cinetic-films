"""Locate useful phrases in Escape Velocity without modifying the recording."""
from pathlib import Path
import sys,subprocess
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from scipy.signal import butter,sosfilt,fftconvolve,find_peaks
import numpy as np
from PIL import Image,ImageDraw
def view():
 rate=12000
 raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-i',str(ROOT/'source/EscapeVelocity.mp3'),'-ac','1','-ar',str(rate),'-f','f32le','pipe:1'])
 mono=np.frombuffer(raw,'f4')
 duration=len(mono)/rate
 image=Image.new('RGB',(1400,780),(12,17,25));pen=ImageDraw.Draw(image)
 bands=[]
 for a,b in [(28,128),(150,1500),(1850,5500)]:
    y=sosfilt(butter(3,[a,b],btype='bandpass',fs=rate,output='sos'),mono)
    y=y[:len(y)//60*60].reshape(-1,60)
    bands.append(np.sqrt((y*y).mean(1)))
    budget(ROOT)
 a=np.array(bands)
 a/=np.percentile(a,99.5,axis=1)[:,None]
 flux=np.maximum(0,a[:,3:]-a[:,:-3]).mean(0)
 c=fftconvolve(flux-flux.mean(),(flux-flux.mean())[::-1],'full')[len(flux)-1:]
 peaks=find_peaks(c[55:190],distance=5)[0]+55
 print('BPM candidates',[(round(12000/i,3),round(float(c[i]/c[0]),2)) for i in sorted(peaks,key=lambda p:-c[p])[:9]])
 for row in range(6):
    start=45*row
    for i in range(46):
        x=24+i*30
        pen.line((x,row*130+12,x,row*130+110),fill=(34,50,62))
        if i%2==0:pen.text((x-3,row*130+112),str(start+i),fill=(211,218,227))
    for j in range(1350):
        off=round((start+j/30)*200)
        if off+7>a.shape[1]:continue
        for k,rgb in enumerate([(78,168,250),(252,147,83),(221,233,251)]):
            x=24+j;y=row*130+110-k*35
            pen.line((x,y,x,y-33*min(1,a[k,off:off+7].mean()**.67)),fill=rgb)
 image.save(ROOT/'research/phrases.png')
 np.savez_compressed(ROOT/'research/song.npz',envelopes=a,flux=flux,rate=200.)
if __name__=='__main__':view()
