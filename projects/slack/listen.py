"""Acoustic and synchronization checks on the master actually heard.

The direct public comparison never subtracts the music. A deliberately
separate stem-subtraction test helps investigate a possible weak match.
Analysis uses the edited, panned and rate-converted take as its template.
"""
from score import *
import os
import re
from collections import Counter

HOME=Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))
DEFAULT_TOOLS=Path(os.environ.get('CINETIC_SCRIPTS',HOME/'skills'/'cinetic-studio'/'scripts'))

def encode_audio(source,target):
    subprocess.run(['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1',
            '-i',str(source),'-t','45','-map','0:a:0','-c:a','aac','-b:a','256k',
            '-ar','48000','-ac','2','-threads','1','-movflags','+faststart',
            '-y',str(target)],check=True)
    return target

def stream(source):
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1',
      '-filter_threads','1','-i',str(source),'-map','0:a:0','-ar',str(SR),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2).copy()

def voice_and_program(name):
    ledger=json.loads((D/'cache'/(name+'-ledger.json')).read_text('utf-8'))
    q=work(ledger['voices'],ledger.get('tail',0))
    truth=q.ordered()
    events=ledger['events']
    assert len(truth)==len(events),'score has new cues, refresh the mix'
    for e,r in zip(truth,events):
        assert pcmhash(e.pcm)==r['pcm_sha256'],f'Changed sound at {e.frame}'
        assert r['attacks_on_sample']==e.frame*STEP
        assert e.start+onset(e.pcm)==e.frame*STEP
    return q,ledger

def dump(path,fields):
    path.write_text(json.dumps(fields,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def loud_sections(y):
    # Not a substitute for BS.1770. These equal-length sections show
    # moments where the instrumental arrangement changes its dynamics.
    mono_program=np.mean(y,axis=1)
    def row(x):return np.asarray(x).reshape(-1,SR)
    def rms(x):return np.sqrt(np.mean(x.astype('float64')**2,axis=1))
    value=db_amp(rms(row(mono_program)))
    left,right=[rms(row(y[:,i])) for i in [0,1]]
    weighted=np.stack([filt(y[:,i],(284.,9200.)) for i in (0,1)],axis=1)
    presence=db_amp(rms(row(mono(weighted))))
    return dict(mono_db=np.round(value,2).tolist(),mono_presence_db=np.round(presence,2).tolist(),
                lr_correlation=float(np.corrcoef(y.T)[0,1]),
                lr_balance_db=np.round(db_amp(left/right),2).tolist())

def check(source,name='score',tools=DEFAULT_TOOLS,final=False):
    guard.budget(D,10)
    if not tools.exists():raise FileNotFoundError(f'Provide --tools with a path to the Cinetic scripts folder')
    sys.path.insert(0,str(tools))
    from stage import find_hit
    q,ledger=voice_and_program(name)
    x=stream(source)
    assert COUNT<=len(x)<COUNT+1024,len(x)
    n=len(x);x=x[:COUNT]
    pre,_=sf.read(D/'cache'/(name+'.wav'),dtype='float32')
    report=dict(decoded_frames=n,timeline=COUNT,padding=n-COUNT,
                lufs=integrated(x),dbtp=fstr(db_amp(oversampled(x).max())),
                input_pcm_sha256=ledger['hash'],stream_sha256=digest(source.read_bytes()),
                tail_60ms_peak_db=fstr(db_amp(abs(x[-ms(60):]).max())),
                head_10ms_peak_db=fstr(db_amp(abs(x[:ms(10)]).max())),
                sections=loud_sections(x))
    # Keep stem assistance distinct from the direct location in the AAC mix.
    # This includes the codec residual and imperfect gain reduction.
    estimate=(x-pre)+q.sum()*db(ledger['mix']['applied_gain'])
    sum_mono=np.repeat(mono(x)[:,None],2,axis=1)
    direct=[];details=[]
    for e in q.ordered():
        at=e.frame/FPS
        marker=(e.frame*STEP-e.start)/SR
        d=find_hit(x,e.pcm,at,marker)
        m=find_hit(sum_mono,pan(mono(e.pcm)),at,marker)
        r=find_hit(estimate,e.pcm,at,marker)
        candidate=e.tag();candidate.update(d)
        candidate.pop('next_peak')
        direct.append(candidate)
        details.append(dict(**e.tag(),direct=d,mono=m,stem_comparison=r))
    report['measurements']=details
    report['direct_status']=dict(Counter(e['evidence'] for e in direct))
    report['direct_matches_above_one_frame']=[e for e in direct if e['evidence']=='match' and abs(e['delay_ms'])>1000/FPS]
    report['corroborating_stem_status']=dict(Counter(e['stem_comparison']['evidence'] for e in details))
    print(source.name,'LUFS',round(report['lufs'],3),'dBTP',round(report['dbtp'],3),'last 60 ms',report['tail_60ms_peak_db'],flush=True)
    print('mono energy',np.round(report['sections']['mono_db']).astype('i').tolist(),flush=True)
    print(report['direct_status'],report['corroborating_stem_status'],flush=True)
    print('Possible misses',[(e['frame'],e['evidence'],e['delay_ms'],e['correlation'])
            for e in direct if e['evidence']!='match' or abs(e['delay_ms'])>3.],flush=True)
    print('mono match',sum(e['mono']['evidence']=='match' for e in details),
          round(report['sections']['lr_correlation'],4),flush=True)
    if final:
        assert source.name=='final.mp4'
        assert -15<=report['lufs']<=-14 and report['dbtp']<=-1.2
        dump(D/'matches.json',direct)
        dump(D/'reports'/'sound.json',report)
    else:
        dump(D/'cache'/(name+'-hearing.json'),report)
    return report

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--name',default='score')
    ap.add_argument('--tools',type=Path,default=DEFAULT_TOOLS)
    ap.add_argument('--final',action='store_true')
    a=ap.parse_args()
    if a.final:path=D/'final.mp4'
    else:
        wav=D/'cache'/(a.name+'.wav')
        path=encode_audio(wav,wav.with_suffix('.m4a'))
    check(path,a.name,a.tools,a.final)
