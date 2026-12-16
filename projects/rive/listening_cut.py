"""Rebuild B from the selected drawing and the preserved, closed picture groups of A."""
from desk import *
import build,script,launch,witness
from dataclasses import dataclass

OLD=D/'earlier'
REFERENCE=OLD/'final.mp4'
SCORED=D/'experiment'/'B-listening.mp4'
INITIAL='c4a963ce9a96df7abd950afb76e97b8d28feac9160e91030f9b5e6fb6feebcfb'
FIRST=2362
NEXT=2491
TRIAL_START=2295
PART=build.Job('answer',1080,14.4,'native',FIRST,NEXT)
WHOLE=build.get_job('final')

@dataclass(frozen=True)
class Candidate(build.Job):
    @property
    def cache(self):return P/'listening-picture.mp4'

def frozen():
    assert sha(REFERENCE)==INITIAL
    subprocess.run([sys.executable,'-B',OLD/'rebuild.py','--verify-only'],check=True)
    records=read(OLD/'notes/manifest.json')['files']
    for name in ('poster.jpg','cues.json','matches.json','credits.md','public.txt'):
        assert sha(D/name)==records[name]['sha256'],name
    assert sha(M/'master.m4a')==sha(OLD/'audio/master.m4a')
    assert sha(M/'feeds-A.npy')==sha(OLD/'audio/feeds-A.npy')
    return records
def packets(path,kind='v'):
    """Compressed packet contents and presentation, including audio priming."""
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams',kind+':0',
        '-show_packets','-show_entries','packet=pts,dts,duration,flags,data_hash',
        '-show_data_hash','SHA256','-of','json',path]))
    return [(int(v['pts']),int(v['dts']),int(v['duration']),v['flags'],v['data_hash']) for v in data['packets']]
def headers(path):
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_streams','-show_entries','stream=extradata_hash','-show_data_hash','SHA256','-of','json',path]))
    return stream['streams'][0]['extradata_hash']
def decode(path):
    """Hash the unconverted 8-bit 4:2:0 frames, in presentation order."""
    out=ff(['-xerror','-err_detect','explode','-i',path,'-map','0:v:0','-an','-threads','1',
            '-fps_mode','passthrough','-f','framemd5','pipe:1'],stdout=subprocess.PIPE).stdout
    return [v.split(',')[-1].strip() for v in out.decode('ascii').splitlines() if v and not v.startswith('#')]
def audio_digest(path):
    raw=ff(['-xerror','-err_detect','explode','-i',path,'-map','0:a:0','-vn',
          '-af','atrim=end_sample=2160000','-c:a','pcm_f32le','-f','f32le','pipe:1'],stdout=subprocess.PIPE).stdout
    assert len(raw)==2160000*2*4
    return hashlib.sha256(raw).hexdigest()
def retained(label,start,stop):
    dest=P/('retained-'+label+'.mp4')
    ff(['-ss',f'{start/60:.6f}','-i',REFERENCE,'-map','0:v:0','-an','-c:v','copy',
        '-frames:v',str(stop-start),*build.TAG,*build.MOVE,dest])
    assert len(packets(dest))==stop-start
    return dest
def assemble(candidate):
    """Keep the original H.264 length-prefixed payloads, including all keyframes."""
    sections=[(retained('opening',0,FIRST),FIRST),(PART.cache,NEXT-FIRST),
              (retained('title',NEXT,2700),2700-NEXT)]
    header=headers(REFERENCE)
    assert all(headers(p)==header for p,n in sections)
    cuts=P/'listening.ffconcat'
    cuts.write_text('ffconcat version 1.0\n'+''.join(
        "file '"+p.name+"'\n"+f'duration {n/60:.9f}\n' for p,n in sections),encoding='ascii')
    ff(['-f','concat','-safe','1','-auto_convert','0','-i',cuts,'-an','-map','0:v:0','-c:v','copy',
        *build.TAG,*build.MOVE,candidate.cache])
    build.verify_cache(candidate,candidate.cache)
    pending=P/'listening-native.mp4'
    build.join(candidate,pending)
    return pending
