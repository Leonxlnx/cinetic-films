"""One serial queue ticket. Each phase writes its own recovery records."""
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
def run(script,*args):
    print("Begin",script,*args,flush=True)
    subprocess.run([sys.executable,'-B','-X','utf8',str(HERE/script),*args],check=True)
if __name__=='__main__':
    run('build.py','master')
    run('check.py')
