"""Verify the assembled film, then use any remaining ticket time for recovery."""
from inputs import ROOT,V,C,digest,budget
from receipt import jsonread
from types import SimpleNamespace
import subprocess,sys,argparse,time

def prints(key):
    """Reuse the interpreter for the short decoded checks on one assembled film."""
    import ledger,contacts,actioncheck,smalltype,punctuation,choices,triptych
    ledger.make(key)
    contacts.inspect(key)
    actioncheck.audit(SimpleNamespace(cues=key))
    smalltype.inspect(SimpleNamespace(movie=key,width=(390,360,320)))
    punctuation.panel(SimpleNamespace(key=key,movie=True))
    choices.print_sheet(key)
    triptych.study(key)

def check(o):
    key='master-'+o.key
    path=V/(key+'.json')
    receipt=jsonread(path)
    if digest(path.with_suffix('.mp4'))!=receipt['movie']['sha256']:
        raise ValueError('The current MP4 differs from its receipt.')
    if o.sheets_only:
        prints(key)
        return
    started=time.perf_counter()
    def task(script,*args):
        budget(ROOT)
        return subprocess.run([sys.executable,'-u',str(ROOT/script),*args],cwd=ROOT).returncode
    result=task('verify.py','--key',o.key)
    elapsed=time.perf_counter()-started
    if elapsed>o.seconds-126:
        print('Recovery deferred to a separate ticket.',flush=True)
    else:
        take=o.take
        folder=C/('recovery-'+take)
        if folder.exists():
            raise FileExistsError('Choose a fresh recovery take before running again.')
        recovery=task('recover.py','--key',key,'--take',take)
        result=result or recovery
    if o.sheets:
        if time.perf_counter()-started<o.seconds-115:
            prints(key)
        else:
            print('Decoded contact sheets deferred. Use --sheets-only.',flush=True)
    print('Checks ran for',round(time.perf_counter()-started,2),'seconds.',flush=True)
    raise SystemExit(result)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='a')
    p.add_argument('--seconds',type=int,default=705)
    p.add_argument('--take',default='one')
    p.add_argument('--sheets',action='store_true')
    p.add_argument('--sheets-only',action='store_true')
    check(p.parse_args())

