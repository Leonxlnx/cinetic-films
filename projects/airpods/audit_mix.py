"""Compare the licensed recordings to the encoded mix and check the seat transients.

The measurements below are local diagnostics. A match means there is a distinct
positive correlation peak, not that every sound can be heard in isolation.
"""
from pathlib import Path
import sys,ast,inspect,json,argparse
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
from scipy import signal
import soundfile as sf
import numpy as np
import mix
from soundmap import RATE,decoded,digest,db

def argument(node):
    # Read the edit decision list from the original Python without executing
    # mix.mix(), which writes a fresh monitor and updated animation drivers.
    if isinstance(node,ast.Name) and node.id=='B':return mix.B
    if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Mult):
        return argument(node.left)*argument(node.right)
    return ast.literal_eval(node)

def recover():
    original=mix.add
    tracks=[]
    by_action={}
    def capture(dst,x,time):
        original(dst,x,time)
        tracks.append((round(time*RATE),x.copy()))
    expected=json.loads((HERE/'cues.json').read_text('utf8'))
    mix.audio.fill(0)
    mix.score.fill(0)
    mix.cues.clear()
    mix.add=capture
    try:
        mix.score_track()
        assert len(tracks)==3 and len(mix.cues)==2
        for cue,piece in zip(mix.cues,tracks[:2]):by_action[cue['action']]=piece
        for s in ast.parse(inspect.getsource(mix.mix)).body[0].body:
            if not isinstance(s,ast.Expr) or not isinstance(s.value,ast.Call):continue
            call=s.value
            if not isinstance(call.func,ast.Name) or call.func.id!='fx':continue
            args=[argument(o) for o in call.args]
            options={kw.arg:argument(kw.value) for kw in call.keywords}
            mix.fx(*args,**options)
            by_action[mix.cues[-1]['action']]=tracks[-1]
    finally:
        mix.add=original
    assert sorted(mix.cues,key=lambda v:v['frame'])==expected
    assert len(by_action)==len(expected)
    # The limiter applies a single gain per sample shared by both channels.
    # Recover it from the exact dry reconstruction and the 24-bit pre-AAC mix.
    raw=mix.filt(mix.audio+mix.score,29,'highpass')
    monitor,rate=sf.read(HERE/'monitor.wav',dtype='float32')
    assert rate==RATE and monitor.shape==raw.shape
    power=(raw*raw).sum(1)
    gain=(raw*monitor).sum(1)/np.maximum(1.e-12,power)
    keep=(power>1.e-9)&(gain>=0.)
    missing=np.flatnonzero(~keep)
    gain[~keep]=np.interp(missing,np.flatnonzero(keep),gain[keep])
    error=db(monitor-raw*gain[:,None])
    if error>-96:raise ValueError(('Monitor not from this edit',error))
    return expected,by_action,gain,round(float(error),3)

def processed(track,gain):
    pos,raw=track
    # Trim at the start of the movie before the bus high-pass filter.
    raw=raw[max(0,-pos):]
    pos=max(0,pos)
    x=mix.filt(raw[:len(gain)-pos],29,'highpass')
    return pos,x*gain[pos:pos+len(x),None]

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

def match(cue,track,movie):
    pos,x=track
    # A short cue uses all of its trimmed source. For long clips compare
    # the first sustained section rather than an initial fade from silence.
    margin=round(.120*RATE)
    lo=max(margin,pos)
    hi=min(len(movie)-margin,pos+len(x))
    if hi-lo>round(2.5*RATE):
        lo=min(hi-round(1.7*RATE),max(lo,pos+round(.52*RATE)))
        hi=min(hi,lo+round(1.7*RATE))
    if hi<=lo:raise ValueError(cue)
    needle=x[lo-pos:hi-pos]
    take=movie[lo-margin:hi+margin]
    best,top,second,contrast=correlation(needle,take,round(.004*RATE))
    delay=(best-margin)*1000./RATE
    # Conservative screening. A closely competing peak or a low ratio to
    # the normal sidelobes is marked ambiguous, regardless of delay.
    status='ambiguous'
    if top>=.04 and top-second>=.01 and contrast>=3.0:status='weak'
    if top>=.08 and top-second>=.025 and contrast>=5.0:status='match'
    short=dict(frame=cue['frame'],action=cue['action'],delay_ms=round(delay,5) if status!='ambiguous' else None,
               correlation=round(top,6),evidence=status)
    full=dict(**short,sound=cue['sound'],peak_delay_samples=best-margin,competitor=round(second,6),
              robust_contrast=round(contrast,4),first_sample=lo,last_exclusive=hi)
    return short,full

