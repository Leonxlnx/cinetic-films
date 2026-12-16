"""Stereo mix bus for the scored proofs and master.

A segment writes a listening sample only. The full stereo render is retained
locally in render/ for picture synchronization and never distributed alone.
"""
from pathlib import Path
import math,sys,subprocess,json,argparse,importlib.util
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import numpy as np
from score import SR,N,db,lufs,splice
from foley import SPF,parts,source,prepare,effects,write_cues,dip,early,place

GOAL=-14.53
LIMIT=-2.24
BED=-15.41
STEREO=Z/'render'/'master.wav'
def dbfs(x):
    return float(20.*np.log10(max(1.e-12,float(x))))

def crest(x):
    b=SR*4
    meter=np.zeros(len(x),np.float32)
    for left in range(0,len(x),b):
        right=min(len(x),left+b)
        start=max(0,left-84);end=min(len(x),right+84)
        # Inter-sample peaks are measured over four phases of both channels.
        y=signal.resample_poly(x[start:end],4,1,axis=0,window=('kaiser',8.9))
        y=y[(left-start)*4:(right-start)*4]
        meter[left:right]=np.max(abs(y.reshape(-1,8)),axis=1)
    return meter

def limit(x,meter,dbtp):
    ceiling=db(dbtp)
    near=maximum_filter1d(meter,round(.022*SR)+1)
    curve=np.minimum(1.,ceiling/np.maximum(near,1.e-6))
    # Smooth release and a separate fast catch for isolated consonant-like strikes.
    slow=maximum_filter1d(1.-curve,round(.056*SR)+1)
    soft=uniform_filter1d(slow,round(.056*SR)+1)
    fast=uniform_filter1d(curve,round(.014*SR)+1)
    fast=uniform_filter1d(fast,round(.006*SR)+1)
    gain=np.minimum(1.-soft*.29,fast)
    return x*gain[:,None],gain

def master(mix):
    assert mix.shape==(N,2) and np.isfinite(mix).all()
    meter=crest(mix)
    target=GOAL
    initial=lufs(mix)
    gain=target-initial
    for _ in range(3):
        q,duck=limit(mix*db(gain),meter*db(gain),LIMIT)
        final=lufs(q)
        if abs(target-final)<.045:break
        gain+=target-final
    info=dict(lufs_in=initial,lufs=final,dbtp=dbfs(crest(q).max()),start=dbfs(meter[:2400].max()),
              loudness_gain=gain,limiter_peak=dbfs(duck.min()),limiter_over_one=float(np.mean(duck<db(-1.))))
    return q,info

def bus(take='A',effect_gain=0.):
    guard.budget(Z,10)
    music=splice(take)
    music_level=lufs(music)
    bed=music*db(BED-music_level)
    fx,ride=effects()
    fx*=db(effect_gain)
    bed*=np.power(10.,-.05*ride[:,None])
    result=bed+fx
    print(f'Bed {music_level:.2f} LUFS before gain, fx {lufs(fx):.2f} LUFS, mono {lufs(result.mean(axis=1)):.2f} LUFS.',flush=True)
    return result,bed,fx

def ffmpeg(*args):
    return ['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','1','-filter_threads','1',*map(str,args)]

def compare(a,b,length=4.,pause=.31,target=-17.):
    la=lufs(a);lb=lufs(b)
    ceiling=max(db(target-la)*float(abs(a).max()),db(target-lb)*float(abs(b).max()))
    scale=min(1.,.845/max(1e-8,ceiling))
    a=a*db(target-la)*scale
    b=b*db(target-lb)*scale
    return np.vstack((a,np.zeros((int(pause*SR),2),np.float32),b))

