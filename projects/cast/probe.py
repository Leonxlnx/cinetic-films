"""Per-call timing at a few still poses. The wrapper only records the elapsed
time spent inside each operation. Not used by the final renderer.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import time,json
from collections import defaultdict
from atlas import Sheet
from last import signature_film


class Tap:
    def __init__(self,canvas):
        self.target=canvas
        self.clock=defaultdict(list)

    def __getattr__(self,name):
        fn=getattr(self.target,name)
        def timed(*args,**kw):
            frame=sys._getframe(1)
            where=Path(frame.f_code.co_filename).stem+"."+frame.f_code.co_name
            if where.startswith("ink.") and frame.f_back:
                frame=frame.f_back
                where=Path(frame.f_code.co_filename).stem+"."+frame.f_code.co_name
            key=f"{where}:{frame.f_lineno} {name}"
            start=time.perf_counter_ns()
            res=fn(*args,**kw)
            self.clock[key].append((time.perf_counter_ns()-start)*1e-6)
            return res
        return timed


def probe(f,s):
    guard.budget(ROOT,10)
    c=Tap(s.start())
    a=time.perf_counter()
    signature_film(c,f,mode="leaflet")
    s.finish()
    cost=(time.perf_counter()-a)*1000
    d={k:(round(sum(v),3),len(v)) for k,v in c.clock.items()}
    ranked=sorted(d.items(),key=lambda z:-z[1][0])
    return {"pose":f,"elapsed_ms":round(cost,3),"canvas_ms":round(sum(v[0] for v in d.values()),3),"top":ranked[:10]}


def inspect(key="ops"):
    s=Sheet()
    records=[]
    signature_film(s.start(),147.8,mode="leaflet")
    signature_film(s.start(),562,mode="leaflet")
    for f in (90,403,410.6,933,1636,1872,1934,2258):
        data=probe(f,s)
        records.append(data)
        print(f,data["elapsed_ms"],data["canvas_ms"],*data["top"][:2],flush=True)
    (ROOT/"review"/(key+".json")).write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    if "new" in sys.argv:
        from proofplates import compact
        from aperture import proof
        compact("withdrawal",["pocket","arch","sheath","plain"],[1361,1364,1366,1368,1370,1373],
                proof,(226,0,1890,1064),269,focus=[1368])
    inspect("ops"+(sys.argv[1] if len(sys.argv)>1 else ""))
