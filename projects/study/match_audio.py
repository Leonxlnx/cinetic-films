"""Trace sounds in the actual AAC mix against their shaped recording excerpts."""
from pathlib import Path
from argparse import ArgumentParser
import json,re,subprocess as sp,sys
import master
from collections import Counter
import numpy as np
from scipy import signal
from scipy.io import wavfile

def detail(x,band):
    if band=='low':return signal.sosfilt(signal.butter(2,[50.,1060.],fs=48000,output='sos',btype='bandpass'),x,axis=0).astype('f')
    y=signal.sosfilt(signal.butter(2,320.,fs=48000,output='sos',btype='highpass'),x,axis=0).astype('f')
    y[1:]-=.68*y[:-1]
    return y
def find(rail,reference,start,rate=48000):
    radius=round(rate*.050)
    lo=max(0,start-radius)
    hi=min(len(rail),start+len(reference)+radius)
    window=rail[lo:hi].astype('d')
    ref=reference.astype('d')
    if len(window)<len(ref) or len(ref)<2:raise ValueError((lo,hi,start,len(ref)))
    dot=sum(signal.correlate(window[:,i],ref[:,i],mode='valid',method='fft') for i in range(2))
    cumulative=np.r_[0.,np.cumsum((window*window).sum(axis=1))]
    power=cumulative[len(ref):]-cumulative[:-len(ref)]
    score=dot/np.sqrt(np.maximum(1.e-19,power*(ref*ref).sum()))
    peak=int(np.argmax(score));best=float(score[peak])
    median=float(np.median(score))
    mad=float(np.median(np.abs(score-median)))
    reliability=(best-median)/max(1.e-8,1.4826*mad)
    competitors=score[np.abs(np.arange(len(score))-peak)>round(rate*.0015)]
    other=float(competitors.max()) if len(competitors) else 0.
    evidence='weak' if best<.16 or reliability<6. else 'ambiguous' if best-other<.05 else 'match'
    delay=lo+peak-start
    return dict(delay_ms=round(1000.*delay/rate,5),correlation=round(best,6),evidence=evidence,
                delay_samples=delay,robust_z=round(reliability,2),competing_correlation=round(other,6),
                reference_samples=len(ref))
def level(video,mono):
    pre='pan=mono|c0=0.5*c0+0.5*c1,' if mono else ''
    result=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','1','-i',str(video),'-map','0:a:0','-vn','-sn',
        '-filter_threads','1','-af',pre+'ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
    data=result.stderr.decode(errors='ignore').split('Summary:')[-1]
    def field(name):return float(re.search(name+r':\s*([0-9.-]+)',data).group(1))
    return dict(LUFS=field('I'),dBTP=field('Peak'),LRA=field('LRA'))
