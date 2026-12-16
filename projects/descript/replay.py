"""Inspect or rebuild the earlier native master without writing to the archive.

For a fresh replay, supply 'native' under projects/queue_run.py. With no
argument, check the frozen source, installed encoder and original master.
"""
from pathlib import Path
import sys,shutil,json,hashlib
HERE=Path(__file__).parent.resolve()
ARCHIVE=HERE/'earlier'
TARGET=HERE/'rebuilt'
REPO=HERE.parents[1]
TOOLS=[str(REPO/'projects'),str(REPO/'cinetic-studio'/'scripts')]
sys.path[:0]=TOOLS
import guard
guard.gentle()
guard.budget(HERE,10)

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def validate():
    path=ARCHIVE/'ARCHIVE.json'
    assert digest(path)=='d7ddc1bbe5f8d840eae8ebda6dabc51fd3de60e345a8f5edeac78e7e5c267937'
    files=json.loads(path.read_text('utf-8'))
    for i,(name,record) in enumerate(files.items()):
        if i%50==0:guard.budget(HERE,10)
        p=ARCHIVE/name
        assert p.resolve().is_relative_to(ARCHIVE)
        assert p.stat().st_size==record['bytes'] and digest(p)==record['sha256'],name
    return files

def stage(files):
    """Use a separate working copy. Keep the archived files read-only by convention."""
    from queue_run import snapshot
    assert ('descript','running') in [tuple(s[:2]) for s in snapshot()]
    assert TARGET.resolve().parent==HERE and not TARGET.is_symlink()
    TARGET.mkdir(exist_ok=True)
    for name in files:
        if name.startswith(('proof/','build/video-')) or name in ('final.mp4','poster.jpg','preview.mp4'):
            continue
        p=TARGET/name
        assert p.resolve().is_relative_to(TARGET)
        p.parent.mkdir(parents=True,exist_ok=True)
        if p.exists():
            assert digest(p)==files[name]['sha256'],name
        else:
            shutil.copy2(ARCHIVE/name,p)
    return TARGET

def boot(base):
    # The original context expects to find the shared queue and typesetter
    # one directory above its project. Keep the exact script bytes intact.
    sys.path[:0]=[str(base),*TOOLS]
    import common
    assert common.ROOT==base
    common.REPO=REPO
    sys.path[:0]=[str(base),*TOOLS]
    sys.path[:]=[p for p in sys.path if Path(p).resolve()!=HERE]
    import render,demo,film
    for m in (render,demo,film):assert Path(m.__file__).parent.resolve()==base
    return render

def main(fresh):
    files=validate()
    bound=stage(files) if fresh else ARCHIVE
    renderer=boot(bound)
    row=json.loads((ARCHIVE/'proof/native-production.json').read_text('utf-8'))
    assert renderer.hashes()==row['source']
    assert renderer.digest(renderer.MIX)==row['mix']
    assert row['sha256']==files['final.mp4']['sha256']
    print('Verified',len(files),'archived files, native source and encoder.',row['sha256'],flush=True)
    if fresh:
        renderer.run('native',force=True)
        actual=digest(TARGET/'final.mp4')
        assert actual==row['sha256'],(actual,row['sha256'])
        print('Replay matches the complete earlier master.',actual)

if __name__=='__main__':
    if sys.argv[1:] not in ([],['native']):raise SystemExit('Expected no argument or native.')
    main(sys.argv[1:]==['native'])

