"""One-time source transition after the approved picture is completely baked.

The public input list omits the private audio reference locations. Preserve the
original render receipts and reuse only exact clips whose picture dependencies,
art, exposure controls and encoding commands all match the published sources.
"""
from pathlib import Path
import ast,sys,json,types,hashlib,shutil,os,argparse
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import master as old
old.guard.gentle()
if not __debug__:raise SystemExit('Run with assertions enabled.')
ready=D/'cache'/'handoff'
frozen=D/'cache'/'prod2'
history=D/'out'/'receipt-history.json'
def read(p):return json.loads(p.read_text('utf8'))
def save(p,obj):
    tmp=p.with_name(p.name+'.publishing')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n','utf8')
    os.replace(tmp,p)
def definitions(p):
    tree=ast.parse(p.read_text('utf8'))
    return {f.name:ast.dump(f) for f in tree.body if isinstance(f,ast.FunctionDef)}
def replacement():
    # Resolve relative imports and paths against the working project.
    n=types.ModuleType('published')
    n.__file__=str(D/'master.py')
    exec(compile((ready/'master.py').read_text('utf8'),str(ready/'master.py'),'exec'),vars(n))
    return n
def stage(commit=False):
    args=argparse.Namespace(width=1920,crf=14,samples=0,draft=False)
    m=read(history)
    if 'published' in m:
        print('Already promoted',m['published']['source_key']);return
    assert old.current_score()
    original=read(D/'manifest.json')
    public=read(ready/'manifest.json')
    assert old.hash_file(D/'manifest.json')==m['original_manifest_sha256']
    assert old.hash_file(ready/'manifest.json')==m['public_manifest_sha256']
    assert set(original['inputs'])==set(public['inputs'])
    assert original['visual_references']==public['visual_references']
    for name,value in public['inputs'].items():
        before=original['inputs'][name]
        assert value['sha256']==before['sha256']==old.hash_file(D/name),name
        if name.startswith('audio/'):
            assert 'url' not in value and 'page' not in value
            assert value['title']==before['title']
        else:assert value==before,name
    after=replacement()
    assert after.SOURCES==old.SOURCES and after.TAKES==old.TAKES
    before=definitions(D/'master.py')
    following=definitions(ready/'master.py')
    for key in ('boundary','queued','confirm','inspect','probe','schedule','render_turn'):
        assert before[key]==following[key],key
    picture={}
    for name in old.SOURCES:
        assert old.hash_file(frozen/name)==old.hash_file(D/name),name
        if name!='master.py':picture[name]=old.hash_file(D/name)
    picture['../ink.py']=old.hash_file(D.parent/'ink.py')
    assert picture['../ink.py']==old.hash_file(frozen/'ink.py')
    original_key=old.signature(args)
    assert original_key.startswith('d5aa62c921bb')
    original_directory=D/'out'/'batches'/f'master-{original_key[:12]}'
    hash_file=after.hash_file
    after.hash_file=lambda p:hash_file(ready/'master.py' if p==D/'master.py' else p)
    release_key=after.signature(args)
    after.hash_file=hash_file
    destination=D/'out'/'batches'/f'master-{release_key[:12]}'
    assert destination!=original_directory
    available=[]
    for i,name in enumerate(old.CHAPTERS):
        p=original_directory/f'{i+1:02d}-{name}.mp4'
        if not commit and not p.exists():continue
        assert old.confirm(p,original_key,i),name
        available.append((i,p))
    print('Checks passed for',len(available),'chapters. Public controller',release_key[:12],flush=True)
    if not commit:return
    result=read(original_directory/'result.json')
    assert result['code']==original_key
    assert result['sha256']==hash_file(D/'final.mp4')
    assert result['poster_sha256']==hash_file(D/'poster.jpg')
    assert result['sources']==old.score_inputs()
    assert len(available)==len(old.CHAPTERS)
    assert not destination.exists()
    destination.mkdir()
    for i,path in available:
        clip=destination/path.name
        assert result['clips'][path.name]==hash_file(path)
        # A hard link adds a name, not a second encoded copy. New renders use
        # os.replace, so replacing a clip cannot change its archived counterpart.
        clip.hardlink_to(path)
        log=read(path.with_suffix('.json'))
        log['rendered_with']=log['code']
        log['code']=release_key
        log['revalidated']='Identical render commands, visual inputs and encoded SHA-256. See receipt-history.json.'
        save(clip.with_suffix('.json'),log)
        assert after.confirm(clip,release_key,i)
    # No public download paths are retained for stock audio. Preserve the original
    # manifest checksum and a traceable bridge to the edited local-only controller.
    m['production']=dict(source_key=original_key,master=old.hash_file(D/'master.py'),receipts=result['sources'])
    for name in ('manifest.json','README.md','master.py'):
        tmp=D/(name+'.publishing')
        shutil.copyfile(ready/name,tmp)
        os.replace(tmp,D/name)
    assert after.signature(args)==release_key
    post=after.score_inputs()
    assert all(post[k]==result['sources'][k] for k in ('cues.json','out/mix.wav','score.py'))
    save(D/'out'/'score.json',post)
    assert after.current_score()
    m['published']=dict(source_key=release_key,master=after.hash_file(D/'master.py'),receipts=post)
    m['unchanged_visual_dependencies']=picture
    m['verified_clips']=result['clips']
    m['film']=result['sha256']
    save(history,m)
    print('Publication checksum and chapter continuity verified.',flush=True)
if __name__=='__main__':stage('--publish' in sys.argv)
