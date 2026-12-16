"""Decoded AAC diagnostics and frame-specific direct contact evidence."""
from machine import *
from media import *
import numpy as np
from scipy import signal
import soundfile as sf
from studio import require_gate
import soundtrack as mix
import re

def decoded(path,n):
    cmd=[FFMPEG,'-nostdin','-v','error','-xerror','-threads','1','-i',path,
         '-map','0:a:0','-vn','-sn','-ar','48000','-ac','2','-f','f32le','pipe:1']
    y=np.frombuffer(run(cmd).stdout,dtype='<f4').reshape(-1,2)
    if not n*800<=len(y)<n*800+1024:raise RuntimeError(('decoded AAC length',len(y)))
    assert np.isfinite(y).all()
    return y[:n*800],len(y)-n*800

def r128(path,n):
    cmd=[FFMPEG,'-nostdin','-nostats','-hide_banner','-threads','1','-filter_threads','1','-i',path,
         '-map','0:a:0','-vn','-sn','-af',f'atrim=end_sample={n*800},ebur128=peak=true:framelog=verbose',
         '-f','null','-']
    out=run(cmd).stderr.decode('utf-8','replace')
    final=out.rsplit('Summary:',1)[-1]
    result={}
    for pattern,label in ((r'\bI:\s+(-?[0-9.]+)\s+LUFS','lufs'),(r'\bLRA:\s+([0-9.]+)\s+LU','lra_lu'),
                          (r'\bPeak:\s+(-?[0-9.]+)\s+dBFS','true_peak_dbtp')):
        m=re.search(pattern,final)
        if not m:raise RuntimeError(final[-1074:])
        result[label]=float(m.group(1))
    return result

def match_cues(y,profile=SCORE):
    checker=mix.local_stage()
    if checker is None:raise FileNotFoundError('Install-free audit uses the local cinetic-studio verification script.')
    score,wet=mix.tracks(profile)
    marks=mix.write_cues(profile)
    gestures={g.frame:g for g in mix.layers(profile)}
    rows=[]
    extended=[]
    onset={}
    for entry in (P/'ref/attacks.txt').read_text(encoding="utf-8-sig").splitlines():
        bits=entry.split()
        onset[int(bits[0])]=float(bits[1])
    for m in marks:
        f=int(m['frame'])
        extra={}
        if f in gestures:
            take,center=mix.build_take(gestures[f])
            meta=checker.contact(take,center/mix.SR)
            extra.update(type='recorded water',contact=meta,isolated_peak_dbfs=round(float(mix.db(mix.peak(take))),3))
        else:
            # The authored picture event uses a measured accent in the music.
            # Verify against an isolated 48 kHz score excerpt from the edit.
            # This tests the score clock independently of the water track.
            pos=f*800
            a=max(0,pos-mix.samples(.083))
            b=min(len(score),pos+mix.samples(.236))
            center=pos-a
            take=score[a:b]
            extra.update(type='edited score',source_attack_s=onset.get(f))
        direct=checker.find_hit(y,take,f/FPS,center/mix.SR)
        extra['next_peak']=direct['next_peak']
        rows.append(dict(**m,delay_ms=direct['delay_ms'],correlation=direct['correlation'],evidence=direct['evidence']))
        extended.append(dict(**rows[-1],**extra))
    return rows,extended
def save_monitors(y,dest,full):
    # Local review only. Audio stems and monitor files stay with the
    # private working project, separate from the deliverable MP4.
    dest.mkdir(exist_ok=True,parents=True)
    mono=signal.resample_poly(y.mean(1),1,2)
    sf.write(dest/'mono.wav',mono,24000)
    if not full:
        sf.write(dest/'stereo.wav',y,48000)
        return
    for j in range(3):
        part=y[j*15*RATE:(j+1)*15*RATE]
        sf.write(dest/f'stereo-{j}.wav',signal.resample_poly(part,1,2,axis=0),24000)
    sf.write(dest/'ending.wav',y[-6*RATE:],48000)
def assess(path,plan):
    require_gate()
    y,padding=decoded(path,plan.count)
    monitor=P/'ref/monitors'/plan.key
    save_monitors(y,monitor,plan.count==2700)
    print(heartbeat(),'AAC decoded',len(y),'frames, trailing unpresented samples',padding,flush=True)
    report=dict(presented_samples=len(y),padding_decoded=padding,
                lufs=round(mix.lufs(y),3),dbtp=round(float(mix.db(mix.true_peak(y))),3),
                sample_peak_dbfs=round(float(mix.db(mix.peak(y))),3),ffmpeg=r128(path,plan.count))
    mono=y.mean(1)
    report['mono_mirrored_lufs']=round(mix.lufs(np.repeat(mono[:,None],2,axis=1)),3)
    report['stereo_correlation']=round(float(np.corrcoef(y[::2].T)[0,1]),4)
    report['last_half_s_rms_dbfs']=round(float(mix.db(np.sqrt(np.mean(y[-24000:]**2)))),2)
    if plan.count==2700:
        results,extended=match_cues(y)
        evidence={k:sum(r['evidence']==k for r in results) for k in ('match','weak','ambiguous')}
        report['contacts']=evidence
        report['max_matched_delay_ms']=max([abs(r['delay_ms']) for r in results if r['evidence']=='match']+[0.])
        report['min_correlation']=min(r['correlation'] for r in results)
        jsonfile(plan.root/'acoustic-checks.json',extended)
        jsonfile(plan.root/'matches.json',results)
        if plan.key=='master':jsonfile(P/'matches.json',results)
    jsonfile(plan.root/'audio-report.json',report)
    print(heartbeat(),'Decoded soundtrack',report,flush=True)
    if plan.count==2700:
        assert -15.<=report['lufs']<=-14. and report['dbtp']<=-1.2,report
        assert -15.<=report['ffmpeg']['lufs']<=-14. and report['ffmpeg']['true_peak_dbtp']<=-1.2,report
    return report
