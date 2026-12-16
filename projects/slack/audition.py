"""Internal, equal-loudness audition and arrangement notes. No picture inputs."""
import sys, subprocess as sub, json, math
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
from scipy import signal
import soundfile as sf
import pyloudnorm as pyl
from PIL import Image,ImageFont,ImageDraw

tracks=(('touch-of-funk',130),('kaleidoscope-1',94),('boulevard-1',108),('stylin',105))
def load(slug,t=0,dur=240,sr=12000,ch=1):
    raw=sub.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1',
        '-ss',str(t),'-t',str(dur),'-i',str(D/'sound'/f'{slug}.mp3'),'-vn','-ar',str(sr),'-ac',str(ch),
        '-f','f32le','-'])
    return np.frombuffer(raw,dtype='f4').reshape(-1,ch).squeeze()

def measure(slug,bpm):
    sr=12000
    y=load(slug)
    dt=60/bpm
    N=512
    step=42
    win=np.lib.stride_tricks.sliding_window_view(y,N)[::step]
    mag=np.empty((len(win),N//2+1),'f')
    window=signal.windows.hann(N).astype('f')
    for j in range(0,len(win),1024):
        mag[j:j+1024]=np.abs(np.fft.rfft(win[j:j+1024]*window))
    bands=np.array([0,105,300,450,970,2000,3900,6001])
    freq=np.fft.rfftfreq(N,1/sr)
    db=np.log1p(4*mag)
    energy=np.stack([np.sqrt(np.mean(mag[:,(freq>=a)&(freq<b)]**2,axis=1)) for a,b in zip(bands,bands[1:])],axis=1)
    onset=np.maximum(0,db[3:]-db[:-3]).mean(1)
    when=(np.arange(len(onset))*step+N*.5+step*1.5)/sr
    kernels=np.linspace(-.5,.5,301)*dt
    amps=np.zeros((len(kernels),2))
    ks=signal.find_peaks(onset,distance=int(.085*sr/step),prominence=np.mean(onset))[0]
    q=onset[ks]**1.5
    for j,k in enumerate(kernels):
        err=(when[ks]-k)/dt
        amps[j,0]=np.sum(np.exp(-((err-np.round(err))/.028)**2)*q)
        amps[j,1]=np.sum(np.exp(-((err-np.round(err*4)*.25)/.021)**2)*q)
    off=kernels[np.argmax(amps[:,0]+.25*amps[:,1])]
    z=np.clip(np.round((when[ks]-off)/dt).astype(int),0,None)
    columns=[]
    for beat in range(0,math.ceil(len(y)/sr/dt)):
        a=off+dt*beat
        i0=max(0,round(a*sr/step));i1=round((a+dt)*sr/step)
        e=energy[i0:i1];u=when[ks][z==beat];v=onset[ks][z==beat]
        if len(e)==0: continue
        def nearest(x):
            if len(u)==0:return None
            idx=np.argmin(np.abs(u-a-x))
            return (round(float(u[idx]),4),round(float(v[idx]),3))
        data={'beat':beat,'at':round(float(a),6),'attack':nearest(0),
              'db':[round(float(20*np.log10(x+.001)),3) for x in np.sqrt(np.mean(e**2,axis=0))],
              'events':[(round(float(ts),4),round(float(vv),3)) for ts,vv in zip(u,v)]}
        columns.append(data)
    levels=20*np.log10(np.max(np.abs(y.reshape(-1,1)),axis=1)+1e-8)
    record={'slug':slug,'bpm':bpm,'start_s':round(float(off),6),'duration_s':len(y)/sr,'last_sound_s':round(float(np.where(levels>-54)[0][-1]/sr),3),'grid':columns}
    print(slug,bpm,record['start_s'],record['duration_s'],record['last_sound_s'],len(columns),flush=True)
    (D/'cache'/f'beat-{slug}.json').write_text(json.dumps(record,indent=1))
    return record

def view(records):
    w=1536;h=242
    out=Image.new('RGB',(w,h*len(records)),'#20202f')
    p=ImageDraw.Draw(out)
    face=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',size=14)
    for k,r in enumerate(records):
        oy=k*h
        def line(pos,s,cl='white'):p.text((pos[0],pos[1]+oy),s,font=face,fill=cl)
        line((15,5),r['slug']+'   '+str(r['bpm'])+' bpm / zero '+str(r['start_s']))
        dx=(w-32)/len(r['grid'])
        A=np.array([d['db'] for d in r['grid']])
        limits=np.percentile(A,[8,92],axis=0)
        E=np.clip((A-limits[0])/(limits[1]-limits[0]),0,1)
        for j,c in enumerate(r['grid']):
            x=j*dx+16
            for b in range(7):
                col=np.array([236,184,78])*(1-b/6)+np.array([88,198,222])*b/6
                f=.045+.91*E[j,b]
                y=oy+142-b*19
                p.rectangle((x,y,x+dx,y+18),tuple((col*f).astype(int)))
            for t,amp in c['events']:
                x1=x+dx*(t-c['at'])*r['bpm']/60
                p.line((x1,oy+208,x1,oy+208-min(44,40*amp)),fill='#ee93db')
            if j%16==0:
                p.line((x,oy+22,x,oy+210),fill='#ffffff')
                line((x+1,oy*0+210),str(j),cl='#dbe4ff')
    out.save(D/'cache'/'tracks.png')

def compare(choices,seconds):
    output=[]; sr=48000
    weights=pyl.Meter(sr)
    for slug,start in choices:
        audio=load(slug,start,seconds,sr,2).astype('f')
        audio[:256,:]*=np.linspace(0,1,256)[:,None]
        audio[-1800:,:]*=np.linspace(1,0,1800)[:,None]
        lufs=weights.integrated_loudness(audio)
        gain=min(-19-lufs,-1-20*np.log10(np.max(np.abs(audio))))
        sound=audio*10**(gain/20)
        output.append(sound)
        output.append(np.zeros((int(.5*sr),2)))
        print(slug,start,round(lufs,2),round(gain,2),round(lufs+gain,2),flush=True)
    sf.write(D/'cache'/'tryouts.wav',np.concatenate(output,axis=0),sr)

if __name__=='__main__':
    guard.budget(D,10)
    if len(sys.argv)>1:
        choices=[(slug,float(start)) for (slug,bpm),start in zip(tracks,sys.argv[1:])]
        compare(choices,6)
    else:
        results=[]
        for slug,bpm in tracks:
            guard.budget(D,10)
            results.append(measure(slug,bpm))
        view(results)
