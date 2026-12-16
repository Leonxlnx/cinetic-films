"""A conditional check of the quieter catch beneath the dry click at frame 2296.

Keep the primary unadjusted measurement in matches.json. This test asks
whether removing a projection of the loud click changes onset visibility.
"""
from pathlib import Path
import sys,json,subprocess as sp
from argparse import ArgumentParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from match_audio import detail,search
import mix as soundtrack
from common import *

def placed(row):
    captured=[]
    old=soundtrack.put
    try:
        soundtrack.put=lambda bus,clip,index:captured.append((clip,index))
        key=Path(row['recording']).stem
        if key.isnumeric():key=int(key)
        soundtrack.take(key,row['hitBeat'],row['role'],row['sourceAttack'],*row['sourceRange'],
                        row['rms'],row['pan'],row['speed'],row['lowpassHz'],row['reverse'],
                        row['attack'],row['release'])
    finally:soundtrack.put=old
    if len(captured)!=1 or captured[0][1]!=row['inSample']:raise ValueError('Recording placement changed.')
    return detail(captured[0][0]),captured[0][1],soundtrack.at(row['hitBeat']*B)

def compare(movie,output):
    rows=json.loads((ROOT/'cues.json').read_text(encoding='utf-8'))
    values={r['role']:r for r in rows if r['frame']==2296}
    lead,lg,la=placed(values['Final prototype click'])
    catch,cg,ca=placed(values['Catch the dot'])
    begin=37.5
    offset=soundtrack.at(begin)
    lg-=offset;la-=offset;cg-=offset;ca-=offset
    data=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(movie),'-ss',str(begin),'-t','1.25',
                         '-map','0:a:0','-vn','-sn','-filter_threads','1','-ar','48000','-ac','2',
                         '-c:a','pcm_f32le','-threads','1','-f','f32le','pipe:1'])
    raw=detail(np.frombuffer(data,np.float32).reshape((-1,2)))
    def result(signal,excerpt,where,at):
        lo=max(0,at-where-soundtrack.at(.012))
        hi=min(len(excerpt),at-where+soundtrack.at(.116))
        lag,best,z,alternate,kind=search(signal,excerpt[lo:hi],where+lo,soundtrack.at(.050))
        return dict(delay_samples=lag,score=round(best,5),robust_z=round(z,3),competitor=round(alternate,4),result=kind)
    dominant=result(raw,lead,lg,la)
    if dominant['result']!='match':raise ValueError('Cannot condition on an unresolved primary cue.')
    base=result(raw,catch,cg,ca)
    trials=[]
    for shift in (-.024,0.,.024):
        x=np.zeros_like(raw)
        destination=lg+dominant['delay_samples']+soundtrack.at(shift)
        x[destination:destination+len(lead)]=lead
        center=la+dominant['delay_samples']+soundtrack.at(shift)
        window=slice(center-soundtrack.at(.006),center+soundtrack.at(.006))
        gain=float((x[window]*raw[window]).sum()/max(1.e-9,(x[window]**2).sum()))
        q=result(raw-gain*x,catch,cg,ca)
        trials.append(dict(click_shift_ms=round(shift*1000),gain=round(gain,4),catch=q))
    report={'file':movie.name,'frame':2296,'attack_gap_ms':1000.*(ca-la)/48000,
            'primary':dominant,'secondary_unadjusted':base,
            'method':'Fit the primary click amplitude only within six milliseconds of its own attack. Project it out, then repeat the secondary search. The shifted trials are controls.',
            'caution':'These conditional trials do not replace the flat, unadjusted source measurement.',
            'trials':trials}
    output.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(report,flush=True)
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('movie',type=Path);a.add_argument('output',type=Path)
    p=a.parse_args()
    compare(p.movie,p.output)
