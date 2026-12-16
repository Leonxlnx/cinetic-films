"""Short selected native-speed passages. Inspect without rendering the entire cut."""
import sys,json,argparse
from pathlib import Path
from master import call,prove,ROOT
from render import encode
from time import perf_counter
CASES={
    'wheel':[(55,109),(1800,1909)],
    'transmission':[(0,55),(218,327)],
    'dynamics':[(0,55),(218,327),(1838,1926)],
    'numbers':[(436,502),(520,580),(615,668)],
    'map':[(695,766),(891,933),(965,1044)],
    'bridges':[(694,748),(969,1047),(1290,1390)],
    'flight':[(1300,1390),(1470,1530),(1608,1654)],
    'rise':[(1909,1980),(2065,2136),(2200,2282)],
    'surface':[(109,167),(327,406),(2332,2360),(2428,2490)]
}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('case',choices=CASES)
    p.add_argument('--key',default='v3')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--shutter',type=float,default=152.)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--proof',action='store_true')
    o=p.parse_args()
    o.fps=60
    o.first=0
    o.last=None
    o.segments=CASES[o.case]
    count=sum(end-start for start,end in o.segments)
    o.out=ROOT/'review'/f'{o.key}-{o.case}-{o.width}-{o.samples}.mp4'
    t=perf_counter()
    encode(o)
    elapsed=perf_counter()-t
    data=prove(o.out,count,o.width)
    data.update(segments=o.segments,elapsed_s=round(elapsed,3),rate=round(count/elapsed,3))
    o.out.with_suffix('.json').write_text(json.dumps(data,indent=2),'utf8')
    print(o.out.name,data['rate'],'fps incl. setup',flush=True)
    if o.case=='bridges' and o.width==1920:
        call(sys.executable,'-u',ROOT/'bridge_check.py','--key',o.key,'--samples',o.samples)
    if o.proof:
        call(sys.executable,ROOT.parent.parent/'cinetic-studio'/'scripts'/'review.py',o.out,'--fps',60,
            '--size',f'{o.width}x{o.width*9//16}','--silent','--auto','--radius','5','--frame','17','36','65','116','143',
            '--out',o.out.with_suffix(''))