def test(video,edition,out):
    base=master.destination(edition)
    meta=master.load(base/'plan.json')
    receipt=master.load(base/'receipt.json')
    if master.hash_file(video)!=receipt['master_sha256']:raise ValueError('This is a different movie.')
    if master.project_record(base/'sealed')!=meta['hashes']:raise ValueError('Changed source or mixer.')
    master.external(master.load(base/'sealed/sources.json'),True)
    sys.path.insert(0,str(base/'sealed'))
    import tones as score
    data=score.decode(video)
    n=score.at(score.DURATION)
    if not n<=len(data)<=n+1023:raise ValueError(len(data))
    raw=data[:n]
    rail={k:detail(raw,k) for k in ('low','high')}
    track=receipt['audio']
    if track['kind']!='recordings':raise ValueError('The calibrated cue comparison requires the offline recording edit.')
    plan=base/'sound/cues.json'
    if master.hash_file(plan)!=track['cues_sha256']:raise ValueError('Changed cues.')
    pcm=base/'sound/score.wav'
    if master.hash_file(pcm)!=track['sha256']:raise ValueError('Changed mix.')
    full=score.decode(pcm)
    if len(full)!=len(raw):raise ValueError('Duration mismatch.')
    clock=[]
    for i in range(45):
        ref=full[48000*i:48000*i+24000]
        rec=find(raw,ref,48000*i)
        clock.append({'second':i,**rec})
    stereo=level(video,False)
    mono=level(video,True)
    lr=float(np.corrcoef(raw.T)[0,1])
    start=0.
    mixed={}
    for chapter,stop in [('counter',3.4),('choose',5.96),('prompt',8.8),('first turn',12.8),
                         ('ruler',13.68),('copies',17.411),('numbers',19.908),('question',24.),
                         ('rearrange',29.5),('factors',33.57),('length',36.404),
                         ('answer',39.615),('page',41.529),('hold',44.8)]:
        audio=raw[score.at(start):score.at(stop)]
        mono_track=audio.mean(axis=1)
        mixed[chapter]={'from':start,'to':stop,
            'stereo_rms_dbfs':round(float(20.*np.log10(score.rms(audio))),3),
            'summed_rms_dbfs':round(float(20.*np.log10(score.rms(mono_track))),3),
            'lr_correlation':round(float(np.corrcoef(audio.T)[0,1]),5)}
        start=stop
    all_rows=[]
    for cue in master.load(plan):
        master.guard.budget(master.BASE)
        action=cue['action']
        x,p=score.sample(**{k:cue[k] for k in ('recording','trim','attack','speed','rms_db','pan','passband','taper','reverse','bridge') if k in cue})
        where,goal=cue['start_sample'],cue['attack_sample']
        if where+p!=goal:raise ValueError((action,where+p,goal))
        error=goal-cue['frame']*800
        if abs(error)>400:raise ValueError('Cue is beyond its chosen frame.')
        band='low' if cue['recording']=='bar' else 'high'
        ambient=cue['recording'] in ('glide','tilt') or (cue['recording']=='chalk' and cue['trim'][1]-cue['trim'][0]>.4)
        left=max(0,-where,p-score.at(.025 if ambient else .012))
        right=min(len(x),n-where,p+score.at(.22 if ambient else .116))
        ref=detail(x,band)[left:right]
        result=find(rail[band],ref,where+left)
        all_rows.append(dict(frame=cue['frame'],action=action,**result,recording=cue['recording'],filter=band,
                             nominal_sample=goal,frame_offset_ms=round((error+result['delay_samples'])/48.,4)))
    all_rows.sort(key=lambda i:i['frame'])
    flat=[{k:m[k] for k in ('frame','action','delay_ms','correlation','evidence')} for m in all_rows]
    anchors=[]
    for t,title in [(.4,'First beat after start'),(3.2,'Caret'),(5.2,'Choose Study'),(8.8,'Send'),
                   (12.8,'Full arrangement'),(16.,'First landing'),(17.2,'Second landing'),
                   (21.2,'Return'),(24.,'Powers'),(28.8,'Same area'),(31.6,'Factors'),
                   (34.4,'Figure and ground'),(38.,'Before music splice'),(38.8,'After music splice'),
                   (40.4,'Leaf'),(41.6,'Title'),(43.2,'Sustain'),(44.4,'Decay')]:
        time=score.IN+t+(score.CUT if t>score.TURN else 0.)
        ref=score.decode(score.D/'cipher.mp3',time-.045,.204)
        result=find(raw,ref,score.at(t-.045))
        anchors.append({'seconds':round(t,5),'source_seconds':round(time,5),'point':title,**result})
    report=dict(movie=video.name,sha256=master.hash_file(video),sample_rate=48000,decoded_samples=len(data),program_samples=n,
        stereo=stereo,mono=mono,left_right_correlation=round(lr,6),chapters=mixed,
        method='Stereo normalized waveform correlation. Each search extends 50 ms either side.',
        reference='Each source after its trim, pitch, filtering, channel balance, envelope and any phase edit. No other effects or music in this reference.',
        weighting='320 Hz high-pass followed by 0.68 pre-emphasis. The notes from the wooden bar use a 50 to 1060 Hz passband.',
        window='Up to 12 ms before and 116 ms after the cue. Long slides and chalk strokes use 25 ms before and 220 ms after.',
        offset='delay_ms is measured from the intended sample. frame_offset_ms includes rounding to a picture frame.',
        evidence='Weak below 0.16 correlation or six robust deviations. Ambiguous if the next peak beyond 1.5 ms is within 0.05. Other results are matches.',
        music_reference='204 ms two-channel source excerpts starting 45 ms before each listed moment. Unweighted.',
        clock_reference='The first half of each programme second in the final PCM mix. Unweighted.',
        clock=clock,music=anchors,measurements=all_rows)
    out.mkdir(exist_ok=True,parents=True)
    master.save(out/'matches.json',flat)
    master.save(out/'audio-measurements.json',report)
    print(stereo,mono,'clock',Counter(m['delay_samples'] for m in clock),'music',Counter(m['delay_samples'] for m in anchors))
    print(Counter(m['evidence'] for m in flat),'good offsets',Counter(m['delay_ms'] for m in flat if m['evidence']=='match'))
    for item in all_rows:
        if item['evidence']!='match' or abs(item['delay_ms'])>.4:print(*(item[k] for k in ('action','evidence','delay_ms','correlation','robust_z')))
    return report
if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('edition')
    a.add_argument('--movie',type=Path)
    a.add_argument('--out',type=Path)
    p=a.parse_args()
    test(p.movie or master.destination(p.edition).with_suffix('.mp4'),p.edition,
         p.out or master.SCRATCH/(p.edition+'-proof')/'audio')
