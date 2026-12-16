"""Measure isolated edited recordings in the delivered audio."""
from foley import *
SCRIPTS=Path(os.environ.get('CINETIC_SCRIPTS',Path(__file__).resolve().parents[2]/'cinetic-studio'/'scripts'))
sys.path.insert(0,str(SCRIPTS))
import stage

def probe(src,dest=None,detail=False):
    x=samples(str(Path(src).resolve()),HZ,2)
    assert len(x)>=N-64,(len(x),N)
    cues=json.loads((P/'cues.json').read_text(encoding='utf-8'))
    with np.load(DECK/'cue-takes.npz') as data:
        rows=[];report=[]
        for cue in cues:
            f=cue['frame'];ident='f'+str(f)
            clip=data[ident];k=data[ident+'_anchor'][0]
            m=stage.find_hit(x,clip,f/60,k/HZ)
            d=stage.contact(clip,k/HZ)
            info={**cue,**m}
            report.append({**info,'source_attack':d})
            rows.append({j:info[j] for j in ('frame','action','delay_ms','correlation','evidence')})
            if detail or m['evidence']!='match' or abs(m['delay_ms'])>1.5:
                print('%4d %5.3f %s %6.2f ms  isolated peak %+6.2f ms  %s' %
                     (f,m['correlation'],m['evidence'],m['delay_ms'],d['peak_ms'],cue['action']))
    if dest:Path(dest).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (DECK/(Path(src).stem+'-sync.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    success=[r for r in rows if r['evidence']=='match']
    drift=max((abs(r['delay_ms']) for r in success),default=None)
    print(len(success),'of',len(cues),'matched | max matched residual',drift,'ms',flush=True)
    return rows

if __name__=='__main__':
    args=sys.argv[1:]
    if not args:probe(MIXFILE,detail=True)
    for name in args:
        file=P/name
        if name=='final.mp4':out=P/'matches.json'
        else:out=DECK/(file.stem+'-matches.json')
        probe(file,out,True)

