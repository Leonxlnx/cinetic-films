"""First light. Test decoded AAC against the named takes and the music recording.

Run a proof through this module before committing a master. All times and
cross-correlation scores are measured again after the actual AAC encode.
"""
from optics import ROOT,guard
import stage,mix,score,score_cues,reel
import subprocess as sp,numpy as np,json,soundfile as sf
from scipy import signal
from collections import Counter
import re,sys,hashlib
from fractions import Fraction

RATE=score.SR
assert stage.RATE==RATE and reel.AUDIO_RATE==RATE
BUILD=ROOT/'build'
PROOF=ROOT/'proof'
FINAL=ROOT/'final.mp4'

def digest(path):
    key=hashlib.sha256()
    with path.open('rb') as src:
        while chunk:=src.read(1024**2):key.update(chunk)
    return key.hexdigest()

def dump(out,obj):
    tmp=out.with_suffix('.part.json')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    tmp.replace(out)

def probe(movie):
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(movie)]))
    rows=info['streams']
    assert len(rows)==2
    v=next(s for s in rows if s['codec_type']=='video')
    a=next(s for s in rows if s['codec_type']=='audio')
    for s in [v,a]:
        assert Fraction(s['start_time'])==0 and Fraction(s['duration'])==45,s
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['field_order']=='progressive',v
    assert v['sample_aspect_ratio']=='1:1' and v['display_aspect_ratio']=='16:9',v
    assert v['width']*9==v['height']*16
    assert Fraction(v['r_frame_rate'])==Fraction(v['avg_frame_rate'])==60,v
    assert int(v['nb_frames'])==2700
    assert [v[k] for k in ['color_range','color_space','color_transfer','color_primaries']]==['tv']+['bt709']*3,v
    assert a['channels']==2 and a['channel_layout']=='stereo' and a['codec_name']=='aac' and int(a['sample_rate'])==RATE,a
    assert Fraction(info['format']['duration'])==45
    with movie.open('rb') as src:
        sample=src.read(2*1024**2)
        assert 0<sample.find(b'moov')<sample.find(b'mdat')
    report=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,dts,duration','-of','json',str(movie)]))
    pts=sorted(int(p['pts']) for p in report['packets'])
    dts=[int(p['dts']) for p in report['packets']]
    tick=1/(Fraction(v['time_base'])*60)
    assert len(pts)==len(dts)==2700
    assert all(t==i*tick for i,t in enumerate(pts))
    assert all(t==i*tick+dts[0] for i,t in enumerate(dts))
    assert all(int(p['duration'])==tick for p in report['packets'])
    return info

def aac(movie):
    buf=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',str(movie),'-map','0:a:0','-threads','1','-ar',str(RATE),'-ac','2','-f','f32le','pipe:1'])
    x=np.frombuffer(buf,dtype='<f4').reshape(-1,2)
    assert 0<=len(x)-45*RATE<1024,('unexpected decoded sample count',len(x))
    return x

def level(movie,program):
    txt=sp.run(['ffmpeg','-nostdin','-hide_banner','-xerror','-threads','1','-filter_threads','1','-i',str(movie),'-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True).stderr.decode('utf-8','replace')
    final=txt.rsplit('Summary:',1)[-1]
    result={'ebu_'+lbl:float(re.search(r'\b'+term+r':\s+(-?\d+\.\d+)',final).group(1)) for lbl,term in [('integrated_LUFS','I'),('peak_dbTP','Peak'),('range_LU','LRA')]}
    samples=program[:RATE*45]
    avg=samples.mean(1)
    result.update({'samples_after_AAC_decode':len(program),'tail_padding_samples':len(program)-len(samples),
                   'integrated_LUFS':round(mix.metric(samples),4),
                   'peak_dbTP':round(mix.db(mix.true_peak_milliseconds(samples).max()),4),
                   'mono_fold_db':round(mix.db(np.sqrt(np.mean(avg**2)/np.mean(samples**2))),4),
                   'correlation':round(float(np.corrcoef(samples.T)[0,1]),5),
                   'last_5ms_dbfs':round(mix.db(np.abs(samples[-RATE//200:]).max()),3)})
    return result

def source_recording():
    # A standalone decode of the actual recording. It is not the final mix,
    # gain-automated music, or a take pulled back out of the picture.
    pcm,sr=sf.read(ROOT/'audio'/'liqwyd-so-good.mp3',dtype='float32')
    assert sr==44100 and pcm.shape[1]==2
    return signal.resample_poly(pcm,160,147,axis=0)

def match(program):
    original=source_recording()
    result=[]
    records=json.loads((ROOT/'cues.json').read_text('utf-8'))
    events=score_cues.events()
    assert len(records)==len(events)
    for cue,e in zip(records,events):
        assert (cue['frame'],cue['action'])==(e.frame,e.action)
        row={'frame':e.frame,'action':e.action}
        if e.take:
            take,first,lead=mix.event_audio(e)
            assert first+lead==cue['onset_sample']
            row.update(kind='edited take',take=e.take,authored_offset_ms=e.offset)
        else:
            before=e.music_beat+(score.REMOVE if e.music_beat>=score.OUT_BEAT else 0)
            assert before==cue['source_beat']
            center=round(before*score.B*RATE)
            lead=round(.06*RATE)
            take=original[center-lead:center+round(.17*RATE)]
            row.update(kind='recording beat grid',source_beat=before)
        row.update(stage.find_hit(program,take,e.frame/60,lead/RATE,search=.085))
        result.append(row)
    return result

def check(movie,code='rough',*,native=False,listen=False):
    guard.budget(ROOT)
    info=probe(movie)
    video=next(s for s in info['streams'] if s['codec_type']=='video')
    if native:assert (video['width'],video['height'])==(1920,1080)
    program=aac(movie)
    metrics=level(movie,program)
    matches=match(program)
    stats=dict(Counter(r['evidence'] for r in matches))
    output={'name':code,'utc':reel.stamp(),'bytes':movie.stat().st_size,'sha256':digest(movie),'metrics':metrics,'source_checks':stats,'stream':info}
    dump(PROOF/f'{code}-analysis.json',output)
    dump(PROOF/f'{code}-matches.json',matches)
    if listen:sf.write(BUILD/f'{code}-decoded.wav',program[:RATE*45],RATE,subtype='PCM_24')
    print(output['sha256'],output['bytes'],flush=True)
    print(metrics,flush=True)
    print(stats,flush=True)
    for m in matches:
        if m['evidence']!='match' or abs(m['delay_ms'])>9:print(m)
    if native:
        assert -15<=metrics['ebu_integrated_LUFS']<=-14 and -15<=metrics['integrated_LUFS']<=-14,metrics
        assert metrics['ebu_peak_dbTP']<=-1.2 and metrics['peak_dbTP']<=-1.2,metrics
    return output,matches

if __name__=='__main__':
    name=(sys.argv[1:] or ['rough'])[0]
    movie=FINAL if name=='final' else PROOF/(name+'.mp4')
    output,results=check(movie,name,native=name=='final',listen=True)
    if name=='final':dump(ROOT/'matches.json',results)

