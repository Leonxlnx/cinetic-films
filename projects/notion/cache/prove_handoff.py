"""Dry run of the public, offline-audio build in an isolated private work area."""
from pathlib import Path
import sys,shutil,subprocess as sp,json,hashlib,ast,io,wave
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
staged=D/'cache'/'handoff'
root=D/'cache'/'handoff-check'
here=root/'projects'/'notion'
shared=here.parent
(here/'prev').mkdir(parents=True,exist_ok=True)
(shared/'assets').mkdir(parents=True,exist_ok=True)
def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
for p in [*D.glob('*.py'),D/'cues.json',D/'README.md',D/'manifest.json',D/'credits.md']:
    src=staged/p.name if (staged/p.name).exists() else p
    if src.suffix=='.py':ast.parse(src.read_text('utf8'))
    shutil.copyfile(src,here/p.name)
for f in ('guard.py','ink.py','limit.py'):shutil.copyfile(D.parent/f,shared/f)
for f in ('Book.ttf','Heavy.ttf','Text.ttf','Strong.ttf'):shutil.copyfile(D.parent/'assets'/f,shared/'assets'/f)
assert not (here/'audio').exists()
manifest=json.loads((here/'manifest.json').read_text('utf8'))
for name,source in manifest['inputs'].items():
    if name.startswith('audio/'):
        assert 'url' not in source and 'page' not in source
        assert hashfile(D/name)==source['sha256']
print('Local hashes intact, no external audio references.',flush=True)
def run(script,*args,ok=0):
    proc=sp.run([sys.executable,'-X','utf8',str(here/script),*map(str,args)],cwd=root,text=True,capture_output=True)
    print(script,proc.returncode,proc.stdout[-280:],proc.stderr[-260:],flush=True)
    if proc.returncode!=ok:raise RuntimeError(script)
    return proc
run('prepare.py','--restore')
assert not (here/'audio').exists()
from fontTools.ttLib import TTFont
for name in ['Stamp.ttf','Bookface.ttf']:
    a=TTFont(D/'type'/name);b=TTFont(here/'type'/name)
    assert a.getGlyphOrder()==b.getGlyphOrder()
    tables=['glyf','hmtx','cmap','GSUB','GPOS']
    checked=[]
    for tag in tables:
        if tag in a and tag in b:
            assert a.getTableData(tag)==b.getTableData(tag),(name,tag)
            checked.append(tag)
    print(name,'matches',checked,flush=True)
    a.close();b.close()
bad=here/'prev'/'too-short.wav'
with wave.open(str(bad),'wb') as w:
    w.setparams((2,2,48000,0,'NONE',''))
    w.writeframes(bytes(480*4))
a=run('master.py','--join','--score',bad,ok=2)
assert '47.5' in a.stderr
a=run('master.py','--join','--score',D/'out'/'mix.wav',ok=1)
assert 'Missing or changed batch 01-plans.mp4' in a.stderr
assert not (shared/'queue_run.py').exists(),'No rendering should be available here.'
print('The local stereo WAV passed. The absent private shots were correctly rejected.',flush=True)
checks=dict(verified_art={f:hashfile(here/f) for f in manifest['inputs'] if not f.startswith('audio/')},
            external_audio='47.5 seconds accepted, 0.01 second rejected',audio_fetched=False,
            raw_recordings_in_fixture=False)
(D/'out'/'restore-check.json').write_text(json.dumps(checks,indent=2),'utf8')
