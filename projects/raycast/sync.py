"""Independent per-take evidence against the decoded delivered stereo audio."""
from project import *
from mix import cut,score,RATE,decode,output_json
import json

def matcher():
    p=D.parents[1]/'cinetic-studio'/'scripts'
    assert (p/'stage.py').is_file(),p
    sys.path.insert(0,str(p))
    prev=sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode=True
        from stage import find_hit
    finally:
        sys.dont_write_bytecode=prev
        sys.path.remove(str(p))
    return find_hit

def verify(path,output=D/'matches.json',edition='main',report=D/'proof/foley-search.json'):
    actual=json.loads((D/'cues.json').read_bytes())
    all_cues=[q for q in score(edition) if q.witness]
    assert actual==[q.cue()for q in all_cues]
    find_hit=matcher()
    program=decode(path)
    detail=[]
    aux=[]
    public=[]
    for q in all_cues:
        mark=cut(q)
        # A turf recording includes two natural contacts. A fixed leading
        # window identifies the first sole and excludes the quieter second
        # contact. Apply the same rule to every instance of the source.
        source=mark.copy
        if q.library==1840:
            source=source[:mark.pre+round(.074*RATE/q.rate)]
        res=find_hit(program,source,q.frame/FPS,mark.pre/RATE,search=.085)
        if q.library==1840:
            from audit_hits import band_test
            whole=find_hit(program,mark.copy,q.frame/FPS,mark.pre/RATE,search=.085)
            bands=band_test(program,source,q.frame/FPS,mark.pre/RATE,find_hit)
            aux.append(dict(**q.cue(),tag=q.tag,first=dict(res),whole=whole,**bands))
            conflicts=[m for m in (whole,*bands.values()) if m['evidence']=='match'
                       and abs(m['delay_ms']-res['delay_ms'])>3.1]
            if res['evidence']=='match' and conflicts:
                # Supplementary signals may veto an inconsistent match.
                # They never change the lag or promote a weak reading.
                res['evidence']='ambiguous'
            res['whole']=whole
        detail.append(dict(**q.cue(),tag=q.tag,**res))
        hit=res['evidence']=='match'
        public.append(dict(**q.cue(),delay_ms=res['delay_ms']if hit else None,
                            correlation=res['correlation']if hit else None,evidence=res['evidence']))
    output_json(output,public)
    output_json(report,detail)
    if aux:output_json(report.with_name(report.stem+'-bands.json'),aux)
    valid=[q for q in public if q['evidence']=='match']
    drift=max([abs(q['delay_ms']) for q in valid]or[0])
    print('matched',len(valid),'of',len(public),'max delay',drift,'ms',flush=True)
    for result in detail:
        if result['evidence']!='match' or abs(result['delay_ms'])>3.1:print(result,flush=True)
    return public

if __name__=='__main__':verify(D/'final.mp4')
