"""Make a self-contained byte-for-byte checkpoint before integrating the chosen ending."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
sys.path.insert(0,str(EX.parent))
from desk import *
import shutil

def checkpoint():
    target=D/'earlier'
    assert target.resolve().parent==D and not target.exists()
    assert sha(D/'final.mp4')=='c4a963ce9a96df7abd950afb76e97b8d28feac9160e91030f9b5e6fb6feebcfb'
    origin=read(N/'manifest.json')
    assert all(sha(D/key)==row['sha256'] for key,row in origin['files'].items())
    sources=[f for f in D.rglob('*') if f.is_file() and not f.is_relative_to(EX)]
    assert not any(f.is_symlink() for f in sources)
    assert sum(p.stat().st_size for p in sources)<600*1024**2
    target.mkdir()
    table={}
    for i,p in enumerate(sources):
        if not i%105:guard.budget(D,10)
        rel=p.relative_to(D)
        dest=target/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,dest)
        assert sha(p)==sha(dest)
        table[rel.as_posix()]=sha(dest)
    save(target/'SNAPSHOT.json',dict(utc=now(),source='A',files=table))
    print(len(table),'verified files including source, proofs, caches and original',table['final.mp4'])
if __name__=='__main__':checkpoint()
