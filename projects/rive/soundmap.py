"""Survey source recordings at attack resolution. No animation output."""
from music import *
from audition import energy
def map_onsets():
    frames=[]
    guide=[]
    takes={'button':[(.83,1.5),(3.36,3.98),(6.56,7.35),(8.86,9.78)],
           'flick':[(.09,.53),(2.14,2.52),(3.99,4.43),(29.54,29.89)],
           'flutter':[(0,.52),(.54,1.13),(1.32,1.76)],
           'elastic':[(13.21,13.65),(20.28,20.78),(33.87,34.38)],
           'breeze':[(4.51,4.91),(13.28,13.78),(21.72,22.37),(23.41,23.98)]}
    for key,pairs in takes.items():
        src=pcm(M/(key+'.mp3'),FS)
        for a,b in pairs:
            seg=src[J(a):J(b)]
            e=energy(seg,.5,FS)
            k=signal.find_peaks(e,height=e.max()*.19,distance=36)[0]
            series=[]
            for i in k:
                part=e[max(0,i-42):i+1]
                ov=np.argmax(part>e[i]*.152)-len(part)+1+i
                series.append([round(float(a+ov/2000),4),round(float(e[i]/e.max()),2)])
            freq=np.arange(FS//2+1)
            mag=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),n=FS))
            peaks=signal.find_peaks(mag[:2400],distance=40)[0]
            hit=peaks[(-mag[peaks]).argsort()[:4]]
            line=f'{key} {a:.2f} {",".join(map(str,hit))} {series}'
            guide.append(line);print(line,flush=True)
            take=seg*.82/(np.max(np.abs(seg))+1e-8)
            frames.append(np.r_[fade(take[:,None],.002,.025)[:,0],np.zeros(J(.22))])
    (N/'contacts.txt').write_text('\n'.join(guide))
    excerpt(np.concatenate(frames),'contacts.wav',d=20)
if __name__=='__main__':map_onsets()
