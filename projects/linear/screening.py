"""Scored test, listening comparison, complete review cut and production delivery.

The two musically different candidates use the same picture and foley.
Only proof and checkpoint files are written during the first review.
"""
from master import *
import audit
from foley import Console
import score

def alternate(original):
    f0,f1,name=PROOF
    selected,hz=sf.read(str(original),dtype='float32')
    assert hz==HZ
    # Match the first named stop in the code and the beat on the test cut.
    first=(612-f0)/FPS
    start=sample(60.552-first)
    v=samples('the',HZ,2)[start:start+len(selected)].copy()
    v=roll(v,34)
    c=Console();c.alt=True
    score.mechanical(c);score.dock(c);score.rail_fx(c)
    effects=sum(c.stems[k][f0*SPF:f1*SPF] for k in ('controls','rail','water'))
    v=shade(v,-6.7)+effects
    v=fadex(v,.021,.107)
    chosen=measure(selected)
    before=measure(v)
    # Digest both on one loudness reference including the identical gestures.
    v=tame(shade(v,chosen['i']-before['i']),-1.91)
    measured=measure(v)
    if abs(chosen['i']-measured['i'])>.08:
        v=tame(shade(v,chosen['i']-measured['i']),-1.94)
        measured=measure(v)
    print('Sequence comparison',chosen,measured,flush=True)
    file=OUT/'scored-contrast.wav'
    sf.write(str(file),v,hz,subtype='PCM_24')
    write_json(OUT/'comparison.json',{'arrangement':chosen,'alternate':measured,'first':f0,'last_exclusive':f1})
    return file

def hear_pair():
    clips=[]
    for stem in ('scored-change','scored-contrast'):
        pic=OUT/(stem+'.mp4')
        x=samples(str(pic),HZ,2)
        m=measure(pic)
        clips.append(shade(x,-16.-m['i']))
        clips.append(np.zeros((int(.47*HZ),2),dtype='f4'))
    mono=audit.signal_small(np.concatenate(clips))
    sf.write(str(OUT/'score-choice.wav'),mono,24000,subtype='PCM_16')

def progress(stage,reuse=True):
    review_errors=[]
    def inspect_once(file):
        try:
            audit.inspect(file)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            review_errors.append((file.name,str(exc)))
    if stage in ('sequence','review'):
        source,primary=challenge(reuse)
        other=alternate(primary)
        picture_with_sound([source],OUT/'scored-contrast.mp4',other,title='Next Stop, Harbor | musical comparison')
        hear_pair()
        inspect_once(OUT/'scored-change.mp4')
    if stage in ('preview','review'):
        preview(reuse)
        inspect_once(OUT/'preview.mp4')
    if stage=='native':
        import runpy,registration,spacing
        runpy.run_path(str(P/'edit.py'),run_name='__main__')
        registration.inspect()
        spacing.run_check()
        conformation(reuse)
        audit.ready()
    if review_errors:raise RuntimeError('Review checks need attention '+repr(review_errors))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['sequence','preview','review','native'])
    parser.add_argument('--fresh',action='store_true')
    arg=parser.parse_args()
    progress(arg.stage,not arg.fresh)

