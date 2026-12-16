"""Check the archived A material or reproduce it in a separate work copy.

From the workspace root, use the same queue and environment as the main cut.
The archive is the input only. Never run the original build inside the archive.
"""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PROJECTS=ROOT.parent
sys.path.insert(0,str(PROJECTS))
import guard
guard.gentle()
import hashlib,json,shutil,runpy

A=ROOT/'earlier'
INDEX=ROOT/'work/earlier.json'
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check():
 index=json.loads(INDEX.read_text('utf-8'))
 guard.budget(ROOT,10)
 for name,expected in index['sha256'].items():
  original=A/name
  if not original.resolve().is_relative_to(A.resolve()):raise ValueError(name)
  assert sha(original)==expected,name
 assert len(index['sha256'])==index['files']
 print('Checked',index['files'],'files of the original cut.',flush=True)
 return index
def replay():
 index=check()
 work=ROOT/'work'
 dst=work/'replay-a'
 k=0
 while dst.exists():
  k+=1
  dst=work/f'replay-a-{k}'
 shutil.copytree(A,dst)
 # The source files keep their byte-identical hashes. Give these files the
 # same two workspace import locations they had at their original depth.
 scripts=PROJECTS.parent/'cinetic-studio/scripts'
 sys.path[:0]=[str(dst),str(PROJECTS),str(scripts)]
 target=dst/'native.py'
 sys.argv=[str(target)]
 runpy.run_path(str(target),run_name='__main__')
 replayed=sha(dst/'final.mp4')
 print('Reproduction',dst,replayed,flush=True)
 assert replayed==index['master']
if __name__=='__main__':
 if sys.argv[1:]==['--rebuild']:replay()
 elif not sys.argv[1:]:check()
 else:raise SystemExit('Use --rebuild to make a separate working copy.')

