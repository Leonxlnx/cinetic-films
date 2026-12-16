"""Preserve the director-approved first edition before replacing its middle insert."""
from pathlib import Path
import sys, shutil, hashlib, json
project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project.parent))
import guard
guard.gentle()
guard.budget(project,10)
archive=project/'earlier'
def sha(p):
 with p.open('rb') as src:
  h=hashlib.sha256()
  while block:=src.read(1024*1024):h.update(block)
  return h.hexdigest()
expected={'final.mp4':'c936de92995f9326ad38dc09f029edb9e4f971a807c30d4f0755582f356f09d3',
 'poster.jpg':'a8c98c03a887cec2c4a778d4980a1296f2b47038933a2f02f428b5ce0fc30070',
 'proof/preview.mp4':'76afc44b058386f77acaa7cad40edd058c01a80da59628122e3044635551f495',
 'output/score.m4a':'8c3ddb515a5bc6198d44ea099df6f2656981c32de87a0b4aa5cd7164e1eb41bf',
 'src/triage.py':'b6b2cd13bbe7959562da1daad28531155fab9faa3dc72d024dd6dcd6076b1c03',
 'edit.json':'e22f2f5fc270992e2b48c88d8b96919f4e09a8c650355208caae2cabc966008f',
 'public.txt':'c424cce6005cc255b7fa89a67de4bf7e847f4d46cafe3b797b278840a1b33cfd',
 'credits.md':'4e658857611efdac70831422adb9047cd2fbb33c0642bda76c92d44a25123db9'}
for k,s in expected.items():assert sha(project/k)==s,k
manifest={}
size=0
for original in sorted(project.rglob('*')):
 rel=original.relative_to(project)
 if rel.parts[0] in ('earlier','experiment'):continue
 assert not original.is_symlink()
 target=archive/rel
 if original.is_dir():target.mkdir(exist_ok=True,parents=True);continue
 if len(manifest)%30==0:guard.budget(project,10)
 target.parent.mkdir(exist_ok=True,parents=True)
 if not target.exists():shutil.copy2(original,target)
 signature=sha(original)
 assert sha(target)==signature,str(rel)
 manifest[rel.as_posix()]=signature
 size+=target.stat().st_size
(archive/'archive.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(len(manifest),'files',size,'bytes verified',manifest['final.mp4'])

