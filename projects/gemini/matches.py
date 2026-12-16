"""Compare listed, edited source sounds to what survived in the decoded stereo film.

The reference for a cue is its own trimmed recording. The lookup never uses the mix
bus, subtracts the music or presumes a peak at the planned time. A positive delay
means that the best observed match occurs after the frame in the cue sheet.
"""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
from scipy import signal
from score import FS,FPS,samples,asset
from timing import N

SPAN=samples(.115)
EXCLUDE=samples(.011)
PRE=signal.butter(2,[380.,10800.],btype='bandpass',fs=FS,output='sos').astype('f4')

def decoded(path):
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-map','0:a:0',
        '-vn','-threads','1','-c:a','pcm_f32le','-ar',str(FS),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)

def reference(c):
    start,end=c['source_trim_s']
    rate=c['rate']
    sync=c['source_sync_s']
    x=asset(c['file'])[samples(start):samples(end)].copy()
    if c['reverse']:x=x[::-1].copy()
    if rate!=1.:x=signal.resample_poly(x,1000,round(rate*1000),axis=0)
    for key,kind in [('highpass_hz','highpass'),('lowpass_hz','lowpass')]:
        if c[key]>0.:
            poles=signal.butter(2,c[key],btype=kind,fs=FS,output='sos').astype('f4')
            x=signal.sosfilt(poles,x,axis=0)
    for field,q in [('attack_s',x),('release_s',x[::-1])]:
        n=min(samples(c[field]),len(q))
        if n:q[:n]*=np.sin(np.linspace(0.,np.pi*.5,n,dtype='f4'))[:,None]**2
    x*=np.sqrt(np.asarray([1.-c['pan'],1.+c['pan']],dtype='f4'))
    # Normalized correlation is invariant to scalar source-level and limiter gain.
    anchor=(end-sync if c['reverse'] else sync-start)/rate
    return x,samples(anchor)

def whiten(x):
    # Fixed filter for every comparison to avoid the beat masking quiet plucks.
    x=signal.sosfilt(PRE,x,axis=0)
    x[1:]-=x[:-1]*np.float32(.84)
    return x.astype('f8')

def find(track,first,c):
    mark=round((c['frame']-first)*FS/FPS)
    x,lead=reference(c)
    begin=mark-lead
    left=max(0,-begin,lead-samples(.49))
    right=min(len(x),len(track)-begin,lead+samples(.77))
    if right-left<samples(.037):return None
    x=whiten(x[left:right])
    base=begin+left
    n=len(x)
    a=base-SPAN
    b=base+n+SPAN
    y=track[max(0,a):min(len(track),b)]
    y=whiten(np.pad(y,((max(0,-a),max(0,b-len(track))),(0,0))))
    # One stereo inner product per possible lag. Normalize by window energies.
    top=sum(signal.correlate(y[:,k],x[:,k],mode='valid',method='fft') for k in range(2))
    powers=np.r_[0.,np.cumsum(np.sum(y*y,axis=1))]
    denominator=np.sqrt(np.maximum(1.e-28,np.sum(x*x)*(powers[n:]-powers[:-n])))
    curve=top/denominator
    at=int(curve.argmax())
    delay=at-SPAN
    peak=float(curve[at])
    other=np.abs(np.arange(len(curve))-at)>EXCLUDE
    rest=curve[other]
    runner=float(rest.max())
    median=float(np.median(rest))
    deviation=float(1.4826*np.median(np.abs(rest-median)))
    if peak<.14 or peak-median<5*deviation:result='weak'
    elif peak-runner<.047 or abs(delay)>SPAN-16:result='ambiguous'
    else:result='match'
    row={'frame':c['frame'],'action':c['action'],'delay_ms':round(delay*1000./FS,3),
         'correlation':round(peak,5),'evidence':result}
    return row,dict(**row,delay_samples=delay,runner=round(runner,5),reference_samples=n,
                    reference_file=c['file'],median=round(median,5),mad_sigma=round(deviation,5))

def stereo_check(x):
    """Report the mono fold and ending from the delivered track without normalizing either."""
    def db(power):return round(float(10.*np.log10(max(1.e-14,power))),3)
    def energy(u):return float(np.mean(u*u,dtype=np.float64))
    def mono_cost(u):return db(energy((u[:,0]+u[:,1])*.5)/max(1.e-14,energy(u)))
    left,right=energy(x[:,0]),energy(x[:,1])
    cross=float(np.mean(x[:,0]*x[:,1],dtype=np.float64))
    width=samples(.4)
    levels=[]
    for i in range(0,len(x)-width+1,samples(.2)):
        u=x[i:i+width]
        if db(energy(u))>-45.:
            levels.append((mono_cost(u),round(i/FS,2)))
    worst,t=min(levels) if levels else (None,None)
    tail={str(ms):db(energy(x[-round(ms*FS/1000):])) for ms in (1000,500,125,25)}
    return dict(stereo_samples=len(x),rms_dbfs=[db(left),db(right)],
                channel_correlation=round(float(cross/max(1.e-14,np.sqrt(left*right))),5),
                mono_relative_db=mono_cost(x),worst_active_400ms_mono_relative_db=worst,
                worst_window_start_seconds=t,ending_window_ms_rms_dbfs=tail,
                final_sample_abs_dbfs=db(float(np.max(x[-1]*x[-1]))))

def match(path,first,cues,folder,frames=None):
    raw=decoded(path)
    samples_in_stream=len(raw)
    if frames:raw=raw[:round(frames*FS/FPS)]
    rows,details=[],[]
    for c in cues:
        if not first<=c['frame']<first+len(raw)/FS*FPS:continue
        guard.budget(D)
        hit=find(raw,first,c)
        if hit:
            row,extra=hit
            rows.append(row);details.append(extra)
    folder.mkdir(exist_ok=True,parents=True)
    stereo=stereo_check(raw)
    stereo['samples_including_decoder_padding']=samples_in_stream
    (folder/'stereo.json').write_text(json.dumps(stereo,indent=2),'utf8')
    (folder/'source-matches.json').write_text(json.dumps(rows,indent=2),'utf8')
    counts={kind:sum(row['evidence']==kind for row in rows) for kind in ('match','weak','ambiguous')}
    strongest=[i['delay_ms'] for i in rows if i['evidence']=='match']
    report=dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                first=first,sample_rate=FS,counts=counts,search_ms=115,exclusion_ms=11,
                median_match_delay_ms=float(np.median(strongest)) if strongest else None,
                max_abs_match_delay_ms=max(map(abs,strongest)) if strongest else None)
    print(report,flush=True)
    report['measurements']=details
    (folder/'source-match-detail.json').write_text(json.dumps(report,indent=2),'utf8')
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--film',default='final.mp4')
    p.add_argument('--first',type=int,default=0,help='Absolute frame of the start of this clip.')
    p.add_argument('--frames',type=int,default=N)
    p.add_argument('--cues',default='cues.json')
    p.add_argument('--out',default='prev/review')
    a=p.parse_args()
    cues=json.loads((D/a.cues).read_text('utf8'))
    if any(not (D/'audio'/c['file']).is_file() for c in cues):
        raise SystemExit('Source matching needs the production recordings. Picture review can run independently.')
    match(D/a.film,a.first,cues,D/a.out,a.frames)
