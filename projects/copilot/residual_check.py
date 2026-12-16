"""Second, explicitly conditional test of repeated effects.

The direct stereo search is authoritative and is never edited here. The
first control applies the same search to the original uncompressed bus.
The second control reconstructs all *other* sources, using their known
times and the recorded master gain. Subtract this predicted background
from the actual decoded stereo data. No copy of the tested recording
is mixed into the measurement. The controls at the end use synthetic
shifts, clearly identified as a separate unit test.
"""
from audit_mix import recover,track,decoded,match,correlation,digest,GAP,MARGIN
from score import ROOT,budget,SR,dbfs,np,json,sf
from collections import Counter
import hashlib,argparse

def local(recording,n):
    pos,wave=recording
    a,b=pos,pos+len(wave)
    if b-a>round(2.5*SR):
        a=min(b-round(1.7*SR),max(a,pos+round(.52*SR)))
        b=min(b,a+round(1.7*SR))
    lo=max(0,a-MARGIN)
    hi=min(n,b+MARGIN)
    return wave[a-pos:b-pos],lo,hi,a-lo

def bed(events,exclude,lo,hi):
    result=np.zeros((hi-lo,2),dtype='f8')
    for j,(p,x) in enumerate(events):
        if j==exclude:continue
        start=max(lo,p)
        end=min(hi,p+len(x))
        if end>start:result[start-lo:end-lo]+=x[start-p:end-p]
    return result

def estimate(needle,take,origin):
    best,top,runner,contrast=correlation(needle,take,GAP)
    flag='ambiguous'
    if top>=.04 and top-runner>=.01 and contrast>=3.:flag='weak'
    if top>=.08 and top-runner>=.025 and contrast>=5.:flag='match'
    lag=best-origin
    return dict(delay_ms=round(lag*1000./SR,5) if flag!='ambiguous' else None,
                peak_samples=lag,correlation=round(top,6),competitor=round(runner,6),
                robust_contrast=round(contrast,4),evidence=flag)

def transported(needle,known,origin,units):
    # Synthetic test only. Shift by a fixed offset different from zero.
    lag=units if len(known)-len(needle)-origin>=units else -units
    assert 0<=origin+lag<=len(known)-len(needle)
    fixture=known.copy()
    fixture[origin+lag:origin+lag+len(needle)]+=needle
    recovered=estimate(needle,fixture-known,origin)
    assert recovered['peak_samples']==lag,(lag,recovered)
    return [lag,recovered['peak_samples']]

def check(movie,folder):
    raw=folder/'source-matches.json'
    checksum=hashlib.sha256(raw.read_bytes()).hexdigest()
    marks=json.loads(raw.read_text('utf8'))
    manifest=json.loads((folder/'source-correlation.json').read_text('utf8'))
    assert manifest['sha256_aac']==digest(movie)
    mix,cues,gain,_=recover()
    monitor,rate=sf.read(ROOT/'monitor.wav',dtype='float32')
    assert rate==SR and len(monitor)==mix.n and len(cues)==len(marks)
    release=decoded(movie,mix.n)
    sources=[track(q,mix,gain) for q in cues]
    recreated=bed(sources,-1,0,mix.n)
    difference=dbfs(monitor-recreated)
    print('Reassembled bus error',difference,flush=True)
    if difference>-93.:raise ValueError('Check the edited source reconstruction.')
    del recreated
    series=[]
    fixtures=[]
    for i,rec in enumerate(sources):
        budget(ROOT)
        raw_again,_=match(cues[i],rec,release)
        if raw_again!=marks[i]:raise ValueError(('Direct test is not the same',i))
        before,_=match(cues[i],rec,monitor)
        target,lo,hi,start=local(rec,mix.n)
        other=bed(sources,i,lo,hi)
        residual=release[lo:hi]-other
        conditional=estimate(target,residual,start)
        row=dict(index=i,frame=cues[i]['frame'],action=cues[i]['action'],
            direct=marks[i],pre_aac=before,conditioned=conditional)
        series.append(row)
        if i%7==0:
            samples=transported(target,other,start,1403+31*((i//7)%6))
            fixtures.append(dict(index=i,injected_samples=samples[0],recovered_samples=samples[1]))
        value=marks[i]['delay_ms']
        if value is not None and abs(value)>4:
            print(i,cues[i]['action'],'direct',value,'master',before['delay_ms'],
                'conditioned',conditional['delay_ms'],conditional['evidence'],flush=True)
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==checksum
    wild=[r for r in series if r['direct']['delay_ms'] is not None and abs(r['direct']['delay_ms'])>4.]
    recap=dict(count=len(series),direct_beyond_4ms=len(wild),
        also_in_uncompressed=sum(1 for r in wild if r['pre_aac']['delay_ms'] is not None and
            abs(r['pre_aac']['delay_ms']-r['direct']['delay_ms'])<=.25),
        residual_evidence=Counter(r['conditioned']['evidence'] for r in series),
        residual_clear_within_1ms=sum(1 for r in series if r['conditioned']['evidence']=='match' and
            abs(r['conditioned']['delay_ms'])<=1.))
    report=dict(method='Direct measurements are unchanged. The supplementary test predicts all sources except the tested cue from their edit decisions, times and gain, subtracts that background from the decoded stereo recording and repeats the search.',
        scope='Conditioned results depend on a known mix. They cannot establish a delay independently. A large direct offset can also be present before AAC when repeated recordings overlap.',
        rate=SR,search_ms=120,sha256_aac=manifest['sha256_aac'],sha256_direct=checksum,
        reassembled_error_dbfs=round(float(difference),4),results=recap,
        algorithm_test='Synthetic shifts on the predicted bed without coding noise. These only test the sign and sample alignment of the estimator.',
        fixtures=fixtures,events=series)
    (folder/'isolated-cues.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
    print(recap,flush=True)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--film',default='final')
    args.add_argument('--folder',default='audit-b')
    a=args.parse_args()
    check(ROOT/(a.film+'.mp4'),ROOT/a.folder)
