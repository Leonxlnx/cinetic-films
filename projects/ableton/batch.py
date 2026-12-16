"""Group short approved master pieces in one shared queue ticket.
Reuse each verified receipt. Stop at a boundary if the next piece is
unlikely to fit. Re-running the same command picks up the remaining work.
"""
import argparse,subprocess as sp,sys,time,re
import master
from master import ROOT

# Active seconds under load, derived from the native tests in this project.
FORECAST={1:170,2:655,3:996,4:419,5:364,6:623,7:438,8:272,9:474,10:356}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('pieces',nargs='+',type=int,choices=sorted(FORECAST))
    parser.add_argument('--version',default='master')
    parser.add_argument('--minutes',type=float,default=22.)
    checks=parser.add_mutually_exclusive_group()
    checks.add_argument('--rehearse',action='store_true',help='First run the source and detail tests')
    checks.add_argument('--refresh',action='store_true',help='First rebuild score, MIDI and cues, then rehearse recovery')
    a=parser.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',a.version):parser.error('Use a short version identifier')
    if not 1.<=a.minutes<=25.:parser.error('Use an active budget between 1 and 25 minutes')
    folder=ROOT/'cache'/a.version
    start=time.monotonic()
    work=False
    status=0
    if a.rehearse or a.refresh:
        script=['rehearse.py'] if a.rehearse else ['rebuild.py','--refresh']
        check=sp.run([sys.executable,str(ROOT/'tests'/script[0]),*script[1:]],cwd=ROOT)
        status=check.returncode
        if a.refresh and not status:
            checks=[['cycle.py']]
            if all(master.names(folder,i)[1].is_file() for i in (5,6)) and a.version=='master':
                checks.append(['dynamics.py','--pieces','--tag','pieces'])
            for file,*args in checks:
                test=sp.run([sys.executable,str(ROOT/'tests'/file),*args],cwd=ROOT)
                status=status or test.returncode
        work=True
    time_ratio=1.
    for index,i in enumerate(a.pieces):
        path,receipt=master.names(folder,i)
        if path.is_file() and receipt.is_file():
            master.checked_piece(folder,i,master.signature(i))
            print(f'Piece {i} is already verified.',flush=True)
            continue
        elapsed=time.monotonic()-start
        reserve=time_ratio*FORECAST[i]
        if work and elapsed+reserve>a.minutes*60.:
            print(f'Checkpoint after {elapsed:.1f} s. Next pieces',*a.pieces[index:],flush=True)
            break
        t=time.monotonic()
        command=[sys.executable,str(ROOT/'master.py'),'--version',a.version,'--part',str(i)]
        sp.run(command,check=True,cwd=ROOT)
        rec=master.checked_piece(folder,i,master.signature(i))
        seconds=time.monotonic()-t
        time_ratio=max(.93,min(1.95,seconds/FORECAST[i]))
        work=True
        print(f'Verified {i} in {seconds:.1f} s. Frames {rec["frames"]}',flush=True)
    sys.exit(status)

if __name__=='__main__':main()