def tiny(x):
    y=mix.filt(x.mean(1),215,'highpass',2)
    return mix.filt(y,7200,'lowpass',4)
def bright(x):
    return mix.filt(tiny(x),1650,'highpass',2)
def seats(master,tracks,gain,folder):
    first=round(RATE*37.94);stop=round(RATE*40.84)
    body=master[first:stop]
    different=body.copy()
    rows=[]
    for action in ['Left magnetic seat','Right magnetic seat']:
        start,src=processed(tracks[action],gain)
        component=np.zeros_like(body)
        component[start-first:start-first+len(src)]=src
        different+=component*np.float32(mix.db(1.5)-1.)
        # mix.fx aligns this exact recording's 4 ms energy maximum to
        # the magnetic acceleration of its corresponding earpiece.
        center=round((75.61 if action.startswith('Left') else 76.1)*mix.B*RATE)-first
        for view,apply in [('stereo',lambda x:x),('mono',lambda x:x.mean(1)),('phone_band',tiny),('phone_1650_up',bright)]:
            x=apply(body);hit=apply(component);rest=x-hit
            for window in (8,30):
                half=round(window*.0005*RATE)
                z=slice(center-half,center+half)
                e=db(hit[z]);m=db(rest[z])
                rows.append(dict(action=action,view=view,window_ms=window,seat_dbfs=round(e,2),bed_dbfs=round(m,2),
                            seat_over_bed=round(e-m,2),with_seat_gain=round(db(x[z])-m,2)))
    # These are brief integrated mix tests. The middle pause separates
    # the unchanged AAC from the +1.5 dB test. No raw stock is exported.
    pause=np.zeros(round(.45*RATE),np.float32)
    a=tiny(body);b=tiny(different)
    for arr in [a,b]:
        edge=round(.025*RATE)
        arr[:edge]*=np.linspace(0.,1.,edge)
        arr[-edge:]*=np.linspace(1.,0.,edge)
    sf.write(folder/'seats-ab.wav',np.r_[a,pause,b]*np.float32(mix.db(-16)),RATE,subtype='PCM_24')
    sf.write(folder/'seats-mono.wav',a*np.float32(mix.db(-16)),RATE,subtype='PCM_24')
    return dict(test_duration_s=round(len(a)/RATE,5),level_db=-16.,pause_s=.45,version_B_seats_gain_db=1.5,
                band_hz=[215,7200],version_A='Encoded master',comparison=rows)

def audit(name,proof):
    folder=HERE/proof;folder.mkdir(parents=True,exist_ok=True)
    file=HERE/(name+'.mp4')
    cues,tracks,gain,error=recover()
    budget(HERE)
    movie=decoded(file)
    seat=seats(movie,tracks,gain,folder)
    short=[];complete=[]
    for cue in cues:
        budget(HERE)
        row,raw=match(cue,processed(tracks[cue['action']],gain),movie)
        short.append(row);complete.append(raw)
        print('%s %s %.4f %s %s'%(row['frame'],row['evidence'],row['correlation'],row['delay_ms'],row['action']),flush=True)
    report=dict(file=file.name,sha256_aac=digest(file),sample_rate=RATE,monitor_residual_dbfs=error,
                search_ms=120,minimum_competitor_distance_ms=4,sources=complete)
    for label,data in [('source-matches',short),('seat-test',seat),('source-correlation',report)]:
        (folder/(label+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='draft-d')
    p.add_argument('--proof',default='audit-d')
    a=p.parse_args()
    audit(a.name,a.proof)
