"""Integer stem reconstruction and music-picture event verification."""
from delivery import *
from packetcheck import run,source_score,sound_id
import mix
import numpy as np
import soundfile as sf

def recover(path):
    raw=run(['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin',
        '-threads','1','-err_detect','explode','-i',str(path),'-map','0:a:0',
        '-filter_threads','1','-ac','2','-ar',str(SR),'-threads:a','1',
        '-c:a','pcm_f32le','-f','f32le','pipe:1'])
    x=np.frombuffer(raw,'<f4').reshape(-1,2)
    assert np.isfinite(x).all()
    return x

def wavs():
    paths=['music.wav','effects.wav','mix.wav']
    report={}
    for path in paths:
        info=sf.info(path)
        assert info.samplerate==SR and info.channels==2 and info.frames==SAMPLES
        assert info.subtype=='PCM_24'
        report[path]=[info.frames,info.channels,info.samplerate,info.subtype]
    # Compare in wide integers at the actual recorded gain, including the tail.
    with sf.SoundFile(paths[0]) as music,sf.SoundFile(paths[1]) as effects,sf.SoundFile(paths[2]) as master:
        largest=0
        count=0
        while master.tell()<SAMPLES:
            m,e,a=[f.read(262144,dtype='int32') for f in (music,effects,master)]
            difference=m.astype('i8')+e-a
            largest=max(largest,int(np.abs(difference).max()))
            count+=len(m)
    assert largest==0 and count==SAMPLES,(largest,count)
    report.update(max_integer_error=largest,frame_count=count)
    return report

def authority(path):
    proc=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-nostats','-threads','1',
        '-i',str(path),'-map','0:a:0','-vn','-filter_threads','1','-af','ebur128=peak=true',
        '-threads:a','1','-f','null','-'],capture_output=True,check=True)
    stats=proc.stderr.decode('utf8','replace').split('Summary:')[-1]
    result={}
    for name,key in (('integrated_lufs','I'),('range_lu','LRA'),('true_peak_db','Peak')):
        hit=re.search(r'\b'+key+r':\s+(-?\d+\.\d+)',stats)
        if not hit:raise ValueError((key,stats))
        result[name]=float(hit[1])
    return result

def verify(stock,path):
    budget()
    data=recover(path)
    n=len(data)
    in_use=stock.samples
    assert 0<=n-in_use<1024,(n,in_use)
    x=data[:in_use]
    meter=mix.pyln.Meter(SR)
    loud=float(meter.integrated_loudness(x))
    true_db=float(mix.decibels(mix.true_peak(x)))
    f=authority(path)
    result=dict(decoded_samples=n,timed_samples=in_use,padding=n-in_use,
                integrated=round(loud,3),peak=round(true_db,3),bs1770=f,
                packet_digest=sound_id(path))
    if stock.complete:
        assert -15.1<=loud<=-13.95 and true_db<=-1.2,result
        assert f['true_peak_db']<=-1.2
        residual=wavs()
        expected,rate=sf.read('mix.wav',dtype='float32')
        assert rate==SR and expected.shape==x.shape
        # Stereo and mono use unshifted presentation time. This also catches
        # a whole-AAC-frame displacement if priming has been mishandled.
        similarities=[]
        for a,b in [(expected[:,i],x[:,i]) for i in range(2)]+[(mix.mono(expected),mix.mono(x))]:
            sim=float(np.mean(a*b)/np.sqrt(np.mean(a*a)*np.mean(b*b)))
            similarities.append(round(sim,7))
        assert min(similarities)>.98,similarities
        eps=np.sqrt(np.mean((x-expected)**2))
        noise_db=float(mix.decibels(eps))
        # Measure in the encoded output. Use the original landing point of
        # each edited attack as the anchor, not the midpoint of the clip.
        matches=mix.certify(x,'test/'+stock.name+'-matches.json')
        cues=readjson('cues.json')
        assert cues==[dict(frame=row['frame'],action=row['action']) for row in matches]
        score=source_score()['packets']
        assert result['packet_digest']==score['aac_sha256']
        result.update(agreement=similarities,residual_db=round(noise_db,2),stems=residual,
            count=len(cues),matched=sum(row['evidence']=='match' for row in matches),
            max_abs_event_ms=max(abs(row['delay_ms']) for row in matches),
            lowest_correlation=min(row['correlation'] for row in matches),
            last_50ms=round(float(mix.decibels(mix.mag(x[-2400:]))),2))
        if stock.name in ('preview','final'):
            from hearflag import run as locate_music
            track=locate_music(stock.name,sound=x)
            result['waveform']=track
            print('Playback at both pickups identified at 04.83',track['all_same_pickup'],
                  'Largest heard-to-seen deviation on the recording',
                  track['measured_deviation_ms'],'ms',flush=True)
    exportjson('test/'+stock.name+'-sound.json',result)
    print(stock.name,'timed samples',in_use,f'{loud:.2f} LUFS, {true_db:.2f} dBTP',
          'monitor',f,flush=True)
    return result

if __name__=='__main__':
    if len(sys.argv)==1:verify(Stock('sound-only',ENCODED_SCORE.as_posix()),ENCODED_SCORE)
    else:
        s=BY_NAME[sys.argv[1]]
        verify(s,s.output)
