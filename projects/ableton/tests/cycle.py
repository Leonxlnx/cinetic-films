"""Trace the completed four-bar performance in MIDI, source events and AAC.
The decoder's evidence is kept separate from the independently checked score.
"""
from pathlib import Path
import sys,argparse,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from paths import ROOT,C,guard,np
from mix import RATE,secs,hp,db
from clockwork import NAMES,BPM,T,FPS,score
from collections import Counter
import soundfile as sf
from midi import read as midi_events
import decoded,json

def planned(notes):
    return [n for n in notes if 56.<=n.beat<72.]
def segment(takes):
    return [q for q in takes if 56.<=q['beat']<72. and q['role'].startswith('row ')]
def event(q):return (q['beat'],q['role'])
def combined(cues):
    written=planned(score())
    midi=midi_events(ROOT/'One-hit.mid')
    raw=segment(cues)
    events={event(c):c for c in raw}
    assert len(raw)==len(events)==len(midi)==len(written)==71
    actual=[]
    details=[]
    for q in written:
        key=(q.beat,f'row {q.row+1}, step {q.column+1}, repeat {q.roll+1}')
        cue=events[key]
        source='Snare 13' if q.row==2 else NAMES[q.row]
        level='hard' if q.v>107 else ('medium' if q.v>78 else 'soft')
        assert cue['source']==f'{source} ({level})'
        # Read the actual trim origin and pitch of the recorded contact.
        sample=cue['start_sample']+RATE*(cue['reference']-cue['source_offset'])/cue['speed']
        onset=sample/(RATE*T)-56.
        note=(42,37,38,36)[q.row]
        tick=round(onset*960)
        actual.append((tick,note,q.v))
        entry=dict(beat=q.beat,note=note,tick=tick,velocity=q.v,role=cue['role'],frame=cue['frame'],
                   reference_error_samples=round(float(sample-q.beat*T*RATE),6))
        assert round(q.beat*T*FPS)==cue['frame']
        assert abs(entry['reference_error_samples'])<=.50001
        details.append(entry)
    assert sorted(actual)==midi
    return details

def auditory_comparison(original,session):
    # Compare identical clock ranges with a single scalar to remove the
    # matched-level audition trim. Exclude the comparison's short edge fades.
    first,last=secs(54.*T),secs(74.*T)
    begin=1521*800
    x,_=sf.read(original,start=first-begin,stop=last-begin,dtype='float32')
    y,_=sf.read(session,start=first,stop=last,dtype='float32')
    xx=np.sum(x*x,dtype='d')
    yy=np.sum(y*y,dtype='d')
    xy=np.sum(x*y,dtype='d')
    gain=xy/xx
    error=np.sum((y-x*gain)**2,dtype='d')
    return dict(beats=[54,74],match_db=round(float(db(abs(gain))),3),
                correlation=round(float(xy/np.sqrt(xx*yy)),8),
                residual_db=round(float(10.*np.log10(max(error/yy,1.e-14))),3))
def sounding(data):
    summary=[]
    for transition in [56.,72.]:
        for a,b in [(transition-2.,transition),(transition,transition+2.)]:
            region=data[secs(a*T):secs(b*T)]
            mono=hp(region.mean(1),234.)
            rms=lambda z:round(float(db(np.sqrt(np.mean(z*z)))),3)
            summary.append(dict(beats=[a,b],rms_dbfs=rms(region),mono_above_234_hz=rms(mono),
                                sample_peak_dbfs=round(float(db(np.max(np.abs(region)))),2)))
    return summary

def review(label,movie=None):
    guard.budget(ROOT)
    path=master.checked_score()
    recipe=json.loads((ROOT/'cues.json').read_text(encoding='utf8'))
    assert recipe['arrangement']=='C' and recipe['bpm']==BPM
    rows=combined(recipe['cues'])
    result=dict(score=master.sha(path),notes=len(rows),arrangement=recipe['arrangement'],events=rows,
                per_note=dict(Counter(q['note'] for q in rows)))
    monitor=C/'fourbars'/'C.wav'
    if monitor.is_file():
        result['compared_to_C']=auditory_comparison(monitor,path)
        print('Audition versus assembled mix',result['compared_to_C'],flush=True)
    data,_=sf.read(path,dtype='float32')
    result['pcm_joins']=sounding(data)
    if movie:
        # Keep matches based solely on signal. Inconclusive peaks do not
        # earn an offset, including peaks that happen to land on the grid.
        report=json.loads((C/f'decoded-{label}.json').read_text(encoding='utf8'))
        assert report['path']==movie.name
        values=segment(report['audio'])
        assert len(values)==len(rows)
        bykey={event(item):item for item in values}
        for note in rows:
            evidence=decoded.matches([bykey[event(note)]])[0]
            note.update(delay_ms=evidence['delay_ms'],correlation=evidence['correlation'],
                        evidence=evidence['evidence'])
        accepted=[abs(q['delay_ms']) for q in rows if q['evidence']=='match']
        result['aac_evidence']=dict(Counter(q['evidence'] for q in rows))
        result['maximum_supported_delay_ms']=max(accepted) if accepted else None
        result['aac_joins']=sounding(decoded.pcm(movie))
        result['movie']=master.sha(movie)
        print('AAC identification',result['aac_evidence'],result['maximum_supported_delay_ms'],flush=True)
    (C/f'cycle-{label}.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result['notes'],'placed over four bars',result['per_note'],flush=True)
    return result

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--tag',default='score')
    args.add_argument('--movie',help='Use after tests/audit.py with the same tag')
    opts=args.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',opts.tag):args.error('Use a short identifier')
    review(opts.tag,ROOT/opts.movie if opts.movie else None)

