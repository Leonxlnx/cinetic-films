"""Cold rebuild and interrupted-render test on a temporary local copy.
All mismatch and truncation checks run on new test files in the local cache.
Run after acquire.py, mix.py, timings.py and pattern.py through the render queue.
"""
from pathlib import Path
import tempfile,sys,subprocess as sp,shutil,json,argparse,gc
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from master import ROOT,sha

def run(directory,script,*args):
    print('Run',script,*args,flush=True)
    sp.run([sys.executable,str(directory/script),*args],cwd=directory,check=True)
def perform(directory):
    run(directory,'pattern.py')
    run(directory,'mix.py')
    run(directory,'timings.py')

def digests(movie):
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','1','-filter_threads','1',
         '-i',str(movie),'-map','0:v:0','-an','-threads','1','-f','framemd5','-']
    text=sp.check_output(cmd).decode().splitlines()
    return [s.rsplit(',',1)[1].strip() for s in text if s and not s.startswith('#')]

def must_refuse(check):
    try:check()
    except (ValueError,FileNotFoundError):return True
    raise AssertionError('The test accepted a stale or missing file')

def exercise():
    marker=ROOT.parents[1]/'rebuild-copy.json'
    if not marker.is_file():raise RuntimeError('The test must run inside its disposable copy')
    expected=json.loads(marker.read_text(encoding='utf8'))
    if master.signature()!=expected['signature']:raise RuntimeError('The font or picture recipe changed on a fresh build')
    if sha(master.checked_score())!=expected['pcm']:raise RuntimeError('Newly generated PCM differs')
    results=dict(cold_picture=True,cold_pcm=True)
    master.CUTS=(0,3,6,9,12,15,18,21)
    master.PARAM.update(width=352,quality=0,samples=1)
    probe=ROOT/'cache'/'recovery'
    probe.mkdir(exist_ok=True)
    def render(i,force=False):
        master.render_one(probe,i,force)
        gc.collect()
    render(1);render(2)
    first,first_note=master.names(probe,1)
    second,second_note=master.names(probe,2)
    stamp=(first.stat().st_mtime_ns,first_note.stat().st_mtime_ns)
    # A terminated process left an incomplete pending movie for piece 3.
    (probe/'part03.pending.mp4').write_bytes(b'unfinished test picture')
    render(1)
    results['resume_preserved']=(first.stat().st_mtime_ns,first_note.stat().st_mtime_ns)==stamp
    signature=master.signature()
    verify=lambda k:master.checked_piece(probe,k,signature)
    results['missing_rejected']=must_refuse(lambda:verify(3))
    second.write_bytes(second.read_bytes()[:192])
    results['truncated_rejected']=must_refuse(lambda:verify(2))
    render(2,True)
    verify(2)
    for i in range(3,len(master.CUTS)):render(i)
    for source,key in [('editor.py','stale_picture_rejected'),('mix.py','stale_score_rejected')]:
        tmp=ROOT/source
        original=tmp.read_bytes()
        try:
            tmp.write_bytes(original+b'\n# local test difference\n')
            test=master.checked_score if source=='mix.py' else lambda:master.checked_piece(probe,1,master.signature())
            results[key]=must_refuse(test)
        finally:tmp.write_bytes(original)
    target=ROOT/'cache'/'test.mp4'
    master.assemble(probe,target)
    decoded=[]
    for i in range(1,len(master.CUTS)):
        decoded.extend(digests(master.names(probe,i)[0]))
    results['decoded_join']=digests(target)==decoded and len(decoded)==master.CUTS[-1]
    # Exercise a picture-only rebuild with a local input. Its assembly
    # should never attribute the original cue sheet to the separate audio.
    import wave
    alternate=ROOT/'cache'/'local-example.wav'
    with wave.open(str(alternate),'wb') as sound:
        sound.setnchannels(2);sound.setsampwidth(2);sound.setframerate(48000)
        sound.writeframes(bytes(master.CUTS[-1]*800*4))
    results['short_input_rejected']=must_refuse(lambda:master.local_score(alternate,master.CUTS[-1]+1))
    alt_mux=ROOT/'cache'/'alternative.mp4'
    master.assemble(probe,alt_mux,alternate)
    alt_record=json.loads((probe/'alternative.mux.json').read_text(encoding='utf8'))
    results['picture_only']=digests(alt_mux)==decoded and alt_record['recipe'] is None and alt_record['score']==sha(alternate)
    if not all(results.values()):raise AssertionError(results)
    results.update(frames=len(decoded),parts=7,pts_error=master.verify_pts(target,len(decoded)))
    (ROOT/'cache'/'result.json').write_text(json.dumps(results,indent=2),encoding='utf8')

def rehearsal():
    cache=ROOT/'cache'
    cache.mkdir(exist_ok=True)
    expected=dict(pcm=sha(master.checked_score()),signature=master.signature())
    with tempfile.TemporaryDirectory(prefix='recovery-',dir=cache) as tmp:
        base=Path(tmp).resolve()
        if not base.is_relative_to(cache):raise ValueError(base)
        root=base/'projects'/'ableton'
        for folder in (root,root/'assets',root/'refs',root/'tests',root.parent/'assets'):
            folder.mkdir(parents=True,exist_ok=True)
        for file in ROOT.glob('*.py'):shutil.copyfile(file,root/file.name)
        for item in ('reference.json','materials.json','refs/mark.svg','tests/rebuild.py'):
            shutil.copyfile(ROOT/item,root/item)
        for item in ('guard.py','ink.py','assets/Text.ttf','assets/Semibold.ttf'):
            shutil.copyfile(ROOT.parent/item,root.parent/item)
        shutil.copytree(ROOT/'source',root/'source')
        for asset in json.loads((ROOT/'materials.json').read_text(encoding='utf8')):
            shutil.copyfile(ROOT/'assets'/asset,root/'assets'/asset)
        (base/'rebuild-copy.json').write_text(json.dumps(expected),encoding='utf8')
        run(root,'acquire.py')
        perform(root)
        for name in ('One-hit.mid','contacts.json','cues.json','cache/score.wav',
                     'assets/Jost500.ttf','assets/Jost620.ttf','assets/Jost740.ttf'):
            if sha(ROOT/name)!=sha(root/name):raise RuntimeError('Cold rebuild changed '+name)
        run(root,'master.py','--list')
        run(root,'tests/rebuild.py','--child')
        result=json.loads((root/'cache'/'result.json').read_text(encoding='utf8'))
        result.update(expected)
        result['cold_midi']=result['cold_fonts']=result['cold_cues']=True
        (cache/'recovery.json').write_text(json.dumps(result,indent=2),encoding='utf8')
        print('Rebuild passed',json.dumps(result,indent=2),flush=True)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--child',action='store_true',help=argparse.SUPPRESS)
    args.add_argument('--refresh',action='store_true',help='First regenerate MIDI, score and cues in this project')
    p=args.parse_args()
    if p.child:exercise()
    else:
        if p.refresh:perform(ROOT)
        rehearsal()

