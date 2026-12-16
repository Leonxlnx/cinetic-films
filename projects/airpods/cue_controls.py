"""Blind offsets and absent-source controls for the flat cue record.

Controls are separate from audit_mix.py and never upgrade a reported result.
"""
from pathlib import Path
import sys,json,argparse
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
from audit_mix import correlation,match,recover,processed,decoded,digest,RATE
import numpy as np

def absent(cues,tracks,recording,width,count):
    # Find a reference window in this film where the selected source is
    # completely absent. Repeated edits of one source must all be avoided.
    protected=sorted((onset,onset+len(clip)) for cue in cues if cue['sound']==recording
                     for onset,clip in (tracks[cue['action']],))
    first=0;free=[]
    for a,b in protected+[(count,count)]:
        if a-first>=width:free.append((first,a))
        first=max(first,b)
    if not free:return None
    a,b=max(free,key=lambda pair:pair[1]-pair[0])
    return a+(b-a-width)//2

def main(name,proof):
    folder=HERE/proof
    src=HERE/(name+'.mp4')
    record=json.loads((folder/'source-correlation.json').read_text('utf8'))
    assert record['sha256_aac']==digest(src)
    movie=decoded(src)
    cues,tracks,gain,error=recover()
    delta=1800 # known 37.5 ms delay of the entire mixed track
    delayed=np.zeros_like(movie);delayed[delta:]=movie[:-delta]
    margin=round(.120*RATE)
    report=[]
    for cue,row in zip(cues,record['sources']):
        budget(HERE)
        assert row['action']==cue['action']
        sound=cue['sound']
        first=row['first_sample'];stop=row['last_exclusive']
        pos,piece=processed(tracks[cue['action']],gain)
        control,detail=match(cue,(pos,piece),delayed)
        # One diagnostic also inspects a single-sample first difference on
        # both tracks. It emphasizes high frequencies in broadband swishes.
        needle=np.diff(piece[first-pos:stop-pos],axis=0)
        x=np.diff(movie[first-margin:stop+margin],axis=0)
        k,v,v2,z=correlation(needle,x,round(.004*RATE))
        absent_at=absent(cues,tracks,sound,stop-first+2*margin,len(movie))
        missing=None
        if absent_at is not None:
            segment=movie[absent_at:absent_at+stop-first+2*margin]
            ref=piece[first-pos:stop-pos]
            no_source,unused=match(cue,(margin,ref),segment)
            missing=dict(first=absent_at,samples=len(segment),correlation=no_source['correlation'],evidence=no_source['evidence'])
        entry=dict(frame=cue['frame'],action=cue['action'],recording=sound,original=row['evidence'],
                   imposed_delay_samples=delta,measured_samples=detail['peak_delay_samples'],delayed=control['evidence'],
                   error_samples=detail['peak_delay_samples']-delta,absent=missing,
                   differential=dict(lag=k-margin,correlation=round(v,5),competitor=round(v2,5),contrast=round(z,3)))
        report.append(entry)
        print(cue['frame'],row['evidence'],entry['error_samples'],missing['evidence'] if missing else 'n/a',k-margin,flush=True)
    (folder/'source-controls.json').write_text(json.dumps(report,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='draft-d')
    p.add_argument('--proof',default='audit-d')
    a=p.parse_args()
    main(a.name,a.proof)
