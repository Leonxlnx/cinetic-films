"""Stereo printmaster, accurate timestamps and source-take checks.

Requires a previously rendered contiguous video run. Only the raw sound
is encoded here. H.264 frames pass untouched into the combined file.
"""
from pathlib import Path
import math,sys,os,time,json,argparse,subprocess,re,hashlib
from dataclasses import asdict
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
sys.path.append(str(P.parents[1]/'cinetic-studio'/'scripts'))
sys.dont_write_bytecode=True
import guard
guard.gentle()
import stage
from studio import sound as S
import numpy as np
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d,uniform_filter1d
import soundfile as sf
from render import info,entry,signature

SR=S.SR
FRAME=S.FRAME
FF=['ffmpeg','-hide_banner','-nostats','-nostdin','-threads','2','-filter_threads','2']
RAW=['-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0']
def decoded(path):
    data=subprocess.check_output([*FF,'-v','error','-i',str(path),'-map','0:a:0',
             '-vn','-sn','-dn','-ar',str(SR),'-ac','2','-f','f32le','pipe:1'])
    return np.frombuffer(data,dtype='<f4').reshape(-1,2)
def measure(data):
    src=RAW if isinstance(data,np.ndarray) else ['-i',str(data)]
    pcm=data.astype('<f4').tobytes() if isinstance(data,np.ndarray) else None
    scan=subprocess.run([*FF,*src,'-map','0:a:0','-vn','-af',
                'loudnorm=I=-14.45:TP=-1.85:LRA=11:print_format=json','-f','null','-'],
                input=pcm,stderr=subprocess.PIPE,check=True)
    stats=scan.stderr.decode(errors='replace')
    vals=json.loads(stats[stats.rindex('{'):stats.rindex('}')+1])
    return {k:float(v) for k,v in vals.items() if k.startswith('input_')}
def print_levels(tag,v):
    print(tag,round(v['input_i'],2),'LUFS',round(v['input_tp'],2),'dBTP',
          round(v.get('input_lra',0),2),'LU range',flush=True)

def guard_peaks(x,limit_db=-1.95):
    """Linked, four-phase peak protection. Smooth gain begins before a peak."""
    peak=np.zeros(len(x),dtype='f4')
    for j in range(0,len(x),SR*3):
        a,b=max(0,j-128),min(len(x),j+SR*3+128)
        s=resample_poly(x[a:b],4,1,axis=0)
        v=np.max(np.abs(s.reshape(-1,4,2)),axis=(1,2))
        end=min(len(x),j+SR*3)
        peak[j:end]=v[j-a:end-a]
    ceiling=S.db(limit_db)
    local=maximum_filter1d(peak,round(.038*SR),origin=round(.011*SR))
    gain=np.minimum(1.,ceiling/np.maximum(local,.00001))
    gain=uniform_filter1d(gain,round(.010*SR))
    gain=uniform_filter1d(gain,round(.004*SR))
    print('Peak safety',round(float(20*np.log10(gain.min())),3),'dB',
          round(float((gain<.999).mean()*100),3),'percent of running time')
    return x*gain[:,None]

def conform(program,target=-14.47):
    pre=measure(program)
    print_levels('Before mastering',pre)
    gain=target-pre['input_i']
    x=program*np.float32(S.db(gain))
    protected=False
    if pre['input_tp']+gain>-1.86:
        x=guard_peaks(x)
        protected=True
    return x,dict(before=pre,gain_db=round(gain,3),peak_protection=protected)
def write_movie(picture,output,pcm):
    comments=('Independent Blender motion study. Music "Monolithic" by Nihilore, '
              'https://www.nihilore.com/ under CC BY 4.0 '
              'https://creativecommons.org/licenses/by/4.0/ . '
              'Edited, synchronized, mixed and faded for this film. '
              'Field recordings by Joseph SARDIN, BigSoundBank, CC0.')
    command=[*FF,'-v','error','-y','-i',str(picture),*RAW,
             '-map','0:v:0','-map','1:a:0','-map_metadata','-1',
             '-metadata','title=Aperture','-metadata','comment='+comments,
             '-c:v','copy','-video_track_timescale','60000','-movie_timescale','60000',
             '-c:a','aac','-b:a','320k','-ac','2','-ar',str(SR),'-movflags','+faststart',
             str(output)]
    subprocess.run(command,input=pcm.astype('<f4').tobytes(),check=True)
