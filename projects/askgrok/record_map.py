"""Find the useful structural breaks, low notes and drum attacks in Black Light.

The clock is the source clock. Music is not time-stretched for the 24-bar cut.
Bar zero begins at approximately 0.25 seconds. Adjust that offset after checking
the repeated kick at the sample level.
"""
from score_read import *
import math
TRACK='black-light'
BPM=128.
Q=60./BPM
BAR=4.*Q
ZERO=.250
PULSE=round(R*Q)
UNIT=4*PULSE
NOTES=('C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B')

def barpos(n):return ZERO+BAR*n
def dbpower(p):
    return float(10.*math.log10(max(1.e-12,p)))
def dbsample(g):
    return float(20.*math.log10(max(1.e-9,g)))
def energy(x):
    return dbpower(np.mean(x*x,dtype='float64'))

def rough_map():
    track=AUDIO/(TRACK+'.mp3')
    info=sf.info(track)
    print(info.samplerate,info.duration)
    sr=info.samplerate
    count=round((info.duration-ZERO)/BAR)
    rows=[]
    srcc=sf.SoundFile(str(track))
    n=8192
    hop=4096
    f=np.fft.rfftfreq(n,1./sr)
    win=np.hanning(n).astype('float32')
    edges=(0.,38.,86.,185.,550.,2500.,6200.,12500.,20000.)
    bands=[np.logical_and(f>=lo,f<hi) for lo,hi in zip(edges,edges[1:])]
    start=round(ZERO*sr)
    tonesize=32768
    ff=np.fft.rfftfreq(tonesize,1./sr)
    cut=np.where((ff>46.)&(ff<260.))[0]
    for k in range(count):
        a,b=round(barpos(k)*sr),round(barpos(k+1)*sr)
        srcc.seek(a)
        segment=srcc.read(b-a,dtype='float32')
        if len(segment)<n:continue
        row=dict(bar=k,at=round(a/sr,5),rms=round(energy(segment),1),
                 peak=round(dbsample(np.max(np.abs(segment))),1))
        mono=(segment[:,0]+segment[:,1])*.5
        sides=(segment[:,0]-segment[:,1])*.5
        row['width']=round(energy(sides)-energy(mono),1)
        crops=np.lib.stride_tricks.sliding_window_view(mono,n)[::hop]
        frames=np.fft.rfft(crops*win,axis=1)
        power=np.abs(frames)**2/(n*(n-1)*.1875)
        spec=power.mean(axis=0)
        row['eq']=[round(dbpower(spec[mask].sum()),1) for mask in bands]
        row['first']=round(energy(mono[:round(.09*sr)]),1)
        row['last']=round(energy(mono[-round(.09*sr):]),1)
        row['flux']=round(float(np.maximum(np.diff(np.sqrt(power),axis=0),0.).sum()/len(crops)),3)
        scores=np.zeros(12)
        for chord in range(4):
            point=round((chord+.175)*Q*sr)
            tone=mono[point:point+round(.28*sr)]
            if len(tone)<round(sr*.16):continue
            local=np.abs(np.fft.rfft(tone*np.hanning(len(tone)),n=tonesize))[cut]
            peaks=signal.find_peaks(local,distance=4)[0]
            for p in peaks[np.argsort(local[peaks])[::-1][:6]]:
                hz=ff[cut[p]]
                midi=69.+12.*math.log2(hz/440.)
                group=round(midi)
                scores[group%12]+=local[p]**.90*max(.3,1.-1.4*abs(midi-group))
        row['notes']=[NOTES[i] for i in np.argsort(scores)[::-1][:3]]
        rows.append(row)
    (AUD/'source-bars.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    print('Bars',len(rows))

def report(period=4):
    data=json.loads((AUD/'source-bars.json').read_text(encoding='utf-8'))
    print('bar  time    dB   S/M   low  bass  mid high air   first low notes')
    for i in range(0,len(data),period):
        a=data[i:i+period]
        if not a:continue
        loud=np.array([v['rms'] for v in a])
        width=np.median([v['width'] for v in a])
        eq=np.median(np.array([v['eq'] for v in a]),axis=0)
        print('%3d %6.2f %4.1f %5.1f  '%(i,a[0]['at'],loud.mean(),width),
              *('%3.0f'%n for n in eq[1:6]),
              ' '.join(v['notes'][0] for v in a),('  ± %.1f'%(np.ptp(loud)*.5) if np.ptp(loud)>3 else ''))
def excerpts(name,bars,duration=3.67):
    track=AUDIO/(TRACK+'.mp3')
    sr=sf.info(track).samplerate
    parts=[]
    for bar in bars:
        n=round(sr*duration)
        begin=max(0,round(sr*(barpos(bar)-.018)))
        y,sr=sf.read(track,start=begin,frames=n,dtype='float32')
        if len(y)<2:continue
        length=min(int(sr*.07),len(y)//2)
        y[:440]*=np.hanning(880)[:440,None].astype('float32')
        y[-length:]*=np.hanning(length*2)[length:,None].astype('float32')
        y*=min(.85/np.max(np.abs(y)),.122/np.sqrt(np.mean(y*y)))
        parts.extend([y,np.zeros((int(sr*.07),2),'float32')])
    sf.write(AUD/(name+'.wav'),np.vstack(parts),sr,'PCM_16')
if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:
        if act.startswith('listen='):
            ids=act.split('=',1)[1].split(',')
            excerpts('bars-'+'-'.join(ids),list(map(int,ids)))
        else:globals()[act]()
