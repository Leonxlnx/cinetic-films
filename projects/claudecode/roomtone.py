"""Small-speaker checks for the direct recording, its accompaniment and the score.

The numbers describe balance and onset positions. Always follow up by listening.
Short clips are for private near-field and mono checks.
"""
from mix import *

# Weighted by relative bandwidth per interval. A small transducer will lose width,
# the lowest two rows, and a good part of the final row.
CUTS=(31,96,167,278,442,762,1233,1938,3000,4870,7730,12500,17720)
SWATCH=('sub','low','punch','low mid','mid','tone','contour','face','strike','air','top','effort')
WINDOW=1376
HOP=260
def bandpower(x,window=WINDOW):
    if len(x)<window:
        x=np.pad(x,(0,window-len(x)))
    windows=np.lib.stride_tricks.sliding_window_view(x,window)[::HOP]
    win=np.hanning(window)
    spect=np.abs(np.fft.rfft(windows*win,n=2048,axis=-1))**2
    spect/=2048*np.sum(win**2)*.5
    ixs=np.int64(np.rint(np.array(CUTS)*2048./SR))
    return np.add.reduceat(spect,ixs,axis=1)[:,:-1]

def power(x):
    return float(np.mean(x.astype('f8')**2))

def level(v):
    return np.log10(np.maximum(1.e-13,v))*10.

def lag(x,i,anchor=0):
    # Positive change of broadband HF energy. For a doublet, keep the first
    # marked attack instead of the reflection.
    air=bus(mono(x),941.,'high',2)
    grain=ms(.56)
    dur=ms(1.)
    work=np.r_[0.,np.cumsum(np.float64(air)**2)]
    span=np.arange(max(grain+dur,i-ms(9.)),min(i+ms(26.),len(x)-grain))
    peak=(work[span+grain]-work[span])/grain
    prev=(work[span-dur]-work[span-dur-grain])/grain
    rise=np.maximum(0.,np.sqrt(peak)-np.sqrt(prev))
    index=np.where(rise>.57*np.max(rise))[0]
    best=span[index[0]] if len(index)>0 else i
    picked=span[np.argmax(peak)]
    return round((best-i)*1000/SR,3),round((picked-i)*1000/SR,3),round(float(level(peak.max())),1)

def swell(f,stems):
    # Short-window difference, same index for both stems. Limit the estimate
    # to the bands actually occupied by each direct event and the first 31 ms.
    i=f*SPF
    start=i-ms(13.)
    end=i+ms(51.)
    mp,fp=[bandpower(mono(x[start:end])) for x in stems]
    voice=fp[:,3:9]
    music=mp[:,3:9]
    overall=level(np.sum(voice,axis=1))-level(np.sum(music,axis=1))
    j=np.argmax(np.sum(voice,axis=1))
    key=int(np.argmax(voice[j]))
    heavy=level(voice[j])>level(np.max(voice[j]))-9.
    cut=level(voice[j])-level(music[j])
    # Is there one detail that the record leaves alone? How broad is it?
    best=int(np.argmax(np.where(heavy,cut,-140.)))
    ratio=level(np.max(np.sum(fp,axis=1)))-level(np.max(np.sum(mp,axis=1)))
    i=float(level(np.max(voice[j])))
    return dict(front_db=round(float(overall[j]),1),broad_db=round(float(ratio),1),
                lead_band=SWATCH[key+3],lead_db=round(float(cut[key]),1),
                open_band=SWATCH[best+3],open_db=round(float(cut[best]),1),peak=round(i,1))

def image(x,hz=None):
    if hz:x=bus(x,hz)
    out={}
    for start,end in ((0.,45.),(.1,2.1),(2.6,6.),(6.,10.1),(10.1,14.1),(14.,18.5),(18.5,23.5),(23.5,28.5),
                      (28.5,31.),(31.,35.),(35.,36.2),(36.2,38.3),(38.3,42.6),(42.6,44.5)):
        i=clip_samples(start)
        j=clip_samples(end)
        p=x[i:j,0];q=x[i:j,1]
        l,r=power(p),power(q)
        m,s=power(.5*(p+q)),power(.5*(p-q))
        corr=float(np.mean(p*q)/np.sqrt(l*r+1.e-20))
        out[str(start)]=dict(left=round(level(l),2),right=round(level(r),2),sides=round(level(s)-level(m),2),
                            corr=round(corr,4),mono_loss=round(level(.5*(l+r))-level(m),3))
    return out

def traces(z):
    # The final release should fall below the noise floor in advance of the cut.
    samplelen=round(.025*SR)
    n=len(z)//samplelen
    lev=level(np.mean(z[:samplelen*n].reshape(n,samplelen*2)**2,axis=1))
    summaries={}
    for t0,t1 in [(0,45),(0,.2),(1.2,1.8),(2.7,3.8),(4.6,5.9),(8.88,10.17),(17.65,19.5),
                  (26.4,28.),(34.15,38.8),(42.2,42.8),(43.6,44.7),(44.7,45.)]:
        at=round(t0*40)
        chunk=lev[at:round(t1*40)]
        summaries[str(t0)]=[float(a.round(3)) for a in (np.min(chunk),np.max(chunk),np.mean(chunk))]
    return summaries

def analyze(tag):
    guard.budget(ROOT,10)
    read=lambda p:sf.read(p,dtype='float32')[0]
    m=read('music.wav');fx=read('effects.wav')
    assert all(x.shape==(SAMPLES,2) for x in (m,fx))
    taps=readjson('test/hits.json')
    takes=np.load('test/hits.npz')
    out=[]
    print('frame | source | rise(ms) brightest(ms) | foley-music in front | biggest | most space')
    for item in taps:
        f=item['frame']
        s=item['source']
        if s=='Miami Spice':continue
        onset,bright,peak=lag(takes[item['ref']],item['hit_sample'])
        delta=swell(f,(m,fx))
        out.append(dict(frame=f,src=s,edge=onset,bright=bright,hf_peak=peak,**delta))
        print(f'{f:4d} | {s:5s} | {onset:6.2f} {bright:6.2f} | {delta["front_db"]:6.1f} | '
              f'{delta["lead_band"]:8s} {delta["lead_db"]:5.1f} | {delta["open_band"]:8s} {delta["open_db"]:5.1f}')
    z=m+fx
    stereo=image(z)
    stereo_fx=image(fx)
    low=image(z,145.)
    macro=traces(z)
    print('Full mono loss',stereo['0.0']['mono_loss'],'LF',low['0.0']['mono_loss'])
    for k in stereo:
        row=stereo[k]
        if row['mono_loss']>.75 or row['corr']<.62 or abs(row['left']-row['right'])>.73:
            print('listen at',k,row)
    print('Last 300ms',macro['44.7'])
    exportjson('test/balance-'+tag+'.json',dict(contacts=out,stereo=stereo,stereo_fx=stereo_fx,
                low=low,envelopes=macro))
    guard.budget(ROOT,10)

if __name__=='__main__':analyze(sys.argv[1])
