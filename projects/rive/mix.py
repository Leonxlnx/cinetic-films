"""Mix the fold, analyze post-AAC cue timing, and audition the mono sum."""
from effects import *
sys.path.insert(0,str(ROOT/'cinetic-studio'/'scripts'))
from stage import find_hit
def write24(name,x):
    sf.write(M/f'{name}.wav',x,FS,subtype='PCM_24')
def levels(x):
    return dict(sample=round(peak(x),3),true=round(truepeak(x),3),lufs=round(float(loud(x)),3))
def oversampled_envelope(x):
    """4x polyphase true peak in bounded chunks, with FIR context around joins."""
    env=np.empty(len(x),'f')
    for start in range(0,len(x),FS*2):
        a,b=max(0,start-48),min(len(x),start+FS*2+48)
        stop=min(len(x),start+FS*2)
        wave=signal.resample_poly(x[a:b],4,1,axis=0)
        env[start:stop]=np.max(abs(wave[4*(start-a):4*(stop-a)]).reshape(stop-start,-1),axis=1)
    return env
def stopped(x):
    p=x[F(STOP)+J(.18):F(PLAY)-J(.025)]
    return dict(frames=[STOP,PLAY],window=[round(STOP/60+.18,3),round(PLAY/60-.025,3)],peak=round(peak(p),3),
       decay=[round(peak(x[J(i/10):J(i/10+.1)]),2) for i in range(431,450)])
def limiter(x,peak_hold,cap):
    # Fast lookahead, held stereo gain, then a soft release.
    red=np.maximum(0,db(peak_hold)-cap)
    # Max window reaches into future peaks before smoothing a held reduction curve.
    fast=ndimage.maximum_filter1d(red,765,origin=159,mode='nearest')
    k=1-math.exp(-1/(.016*FS))
    smooth=signal.lfilter([k],[1.,k-1.],fast).astype('f')
    curve=np.maximum(fast,smooth)
    for i in range(3):curve=ndimage.uniform_filter1d(curve,125,mode='nearest')
    mult=g(-curve)
    return x*mult[:,None],dict(maximum=round(float(np.max(curve)),3),active=round(float(np.mean(curve>.05)),4),
                             p99=round(float(np.percentile(curve,99)),3))
def normalize(x,aim=-14.38,cap=-1.98):
    pre=loud(x);gain=aim-pre
    step=oversampled_envelope(x)
    for itr in range(3):
        factor=float(g(gain))
        output,red=limiter(x*factor,step*factor,cap)
        post=loud(output)
        if abs(post-aim)<.043 or itr>=2:break
        gain+=aim-post
    return output,dict(lufs_in=round(pre,3),trim=round(gain,3),ceiling=cap,limiting=red,out=levels(output))
def recipe(rows,variant='A'):
    score=sf.read(M/f'cut-{variant}.wav',dtype='float32')[0]
    fx=position(np.zeros_like(score),rows)
    score*=cue_gain(rows)
    score+=fx
    return score
def aac(path,name):
    ff(['-i',path,'-vn','-ar',48000,'-c:a','aac','-b:a','256k','-movflags','+faststart',M/f'{name}.m4a'])
def evidence(program,rows,summed=False):
    channels=[]
    for f,act,t,duck in rows:
        take=t.wave
        if summed:take=np.tile(mono(take)[:,None],(1,2))
        info=find_hit(program,take,f/60,t.attack/FS,search=.085)
        channels.append(dict(frame=f,action=act,**info))
    return channels
def check(program,rows,label='mix',final=False):
    y=mono(program)
    summed=np.tile(y[:,None],(1,2))
    report=dict(decoded=levels(program),mono_pair=levels(summed),stopped=stopped(program))
    stereo=evidence(program,rows)
    single=evidence(summed,rows,True)
    save(N/f'{label}-matches.json',dict(stereo=stereo,mono=single))
    if final:save(D/'matches.json',stereo)
    for s,m in zip(stereo,single):
        print('%04d %+7.3f %4.2f %-9s | sum %+7.3f %4.2f %s'%(s['frame'],s['delay_ms'],s['correlation'],s['evidence'],
              m['delay_ms'],m['correlation'],m['evidence']),flush=True)
    save(N/f'{label}-decode.json',report)
    return report
def listen(program,prefix='mix'):
    norm=program/np.max(np.abs(program))*.93
    for j in range(3):
        t=mono(norm[J(j*15):J((j+1)*15)])
        sf.write(P/f'{prefix}{j}.wav',signal.resample_poly(t,1,3),16000)
def run(name='mix',cap=-1.98):
    rows=designed()
    document(rows)
    mix=recipe(rows)
    out,summary=normalize(mix,cap=cap)
    print(summary,flush=True)
    save(N/f'{name}-source.json',summary)
    write24(name,out)
    aac(M/(name+'.wav'),name)
    guard.budget(D,10)
    pcmout=pcm(M/(name+'.m4a'),FS,2)
    print('post-AAC',len(pcmout),flush=True)
    report=check(pcmout[:LEN],rows,name)
    print(report,flush=True)
    listen(pcmout[:LEN],name)
if __name__=='__main__':run(*(sys.argv[1:2] or ['mix']),cap=float(sys.argv[2]) if len(sys.argv)>2 else -1.98)
