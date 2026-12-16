"""Beat grids and foley attack timing. Never renders a video."""
from audition import *
import math
def rhythm():
    src=pcm(M/'d12.mp3')
    a=signal.sosfilt(signal.butter(4,156,fs=SR,output='sos'),src)
    b=signal.sosfilt(signal.butter(3,2400,btype='high',fs=SR,output='sos'),src)
    lo,hi,all=[energy(w,2.0) for w in (a,b,src)]
    on=np.maximum(0,np.diff(np.log(.03+all)))+.78*np.maximum(0,np.diff(np.log(.005+hi)))
    peaks=signal.find_peaks(on,height=.41,distance=14)[0]
    beat=60/166
    print('Timing of early accents relative to source zero')
    for start in [24.12,35.65,58.8,69.5,91.7,116.3,154.6,160.48]:
        records=[]
        for idx in peaks:
            t=idx/500
            if start<t<start+1.6:
                delta=round(((t/beat+.125)%.25-.125)*beat*1000)
                color='k' if max(lo[idx:idx+25])>.12 else 's'
                records.append('%6.3f%+d%s'%(t,delta,color))
        print(start,' '.join(records[:16]))
    print('Bass drum / snare landmarks, first sixteen attacks')
    spots=signal.find_peaks(lo,height=.145,distance=136)[0][:16]
    print([float(i/500) for i in spots])
    # Dominant frequencies of the source bass and final melody by bar
    bar=240/166
    freq=np.fft.rfftfreq(int(SR*bar),1/SR)
    lines=[]
    for i in range(16,147):
        section=src[round(SR*bar*i):round(SR*bar*i)+len(freq)*2-2]
        spec=np.abs(np.fft.rfft(section*np.hanning(len(section))))
        group=signal.find_peaks(spec[:round(960*bar)],distance=8)[0]
        top=group[(-spec[group]).argsort()[:6]]
        notes=' '.join(f'{int(freq[i]):4d}' for i in top)
        lines.append(f'{i:3d} {i*bar:7.3f} {notes}')
    (N/'notes.txt').write_text('\n'.join(lines))
    for j,times in enumerate([[22.9,57,79.7,103.3],[114.4,137.9,160.8,207.8]]):
        sf.write(P/f'phrases-{j}.wav',np.concatenate([fragment(src,t,4.52) for t in times]),SR)
def foley():
    takes={};parts=[]
    for k,row in read(N/'foley.json').items():
        x=pcm(M/(k+'.mp3'))
        e=energy(x,1)
        p0=signal.find_peaks(e,distance=625,height=.15*e.max())[0]
        ordered=p0[(-e[p0]).argsort()[:7]]
        indices=np.sort(ordered)
        picks=[]
        for i in indices:
            left=max(0,i-270)
            onset=np.where(e[left:i+1]>.22*e[i])[0][0]+left
            picks.append(dict(peak=float(i*.001),onset=float(onset*.001),strength=round(float(e[i]/e.max()),3)))
        print(k,[round(i['peak'],3) for i in picks])
        if len(picks):parts.extend([fragment(x,max(0,t['peak']-.38),.99) for t in picks[:3]])
        takes[k]=picks
    sf.write(P/'texture.wav',np.concatenate(parts),SR)
    save(N/'foley-peaks.json',takes)
if __name__=='__main__':rhythm();foley()