def listening(windows,take='A',fx_gain=0.,alternative=False):
    """Short isolated auditions with matched perceived volume on both choices."""
    guard.budget(Z,10)
    buspath=Z/'review'/f'music-{take}.wav'
    ref=sf.SoundFile(buspath)
    assert ref.samplerate==SR and ref.channels==2
    taps=parts()
    cue_audio=[]
    for f,seconds in windows:
        n=round(seconds*SR)
        p=f*SPF
        ref.seek(p)
        original=ref.read(n,dtype='float32')
        n=len(original)
        fxb=np.zeros((n,2),np.float32)
        duck=np.zeros(N,np.float32)
        for t in taps:
            if not (f-120<t.f<f+n/SPF+120):continue
            stem,hit=prepare(t)
            place(fxb,early(stem,t),t.f*SPF-p-hit)
            dip(duck,t)
        ride=np.power(10.,-.05*duck[p:p+n,None])
        a=original*db(BED+17.)*ride+fxb*db(fx_gain)
        b=(original*db(BED+17.)*ride+fxb*db(fx_gain+4.)) if alternative else fxb
        ticks=min(552,len(a)//8)
        tap=np.sin(np.linspace(0.,math.pi*.5,ticks,dtype=np.float32))**2
        for seq in (a,b):
            seq[:ticks]*=tap[:,None]
            seq[-ticks:]*=tap[::-1,None]
        name=Z/'review'/f'hearing-{f}.wav'
        if abs(b).max()<.0001:continue
        obs=compare(a,b)
        levels=(lufs(a),lufs(b))
        print(f'{name.name} levels {levels[0]:.1f} {levels[1]:.1f}, peak {dbfs(abs(obs).max()):.1f}, {len(obs)/SR:.2f}s',flush=True)
        sf.write(name,obs,SR,subtype='PCM_24')
    ref.close()

def checker(source):
    h=importlib.util.spec_from_file_location('reference_cinematic_sync',source)
    module=importlib.util.module_from_spec(h)
    sys.modules[h.name]=module
    h.loader.exec_module(module)
    assert module.RATE==SR
    return module.find_hit

def evidence(master_path,tool,out=None,first=0,last=2700,rate=60):
    """Compare every processed, unmastered direct take to AAC after decoding."""
    guard.budget(Z,10)
    find_hit=checker(tool)
    audio=subprocess.check_output(ffmpeg('-i',master_path,'-vn','-map','0:a:0','-ac','2','-ar',SR,'-f','f32le','pipe:1'))
    decoded=np.frombuffer(audio,dtype='<f4').reshape(-1,2)
    assert 0<=first<last<=2700 and rate in (30,60)
    assert len(decoded)>=(last-first)*SPF
    records=[]
    for c in parts():
        if not c.action or not first<=c.f<last:continue
        take,offset=prepare(c)
        r=find_hit(decoded,take,(c.f-first)/60.,offset/SR,search=.085)
        q={**c.cue(),**{k:r[k] for k in ('delay_ms','correlation','evidence')}}
        # On the reduced-rate review only, the first available picture
        # of an event on an odd index lands one 60Hz frame later.
        frame=math.ceil((c.f-first)*rate/60.)
        frame=min((last-first)*rate//60-1,frame)
        q['frame']=frame
        q['delay_ms']=round(q['delay_ms']+1000.*((c.f-first)/60.-frame/rate),3)
        records.append(q)
        print(f"{c.f:4d}  {q['correlation']:.3f} {q['delay_ms']:6.3f} {q['evidence']} {c.action}",flush=True)
    if out:
        out.write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    return records

def measure(path):
    cmd=ffmpeg('-v','info','-i',path,'-map','0:a:0','-vn','-af','loudnorm=I=-14.5:TP=-1.2:LRA=11:print_format=json','-f','null','-')
    r=subprocess.run(cmd,capture_output=True,check=True)
    log=r.stderr.decode('utf8','replace')
    item=json.loads(log[log.rindex('{'):log.rindex('}')+1])
    return {k:float(v) for k,v in item.items() if k.startswith('input_')}

def mixdown(take='A',fx_gain=0.):
    guard.budget(Z,10)
    mix,bed,fx=bus(take,fx_gain)
    x,stats=master(mix)
    print(json.dumps(stats),flush=True)
    out=STEREO
    out.parent.mkdir(exist_ok=True,parents=True)
    sf.write(out,x,SR,subtype='PCM_24')
    write_cues()
    test=Z/'review'/'sound-test.m4a'
    subprocess.run(ffmpeg('-y','-i',out,'-map','0:a:0','-c:a','aac','-b:a','256k','-ac','2','-ar',SR,'-threads:a','1',test),check=True)
    meter=measure(test)
    print('AAC',meter,flush=True)
    (Z/'review'/'sound-test.json').write_text(json.dumps({'take':take,'fx_dB':fx_gain,'pre':stats,'aac':meter},indent=2))
    if meter['input_tp']>-1.2 or not -15.<=meter['input_i']<=-14.:
        raise ValueError(f'Check AAC headroom and level {meter}')
    return stats

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=('listen','level','full','cues','sync'))
    parser.add_argument('args',nargs='*')
    parser.add_argument('--fx',type=float,default=0.)
    parser.add_argument('--take',default='A')
    parser.add_argument('--stage',type=Path)
    p=parser.parse_args()
    if p.mode in ('listen','level'):
        spans=[(int(i.split(',')[0]),float(i.split(',')[1])) for i in p.args]
        if not spans or sum(j for _,j in spans)>18:raise ValueError('Keep auditions short')
        listening(spans,p.take,p.fx,p.mode=='level')
    elif p.mode=='full':
        mixdown(p.take,p.fx)
        if p.stage:evidence(Z/'review'/'sound-test.m4a',p.stage,Z/'review'/'sound-sync.json')
    elif p.mode=='cues':write_cues()
    elif p.mode=='sync':evidence(Z/'final.mp4',p.stage,Z/'matches.json')
