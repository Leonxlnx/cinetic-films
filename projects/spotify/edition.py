"""Native 60 Hz render chapters, cache integrity and lossless picture assembly.

Call rebuild.py from the project root to run these operations through the queue.
"""
from common import *
import subprocess as sp
from render import Budget,render,digest,count
import listening,recap
ROOT=H.parents[1]
CACHE=H/'cache'/'native'
# The close sleeve, the two-lane aperture and the last moving background get
# their own resumable fragments. Every fragment uses real native camera samples.
TIMES=(0,294,531,732,900,1209,1631,1856,1913,2067,2250,2556,2700)
NAMES=('search','pool','library','title','order','editor','lanes','aperture','waterline','save','arena','mark')
GROUPS=((0,1),(2,3),(4,5,6),(7,8,9),(10,11))
CRF=(13.2,13.8,13.2,13.8,13.2,13.2,13.1,13.3,13.3,13.2,13.6,12.5)
VISUAL_DEPS=('launch splice','launch swell route splice','route launch splice','route basin splice','route splice','route splice','splice',
             'splice swell','splice swell','end splice route launch','end route launch splice swell','end')
MP4_TITLE='Night Swim'
def utc():
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def verify_sources():
    items=json.loads((H/'reference/files.json').read_text())
    for name in ['media/DMSans.ttf','media/OFL.txt','media/logo.png','media/mark.png']:
        if digest(H/name)!=items[name]['sha256']:raise ValueError('Asset changed',name)
    for name in ('kv-pool.mp3','kv-arena.mp3','2650.wav','1446.wav','3428.wav','1529.wav'):
        p=H/'recordings'/name
        m=json.loads(p.with_suffix('.json').read_text())
        if digest(p)!=m['sha256']:raise ValueError('Recording changed',name)
def assets():
    """Rebuild only the original images. Official marks and licensed sound stay untouched."""
    import art,coast,sleeves
    guard.budget(H,11)
    verify_sources()
    before={p.name:digest(p) for p in (H/'media').glob('*') if p.is_file()}
    art.draw(3072)
    sleeves.swim_cover()
    for name,fn,n in [('jam',sleeves.jam,740),('breath',sleeves.breath,740),('rain',sleeves.rain,540),
                      ('city',sleeves.city,540),('sun',sleeves.sun,540)]:sleeves.paint(name,fn,n)
    coast.prepare()
    after={p.name:digest(p) for p in (H/'media').glob('*') if p.is_file()}
    changed=[name for name,sha in after.items() if before.get(name)!=sha]
    print('Painted all study assets. Different since prior build',changed,flush=True)
    (H/'review/assets.receipt.json').write_text(json.dumps(dict(files=after,changed=changed),indent=2))
def score_signature():
    files=['music.py','listening.py','recap.py','media/waves.json']
    return {p:digest(H/p) for p in files}
def score():
    verify_sources()
    guard.budget(H,11)
    listening.waveform_data()
    a=listening.output('mix',quick=False)
    levels=listening.loud(a)
    sheet=recap.sheet()
    print('PCM',levels,'cues',len(sheet),flush=True)
    (H/'review/mix.receipt.json').write_text(json.dumps(dict(sha256=digest(H/'review/mix.wav'),sources=score_signature(),levels=levels,cues=len(sheet)),indent=2))
@lru_cache(maxsize=1)
def inputs():
    files=list(H.glob('media/*'))
    files.extend([H/'cache/coast0.npz',H/'cache/coast1.npz',ROOT/'cinetic-studio/scripts/lettering.py'])
    return {str(k.relative_to(ROOT)):digest(k) for k in sorted(files) if k.is_file()}
def signature(i):
    names=('common ui screens picture render art '+VISUAL_DEPS[i]).split()
    dependency={x:digest(H/(x+'.py')) for x in sorted(set(names))}
    payload=dict(files=inputs(),code=dependency,crf=CRF[i],start=TIMES[i],end=TIMES[i+1])
    return hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
def fragment(i):return CACHE/f'{i:02}-{NAMES[i]}.mp4'
def receipt(i):
    p=fragment(i); manifest=p.with_suffix('.receipt.json')
    if not p.exists() or not manifest.exists():return None
    data=json.loads(manifest.read_text())
    if data.get('fingerprint')!=signature(i):return None
    if digest(p)!=data.get('sha256'):return None
    return data
