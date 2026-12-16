"""Encode a single uninterrupted AAC rendition. Check the decode before
muxing, and use the exact same independent checks against the finished MP4.
"""
from media import *
from mix import *
import collections,math
AAC=Path('sound/score.m4a')
WAVE=Path('sound/mix.wav')
AUDIO_LOG=Path('proofs/aac-check.json')
def make():
    tmp=tmp_name(AAC)
    ff('-y','-i',WAVE,'-vn','-map','0:a:0','-map_metadata','-1','-map_chapters','-1',
          '-c:a','aac','-aac_coder','twoloop','-profile:a','aac_low','-b:a','256k',
          '-ac','2','-ar',str(SR),'-threads','1','-movflags','+faststart',
          '-movie_timescale',str(SR),tmp)
    seal(tmp,AAC)
def decode_track(p):
    raw=ff('-err_detect','explode','-i',p,'-vn','-map','0:a:0','-ar',str(SR),
         '-ac','2','-threads','1','-f','f32le','pipe:1')
    x=np.frombuffer(raw,'<f4').reshape(-1,2)
    require(N<=len(x)<N+1024,('sample count',len(x)))
    require(np.isfinite(x).all(),'invalid audio')
    return x[:N],len(x)-N
def phase_test(a,b,center):
    """High-band, phase-only check against an independent PCM reference.
    Descriptive evidence only. It never replaces find_hit or its confidence.
    """
    half=4096
    m=max(half,min(len(a)-half,center))
    window=np.hanning(half*2)[:,None]
    x=a[m-half:m+half]*window
    y=b[m-half:m+half]*window
    A,B=np.fft.rfft(x,axis=0),np.fft.rfft(y,axis=0)
    freq=np.fft.rfftfreq(len(x),1./SR)
    weight=(freq>1100.) & (freq<14700.)
    S=np.sum(A.conj()*B,axis=1)
    scale=np.maximum(abs(S),max(.01,float(abs(S).max())*.00003))
    cc=np.fft.irfft(S/scale*weight)
    size=sample(.024)
    r=np.r_[cc[-size:],cc[:size+1]]
    i=int(r.argmax())
    others=r[np.abs(np.arange(len(r))-i)>10]
    return dict(shift_samples=i-size,peak=round(float(r[i]),6),other=round(float(others.max()),6))
def passage_control(program,pcm,score,direct,folder):
    """Check transport of a music passage. No isolated instrument stem exists.

    Omit a passage with no sound effects. Encode two short, packet-aligned
    controls. Retain the same surrounding music, mix processing and effects.
    Compare the difference to the corresponding decoded master interval.
    The original find_hit judgement is never overwritten.
    """
    frame=793
    cue=next(v for v in direct if v['frame']==frame)
    musical=next(v for v in score_windows(score) if v['frame']==frame)
    center=sample(musical['weighted_peak'])
    fx=load('refs/mix-log.json')['events']
    left,right=sample(13.068),sample(13.296)
    for e in fx:
        onset=e['frame']*FRAME-e['hit_sample']
        end=onset+sample(e['length'])+3
        require(right<=onset or left>=end,('FX overlaps music omission',e['frame']))
    start=576*1024
    end=680*1024
    lo,hi=left-start,right-start
    hit=center-start
    w=sample(.012)
    gate=np.ones((end-start,1),dtype='f4')
    gate[lo:hi]=0.
    gate[lo:lo+w,0]=np.cos(np.linspace(0,np.pi/2,w))**2
    gate[hi-w:hi,0]=np.sin(np.linspace(0,np.pi/2,w))**2
    require(lo+w<hit<hi-w,'omission alignment')
    audio=pcm[start:end].copy()
    omitted=audio*gate
    require(np.array_equal(omitted[:lo],audio[:lo]) and np.array_equal(omitted[hi:],audio[hi:]),'control edges')
    def pending(x):
        temp=folder/'music-passage.partial.m4a'
        try:
            _=command(['ffmpeg.exe','-hide_banner','-nostdin','-nostats','-loglevel','error','-xerror',
              '-y','-threads','1','-filter_threads','1','-f','f32le','-ar',str(SR),'-ac','2',
              '-i','pipe:0','-vn','-map','0:a:0','-map_metadata','-1','-c:a','aac',
              '-aac_coder','twoloop','-profile:a','aac_low','-b:a','256k','-ac','2',
              '-ar',str(SR),'-threads','1','-movie_timescale',str(SR),temp],x.astype('<f4').tobytes())
            z=ff('-err_detect','explode','-i',temp,'-vn','-map','0:a:0','-ar',str(SR),'-ac','2',
                 '-threads','1','-f','f32le','pipe:1')
            raw=np.frombuffer(z,'<f4').reshape(-1,2)
            require(raw.shape==x.shape,('control length',raw.shape,x.shape))
            return raw
        finally:
            temp.unlink(missing_ok=True)
    full=pending(audio)
    control=pending(omitted)
    actual=program[start:end]
    diff=full-control
    residual=actual-control
    original=audio-omitted
    interval=slice(lo+w,hi-w)
    def rel(x,y):
        return round(float(np.sum(x*y)/np.sqrt(max(1.e-20,np.sum(x*x)*np.sum(y*y)))),6)
    def energy(x):return round(20.*math.log10(max(1.e-9,float(rms(x[interval])))),3)
    def motion(a,b):
        row=phase_test(a,b,hit)
        row['passage_correlation']=rel(a[interval],b[interval])
        return row
    tap=score[center-sample(.08):center+sample(.224)]
    def test(x):return find_hit(x,tap,(frame*FRAME-start)/SR,.08)
    check=dict(description='Transport of the short musical passage only. No isolated instrument test.',
          frame=frame,sample_rate=SR,recording='All Out by Grumplefunk',
          original_measurement=cue,music_event=musical,
          source_span=[start,end],omission_span=[left,right],edge_samples=w,fx_overlap=False,
          source_peak_offset_samples=center-frame*FRAME,
          localized_full_mix=test(full),localized_omission=test(control),
          central_rms_dbfs=dict(release=energy(actual),full_control=energy(full),omission_control=energy(control)),
          release_residual_vs_control_difference=motion(diff,residual),
          release_residual_vs_removed_pcm=motion(original,residual),
          central_passage_vs_recording=motion(score[start:end],actual))
    save(folder/'music-control.json',check)
    print('f793 music passage',check['central_rms_dbfs'],check['release_residual_vs_control_difference'],flush=True)
    return check

