from common import *
import subprocess as sp
def run():
 guard.budget(proj)
 for kind in sys.argv[1:]:
  if kind=='film':
   sp.run([sys.executable,'-c','import film; film.generate()'],cwd=src,check=True)
  elif kind=='matches-preview':
   sp.run([sys.executable,str(src/'matches.py'),'--test'],cwd=src,check=True)
  else:
   sp.run([sys.executable,str(src/(kind+'.py'))],cwd=src,check=True)
   if kind=='release':
    sp.run([sys.executable,str(src/'audio.py')],cwd=src,check=True)
    sp.run([sys.executable,str(src/'matches.py'),'--test'],cwd=src,check=True)
if __name__=='__main__':run()
