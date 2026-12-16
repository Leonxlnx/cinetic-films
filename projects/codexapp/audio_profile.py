from ears import *
import pyloudnorm as pyln
def peaks(y,sr=FS,n=8):
    count=1<<int(np.ceil(np.log2(max(1024,len(y)*4))))
    v=np.hanning(len(y))
    w=abs(rfft(y*v,n=count))
    f=np.arange(len(w))*sr/count
    hits=signal.find_peaks(w,distance=max(1.,25./(sr/count)),prominence=peak(w)*.03)[0]
    hits=hits[f[hits]>31.]
    hits=hits[np.argsort(w[hits])[::-1][:n]]
    return [(round(float(f[i]),1),note(midi(f[i])),round(db(w[i]/max(1.,len(y)*.25)),1))for i in hits]
def profile():
    meter=pyln.Meter(FS,block_size=.4)
    track,_=sf.read(CACHE/'music-a.wav',dtype='float32')
    print('music',round(meter.integrated_loudness(track),2),round(db(peak(track)),2),round(db(rms(track)),2))
    report={}
    for k in ('mouse','keys','palm','paper','chime','silk'):
        room()
        raw=get(k)
        qr=load(SEE/(k+'-transients.json'))
        rows=[]
        for i,node in enumerate(qr):
            ms=node['ms']
            start=round(ms*.001*FS)
            size=min(len(raw)-start,round(FS*.052))
            after=raw[start:start+size]
            a0=after[:min(size,round(.012*FS))]
            strength=np.sqrt(np.convolve(a0*a0,np.full(33,1./33),'same'))
            ix=np.flatnonzero(strength>.196*max(1.e-9,peak(strength)))
            contact=int(ix[0])if len(ix)else 0
            next0=(qr[i+1]['ms']-ms) if i+1<len(qr)else 555
            previous=(ms-qr[i-1]['ms']) if i>0 else ms
            row={**node,'sample':start+contact,'offset_ms':round(contact*1000./FS,3),
                 'next_ms':next0,'previous_ms':previous,
                 'strength':round(db(peak(strength)),2)}
            rows.append(row)
        pick=sorted(rows,key=lambda x:-x['strength'])[:7]
        ranked=[(x['ms'],x['strength'],x['next_ms'])for x in pick]
        print(k,ranked)
        report[k]={str(x['ms']):x for x in rows}
    save(SEE/'origins.json',report)
    for k,t,d in [('chime',.391,.247),('chime',.716,.32),('chime',1.567,.56),
                  ('palm',.964,.066),('mouse',.238,.08),('silk',4.64,.282)]:
        print(k,t,peaks(segment(k,t,d),n=5))
    for f in [17,250,522,771,901,1155,1402,1764,1891,2066,2335,2486,2520]:
        t=f*800
        region=track[t:t+15500].mean(axis=1)
        print(f,peaks(region,n=4))
if __name__=='__main__':profile()
