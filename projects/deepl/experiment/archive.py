"""Take an immutable-by-convention file snapshot before integrating B."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import json,shutil,hashlib
from datetime import datetime,timezone

def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
dest=ROOT/'earlier'
manifest=ROOT/'work/earlier.json'
if dest.exists() or manifest.exists():raise FileExistsError('Archive already exists')
guard.budget(ROOT,10)
files=[p for p in ROOT.rglob('*') if p.is_file() and p.relative_to(ROOT).parts[0] not in ('experiment','earlier')]
assert all(p.resolve().is_relative_to(ROOT) and not p.is_symlink() for p in files)
expected='f71e9cd7c715c6ac1df22496605cbb147e25017794bce3743f29c8724c0fd3fb'
assert sha(ROOT/'final.mp4')==expected
dest.mkdir(exist_ok=False)
records={};total=0
for src in sorted(files):
 name=src.relative_to(ROOT)
 out=dest/name
 out.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(src,out)
 assert not out.samefile(src)
 h=sha(src);assert h==sha(out),str(name)
 records[name.as_posix()]=h
 total+=out.stat().st_size
receipt=json.loads((dest/'work/delivery.json').read_text('utf-8'))
inputs=json.loads((dest/'work/inputs.json').read_text('utf-8'))
for name,meta in (receipt['files']|inputs['assets']).items():
 assert records[name]==meta['sha256'],name
note=dict(archived=datetime.now(timezone.utc).isoformat(timespec='seconds'),version='A',
   files=len(files),bytes=total,approved_inputs=len(inputs['assets']),approved_delivery=len(receipt['files']),
   master=expected,sha256=records)
manifest.write_text(json.dumps(note,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(dest,'Original files',len(files),'Total bytes',total,'Verified',expected,flush=True)

