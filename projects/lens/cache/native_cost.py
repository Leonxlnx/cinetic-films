"""One representative final-quality sample from each performance range."""
from pathlib import Path
import sys,time,json,hashlib
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from expose import Stage,frame,Image
INDEX=[1,22,32,55,67,109,169,218,237,295,349,413,487,517,561,608,673,721,758,883,925,967,1028,1072,
       1135,1193,1200,1231,1297,1347,1418,1463,1517,1525,1547,1595,1663,1710,1768,1797,1820,1826,1842,1912,1968,
       2037,2091,2153,2224,2307,2329,2384,2402,2429,2466,2526,2610,2675]
name=sys.argv[1]
target=D/'prev'/name
target.mkdir(exist_ok=True)
if len(sys.argv)>2:INDEX=list(map(int,sys.argv[2:]))
n=4
start=time.perf_counter()
s=Stage(1920,True)
book=[]
for i in INDEX:
    guard.budget(D)
    t0=time.perf_counter()
    x=frame(s,'travel',i,n,1)
    elapsed=time.perf_counter()-t0
    Image.fromarray(x).save(target/f'f{i:04}.png',compress_level=1)
    book.append(dict(index=i,elapsed=round(elapsed,4),shutter=n,sha256=hashlib.sha256(x.tobytes()).hexdigest()))
    print(i,round(elapsed,3),round(time.perf_counter()-start,1),guard.report(D),flush=True)
(target/'measure.json').write_text(json.dumps(book,indent=2),'utf8')
