"""Measure the exact source recordings against the encoded, trimmed stereo track."""
from score import *
from pathlib import Path
from collections import Counter
import argparse,hashlib
MARGIN=round(.120*SR)
GAP=round(.004*SR)

def recover(tag=''):
    from needle import score
    mix=score()
    notes=json.loads((ROOT/(tag+'-cues.json' if tag else 'cues.json')).read_text('utf8'))
    assert json.loads(json.dumps(sorted(mix.notes,key=lambda q:q['frame'])))==notes
    actual,rate=sf.read(ROOT/((tag or 'monitor')+'.wav'),dtype='float32')
    raw=mix.song+mix.sfx
    assert rate==SR and raw.shape==actual.shape
    # The same two-channel bus and loudness operation that produced the print.
    loud,_=meter(raw)
    gain=-14.4-loud
    est,env=limit(raw*linear(gain))
    final,_=meter(est)
    if abs(final+14.4)>.32:
        gain+=-14.4-final
        est,env=limit(raw*linear(gain))
    error=dbfs(actual-est)
    if error>-96:raise ValueError(('Monitor does not match these edit decisions',error))
    return mix,notes,env*linear(gain),float(error)
def digest(path):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-map','0:a:0','-c:a','copy',
         '-f','hash','-hash','sha256','pipe:1']
    return sp.check_output(cmd).decode().strip().split('=')[-1]
def decoded(path,n):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-i',str(path),
         '-map','0:a:0','-ac','2','-ar',str(SR),'-threads','1','-f','f32le','pipe:1']
    pcm=np.frombuffer(sp.check_output(cmd),np.float32).reshape(-1,2)
    if len(pcm)<n:raise ValueError(('Audio ends too early',len(pcm),n))
    return pcm[:n]
def track(q,mix,gain):
    if 'start_sample' not in q:return 0,mix.song*gain[:,None]
    p=q['start_sample']
    assert p+at(q['pin'])==at(q['time'])
    x=extract(q['source'],q['trim'],q['length'],q['speed'],q['reverse'],q['band'])
    x*=envelope(len(x),q['fade'])[:,None]
    x*=np.sqrt(np.array([[1.-q['pan'],1.+q['pan']]],'f4'))
    x*=linear(q['source_gain_db'])
    i=max(-p,0);j=min(len(x),mix.n-p)
    return p+i,x[i:j]*gain[p+i:p+j,None]
def correlation(needle,take,gap):
    n=len(needle)
    a=needle.astype('f8')
    b=take.astype('f8')
    energy=np.r_[0.,np.cumsum(np.sum(b*b,axis=1))]
    total=np.sum(a*a)*(energy[n:]-energy[:-n])
    products=sum(signal.correlate(b[:,c],a[:,c],'valid',method='fft') for c in (0,1))
    v=products/np.sqrt(np.maximum(1.e-20,total))
    best=int(v.argmax());values=v[abs(np.arange(len(v))-best)>=gap]
    top=float(v[best]);runner=float(values.max())
    median=float(np.median(values))
    noise=float(np.median(abs(values-median)))*1.4826
    contrast=(top-median)/max(1.e-7,noise)
    return best,top,runner,contrast
def match(cue,recording,movie):
    pos,x=recording
    # Early contacts can start right on frame zero. No padding or assumed
    # alignment is used, so near a boundary only available delays are tested.
    lo=pos
    hi=pos+len(x)
    if hi-lo>round(2.5*SR):
        lo=min(hi-round(1.7*SR),max(lo,pos+round(.52*SR)))
        hi=min(hi,lo+round(1.7*SR))
    if hi<=lo:raise ValueError(cue)
    needle=x[lo-pos:hi-pos]
    left=min(lo,MARGIN)
    right=min(len(movie)-hi,MARGIN)
    take=movie[lo-left:hi+right]
    best,top,second,contrast=correlation(needle,take,GAP)
    delay=(best-left)*1000./SR
    status='ambiguous'
    if top>=.04 and top-second>=.01 and contrast>=3.:status='weak'
    if top>=.08 and top-second>=.025 and contrast>=5.:status='match'
    short=dict(frame=cue['frame'],action=cue['action'],delay_ms=round(delay,5) if status!='ambiguous' else None,
               correlation=round(top,6),evidence=status)
    full=dict(**short,source=cue['source'],peak_delay_samples=best-left,competitor=round(second,6),
              robust_contrast=round(contrast,4),first_sample=lo,last_exclusive=hi,negative_limit=left,positive_limit=right)
    return short,full
def audit(file,folder,tag=''):
    folder.mkdir(exist_ok=True,parents=True)
    mix,cues,gain,error=recover(tag)
    pcm=decoded(file,mix.n)
    loud,peak=meter(pcm)
    short=[];full=[]
    for item in cues:
        budget(ROOT)
        a,b=match(item,track(item,mix,gain),pcm)
        short.append(a);full.append(b)
        if a['evidence']!='match' or abs(a['delay_ms'])>.1:
            print(a['frame'],a['evidence'],a['correlation'],a['delay_ms'],ascii(a['action']),flush=True)
    info=dict(file=file.name,sha256_aac=digest(file),sample_rate=SR,samples=mix.n,integrated_lufs=loud,
              true_peak_dbtp=peak,monitor_residual_dbfs=round(error,3),search_ms=120,
              minimum_competitor_distance_ms=4,counts=Counter(a['evidence'] for a in short))
    print(info,flush=True)
    for name,obj in [('source-matches',short),('source-correlation',dict(**info,sources=full))]:
        (folder/(name+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False),'utf8')
    from phonecontact import test
    expected=(mix.song+mix.sfx)*gain[:,None]
    test(folder,expected,pcm,(mix,gain))
    return info
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--film',default='final')
    p.add_argument('--out',default='audit-final')
    p.add_argument('--tag',default='')
    a=p.parse_args()
    audit(ROOT/(a.film+'.mp4'),ROOT/a.out,a.tag)
