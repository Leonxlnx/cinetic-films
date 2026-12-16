"""Build the paired motion proof, screening copy or native launch master.

Use the workstation queue for these commands. The clock of every authored
input is the same zero-based 60 Hz simulation. Do not mix profile rates.
"""
from pathlib import Path
import argparse,sys,hashlib,subprocess,json,time
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
from milestones import record
from render import build,digest,roots,key,ffmpeg,AUDIO,PROFILES
from soundtrack import mixdown,evidence
from verification import validate,save_json,KIT,REVIEW,poster
from motion import LENGTH

SOUND_FILES=('foley.py','score.py','soundtrack.py','music/horizons-1.mp3',
             'music/1384.mp3','music/1532.mp3','music/1731.mp3',
             'music/1740.mp3','music/1812.mp3','music/1816.mp3')
HARD=(1164,1458)

def sound_print():
    return {f:digest(Z/f) for f in SOUND_FILES}

def score(fresh=False):
    """Reuse only an unchanged mix of exactly the edited source takes."""
    guard.budget(Z,10)
    imprint=sound_print()
    manifest=AUDIO.with_suffix('.json')
    if not fresh and AUDIO.exists() and manifest.exists():
        doc=json.loads(manifest.read_text())
        if doc['files']==imprint and doc['sha256']==digest(AUDIO):
            print('verified score',doc['sha256'],flush=True)
            return
    mixdown(take='A')
    evidence(REVIEW/'sound-test.m4a',KIT/'stage.py',REVIEW/'sound-sync.json')
    save_json(manifest,dict(files=imprint,sha256=digest(AUDIO)))

def note(profile,tag=None):
    if profile=='master':return Z/'final.mp4'
    return REVIEW/((tag or profile)+'.mp4')

def instance(profile,opts,first=None,last=None,tag=None,variant='A'):
    name=tag or profile
    if opts.review_only:
        movie=note(profile,name)
    else:
        movie=build(profile,first,last,tag=name,variant=variant,crf=opts.crf,
                    preset=opts.preset,fresh=opts.fresh_picture)
    checks=validate(movie,name,run_review=not opts.no_sheets,poster_at=opts.poster_at)
    print('checks',checks['filename'],checks['direct_evidence'],checks.get('hold'),flush=True)
    return movie

def same_audio(files):
    hashes=[]
    for movie in files:
        cmd=ffmpeg('error')+['-xerror','-i',str(movie),'-map','0:a:0','-c:a','copy','-f','adts','pipe:1']
        audio=subprocess.run(cmd,capture_output=True,check=True)
        hashes.append(hashlib.sha256(audio.stdout).hexdigest())
    if len(set(hashes))!=1:raise ValueError('Picture alternatives need identical audio')
    print('identical AAC for the picture alternatives',hashes[0],flush=True)
    sections=[]
    for movie in files:
        recipe=json.loads((REVIEW/(movie.stem+'-build.json')).read_text(encoding='utf8'))
        sections.append([q['sha256'] for q in recipe['parts']])
    if len(sections[0])==3:
        same=[a==b for a,b in zip(*sections)]
        if same!=[True,False,True]:raise ValueError(('Check A/B setup',same))
        save_json(REVIEW/'pair-check.json',dict(aac_sha256=hashes[0],same_sections=same,
            start=HARD[0],stop=HARD[1],alternate_start=1316,alternate_stop=1358))
        print('The shots before F1316 and after F1357 agree byte for byte',flush=True)

def poster_only(k):
    if k is None or not 0<=k<LENGTH:raise ValueError('Supply --poster-at FRAME')
    movie=note('master')
    previous=REVIEW/'master-verification.json'
    result=json.loads(previous.read_text(encoding='utf8'))
    assert result['sha256']==digest(movie)
    result['poster']=poster(movie,k,Z/'poster.jpg')
    save_json(previous,result)
    print('poster',result['poster'],flush=True)

def perform(opts):
    guard.budget(Z,10)
    action=opts.action
    if action=='poster':return poster_only(opts.poster_at)
    if action=='master' and opts.no_sheets:raise ValueError('Use the complete native audit')
    record()
    if not opts.review_only:score(opts.fresh_audio)
    if action=='score':return
    if action=='pair':
        movies=[instance('passage',opts,*HARD,tag=k+'-pass',variant=k) for k in ('A','B')]
        return same_audio(movies)
    if action=='passage':
        if opts.first is None or opts.last is None or not opts.name:
            raise ValueError('Choose --first, --last and a distinct --name')
        if opts.name in ('preview','master','A-pass','B-pass'):raise ValueError('Name is reserved')
        return instance(action,opts,opts.first,opts.last,tag=opts.name,variant=opts.variant)
    return instance(action,opts)

if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('action',choices=('score','pair','passage','preview','master','poster'))
    q.add_argument('--review-only',action='store_true')
    q.add_argument('--fresh-audio',action='store_true')
    q.add_argument('--fresh-picture',action='store_true')
    q.add_argument('--no-sheets',action='store_true')
    q.add_argument('--poster-at',type=int)
    q.add_argument('--first',type=int)
    q.add_argument('--last',type=int)
    q.add_argument('--variant',choices=('A','B'),default='A')
    q.add_argument('--name')
    q.add_argument('--crf',type=float)
    q.add_argument('--preset',choices=('medium','fast','faster','veryfast'))
    opts=q.parse_args()
    clock=time.monotonic()
    perform(opts)
    print('complete in',round(time.monotonic()-clock,2),'seconds',guard.report(Z),flush=True)