def paint(i,force=False):
    if not 0<=i<len(NAMES):raise ValueError(i)
    guard.budget(H,11)
    if not force and receipt(i):
        print('Reusing',NAMES[i],flush=True)
        return
    sig=signature(i)
    p=fragment(i)
    then=utc()
    from journey import Monitor
    observation=Monitor(i,TIMES[i],TIMES[i+1])
    render('film',p,Budget(1920,'native'),TIMES[i],TIMES[i+1],None,CRF[i],'medium',observer=observation)
    observation.finish()
    manifest=p.with_suffix('.receipt.json')
    data=json.loads(manifest.read_text())
    data.update(utc_start=then,utc_stop=utc(),fingerprint=sig,crf=CRF[i])
    manifest.write_text(json.dumps(data,indent=2))
    print('Native fragment ready',i,NAMES[i],data['bytes'],flush=True)
def mux(parts,track,out,first=0):
    """Preserve native samples exactly. Encode the final stereo program once."""
    out.parent.mkdir(parents=True,exist_ok=True)
    rows=['ffconcat version 1.0']
    end=0
    for p in parts:
        streams=count(p)
        if len(streams)!=1 or streams[0]['codec_type']!='video':raise ValueError('Video-only part expected',p)
        n=int(streams[0]['nb_frames'])
        rows.extend([f"file '{p.as_posix()}'",f'duration {n/60:.9f}'])
        end+=n
    cue=out.with_suffix('.ffconcat')
    cue.write_text('\n'.join(rows)+'\n',encoding='utf-8')
    comment=(H/'public.txt').read_text(encoding='utf-8').strip()
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-threads','1','-filter_threads','1',
         '-f','concat','-safe','0','-i',str(cue),'-ss',f'{first/60:.9f}','-t',f'{end/60:.9f}','-i',str(track),
         '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','288k','-ac','2','-ar','48000',
         '-metadata','title='+MP4_TITLE,'-metadata','album=Independent motion study',
         '-metadata','composer=KV','-metadata','comment='+comment,'-movflags','+faststart',str(out)]
    sp.run(cmd,check=True)
    return end
def assemble():
    import verify_master
    guard.budget(H,11)
    verify_sources()
    mix_receipt=json.loads((H/'review/mix.receipt.json').read_text())
    if mix_receipt.get('sources')!=score_signature() or mix_receipt.get('sha256')!=digest(H/'review/mix.wav'):
        raise RuntimeError('Refresh the soundtrack with rebuild.py audio before assembling')
    parts=[]
    records=[]
    for i in range(len(NAMES)):
        m=receipt(i)
        if not m:raise RuntimeError('Stale or missing native fragment',NAMES[i])
        parts.append(fragment(i));records.append(m)
    dest=CACHE/'picture-and-sound.mp4'
    n=mux(parts,H/'review/mix.wav',dest)
    if n!=2700:raise ValueError('Unexpected frame count',n)
    import native_details
    assembly=native_details.compare_assembly(dest,parts)
    assembly['temporal_samples']=sum(r['temporal_samples'] for r in records)
    assembly['movie_sha256']=digest(dest)
    (H/'review/assembly-check.json').write_text(json.dumps(assembly,indent=2))
    checked=verify_master.audit(dest)
    dest.replace(H/'final.mp4')
    (H/'review/native-record.json').write_text(json.dumps(records,indent=2))
    print('Master',checked['bytes'],checked['sha256'],checked['meter'],flush=True)
def main():
    (H/'review').mkdir(exist_ok=True)
    CACHE.mkdir(exist_ok=True,parents=True)
    action=sys.argv[1]
    force='--force' in sys.argv
    if action=='sources':verify_sources()
    elif action=='assets':assets()
    elif action=='audio':score()
    elif action=='group':
        ids=GROUPS[int(sys.argv[2])]
        for i in ids:paint(i,force)
    elif action=='fragment':paint(int(sys.argv[2]),force)
    elif action=='assemble':assemble()
    elif action=='audit':
        import verify_master
        verify_master.audit(H/'final.mp4')
    else:raise ValueError(action)
if __name__=='__main__':main()
