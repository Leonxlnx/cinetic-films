"""Verify the assembled AAC against the finished stereo file.
With --rebuild, also reconstruct the private offline mix inside a temporary folder.
The one-frame sensitivity test holds other sources and bus envelopes fixed.
It complements, and never replaces, the blind lag search in cuecheck.py.
"""
from finish import ROOT,V,write_json,digest,utc,guard
import score
from score import sf,np,R,SAMPLES,FPS
import argparse, tempfile, subprocess, json
from pathlib import Path
F=R//FPS

def dbpower(value):
    return round(float(10.*np.log10(max(1.e-16,value))),4)

def energy(x):
    return float(np.sum(x*x,dtype='float64'))

def peak(x):
    return dbpower(float(np.max(np.abs(x)))**2) if len(x) else None

def stereo(x):
    l,r=x[:,0],x[:,1]
    lp,rp=energy(l),energy(r)
    m=(l+r)*.5
    return dict(stereo_rms_dbfs=dbpower(.5*(lp+rp)/len(x)),peak_dbfs=peak(x),
        fold_down_db=dbpower(energy(m)/(.5*(lp+rp)+1.e-16)),
        correlation=round(float(np.sum(l*r,dtype='float64')/np.sqrt(1.e-16+lp*rp)),6),
        left_minus_right_db=dbpower(lp/(rp+1.e-16)))