def tail_stats(x):
    answer=[]
    for lo,hi in [(41.9,42.38),(42.38,42.8),(42.8,43.2),(43.2,43.7),(43.7,44.1),
                  (44.1,44.5),(44.5,44.9),(44.9,45.)]:
        q=x[sample(lo):sample(hi)]
        answer.append(dict(start=lo,end=hi,rms=round(db(rms(q)),2),peak=round(db(peak(q)),2)))
    return answer
def inspect_audio(p,logfile,write_matches=False,listen=False):
    props=probe(p)
    ch=stream(props,'audio')
    require(ch['codec_name']=='aac' and ch['profile']=='LC',(ch['codec_name'],ch['profile']))
    require(ch['channels']==2 and ch.get('channel_layout')=='stereo',ch['channels'])
    require(ch['time_base']=='1/48000' and int(ch['sample_rate'])==SR,ch['time_base'])
    require(ch['start_pts']==0 and ch['duration_ts']==N,(ch['start_pts'],ch['duration_ts']))
    require(235000<=int(ch['bit_rate'])<=274000,ch['bit_rate'])
    frames=packets(p,'a',True)
    future=[(f['pts'],g['pts']) for f,g in zip(frames,frames[1:]) if f['pts']+f['duration']!=g['pts']]
    require(not future,('discontinuity',future[:10]))
    require(frames[-1]['pts']+frames[-1]['duration']==N,str(frames[-1]))
    skip=frames[0].get('side_data_list',[{}])[0].get('skip_samples')
    require(skip==-frames[0]['pts'] and skip>0,('priming',skip,frames[0]['pts']))
    y,padding=decode_track(p)
    src,fs=sf.read(WAVE,dtype='float32')
    require(src.shape==y.shape and fs==SR,('WAV mismatch',src.shape,y.shape))
    stats=meter(y)
    mono=meter(y.mean(axis=1))
    corr=float(np.corrcoef(y.T)[0,1])
    print(pulse(),p,stats,'mono',mono,'corr',round(corr,4),'AAC',ch['bit_rate'],flush=True)
    require(-15.<=stats['I']<=-14.,stats)
    require(stats['TP']<=-1.2,stats)
    require(corr>.45 and mono['I']>-19.,(corr,mono))
    pulse()
    score=assemble()
    direct=match_cues(y,score=score)
    declared=load('cues.json')
    require([dict(frame=v['frame'],action=v['action']) for v in direct]==declared,'cue order')
    counts=dict(collections.Counter(v['evidence'] for v in direct))
    weak=[v for v in direct if v['evidence']!='match']
    largest=max(abs(v['delay_ms']) for v in direct)
    supplemental=[]
    for mark in declared:
        f=mark['frame']
        supplemental.append(dict(frame=f,**phase_test(src,y,f*FRAME)))
    musical=[]
    for t in score_windows(score):
        fit=phase_test(score,y,sample(t['weighted_peak']))
        musical.append(dict(frame=t['frame'],nominal_ms=t['peak_offset_ms'],**fit))
    tail=tail_stats(y)
    same=compare_packets(packets(AAC,'a',True),frames)
    require(same,'AAC packet payloads changed')
    print('Evidence',counts,'largest',largest,'ms',weak,flush=True)
    print('Independent PCM lags',collections.Counter(z['shift_samples'] for z in supplemental),
          'last 0.1s',tail[-1],flush=True)
    note=dict(source=digest(WAVE),encoded=digest(AAC),same_aac_packets=same,
           sample_rate=SR,program_samples=N,priming_samples=skip,decoded_extra_samples=padding,
           bit_rate=int(ch['bit_rate']),aac_packets=len(frames),stereo=stats,mono=mono,
           interchannel_correlation=round(corr,6),direct=direct,summary=counts,
           phase_pcm=supplemental,phase_music=musical,tail=tail)
    save(logfile,note)
    if write_matches:
        save('matches.json',direct)
        passage_control(y,src,score,direct,Path(logfile).parent)
    if listen:audition_files(y,'decoded')
    return note
def main():
    gated()
    make()
    inspect_audio(AAC,AUDIO_LOG)
if __name__=="__main__":main()