def compare(path):
    print('Checking H.264 samples, presentation and full AAC stream.',flush=True)
    old=packets(REFERENCE)
    new=packets(path)
    assert len(old)==len(new)==2700
    assert headers(REFERENCE)==headers(path)
    # B-frame ordering may differ within the newly encoded interval.
    assert sorted(v[0] for v in old)==sorted(v[0] for v in new)
    assert [v[1:3] for v in old]==[v[1:3] for v in new]
    assert [v[0] for v in old if 'K' in v[3]]==[v[0] for v in new if 'K' in v[3]]
    outside=[(a,b) for a,b in zip(old,new,strict=True) if not FIRST<=a[0]/1000<NEXT]
    different=[a[0]//1000 for a,b in outside if a!=b]
    assert not different,different
    aurals=packets(path,'a')
    assert aurals==packets(REFERENCE,'a')
    adigest=audio_digest(path)
    assert adigest==audio_digest(REFERENCE)
    print('Checking decoded native picture, complete A and B and scored excerpt.',flush=True)
    guard.budget(D,10)
    ab=decode(REFERENCE)
    cb=decode(path)
    assert len(ab)==len(cb)==2700
    assert ab[:FIRST]==cb[:FIRST] and ab[NEXT:]==cb[NEXT:]
    assert cb[TRIAL_START:]==decode(SCORED)
    assert sha(SCORED)==next(q['sha256'] for q in read(D/'experiment/receipts.json')['files'] if q['name']==SCORED.name)
    change=[i for i,(l,r) in enumerate(zip(ab,cb)) if l!=r]
    assert change and change[0]>=FIRST and change[-1]<NEXT
    return dict(earlier_sha256=INITIAL,master_sha256=sha(path),selected_excerpt_sha256=sha(SCORED),
          codec_headers_sha256=headers(path),same_packet_cadence=True,
          retained_picture_packets=len(outside),retained_decoded_frames=2700-len(change),
          changed_gops=[FIRST,NEXT],design_interval=[2364,2489],selected_matching_frames=2700-TRIAL_START,
          identical_audio_packets=len(aurals),identical_stereo_samples=2160000,
          audio_f32le_sha256=adigest,poster_sha256=sha(D/'poster.jpg'))
def adopt(candidate,pending,check,start):
    guard.budget(D,10)
    # Only switch the active files after both independent comparisons succeed.
    candidate.cache.replace(WHOLE.cache)
    pending.replace(D/'final.mp4')
    before=read(OLD/'notes/final-timings.json')
    combined=before[:FIRST]+read(N/'answer-timings.json')+before[NEXT:]
    assert len(combined)==2700
    save(N/'final-timings.json',combined)
    save(WHOLE.ticket,dict(created=start,ended=now(),digest=WHOLE.digest(),
         stream=sha(WHOLE.cache),frames=2700,retained_source=INITIAL,
         insert=read(PART.ticket),insert_range=[FIRST,NEXT],method='closed GOP replacement',
         timings='Original per-frame times outside the replacement and this build inside.'))
    save(N/'listening-conform.json',check)
    print('Adopted',sha(D/'final.mp4'),check,flush=True)
def editorial():
    plan=script.design()
    launch.metadata()
    def readings(plan):
        return [(b['line'],b['readable'],b['read_until']) for b in plan if b.get('line')]
    assert readings(plan)==readings(read(OLD/'edit.json'))
    result=subprocess.check_output([sys.executable,'-B',ROOT/'cinetic-studio/scripts/review.py','--plan',
         D/'edit.json','--fps','60','--seconds','45'],env={**os.environ,'PYTHONIOENCODING':'utf8'})
    layout=json.loads(result.decode('utf-8-sig'))
    assert layout['script']['clear_frames']==1912
    save(N/'check-plan.json',layout)
    print('Editorial checks',len(plan),len(readings(plan)),layout['questions'],flush=True)
def release():
    started=now()
    frozen()
    editorial()
    guard.budget(D,10)
    build.picture(PART,force='--new-answer' in sys.argv)
    candidate=Candidate('final',1080,14.4,'native')
    pending=assemble(candidate)
    check=compare(pending)
    adopt(candidate,pending,check,started)
    witness.review(WHOLE)
    frozen()
    receipt=read(N/'final-receipt.json')
    assert receipt['sha256']==check['master_sha256']
    assert all(t['maximum']==0 for t in receipt['picture']['seeking'])
    launch.launch()
    print('Native release and launch checks complete.',now(),sha(D/'final.mp4'),flush=True)
if __name__=='__main__':release()
