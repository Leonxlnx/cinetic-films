"""Build a text-only recovery package directly from the accepted shot receipt."""
from pathlib import Path,PurePosixPath
import argparse,ast,hashlib,json,re,sys,zipfile
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
EDIT='A-Second-of-Light-Editable.zip'
STAGE=ROOT/'parts'/'master-a'
CAPTURE=b"photo=sk.Image.open(str(SRC/'select-sky-lrd.jpg'))"
INERT=b"photo=None  # The thumbnail uses the fitted depth plate in veil()."
EXTRA=['README.md','credits.md','source-inputs.json','prepare.py','requirements.txt',
       'cache/camera.json','audit_mix.py','audit_picture.py','covers.py']
AUDIT=['camera-checks.json','source-matches.json','source-correlation.json']
def digest(raw):return hashlib.sha256(raw).hexdigest()
def capture(qa):
    version=json.loads((STAGE/'state.json').read_text('utf8'))
    assert digest((STAGE/'source.zip').read_bytes())==version['archive']
    contents={}
    with zipfile.ZipFile(STAGE/'source.zip') as archive:
        for name in archive.namelist():
            file=PurePosixPath(name)
            assert file.name in version['render']['code'] or file.name=='cues.json'
            raw=archive.read(name)
            assert digest(raw)==version['render']['code'].get(file.name,version['render']['records']['cues.json'])
            if file.name=='control.py':
                assert raw.count(CAPTURE)==1
                raw=raw.replace(CAPTURE,INERT)
            contents['projects/'+name]=raw
    for name in EXTRA:contents['projects/lightroom/'+name]=(ROOT/name).read_bytes()
    if qa:
        for name in AUDIT:
            contents['projects/lightroom/audit-a/'+name]=(ROOT/'audit-a'/name).read_bytes()
    board={'source_archive_sha256':version['archive'],'camera_settings':version['render']['settings'],
           'master_sha256':version['output']['sha256'],'source_identity':version['render']['hash'],
           'chapters':version['render']['schedule'],'recovery_change':'Omit an unused reference screenshot read in control.py.',
           'files':{name:digest(raw) for name,raw in sorted(contents.items())}}
    contents['receipt.json']=json.dumps(board,indent=2).encode('utf8')
    return contents

def verify(files):
    for name,raw in files.items():
        p=PurePosixPath(name)
        assert not p.is_absolute() and '..' not in p.parts
        assert p.suffix in ('.md','.py','.frag','.vert','.glsl','.txt','.json')
        source=raw.decode('utf-8-sig')
        assert not re.search(r'[a-zA-Z]:[\\/](?:Users|Codex|astra)',source,re.I)
        assert not re.search(r'\.codex|mixkit',source,re.I)
        if p.suffix=='.py':
            compile(source,name,'exec')
            for n in ast.walk(ast.parse(source)):
                if isinstance(n,ast.ImportFrom):
                    dep=n.module.split('.')[0]
                    if (ROOT/(dep+'.py')).exists():
                        assert 'projects/lightroom/'+dep+'.py' in files,(name,dep)
        if p.suffix in ('.glsl','.frag','.vert'):
            for inc in re.findall(r'#include "([^"]+)"',source):
                assert 'projects/lightroom/'+inc in files,(name,inc)
    assert 'projects/ink.py' in files and 'projects/guard.py' in files
    assert b'select-sky-lrd.jpg' not in files['projects/lightroom/control.py']
    receipt=json.loads(files['receipt.json'])
    for name,sha in receipt['files'].items():assert digest(files[name])==sha
    assert len(files)==len(receipt['files'])+1

def pack(qa):
    files=capture(qa);verify(files)
    out=ROOT/EDIT if qa else ROOT/'research'/'proof-recovery.zip'
    with zipfile.ZipFile(out,'w') as archive:
        for name,raw in sorted(files.items()):
            item=zipfile.ZipInfo(name,(2026,12,12,14,14,0))
            archive.writestr(item,raw,zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as archive:
        assert archive.testzip() is None
        verify({p:archive.read(p) for p in archive.namelist()})
    print(out,len(files),'files',out.stat().st_size,digest(out.read_bytes()),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--qa',action='store_true')
    pack(p.parse_args().qa)
