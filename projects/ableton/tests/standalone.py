"""Smoke-test the local-score handoff without any production sound files.
The disposable project has the original source, artwork and fonts, no stem
or prebuilt soundtrack. Render a three-frame excerpt from each setup and
verify a silent diagnostic WAV against that short assembly.
"""
from pathlib import Path
import tempfile,sys,json,shutil,subprocess as sp,wave,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from master import ROOT,sha,guard

def run(root,script,*arguments):
    return sp.run([sys.executable,str(root/script),*arguments],cwd=root,check=True)
def child():
    marker=ROOT.parents[1]/'standalone-copy.json'
    if not marker.is_file():raise RuntimeError('Use only the disposable test copy.')
    target=json.loads(marker.read_text(encoding='utf8'))
    assert master.signature()==target['picture']
    assert sha(ROOT/'One-hit.mid')==target['midi']
    assert not (ROOT/'cues.json').exists()
    inputs=list((ROOT/'assets').iterdir())
    assert all(f.suffix.lower() not in ('.wav','.mp3','.zip') for f in inputs)
    assert not (ROOT/'cache'/'score.wav').exists()
    import render as r
    from rebuild import digests
    width=640
    starts=[14,100,163,268,526,635,824,1188,1388,1612,1830,2040,2290,2450,2628,2692,2795]
    scene=r.Studio(width,0)
    r.prepare_stage(scene);r.prepare_resonator(scene)
    output=ROOT/'cache'/'checks'
    output.mkdir(exist_ok=True,parents=True)
    sequence=[]
    expected=[]
    for i,first in enumerate(starts,1):
        guard.budget(ROOT)
        movie,_=master.names(output,i)
        r.film(scene,movie,first,first+3,60,17,1,True,'fast')
        master.check_video(movie,3,width)
        sequence.append(movie)
        expected.extend(digests(movie))
    assert not (ROOT/'cache'/'score.wav').exists()
    count=len(starts)*3
    wav=output/'diagnostic.wav'
    with wave.open(str(wav),'wb') as sound:
        sound.setnchannels(2);sound.setsampwidth(2);sound.setframerate(48000)
        sound.writeframes(bytes(count*800*4))
    scored=output/'test.mp4'
    error=master.mux(output,sequence,master.local_score(wav,count),scored,count,width)
    assert digests(scored)==expected and len(expected)==count
    state=dict(target,production_audio_files=0,source_frames=starts,decoded_frames=count,
               synthetic_audio='silence',max_pts_error_s=error,frame_match=True)
    (ROOT/'cache'/'result.json').write_text(json.dumps(state,indent=2),encoding='utf8')
def standalone():
    cache=ROOT/'cache'
    cache.mkdir(exist_ok=True)
    expected=dict(picture=master.signature(),midi=sha(ROOT/'One-hit.mid'))
    with tempfile.TemporaryDirectory(prefix='standalone-',dir=cache) as tmp:
        base=Path(tmp).resolve()
        if not base.is_relative_to(cache):raise ValueError(base)
        root=base/'projects'/'ableton'
        for folder in (root,root/'assets',root/'refs',root/'tests',root.parent/'assets'):
            folder.mkdir(parents=True,exist_ok=True)
        for file in ROOT.glob('*.py'):shutil.copyfile(file,root/file.name)
        for item in ('reference.json','materials.json','refs/mark.svg','tests/rebuild.py',
                     'tests/standalone.py','assets/Jost.ttf','assets/Jost-LICENSE.txt'):
            shutil.copyfile(ROOT/item,root/item)
        for item in ('guard.py','ink.py','assets/Text.ttf','assets/Semibold.ttf'):
            shutil.copyfile(ROOT.parent/item,root.parent/item)
        shutil.copytree(ROOT/'source',root/'source')
        (base/'standalone-copy.json').write_text(json.dumps(expected),encoding='utf8')
        run(root,'acquire.py','--picture-only')
        run(root,'pattern.py')
        run(root,'tests/standalone.py','--in-copy')
        result=json.loads((root/'cache'/'result.json').read_text(encoding='utf8'))
        (cache/'standalone.json').write_text(json.dumps(result,indent=2),encoding='utf8')
        print('Standalone smoke check passed',result,flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--in-copy',action='store_true',help=argparse.SUPPRESS)
    if args.parse_args().in_copy:child()
    else:standalone()

