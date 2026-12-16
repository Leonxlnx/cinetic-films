"""Look for recorded contact waveforms in the decoded stereo AAC soundtrack."""
import mix as soundtrack
from common import *
import subprocess as sp
from argparse import ArgumentParser
import json
from scipy import signal

# Restrict the comparison to placed attacks. The background layers and
# broad swells serve as ambience and have no unique contact frame.
CONTACTS={
    'Baseline contact','Near baseline','Select ball','Prototype tab','Drag starts','Release destination',
    'Open animation picker','Smart animate','Select duration','Duration key','Present','Trigger hotspot',
    'First serve','Ace lands','Line call','Game','Set','Match','Return volley','String bed',
    'Dot bounce','Final prototype click','Catch the dot','Punctuation settles','Signature'
}

def waveforms():
    """Ask the mixer for its exact timed excerpts before recording to the bus."""
    rows=[]
    def capture(bus,clip,index):
        rows.append((clip,index))
    original=soundtrack.put
    try:
        soundtrack.CUES.clear()
        soundtrack.put=capture
        soundtrack.spot()
    finally:soundtrack.put=original
    if len(soundtrack.CUES)!=len(rows):raise ValueError('The mix and the recorded event list differ.')
    listed=json.loads((ROOT/'cues.json').read_text(encoding='utf-8'))
    for cue,(clip,index) in zip(soundtrack.CUES,rows):
        if cue['role'] not in CONTACTS:continue
        if not any(all(other.get(k)==v for k,v in cue.items()) for other in listed):
            raise ValueError(f'The cue sheet no longer agrees with the mixer at {cue["frame"]}.')
        if index!=cue['inSample']:raise ValueError('The clip offset changed.')
        yield cue,clip,index

def detail(x):
    # The low notes of the record dominate a raw waveform comparison.
    # Pre-emphasis reduces their contribution without discarding stereo.
    y=soundtrack.tone(x,320.,'highpass')
    y[1:]-=.68*y[:-1]
    return y

def search(rail,reference,index,radius):
    lower=max(0,index-radius)
    upper=min(len(rail),index+len(reference)+radius)
    window=rail[lower:upper].astype(np.float64)
    ref=reference.astype(np.float64)
    if len(window)<len(ref):raise ValueError('Source window exceeds the soundtrack.')
    dot=sum(signal.correlate(window[:,i],ref[:,i],mode='valid',method='fft') for i in range(2))
    cumulative=np.r_[0.,np.cumsum((window*window).sum(axis=1))]
    power=cumulative[len(ref):]-cumulative[:-len(ref)]
    score=dot/np.sqrt(np.maximum(1.e-19,power*(ref*ref).sum()))
    peak=int(np.argmax(score));best=float(score[peak])
    median=float(np.median(score))
    mad=float(np.median(np.abs(score-median)))
    reliability=(best-median)/max(1.e-8,1.4826*mad)
    competitors=score[np.abs(np.arange(len(score))-peak)>soundtrack.at(.0015)]
    other=float(competitors.max()) if len(competitors) else 0.
    evidence='weak' if best<.16 or reliability<6. else 'ambiguous' if best-other<.05 else 'match'
    return lower+peak-index,best,reliability,other,evidence

def run(video,out):
    guard.budget(ROOT)
    data=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(video),'-map','0:a:0',
                          '-vn','-sn','-filter_threads','1','-ac','2','-ar',str(soundtrack.SR),
                          '-threads','1','-c:a','pcm_f32le','-f','f32le','pipe:1'])
    decoded=np.frombuffer(data,np.float32).reshape((-1,2))
    if len(decoded)<soundtrack.N:raise ValueError('The complete 45 s soundtrack is required.')
    rail=detail(decoded[:soundtrack.N])
    matches=[];full=[]
    for cue,x,index in waveforms():
        guard.budget(ROOT)
        goal=soundtrack.at(cue['hitBeat']*B)
        start=max(0,goal-index-soundtrack.at(.012))
        stop=min(len(x),goal-index+soundtrack.at(.116))
        ref=detail(x)[start:stop]
        delay,r,rel,competitor,state=search(rail,ref,index+start,soundtrack.at(.050))
        row={'frame':cue['frame'],'action':cue['role'],'delay_ms':round(1000.*delay/soundtrack.SR,4),
             'correlation':round(r,5),'evidence':state}
        matches.append(row)
        full.append({**row,'recording':cue['recording'],'nominal_sample':goal,'delay_samples':delay,
                     'frame_offset_ms':round((goal+delay-cue['frame']*soundtrack.SR/FPS)*1000./soundtrack.SR,4),
                     'robust_z':round(rel,2),'competing_correlation':round(competitor,5),
                     'reference_samples':stop-start})
    matches.sort(key=lambda i:i['frame'])
    info={'movie':video.name,'sample_rate':soundtrack.SR,
          'method':'Stereo normalized waveform correlation after a 320 Hz high-pass and sample pre-emphasis.',
          'reference':'Each timed effect after source trim, filtering, speed, taper and channel balance, before bus mastering.',
          'window':'Up to 12 ms before and 116 ms after the cue, searched within 50 ms either side.',
          'offset':'delay_ms is relative to the intended sample. frame_offset_ms also includes nearest-frame rounding.',
          'evidence':'Weak below 0.16 correlation or six robust deviations. Ambiguous if the next peak beyond 1.5 ms is within 0.05. All other results are matches.',
          'measurements':sorted(full,key=lambda i:i['frame'])}
    out.mkdir(exist_ok=True,parents=True)
    (out/'matches.json').write_text(json.dumps(matches,indent=2),encoding='utf-8')
    (out/'audio-measurements.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    print({kind:sum(m['evidence']==kind for m in matches) for kind in ('match','weak','ambiguous')},flush=True)
    for row in matches:
        if row['evidence']!='match' or abs(row['delay_ms'])>.4:print(row,flush=True)
    return matches

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    run(args.video,args.out)
