"""Find a continuous excerpt that lets the launch play across a change."""
import sys,json,subprocess as sp
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent))
import guard
guard.gentle()
import numpy as np
from scipy import signal
from PIL import Image,ImageDraw
D=root/'private'
S=root/'scratch'
sr=12000
rate=100
n=720
data=np.frombuffer(sp.check_output(['ffmpeg','-hide_banner','-v','error','-threads','1','-i',str(D/'resonance.mp3'),'-vn','-sn',
       '-filter_threads','1','-ar',str(sr),'-ac','1','-c:a','pcm_f32le','-threads','1','-f','f32le','pipe:1']),np.float32)
features=[]
window=np.hanning(n).astype('f')
for a in range(0,len(data)-n,6*sr):
    guard.budget(root)
    chunk=data[a:a+6*sr+n-1]
    cols=np.lib.stride_tricks.sliding_window_view(chunk,n)[::sr//rate]
    spec=np.abs(np.fft.rfft(cols*window,axis=1))
    row=[np.sqrt(np.mean(cols**2,axis=1))]
    for f,g in [(17,125),(125,350),(350,1500),(1500,6000)]:
        row.append(np.linalg.norm(spec[:,round(f*n/sr):round(g*n/sr)],axis=1)/n)
    row.append(np.maximum(0,np.diff(np.log1p(spec),axis=0,prepend=0)).sum(axis=1)/n)
    features.extend(np.stack(row,axis=1))
features=np.array(features)
np.save(S/'resonance.npy',features)
for sec in (0,50,100,150,200,250):
    x=features[sec*rate:(sec+50)*rate]
    print('t',sec,'rms',*[round(20*np.log10(y[:,0].mean()),1) for y in np.array_split(x,10)])
    for name,y in [('kick',x[:,1]),('onset',x[:,-1])]:
        y=y-y.mean()
        c=signal.correlate(y,y)[len(y)-1:];c=c/max(c[0],.0001)
        p=signal.find_peaks(c,distance=4)[0]
        peaks=sorted([(float(c[i]),round(6000/i,2),int(i)) for i in p if i>28 and i<126],reverse=True)[:3]
        print(name,[(i,j,round(k,3)) for k,i,j in peaks])
w=1250;h=105
pic=Image.new('RGB',(w+60,6*h+8),(14,10,26));draw=ImageDraw.Draw(pic)
bands=[1,3,4,0]
colors=[(228,40,44),(255,100,60),(245,201,133),(133,224,255)]
for j in range(6):
    for k in range(26):
        x=55+k*50;draw.line((x,j*h+2,x,(j+1)*h),fill=(59,48,70))
        draw.text((x+1,j*h+2),str(k*2+j*50),(251,248,255))
    for k in range(w):
        a=j*5000+k*4
        if a>=len(features):break
        row=features[a:a+4].mean(0)
        x=k+55
        for i,col in enumerate(bands):
            y=(j+1)*h-i*22
            draw.line((x,y,x,y-min(21,int(row[col]*[304,490,850,98][i]))),fill=colors[i])
pic.save(S/'envelope.png')
