from source import *
sys.path.insert(0,str(ROOT.parent.parent/'cinetic-studio'/'scripts'))
import rhythm
from references import thumb
def scan(k,bpm=None,zero=None):
    rep=rhythm.analyze(ROOT/'music'/(k+'.mp3'),bpm=bpm,zero=zero)
    (ROOT/'refs'/(k+'.json')).write_text(json.dumps(rep,indent=2))
    rhythm.chart(rep,ROOT/'refs'/(k+'-timing.svg'),k)
    print(k,{a:b for a,b in rep.items() if a!='rows'})
    rs=rep['rows']
    for i in range(0,len(rs),16):
        rows=rs[i:i+16]
        print(i,round(rows[0]['source_s'],3),' '.join(str(s).rjust(3) for s in [round(sum(r[w] for r in rows)/len(rows)) for w in ['rms_db','bass_db_rel','rise_ms']]), ''.join('!Xx-.. '[max(0,min(6,6-round(5*r['attack'])))] for r in rows))
    thumb(k+':0,15,29,55,72,86,'+str(int(rep['duration']-8)))
if __name__=='__main__':
    for k in sys.argv[1:]:
        name,*values=k.split(':')
        scan(name,*(float(v) for v in values))

