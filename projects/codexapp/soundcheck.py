"""Peak check at several AAC operating points. Diagnostic files stay private."""
from cuecheck import *
def hot(name,source,samples):
    q=samples[:CLIP]
    e=oversampled(q,True)
    at=int(np.argmax(e))
    result=dict(source=here(source),sha256=sign(source),samples=len(samples),
                peak=round(db(peak(q)),4),tp=round(db(e[at]),4),
                sample=at,frame=at/800.,lufs=round(loudness(q),5))
    print(name,result['tp'],result['peak'],round(result['frame'],1),result['lufs'],flush=True)
    return result
def test():
    pre=hot('previous',CACHE/'aac-trial.m4a',decode(CACHE/'aac-trial.m4a'))
    produce('c',True)
    p=H/'mix.wav'
    assert sign(p)==sign(CACHE/'desk-c'/'mix.wav')
    out={'prior':pre,'pcm':hot('pcm',p,decode(p))}
    for rate in [256,192,224,288,320]:
        room()
        dest=CACHE/('op-%d.m4a'%rate)
        run_ff(['-y','-loglevel','error','-i',str(p),'-map_metadata','-1',
                '-c:a','aac','-b:a',str(rate)+'k','-ar','48000','-ac','2',
                '-threads:a','1','-movflags','+faststart',str(dest)])
        out[str(rate)]=hot(rate,dest,decode(dest))
    report=inspect(H,audition_aac(p))
    save(V/'op-aac.json',out)
    assert report['audio']['true_peak']<=-1.3
if __name__=='__main__':test()
