"""Serial native comparisons followed by a fresh source rehearsal."""
from pathlib import Path
import sys,subprocess as sp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from paths import ROOT
def run(file,*args):
    print('Check',file,flush=True)
    job=sp.run([sys.executable,str(ROOT/file),*args],cwd=ROOT)
    if job.returncode:failed.append(file)
if __name__=='__main__':
    failed=[]
    run('tests/registration.py')
    run('tests/equivalence.py')
    run('tests/letterpress.py')
    run('tests/joins.py','-w','1920','-q','1','-n','6','--name','registered',
        '--project','-b','24','36','52')
    run('tests/lens3.py')
    run('tests/rebuild.py','--refresh')
    run('tests/midi.py')
    run('tests/fourbars.py')
    run('poster.py','--movie','cache/wave3.mp4','--choices')
    if failed:raise RuntimeError('Review failed parts '+str(failed))

