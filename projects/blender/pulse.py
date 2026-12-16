"""Independent clock checks for the soundtrack and for the two shutter attacks.

These measurements supplement matches.json. Musical correlation verifies
the recorded source alignment, not an automatic estimate of perceptual beat.
"""
from pathlib import Path
import math,sys,os,json,argparse
from fractions import Fraction
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import mix as M
import score
from render import signature,entry
import numpy as np
import soundfile as sf

def both(audio):
    event=next(e for e in M.S.design().events if e.frame==2621 and e.reel=='0011')
    sample,hit=event.sound()
    t1,t2=1257.77,1395.02
    speed=float(Fraction(1/event.rate).limit_denominator(120))
    # Resolve each attack separately. The halves cannot see one another.
    b=round(hit*M.SR)
    a=round((round(t1*M.SR/1000)-round(t2*M.SR/1000)+round(event.lead_ms*M.SR/1000))*speed)
    cut=(a+b)//2
    checks=[]
    for f,k0,k1,n in [(2613,0,cut,a),(2621,cut,len(sample),b)]:
        found=M.stage.find_hit(audio,sample[k0:k1],f/60.,(n-k0)/M.SR)
        checks.append(dict(frame=f,begin_sample=k0,end_sample=k1,anchor=n,**found))
    print('Shutter attacks measured separately',checks)
    return checks

def investigate(audio):
    rows=[]
    # Pull independent 172 ms windows out of the original 176 BPM song.
    # No premixed stage, effects stem or reference audio from the movie.
    entries=[(0,705),(32,769),(64,1025),(96,1185)]
    with sf.SoundFile(score.MUSIC) as song:
        for index in range(0,129,4):
            dst,src=max((d,s) for d,s in entries if d<=index)
            beat_original=src+index-dst
            dt=.016
            expected=score.sample(index)/M.SR
            window=score.source(song,score.origin(beat_original)-dt,round(.172*M.SR))
            found=M.stage.find_hit(audio,window,expected,dt)
            rows.append(dict(beat=index,source_beat=beat_original,frame=score.picture(index),
                        sample=score.sample(index),frame_distance_ms=round((score.picture(index)/60.-expected)*1000,4),
                        **found))
    print('Independent recorded score',len(rows),'bars,',sum(x['evidence']=='match' for x in rows),'clear',
          'max source displacement',max(abs(x['delay_ms']) for x in rows),'ms')
    return rows

def analyze(name=''):
    name=entry(name or 'aperture')
    folder=P/'proofs'/name
    path=P/'final.mp4' if name=='aperture' else folder/'cut.mp4'
    guard.budget(P,10)
    pcm=M.decoded(path)[:45*M.SR]
    if len(pcm)!=45*M.SR:raise ValueError(path.name)
    source_sha=signature(score.MUSIC)
    if source_sha!=json.loads(score.MUSIC.with_suffix('.json').read_text())['sha256']:
        raise ValueError('Music identity')
    result=dict(movie_sha256=signature(path),reference_sha256=source_sha,
                sample_rate=M.SR,picture_rate=60,measure='Direct stereo, ±85 ms search',
                shutter=both(pcm),score=investigate(pcm))
    (folder/'pulse.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':analyze(sys.argv[1] if len(sys.argv)>1 else '')
