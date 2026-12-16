"""Recover the final production camera and package its editable, text-only sources."""
from pathlib import Path,PurePosixPath
import argparse,ast,hashlib,json,re,sys,zipfile,tempfile,subprocess,os
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
EDIT='Two-Sides-Editable.zip'
STAGE=ROOT/'parts'/'master-b'
HELPERS=('audit_mix audit_picture contact count covers edges edition fit lineage mechanics palette_check '
         'phonecontact print_geometry print_match reader residual_check sightline spacing still tracking viewport').split()
FILES=['README.md','credits.md','requirements.txt','source/OFL.txt','source/codicons/LICENSE',
       'extras/README.md','extras/paper.py','extras/pleat.py','extras/before.svg','extras/between.svg','extras/after.svg']
EVIDENCE=['camera-checks.json','contacts.json','source-matches.json','source-correlation.json',
          'native/edges.json','readback/reading.json','readback/palette.json','readback/sections.json',
          'view/measurements.json','phone-contact.json','continuity.json','screening.json',
          'native/sample.json','release.json','isolated-cues.json']
EXTERNAL={'PIL','numpy','scipy','psutil','moderngl','fontTools','cv2','uharfbuzz','skia','soundfile'}
PREFIX='projects/copilot/'
def sha(data):
    return hashlib.sha256(data).hexdigest()
def filehash(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def capture(qa):
    budget(ROOT)
    data={}
    if qa:
        notes=json.loads((STAGE/'state.json').read_text('utf8'))
        assert notes['archive']==filehash(STAGE/'source.zip')
        output=notes['output']
        assert filehash(ROOT/'final.mp4')==output['sha256']
        with zipfile.ZipFile(STAGE/'source.zip') as archive:
            for name in archive.namelist():
                data['projects/'+name]=archive.read(name)
        version=notes['render']
        delivery=dict(master_sha256=output['sha256'],master_bytes=output['bytes'],
             cover_sha256=filehash(ROOT/'poster.jpg'),camera_archive_sha256=notes['archive'])
        for name in EVIDENCE:
            data[PREFIX+'audit-b/'+name]=(ROOT/'audit-b'/name).read_bytes()
        review=json.loads((ROOT/'audit-b/report.json').read_text('utf8'))
        assert not review['errors']
        delivery['review']={k:review[k] for k in ('frames','fps','video_codec','seconds','dimensions','signal','audio','errors')}
        audit=json.loads(data[PREFIX+'audit-b/camera-checks.json'])
        assert audit['camera_matches']==audit['checks'] and audit['sha256']==output['sha256']
        assert audit['camera']==version['hash']
        proof=json.loads((ROOT/'research/lock/closed.json').read_text('utf8'))
        assert proof['source']==version['hash']
    else:
        from masterplan import inputs
        version,paths=inputs()
        for f in paths:data['projects/'+f.relative_to(ROOT.parent).as_posix()]=f.read_bytes()
        delivery=dict(stage='Verification prior to encoding')
    for path,raw in data.items():
        name=PurePosixPath(path).name
        if name in version['code']:assert sha(raw)==version['code'][name]
        elif name in version['records']:assert sha(raw)==version['records'][name]
        else:assert path.startswith(PREFIX+'audit-b/')
    for item in version['code'].keys()|version['records'].keys():
        path='projects/'+item if item in ('guard.py','ink.py') else PREFIX+item
        assert path in data,path
    for name in FILES+[k+'.py' for k in HELPERS]:data[PREFIX+name]=(ROOT/name).read_bytes()
    data['verify_delivery.py']=(ROOT/'verify_delivery.py').read_bytes()
    assert data[PREFIX+'paper.py']==data[PREFIX+'extras/paper.py']
    assert data[PREFIX+'pleat.py']==data[PREFIX+'extras/pleat.py']
    recipe=dict(delivery=delivery,source_identity=version['hash'],camera_settings=version['settings'],
                chapters=version['schedule'],production_assets=version['assets'],
                files={name:sha(content) for name,content in sorted(data.items())})
    data['receipt.json']=json.dumps(recipe,ensure_ascii=False,indent=2).encode('utf-8')
    return data

def verify(data):
    for name,raw in data.items():
        path=PurePosixPath(name)
        assert not path.is_absolute() and '..' not in path.parts
        assert path.suffix in ('.md','.py','.frag','.vert','.glsl','.txt','.json','.svg') or path.name=='LICENSE'
        text=raw.decode('utf-8-sig')
        assert not re.search(r'[a-zA-Z]:[\\/](?:Users|Codex|astra)',text,re.I),name
        assert not re.search(r'\.codex|mixkit',text,re.I),name
        if path.suffix=='.svg':
            assert '/extras/' in name
            assert not re.search(r'<script|<image|href=',text,re.I)
        if path.suffix=='.py':
            compile(text,name,'exec')
            for n in ast.walk(ast.parse(text)):
                required=[]
                if isinstance(n,ast.ImportFrom):required=[n.module]
                if isinstance(n,ast.Import):required=[q.name for q in n.names]
                for module in required:
                    module=module.split('.')[0]
                    if module in sys.stdlib_module_names or module in EXTERNAL:continue
                    local=PREFIX+module+'.py'
                    assert local in data or 'projects/'+module+'.py' in data,(name,module)
        if path.suffix in ('.glsl','.frag','.vert'):
            for inc in re.findall(r'#include "([^"]+)"',text):
                assert PREFIX+inc in data,(name,inc)
    receipt=json.loads(data['receipt.json'])
    for name,v in receipt['files'].items():assert sha(data[name])==v
    assert len(data)==len(receipt['files'])+1
    assert len(json.loads(data[PREFIX+'cues.json']))==167
    groups=json.loads(data[PREFIX+'source-inputs.json'])
    assert sum(len(v['files']) for v in groups.values())==55

def pack(qa):
    data=capture(qa)
    verify(data)
    out=ROOT/EDIT if qa else ROOT/'research'/'proof-recovery.zip'
    tmp=out.with_suffix('.working')
    with zipfile.ZipFile(tmp,'w') as archive:
        for name,raw in sorted(data.items()):
            item=zipfile.ZipInfo(name,(2026,12,12,16,40,0))
            archive.writestr(item,raw,zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(tmp) as archive:
        assert archive.testzip() is None
        verify({p:archive.read(p) for p in archive.namelist()})
        with tempfile.TemporaryDirectory(dir=ROOT/'research') as scratch:
            archive.extractall(scratch)
            subprocess.run([sys.executable,'-B','verify_delivery.py'],cwd=scratch,check=True)
            subprocess.run([sys.executable,'-B','projects/copilot/print_geometry.py'],cwd=scratch,check=True)
    os.replace(tmp,out)
    print(out,len(data),'files',out.stat().st_size,filehash(out),flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--qa',action='store_true')
    pack(args.parse_args().qa)
