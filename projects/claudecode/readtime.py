"""Locate attacks, section changes and candidate seams in professional records."""
from audition import *
import gc

def inspect(name):
    guard.budget(ROOT,10)
    data=decode('music/'+name+'.mp3',sr=24000)
    mono=data.mean(axis=1)
    sr=24000
    rate=200
    win=np.hanning(1200).astype(np.float32)
    frames=np.lib.stride_tricks.sliding_window_view(mono,1200)[::120]
    stats=[]
    for i in range(0,len(frames),500):
        fft=np.abs(np.fft.rfft(frames[i:i+500]*win,axis=1))
        low,mid,high,top=[np.sqrt(np.mean(fft[:,a:b]**2,axis=1)) for a,b in [(1,8),(8,76),(76,240),(240,575)]]
        stats.append(np.stack((low,mid,high,top),axis=1))
    v=np.concatenate(stats)
    def norm(a):return a/np.maximum(np.percentile(a,97,axis=0),.001)
    v=norm(v)
    onset=norm(np.maximum(0,np.diff(np.log(.03+v),axis=0)))
    s=np.minimum(4,onset).mean(axis=1)
    x=s-np.mean(s)
    ac=sg.correlate(x,x,method='fft')
    ac=ac[len(x)-1:]/ac[len(x)-1]
    bpms=np.arange(75,181,.01)
    period=60/bpms*rate
    score=np.zeros_like(period)
    for k in range(1,41):
        score+=np.interp(k*period,np.arange(len(ac)),ac)*(1.12 if k%4==0 else .9)
    peaks=sg.find_peaks(score,distance=180)[0]
    picks=peaks[np.argsort(-score[peaks])][:5]
    print(name,'tempo guesses',[(round(float(bpms[p]),2),round(float(score[p]),2)) for p in picks],flush=True)
    b=round(float(bpms[picks[0]]),1)
    if 82<b<90:b=round(b*2,1)
    if 121<b<133:b=round(b)
    if 77<b<82:b=round(b)
    times=np.arange(len(s))/rate+.025
    p=60/b
    bins=round(p*sr/24)
    def phase(track):
        yi=np.round((times % p)/p*bins).astype(int)%bins
        hist=np.bincount(yi,track,minlength=bins)
        w=sg.windows.gaussian(45,5)
        return float(np.argmax(np.convolve(np.tile(hist,3),w,'same')[bins:2*bins]))/bins*p
    print('pulse offset',phase(s),phase(onset[:,0]),'pulse',p)
    signs=' .:-=+*#%@'
    for channel,x in zip(['low','mid','hi ','air'],v.T):
        chart=[float(x[i:i+rate*3].mean()) for i in range(0,len(x),rate*3)]
        print(channel,'|',''.join(signs[min(9,int(m*12))] for m in chart))
    peaks=sg.find_peaks(s,distance=12)[0]
    tops=peaks[np.argsort(-s[peaks])[:40]]
    print('big attacks',times[np.sort(tops)].round(3))
    np.savez_compressed('proof/'+name+'-pulse.npz',v=v.astype(np.float32),s=s.astype(np.float32),onset=onset.astype(np.float32),times=times)
    # Private 12-second matched selections at full stereo rate
    positions={
      'miami-spice':[136,242,316],
      'rockets':[13,84,150],
      'relativity':[31,74,130],
      'unity-1':[19,94,137],
      'night-flow-day-grow':[6,75,136]
    }[name]
    comps=[]
    for i,a in enumerate(positions):
        clip=level(fades(select(data,a,12,sr),.008,.08,sr),sr,-17)
        print(name,i,a,round(pyln.Meter(sr).integrated_loudness(clip),2))
        if i==1:
            stereo=sg.resample_poly(clip,2,1,axis=0)
            sf.write('proof/'+name+'-12.wav',stereo,48000,subtype='PCM_24')
        sf.write('proof/'+name+str(i)+'.wav',clip.mean(axis=1),sr)
    gc.collect()
if __name__=='__main__':
    for name in sys.argv[1:]:
        inspect(name)
        gc.collect()
    size()