def sync(program,events,first=0):
    results=[]
    for event in events:
        source,hit=event.sound()
        target=(event.frame-first)/60.
        found=stage.find_hit(program,source,target,hit)
        if event.reel=='0011' and event.frame==2621 and first<=2613:
            # One intact shutter take. Its two mechanical impulses fall about
            # 137 ms apart on the raw recording. Measure both from the AAC.
            from fractions import Fraction
            speed=float(Fraction(1/event.rate).limit_denominator(120))
            anchor=hit-speed*(event.hit_ms-1257.77)*.001
            pulse=stage.find_hit(program,source,(2613-first)/60.,anchor)
            results.append(dict(frame=2613,action='Shut the diaphragm',**pulse))
        results.append(dict(frame=event.frame,action=event.action,**found))
    return results

def build(name,start,end,label=None,target=-14.47,fx=0.,head=None,nomovie=False,master=False,replace=False):
    guard.budget(P,10)
    take=entry(label or name)
    base=P/'proofs'/take
    base.mkdir(exist_ok=True,parents=True)
    picture=P/'frames'/entry(name)/(f'{start:04d}-{end:04d}.mp4')
    movie=P/'final.mp4' if master else base/'cut.mp4'
    pending=base/'pending.mp4'
    if master and (start!=0 or end!=2700 or nomovie):raise ValueError('Master needs 0 … 2699')
    if not nomovie:
        if movie.exists() and not replace:raise FileExistsError(movie)
        check=info(picture)
        if int(check['nb_frames'])!=end-start:raise ValueError('Different picture length')
        if master and check['width']!=1920:raise ValueError('Only native plates can be mastered')
    t0=time.perf_counter()
    design=S.design()
    events=[e for e in design.events if start<=e.frame<end]
    dry,music,contacts=design.bus(start,end,sfx_db=fx)
    x,audio=conform(dry,target)
    receipt=dict(start=start,end=end,sfx_gain_db=fx,audio=audio,
                 events=[asdict(e) for e in events],
                 movements=[asdict(k) for k in design.moves if k.first<end and k.end>start],
                 motors=[asdict(k) for k in design.servos if k.first<end and k.end>start])
    if not nomovie:
        write_movie(picture,pending,x)
        actual=measure(pending)
        print_levels('AAC',actual)
        if actual['input_tp']>-1.23:
            x=guard_peaks(x,limit_db=-2.52)
            write_movie(picture,pending,x)
            actual=measure(pending)
            print_levels('Adjusted AAC',actual)
        if master and not (-15.0<=actual['input_i']<=-14.0 and actual['input_tp']<=-1.2):
            raise ValueError(f'Outside requested delivery levels {actual}')
        stream=info(pending)
        if int(stream['nb_frames'])!=end-start or stream['avg_frame_rate']!='60/1':raise RuntimeError(stream)
        signal=decoded(pending)
        count=FRAME*(end-start)
        if len(signal)<count-2:raise ValueError(f'Short audio {len(signal)} vs {count}')
        signal=signal[:count]
        os.replace(pending,movie)
        receipt.update(picture=stream,encoded=actual,size=movie.stat().st_size,sha256=signature(movie))
    else:signal=x
    samples=sync(signal,events,start)
    for row in samples:
        print(row['frame'],row['action'],row['delay_ms'],row['correlation'],row['evidence'])
    print('Correlation between channels',round(float(np.corrcoef(signal.T)[0,1]),4))
    report=base/'mix.json'
    report.write_text(json.dumps(receipt,indent=2))
    match_path=P/'matches.json' if master else base/'matches.json'
    match_path.write_text(json.dumps(samples,indent=2))
    if head is None:head=[start]
    for f in head:
        i=max(0,(f-start)*FRAME)
        j=min(len(signal),i+SR*15)
        if j<=i:continue
        mono=signal[i:j].mean(axis=1)
        sf.write(base/f'print-{f:04d}.wav',resample_poly(mono,1,3),16000)
        if not master:
            s=contacts[i:j].mean(axis=1)
            sf.write(base/f'foley-{f:04d}.wav',resample_poly(s,1,3),16000)
    if not nomovie:
        print(movie,receipt['size'],'bytes',receipt['sha256'])
    print(len(samples),'contacts checked in',round(time.perf_counter()-t0,2),'s')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('start',type=int)
    p.add_argument('end',type=int)
    p.add_argument('--label')
    p.add_argument('--fx',type=float,default=0.)
    p.add_argument('--target',type=float,default=-14.47)
    p.add_argument('--head',nargs='*',type=int)
    p.add_argument('--nomovie',action='store_true')
    p.add_argument('--master',action='store_true')
    p.add_argument('--replace',action='store_true')
    build(**vars(p.parse_args()))
