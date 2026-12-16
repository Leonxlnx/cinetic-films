"""Listen to the two percussion treatments against the same mechanical shot.
All alternatives use the original uncut bed, original effects and identical
points for the edit. The short comparison clips match integrated loudness.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mix import *
import chorus
from collections import Counter
import decoded
from midi import read as midi_events

FIRST=1521
LAST_FRAME=2223
OFFSET=FIRST*800
COUNT=(LAST_FRAME-FIRST)*800
HOME=C/'fourbars'
PREVIEW=HOME/'picture.mp4'

def ready_picture():
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-threads','2','-filter_threads','2',
         '-ss',str(FIRST/60.),'-i',str(C/'wave3.mp4'),'-an','-frames:v',str(LAST_FRAME-FIRST),
         '-vf','scale=640:360:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p,setsar=1,setparams=field_mode=prog:range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
         '-c:v','libx264','-preset','fast','-threads','4','-crf','15','-movflags','+faststart',str(PREVIEW)]
    sp.run(cmd,check=True)
    from master import check_video
    check_video(PREVIEW,LAST_FRAME-FIRST,640)

def score_picture(version):
    dest=HOME/(version+'.mp4')
    cmd=['ffmpeg','-v','error','-threads','2','-filter_threads','2','-y','-i',str(PREVIEW),
         '-i',str(HOME/(version+'.wav')),'-map','0:v:0','-map','1:a:0','-c:v','copy',
         '-c:a','aac','-b:a','320k','-ac','2','-ar','48000','-movflags','+faststart',str(dest)]
    sp.run(cmd,check=True)
    from master import check_video
    check_video(dest,LAST_FRAME-FIRST,640,True)
    return dest

def sample_window(x):return x[OFFSET:OFFSET+COUNT]
def small_speaker(x):
    # A quiet, bandwidth-limited mono check, not a particular device model.
    mono=x.mean(1)
    sos=signal.butter(3,(238.,8600.),btype='bandpass',fs=RATE,output='sos')
    return signal.sosfilt(sos,mono).astype('f')*amp(-9.)
def ceiling(x,trim):
    y=hp(x.astype('f'),28.)*amp(trim)
    peak=np.max(np.abs(y),axis=1)
    raw=maximum_filter1d(peak,481)
    slow=signal.lfilter([.00036],[1.,-.99964],raw).astype('f')
    gain=np.minimum(1.,amp(-2.75)/np.maximum(np.maximum(raw,slow),1.e-6))
    gain=1.+signal.lfilter([.0085],[1.,-.9915],gain-1.).astype('f')
    return y*gain[:,None]

def row_of(tag):
    return int(tag.split(',')[0].split()[1])-1 if tag.startswith('row ') else -1
def target(cue):return 56.<=cue['beat']<72. and row_of(cue['role'])>=0

def assert_cycle(cues,midi):
    # The file stores just the original rhythm. The stock bed is independent.
    events=[]
    for c in cues:
        row=row_of(c['role'])
        tick=round((c['beat']-56.)*960)
        vel=(99,103,46 if c['source'].endswith('(soft)') else 111,112)[row]
        events.append((tick,(42,37,38,36)[row],vel))
    assert sorted(events)==midi

def band(x,row):
    freq=((4100.,10700.),(530.,4200.),(340.,6300.),(35.,132.))[row]
    sos=signal.butter(2,freq,btype='bandpass',fs=RATE,output='sos')
    return signal.sosfilt(sos,x.mean(1)).astype('f')
def rms(x):return float(db(np.sqrt(np.mean(x*x)+1.e-14)))
def balance(stems,total):
    # Attack vs. the rest, pre-limiter, in a fixed band per instrument.
    rows=[]
    for row in range(4):
        isolated=sample_window(stems[row])
        x=band(isolated,row)
        z=band(total,row)
        residual=z-x
        diffs=[]
        combined=[]
        for q in score():
            if q.row!=row or not 56.<=q.beat<72.:continue
            i=secs(q.beat*T)-OFFSET
            window=slice(i-secs(.0016),i+secs(.026 if row!=3 else .074))
            if rms(x[window])<-99.:continue
            contrast=rms(x[window])-rms(residual[window])
            diffs.append(round(contrast,2))
            combined.append(round(rms(z[window]),2))
        rows.append(dict(instrument=NAMES[row],count=len(diffs),contrast_db=diffs,combined_db=combined))
    return rows

class Compare(Mix):
    arrangement='A'
    def __init__(self):
        super().__init__()
        self.music()
        self.music_only=self.data.copy()
        self.data[:]=0.
        self.tracks=[np.zeros_like(self.data) for _ in range(4)]+[self.data]
        self.percussion()
        self.foley()
        self.base=self.cues[:]
        self.initial={i:sample_window(self.tracks[i]).copy() for i in (0,2,3)}
    def add(self,b,*args,**kwargs):
        if not FIRST/(FPS*T)-1.9<=b<=LAST_FRAME/(FPS*T)+.94:return
        self.data=self.tracks[row_of(kwargs['tag'])]
        super().add(b,*args,**kwargs)
    def take(self,version,trim,midi):
        guard.budget(ROOT)
        self.cues=self.base[:]
        for i in [0,2,3]:
            # Remove only this treatment's layer between takes.
            sample_window(self.tracks[i])[:]=self.initial[i]
        chorus.support(self,version)
        layers=[sample_window(t) for t in self.tracks]
        full=sample_window(self.music_only).copy()
        table=chorus.BALANCE[version]
        if table:
            beats=(np.arange(COUNT)+OFFSET)/(RATE*T)
            adjustment=np.interp(beats,*np.array(table).T)
            full*=amp(adjustment[:,None]).astype('f')
        for layer in layers:full+=layer
        mix=ceiling(full,trim)
        fade(mix,.015)
        tail(mix,.039)
        cues=sorted((c for c in self.cues if target(c)),key=lambda c:c['beat'])
        if version!='A':assert_cycle(cues,midi)
        diagnostic=balance(self.tracks,full)
        out=HOME/(version+'.wav')
        sf.write(out,mix,RATE,subtype='PCM_24')
        meter=lufs(out)
        return dict(version=version,analysis=meter,rows=diagnostic,cues=cues)

def audition(session,result,target_level):
    version=result['version']
    out=HOME/(version+'.wav')
    x=read_file(out)
    g=target_level-float(result['analysis']['input_i'])
    x*=amp(g)
    sf.write(out,x,RATE,subtype='PCM_24')
    movie=score_picture(version)
    x=decoded.pcm(movie)
    sf.write(HOME/(version+'-small.wav'),small_speaker(x)[:COUNT],RATE,subtype='PCM_24')
    matches=[]
    for c in result['cues']:
        local=dict(c,start_sample=c['start_sample']-OFFSET,beat=c['beat']-FIRST/(T*FPS))
        match=decoded.align(x,local,session)
        match['beat']=c['beat']
        matches.append(match)
    result['match_adjustment_db']=g
    result['level_after_aac']=lufs(movie)
    result['decoded']=matches
    evidence=Counter(v['evidence'] for v in decoded.matches(matches))
    print(version,'gain',g,'integrated',result['level_after_aac']['input_i'],'matches',evidence,flush=True)
    for row in result['rows']:
        ratios=row['contrast_db']
        print(row['instrument'],len(ratios),'median',round(float(np.median(ratios)),2) if ratios else None,flush=True)

def main():
    HOME.mkdir(exist_ok=True)
    midi=midi_events(ROOT/'One-hit.mid')
    trim=json.loads((ROOT/'cues.json').read_text(encoding='utf8'))['trim_db']
    session=Compare()
    if any(target(c) and row_of(c['role'])!=1 for c in session.base):
        raise RuntimeError('Run the comparison from the saved original arrangement.')
    results=[session.take(v,trim,midi) for v in chorus.BALANCE]
    target_level=min(float(d['analysis']['input_i']) for d in results)
    ready_picture()
    for item in results:audition(session,item,target_level)
    (HOME/'report.json').write_text(json.dumps(results,indent=2),encoding='utf8')

if __name__=='__main__':main()

