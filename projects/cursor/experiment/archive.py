"""Single-use archival job. Keep the approved edition available and runnable."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
sys.path.insert(0,str(EX.parent))
from media import *
import shutil

dest=P/'earlier'
original=dest/'original'
expected='a7435e9201290fb1913c287b7749ecf495c06e7ee2ffb4f5685be21f1d5d13d6'
def archive():
    gated()
    assert P==EX.parent and dest.parent==P and dest.name=='earlier'
    assert hashfile('final.mp4')==expected
    assert not dest.exists(),'The archive already exists.'
    entries=[]
    for src in sorted(P.iterdir()):
        if src in (dest,EX):continue
        if src.is_file():entries.append(src)
        else:entries.extend(p for p in sorted(src.rglob('*')) if p.is_file())
    for i,src in enumerate(entries):
        if i%100==0:pulse()
        out=dest/src.relative_to(P)
        assert not src.is_symlink() and src.resolve()==src
        out.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,out)
    print(pulse(),len(entries),'copied',flush=True)
    # Preserve exact copies of every path that needs adjusting at the new
    # depth. The actual picture, score and all rendering inputs stay intact.
    original.mkdir(parents=True)
    special=('README.md','common.py','outputs/master/handoff.json','proofs/script-check.json')
    for name in special:
        target=original/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(dest/name,target)
    initial=read(dest/'common.py')
    new=initial.replace('ROOT=P.parents[1]','ROOT=P.parents[2]').replace(
                            'sys.path.insert(1,str(P.parent))',"sys.path.insert(1,str(ROOT/'projects'))")
    (dest/'common.py').write_text(new,encoding='utf-8')
    guide=read(dest/'README.md').replace('projects/cursor/','projects/cursor/earlier/')
    guide=guide.replace('## The idea',"""## Earlier edition

This is the original approved edit from 03:10 UTC. Its media, narrative, source and caches are preserved here. Use the paths below from the shared workspace root. Only the project locator in common.py and the paths in this guide need adjustment at this depth. The original copies of these two files and the earlier handoff and review reports live under the original folder. archive.json records all source hashes and locations.

## The idea""")
    (dest/'README.md').write_text(guide,encoding='utf-8')
    smoke=command([sys.executable,'-B',dest/'build.py','inputs']).decode('utf-8',errors='replace')
    manifest=load(dest/'outputs/master/handoff.json')
    assert manifest['picture_source_hash'] in smoke and 'Make It Jump' in smoke
    print(pulse(),'input paths checked',flush=True)
    result=command([sys.executable,'-B',dest/'release.py','master'])
    status=json.loads(result)
    require(status['movie']==manifest['movie'] and status['picture_source_hash']==manifest['picture_source_hash'],'archive release')
    require(status['poster']==manifest['poster'],'poster changed')
    records=[]
    for i,src in enumerate(entries):
        name=src.relative_to(P).as_posix()
        if i%100==0:pulse()
        stored=original/name if name in special else dest/name
        assert hashfile(src)==hashfile(stored),name
        records.append(dict(path=name,preserved=stored.relative_to(dest).as_posix(),sha=hashfile(stored),bytes=src.stat().st_size))
    data=dict(time=now(),files=records,original_manifest=digest(original/'outputs/master/handoff.json'),
              adapted_manifest=digest(dest/'outputs/master/handoff.json'),build_inputs=smoke,
              total=sum(r['bytes'] for r in records),movie=status['movie'],poster=status['poster'])
    save(dest/'archive.json',data)
    print(pulse(),'archive complete',len(records),'files',data['total'],'bytes',data['movie'])
if __name__=='__main__':archive()
