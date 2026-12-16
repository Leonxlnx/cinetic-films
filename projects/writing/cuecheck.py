"""Measure each known edited source against the mixed, decoded AAC.
The lag belongs to the source recording at its scheduled sample. If a cue
includes pre-roll this differs from the time of its labelled picture event.
"""
from orchestra import ROOT,budget,json,np,signal,make,rolloff,R,sp,LENGTH,V,digest
from collections import Counter
import argparse
from pathlib import Path
SAMPLES=LENGTH*800
def decoded(path):
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-i',str(path),'-vn','-map','0:a:0',
         '-filter_threads','1','-ac','2','-ar',str(R),'-threads','2','-f','f32le','-']
    raw=sp.check_output(cmd)
    y=np.frombuffer(raw,'<f4').reshape((-1,2))
    if len(y)<SAMPLES-1 or len(y)>SAMPLES+1024:raise ValueError(('Audio sample count',len(y)))
    return y[:SAMPLES]
def rebuild(spec):
    # Every edit is rebuilt from the cited source and the actual mix settings.
    x=make(spec)
    start=spec['timeline_sample']
    end=min(SAMPLES,start+len(x))
    lo=max(0,start)
    return x[lo-start:end-start],lo
def prepare(x,highpass,lowpass):
    y=rolloff(np.array(x,copy=True),max(42.,highpass*.7),min(15500.,lowpass*1.12))
    # A fixed mild emphasis prevents a long bass note from drowning a transient.
    y[1:]=y[1:]-.83*y[:-1]
    return y.astype('float64')
def cross_correlation(x,y):
    nx=len(x)
    xm=x-x.mean(axis=0)
    xx=np.sum(xm*xm)
    yy=np.cumsum(np.sum(y*y,axis=1),axis=0,dtype='float64')
    yy=np.r_[0.,yy]
    yy=yy[nx:]-yy[:-nx]
    mean=np.cumsum(y,axis=0,dtype='float64')
    mean=np.vstack([np.zeros((1,2)),mean])
    yy-=np.sum((mean[nx:]-mean[:-nx])**2,axis=1)/nx
    xy=sum(signal.correlate(y[:,i],xm[:,i],mode='valid',method='fft') for i in [0,1])
    return xy/np.sqrt(np.maximum(1.e-14,xx*yy))
def match(spec,y):
    x,start=rebuild(spec)
    hp=spec.get('hp') or 50.
    lp=spec.get('lp') or 13500.
    x=prepare(x,hp,lp)
    # Choose the highest-energy 0.83 s interval in the source alone. No search
    # over arbitrary decoded material or score-dependent choice of excerpt.
    span=min(round(.83*R),len(x))
    if span<240:raise ValueError('Short cue '+spec['action'])
    power=np.sum(x**2,axis=1)
    energy=np.r_[0.,np.cumsum(power)]
    lo=int(np.argmax(energy[span:]-energy[:-span]))
    t0=start+lo
    search=round(.135*R)
    a=max(0,t0-search)
    z=min(len(y),t0+span+search)
    scores=cross_correlation(x[lo:lo+span],prepare(y[a:z],hp,lp))
    best=int(np.argmax(scores))
    c=float(scores[best])
    valid=np.abs(np.arange(len(scores))-best)>round(.004*R)
    second=float(scores[valid].max())
    med=float(np.median(scores))
    scale=max(1.e-7,1.4826*np.median(np.abs(scores-med)))
    sharp=(c-med)/scale
    lag=best+a-t0
    evidence='weak'
    if c>=.12:evidence='ambiguous'
    if c>=.18 and c-second>=.045 and sharp>=4. and (span>=960 or c>.45):evidence='match'
    result=dict(frame=spec['frame'],action=spec['action'],delay_ms=round(1000.*lag/R,4),correlation=round(c,4),evidence=evidence)
    detail=dict(**result,source=spec['source'],lag_samples=lag,reference_first=t0,reference_samples=span,
                second_correlation=round(second,4),robust_score=round(float(sharp),3))
    return result,detail
def compare(path,selected=(),sample_receipt=False):
    cues=(ROOT/'cues.json' if path.parent==ROOT else V/(path.stem+'-cues.json'))
    specs=json.loads(cues.read_text('utf8'))
    signal=decoded(path)
    details=[];rows=[]
    for i,cue in enumerate(specs):
        if selected and i not in selected:continue
        budget(ROOT)
        row,extra=match(cue,signal)
        if selected:print(i,row,flush=True)
        rows.append(row);details.append(extra)
    stats=dict(Counter(r['evidence'] for r in rows))
    matches=[abs(r['delay_ms']) for r in rows if r['evidence']=='match']
    largest=max(matches,default=None)
    summary=dict(counts=stats,max_confident_abs_ms=largest,rate=R,compare_samples=len(signal),
                 metric='Signed stereo normalized cross-correlation with 135 ms search each side. Positive is late.',
                 thresholds='Match requires correlation at least 0.18, margin at least 0.045 over other peaks beyond 4 ms and robust z at least 4. For clips shorter than 20 ms correlation must exceed 0.45.',
                 movie=path.name,movie_sha256=digest(path),cues_sha256=digest(cues),results=details)
    print(path.name,stats,'largest absolute lag among matches',largest,'ms',flush=True)
    if not selected or sample_receipt:
        stem=path.stem+('-sample' if selected else '')
        (V/(stem+'-cue-matches.json')).write_text(json.dumps(rows,indent=2,ensure_ascii=False),'utf8')
        (V/(stem+'-cue-detail.json')).write_text(json.dumps(summary,indent=2,ensure_ascii=False),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    p.add_argument('--indices',type=int,nargs='+')
    p.add_argument('--sample-receipt',action='store_true')
    opts=p.parse_args()
    compare(ROOT/opts.source,opts.indices,opts.sample_receipt)


