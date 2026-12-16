from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import sequence,weave,music,proof
T=music.ORDER_IN
for k,name in enumerate(('sort-C','sort-B')):
    def show(s,t,jitter):
        weave.expose(s,t-T,jitter,k)
    sequence.show=show
    proof.proof(name,800,958,1190,3)