def inspect_aac(path,source):
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_packets',
          '-show_entries','stream=codec_name,profile,sample_rate,channels,time_base,duration_ts,start_pts,nb_frames:packet=pts,dts,duration,side_data_list',
          '-of','json',str(path)]))
    stream=probe['streams'][0]
    required=dict(codec_name='aac',time_base='1/'+str(R),start_pts=0,duration_ts=SAMPLES,sample_rate=str(R),channels=2)
    if any(stream.get(k)!=v for k,v in required.items()):raise ValueError(stream)
    packets=probe['packets']
    skip=sum(side.get('skip_samples',0) for side in packets[0].get('side_data_list',[]))
    cursor=-skip
    for i,p in enumerate(packets):
        if p['pts']!=cursor or p['dts']!=cursor or p['duration']<=0:raise ValueError((i,cursor,p))
        cursor+=p['duration']
    if cursor!=SAMPLES:raise ValueError(cursor)
    raw=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-threads','2','-i',str(path),'-vn',
          '-filter_threads','1','-map','0:a:0','-ar',str(R),'-ac','2','-threads','1','-f','f32le','-'])
    samples=np.frombuffer(raw,'<f4').reshape(-1,2)
    if len(samples)<SAMPLES or len(samples)>=SAMPLES+1024:raise ValueError(len(samples))
    audio=samples[:SAMPLES]
    residual=audio-source
    corr=np.sum(audio*source,dtype='float64')/np.sqrt(energy(audio)*energy(source))
    coding=dict(stream=stream,packets=len(packets),skip_samples=skip,final_packet_duration=packets[-1]['duration'],
                raw_decoder_samples=len(samples),unpresented_tail_samples=len(samples)-SAMPLES,
                unpresented_tail_peak_dbfs=peak(samples[SAMPLES:]),presented_samples=len(audio),
                first_sample_peak_dbfs=peak(audio[:1]),final_sample_peak_dbfs=peak(audio[-1:]),
                final_ms_peak_dbfs=peak(audio[-R//1000:]),relative_error_db=dbpower(energy(residual)/energy(source)),
                pcm_similarity=round(float(corr),8))
    groups={}
    bounds=[0,55,436,708,982,1364,1800,1909,2240,2455,2518,SAMPLES//F]
    for a,b in zip(bounds,bounds[1:]):
        groups[f'{a}-{b-1}']=stereo(audio[a*F:b*F])
    groups['program']=stereo(audio)
    block=R//4
    moving=[]
    for a in range(0,len(audio)-block,R//20):
        stats=stereo(audio[a:a+block])
        if stats['stereo_rms_dbfs']>-42.:moving.append(dict(start_sample=a,**stats))
    fold=min(moving,key=lambda r:r['fold_down_db'])
    return audio,dict(timing_and_encoding=coding,stereo=groups,worst_active_quarter_second=fold)

class Capture(score.Edit):
    def __init__(self):
        super().__init__()
        self.takes=[]
    def place(self,bus,time,x):
        super().place(bus,time,x)
        self.takes.append((round(time*R),x))
    def build(self):
        super().build()
        if len(self.takes)!=len(self.cues):raise ValueError('Take count')
        # The cue list was sorted after place(). Use bus entries in build order.
    def cue(self,*args,**kwargs):
        super().cue(*args,**kwargs)
        self.takes[-1]=(*self.takes[-1],self.cues[-1])
    def music(self):
        start=len(self.takes)
        super().music()
        for i in range(start,len(self.takes)):
            t,x=self.takes[i]
            self.takes[i]=(t,self.stems['music'][t:t+len(x)],self.cues[i])

def one_frame(takes,stereo,pcm,pre,gain):
    # Recover the gain already applied at each sample. The limiter, fades
    # and music automation stay frozen across the comparisons.
    numerator=np.sum(pcm*pre,axis=1)
    denominator=np.sum(pre*pre,axis=1)
    g=np.full(len(pre),10.**(gain*.05),dtype='float32')
    np.divide(numerator,denominator,out=g,where=denominator>1.e-10)
    gate=score.edges(np.ones((SAMPLES,1),dtype='float32'),.012,.39)[:,0]
    out=g*gate
    residual=stereo-pcm
    rows=[]
    for t,x,q in takes:
        guard.budget(ROOT)
        start=max(0,t-F)
        stop=min(SAMPLES,t+len(x)+F)
        def shifted(offset):
            v=np.zeros((stop-start,2),dtype='float32')
            a=max(start,t+offset)
            b=min(stop,t+offset+len(x))
            if b>a:v[a-start:b-start]=x[a-t-offset:b-t-offset]
            return v*out[start:stop,None]
        current=shifted(0)
        err=residual[start:stop]
        base=energy(err)
        delta=[]
        for offset in (-F,F):
            changed=err+current-shifted(offset)
            delta.append(dbpower(energy(changed)/max(1.e-16,base)))
        rows.append(dict(frame=q['frame'],action=q['action'],recorded_start_sample=t,
                    rounding_error_samples=t-round(q['timeline_s']*R),
                    one_frame_early_delta_db=delta[0],one_frame_late_delta_db=delta[1]))
    rows.sort(key=lambda r:r['frame'])
    weaker=[r['frame'] for r in rows if min(r['one_frame_early_delta_db'],r['one_frame_late_delta_db'])<=0.]
    return dict(method='Each take moves 800 samples earlier or later while all other takes and the music, limiter and master envelopes stay fixed. Positive values mean higher squared error against the decoded AAC over that take. A controlled comparison, not an independent lag estimate.',
                count=len(rows),at_least_one_shift_as_close=weaker,tests=rows)

def rebuild(stereo,pcm,mix):
    original=(score.ROOT,score.C)
    with tempfile.TemporaryDirectory(prefix='soundcheck-',dir=ROOT/'cache') as temp:
        area=Path(temp)
        try:
            score.ROOT=score.C=area
            edit=Capture()
            edit.build()
            rebuilt=area/'mix.wav'
            edit.mix(rebuilt)
            cue_file=area/'cues.json'
            if digest(cue_file)!=digest(ROOT/'cues.json'):raise ValueError('Cue sheet changed on rebuild')
            if digest(rebuilt)!=digest(mix):raise ValueError('Stereo master changed on rebuild')
            levels=json.loads((area/'levels.json').read_text('utf8'))
            before,sr=sf.read(area/'premix.wav',dtype='float32',always_2d=True)
            if sr!=R:raise ValueError(sr)
            shifts=one_frame(edit.takes,stereo,pcm,before,levels['gain'])
            return dict(rebuilt_pcm_sha256=digest(rebuilt),rebuilt_cues_sha256=digest(cue_file),
                        levels=levels,one_frame_sensitivity=shifts)
        finally:score.ROOT,score.C=original

def run(o):
    guard.budget(ROOT)
    movie=ROOT/o.movie
    mix=ROOT/o.mix
    pcm,sr=sf.read(mix,dtype='float32',always_2d=True)
    if sr!=R or pcm.shape!=(SAMPLES,2):raise ValueError('Use the native 48 kHz stereo mix')
    sound,report=inspect_aac(movie,pcm)
    report.update(sha256=digest(movie),mix_sha256=digest(mix),time=utc())
    print(report['timing_and_encoding'],report['stereo']['program'],flush=True)
    if o.rebuild:
        check=rebuild(sound,pcm,mix)
        report.update(check)
        print('PCM, cue sheet identical. One-frame alternatives as close at',check['one_frame_sensitivity']['at_least_one_shift_as_close'],flush=True)
    write_json(V/(movie.stem+'-sound.json'),report)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('movie')
    p.add_argument('--mix',default='cache/v3e-mix.wav')
    p.add_argument('--rebuild',action='store_true')
    run(p.parse_args())

