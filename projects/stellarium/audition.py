"""Private editorial checks. No uncut source files are used in release folders."""
from mix import *
def chords():
    x=read('climb.mp3',188.,117.).mean(axis=1)
    sr=12000
    y=signal.resample_poly(x,1,4)
    for j in list(range(193,218))+list(range(279,291)):
        start=(j-188)*sr
        a=np.abs(np.fft.rfft(y[start:start+sr]*np.hanning(sr),sr*2))
        hz=np.fft.rfftfreq(sr*2,1/sr)
        idx=signal.find_peaks(a)[0]
        idx=idx[(hz[idx]>36)&(hz[idx]<500)]
        peaks=idx[np.argsort(-a[idx])[:5]]
        names=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
        notes=[round(12*log2(hz[i]/440.)+69.)for i in peaks]
        print(j,' '.join(names[n%12]+str(n//12-1) for n in notes))
def cues():
    selected=['click_001','click_002','click_003','click_004','click_005','switch_001','switch_002','switch_003','switch_006','switch_007','glass_001','glass_003','glass_004','glass_005','glass_006','open_001','open_003','scroll_003','tick_001','tick_004','toggle_002']
    a=np.zeros((int(.36*R)*len(selected),2),'float32')
    for j,k in enumerate(selected):
        x=read(k+'.ogg',0.,.345)
        level=np.max(abs(x),axis=1)
        onset=np.argmax(level>.23*np.max(level))/R
        print(k,round(len(x)/R,3),round(onset,4))
        start=round(.36*j*R)
        a[start:start+len(x)]+=x*.628/(np.max(level)+1.e-6)
    sf.write(C/'ken-audition.wav',a,R)
if __name__=='__main__':chords();cues()
