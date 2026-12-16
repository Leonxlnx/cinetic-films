"""Independent timing probes for timed events. Correlate individual, clocked
rendered effects directly against the decoded program, without subtracting music.
The event anchor is the intended action, not the peak of an entire paragraph.
"""
from mixdesk import *
import subprocess
def run_ff(cmd,binary=False):
    runner=['ffmpeg','-hide_banner','-nostdin','-threads','2','-filter_threads','1','-filter_complex_threads','1']
    p=subprocess.run(runner+cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace')[-1000:])
    return p.stdout if binary else p.stderr.decode('utf8','replace')
def audition_aac(wav):
    room()
    output=wav.with_suffix('.m4a') if wav.parent!=H else CACHE/'aac-trial.m4a'
    run_ff(['-y','-loglevel','error','-i',str(wav),'-vn','-map_metadata','-1','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-threads','2',str(output)])
    return output
def decode(p):
    data=run_ff(['-v','error','-i',str(p),'-map','0:a:0','-vn','-f','f32le','-threads','1','-ar','48000','-ac','2','-'],True)
    y=np.frombuffer(data,'f4').reshape(-1,2)
    if not CLIP<=len(y)<=CLIP+1024:raise ValueError((p,y.shape))
    return y
def ffstats(p):
    s=run_ff(['-nostats','-i',str(p),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'])
    report=s.rsplit('Summary:',1)[-1].strip()
    return report
def preemphasis(x):
    # Identical first difference on a modestly band-limited source and master.
    a=signal.sosfilt(signal.butter(2,[97.,14900.],'bandpass',fs=FS,output='sos'),x,axis=0)
    return (a[1:,:]-.91*a[:-1,:]).astype('f8')
def match(source,program,start):
    """Fixed 160ms total search interval and normalized, two-channel correlation."""
    # Aligning the template start aligns its entire sample-accurate event ledger.
    n=len(source)
    search=sec(.08)
    lo=max(0,start-search)
    hi=min(len(program),start+n+search)
    region=program[lo:hi]
    vals=np.zeros(len(region)-n+1,'f8')
    for ch in range(2):
        vals+=signal.correlate(region[:,ch],source[:,ch],method='fft',mode='valid')
    total=np.dot(source.ravel(),source.ravel())
    cumulative=np.r_[.0,np.cumsum(np.sum(region*region,axis=1))]
    denom=np.sqrt(np.maximum(1.e-16,(cumulative[n:]-cumulative[:-n])*total))
    x=vals/denom
    ix=int(np.argmax(x))
    value=float(x[ix])
    lag=ix+lo-start
    secondary=float(np.max(x[np.abs(np.arange(len(x))-ix)>sec(.0022)]))
    factor=value/max(.001,secondary)
    if value>=.092 and factor>=1.364 and abs(lag)<sec(.013):ok='match'
    elif value<.061:ok='weak'
    else:ok='ambiguous'
    return dict(delay_ms=round(lag*1000./FS,4),correlation=round(value,6),
                evidence=ok,lag_samples=lag,runner_up=round(secondary,6),
                contrast=round(factor,3),zero=round(float(x[start-lo]),6))
def inspect(folder,source,final=False):
    room()
    y=decode(source)
    quality=describe(y[:CLIP])
    print('decoded',len(y),'frames of stereo','LU',round(quality['loudness'],3),'TP',round(quality['true_peak'],3))
    ledger=load(folder/'levels.json')
    gain=np.load((CACHE if folder==H else folder)/'gain.npy',allow_pickle=False)
    readings=[]
    limited=y[:CLIP]
    filtered=preemphasis(limited)
    rows=[]
    for entry in ledger:
        room()
        idx=entry['ident']
        p=FX/(idx+'.npy')
        if sign(p)!=entry['sha256']:raise ValueError('Rebuild foley before matching changed input '+idx)
        cue=np.load(p,allow_pickle=False)
        start=entry['start']
        signal0=image_width(cue,entry.get('stereo_width',1.))*gain[start:start+len(cue)]*ratio(entry['mix_level'])
        transformed=preemphasis(signal0)
        # Truncate <−48 dB room tails, preserving all deliberately overlapping contacts.
        weights=np.sum(transformed*transformed,axis=1)
        support=np.flatnonzero(weights>weights.max()*10.**(-48./10.))
        if not len(support):raise ValueError(idx)
        a=max(0,int(support[0])-165)
        b=min(len(weights),int(support[-1])+201)
        m=match(transformed[a:b],filtered,start+a)
        report={**entry,**m,'template_start':start+a,'template_length':b-a}
        row={k:report[k]for k in ('frame','action','delay_ms','correlation','evidence')}
        at=tick(entry['frame'])
        l=max(0,at-start-sec(.022))
        r=min(len(signal0),at-start+sec(.11))
        action_energy=db(rms(signal0[l:r]))
        ref_energy=db(rms(limited[l+start:r+start]))
        report.update(local_fx=round(action_energy,2),local_mix=round(ref_energy,2))
        readings.append(report)
        rows.append(row)
    report=ffstats(source)
    result=dict(source=here(source),sha256=sign(source),decoded_samples=len(y),root_samples=CLIP,
                audio=quality,ebur128=report,events=readings,
                method='Two channel normalized waveform correlation after a fixed pre-emphasis. Search is plus or minus 80 ms. No music subtraction.')
    save(folder/('decoded-'+source.stem+'.json'),result)
    if final:
        assert source.name=='final.mp4'
        save(H/'matches.json',rows)
    print('direct',sum(1 for x in rows if x['evidence']=='match'),'/',len(rows),flush=True)
    for r in readings:
        print('%4d %-12s %+7.3f  %5.3f  %6.2f %5.1f %5.1f %s'%(r['frame'],r['ident'],r['delay_ms'],r['correlation'],r['contrast'],r['local_fx'],r['local_mix'],r['evidence']))
    print(report)
    return result
def smallspeaker(y):
    # A deliberately narrow diagnostic. Deliver the unaltered stereo mix.
    z=band(y.mean(axis=1),229.,7681.,order=2)
    z=np.tanh(z*2.7)/1.62
    return z.astype('f4')
def cases(folder,prefix):
    x=decode(folder/'mix.wav')[:CLIP]
    mono=smallspeaker(x)
    for i,(l,r) in enumerate([(0.,7.89),(8.3,17.92),(18.07,27.33),(27.,35.27),(35.28,45.)]):
        sample(prefix+str(i),mono[sec(l):sec(r)])
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--preset',default='a')
    a.add_argument('--file')
    a.add_argument('--final',action='store_true')
    a.add_argument('--master',action='store_true')
    a.add_argument('--small',action='store_true')
    q=a.parse_args()
    folder=H if (q.master or q.final or q.file) else CACHE/('desk-'+q.preset)
    if q.file:source=H/q.file
    elif q.final:source=H/'final.mp4'
    else:source=audition_aac(folder/'mix.wav')
    inspect(folder,source,q.final)
    if q.small:cases(folder,'small-'+q.preset)
