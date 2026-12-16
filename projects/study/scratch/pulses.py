from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import guard
guard.gentle()
import subprocess as sp,numpy as np
from scipy import signal
here=Path(__file__).resolve().parents[1]
def listen(name):
    file=here/'private'/(name+'.mp3')
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','1','-i',str(file),'-vn','-sn',
         '-filter_threads','1','-ac','1','-ar','24000','-c:a','pcm_f32le','-threads','1','-f','f32le','pipe:1']
    y=np.frombuffer(sp.check_output(cmd),np.float32)
    print(name,len(y)/24000,flush=True)
    guard.budget(here)
    # Smoothly average 4 ms bins and emphasize positive energy transitions.
    def band(y):
        z=y[:len(y)//96*96].reshape(-1,96)
        return np.sqrt(np.mean(z**2,axis=1))
    low=signal.sosfilt(signal.butter(2,[45,160],fs=24000,btype='bandpass',output='sos'),y)
    high=signal.sosfilt(signal.butter(2,4500,fs=24000,btype='highpass',output='sos'),y)
    data=np.array([band(k) for k in (y,low,high)])
    env=np.maximum(0,data[:,3:]-data[:,:-3])
    power=env.mean(axis=1)
    movement=np.mean(env/power[:,None],axis=0)
    lag=signal.correlate(movement,movement,mode='full',method='fft')[len(movement)-1:]
    peaks,_=signal.find_peaks(lag[:500],distance=6)
    strongest=sorted((f for f in peaks if f>36),key=lambda j:-lag[j])[:9]
    print('periods',[(round(i/250,4),round(15000./i,2)) for i in strongest])
    for beat in ([100,200] if name=='cipher' else strongest[:2]):
        folded=movement[:len(movement)//beat*beat].reshape(-1,beat)
        print('at',beat/250,'phase seconds',np.argsort(folded.mean(0))[-8:][::-1]/250+.012)
    rows=[]
    for n in range(0,len(data[0]),1600):
        s=data[:,n:n+1600]
        rows.append((round(n/250,2),*[round(20*np.log10(x+1.e-6),1) for x in np.sqrt(np.mean(s**2,axis=1))]))
    print(rows)
    tops=signal.find_peaks(movement,distance=44)[0]
    for start in (0.,25.6,80.,120.,160.,len(y)/24000-22.):
        print('attacks from',round(start,3),[(round((i+3)/250,4),round(movement[i],1)) for i in tops if start*250<=i<start*250+1540 and movement[i]>4.5])
    np.save(here/'scratch'/(name+'-pulse.npy'),data)
if __name__=='__main__':
    listen('cipher');listen('life')
