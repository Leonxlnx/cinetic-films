"""Build the portable, offline editing project, with no brand or stock media.

The immutable master checkpoints and their timelines never change. The copy
contains a local-only resolver that can use those same art inputs, bakes and
integrated soundtrack in place without modifying them.
"""
from pathlib import Path
import sys,hashlib,zipfile,json,argparse,re
HERE=Path(__file__).resolve().parent
PROJECTS=HERE.parent
sys.path.insert(0,str(PROJECTS))
from guard import gentle,budget
gentle()
from masterplan import valid,file_hash

DEST=HERE/'edition'
SUBDIR=Path('projects/airpods')
EXTRAS=['cover.py','register.py','cavity.py','sightline.py','poster.py','dailies.py','vision.py',
        'joints.py','screen.py','audit.py','soundmap.py','readability.py','shimmer.py','bounds.py',
        'motion_sheet.py','microscope.py','credits.md']
def text(data):return json.dumps(data,ensure_ascii=False,indent=2).encode('utf8')
def replace(src,old,new):
    if old not in src:raise ValueError(old)
    return src.replace(old,new)
def block(src,start,end,new):
    a=src.index(start);b=src.index(end,a+len(start))
    return src[:a]+new+'\n'+src[b:]
def adapt(name,raw):
    if name=='retrieve.py':return (HERE/'edition_inputs.py').read_bytes()
    if name=='sources.json':
        receipts=json.loads(raw)
        allowed=('title','artist','sha256','duration','bpm')
        return text({key:{k:row[k] for k in allowed if k in row} for key,row in receipts.items()})
    if not name.endswith('.py'):return raw
    s=raw.decode('utf8').replace('\r\n','\n')
    if name=='core.py':
        s=block(s,"ASSETS=HERE.parent/","CHECK=HERE/",
                "from retrieve import existing,resource,fonts\nASSETS=existing('airpods.npz').parent")
        s=replace(s,"HERE/'visibility.npz'","existing('visibility.npz')")
    if name=='typeplate.py':
        s=block(s,'if all((HERE/','VERT=',"ink.A=fonts()\n")
    if name=='prepare.py':
        s=block(s,"MODEL=BASE/","def smooth(",
                "from retrieve import existing\nMODEL=existing('airpods-pro.usdz')\nPRIVATE=Path(__file__).resolve().parent/'source'\n")
    if name=='build.py':
        s=replace(s,'    from retrieve import existing\n','')
        s=replace(s,'from guard import gentle,budget,report','from guard import gentle,budget,report\nfrom retrieve import existing,fonts')
        s=replace(s,"song=ROOT/'monitor.wav'","song=existing('monitor.wav')")
        s=replace(s,"art=ROOT/'source' if all((ROOT/'source'/n).exists() for n in shared) else ROOT.parent/'assets'","art=fonts()")
        s=replace(s,"assets+=[ROOT/f for f in ('levels.npy'","assets+=[existing(f) for f in ('levels.npy'")
    if name=='masterplan.py':
        s=replace(s,'from retrieve import existing','from retrieve import existing,fonts')
        s=replace(s,"folder=ROOT/'source' if all((ROOT/'source'/n).exists() for n in shared) else ROOT.parent/'assets'","folder=fonts()")
        s=replace(s,"media+=[ROOT/f for f in ('levels.npy'","media+=[existing(f) for f in ('levels.npy'")
        s=replace(s,"str(ROOT/'monitor.wav')","str(existing('monitor.wav'))")
    if name in ('contact.py','build.py','masterplan.py'):
        for item in ['presence.npz','presence-b.npz']:
            path='HERE' if name=='contact.py' else 'ROOT'
            s=replace(s,path+"/'"+item+"'",f"existing('{item}')")
    if name in ('boulevard.py','scoreglass.py','cut.py'):
        item='levels.npy' if name=='cut.py' else 'bands.npy'
        s=replace(s,"HERE/'"+item+"'",f"existing('{item}')")
    if name=='render.py':
        s=replace(s,'str(HERE/args.sound)',"str(existing(args.sound) if args.sound=='monitor.wav' else HERE/args.sound)")
    if name=='soundmap.py':
        s=replace(s,"sf.read(HERE/'monitor.wav'","sf.read(existing('monitor.wav')")
    if name=='spectrum.py':
        s=replace(s,'    import soundfile as sf','    import soundfile as sf\n    from retrieve import existing')
        s=replace(s,"sf.read(HERE/'monitor.wav'","sf.read(existing('monitor.wav')")
    if name=='mix.py':
        s=block(s,"RAW=PROJECTS/","audio=np.zeros",
                "src=json.loads((HERE/'sources.json').read_text('utf8'))")
        s=replace(s,"candidates=(HERE/'source'/f,RAW/f,EXTRA/f)","candidates=(HERE/'source'/f,)")
        s=replace(s,"path=next(o for o in candidates if o.exists())","path=candidates[0]\n    if not path.exists():raise FileNotFoundError(f'Local recording {f} is unavailable. The film can use its existing integrated soundtrack.')")
        s=replace(s,'Stock files are acquired independently. Only the integrated film is distributable.','Original recordings are omitted. The source edit is documented here.')
    if name=='screen.py':
        s=block(s,"      ('audit_mix'","    ]\n    for step",'')
    if name=='audit.py':
        s=block(s,'if not SCRIPT.is_file():SCRIPT=','Popen=subprocess.Popen','if not SCRIPT.is_file():raise FileNotFoundError(SCRIPT)')
    compile(s,name,'exec')
    return s.encode('utf8')
def safe_member(path,data):
    if path.suffix not in {'.py','.txt','.md','.frag','.vert','.glsl','.json'}:
        raise ValueError(f'Unrecognized content {path}')
    s=data.decode('utf8')
    for search in ['urllib.request','urlopen(', 'requests.get(', 'http.client','httpx.get(']:
        if search in s:raise ValueError(f'Unexpected network use in {path}')
    for url in re.findall(r'https?://[^\s)]+',s):
        if 'mixkit.co' not in url:continue
        if not (url.startswith('https://mixkit.co/license/') or url=='https://mixkit.co/terms/'):
            raise ValueError(f'Unexpected stock link in {path}')
    if path.suffix=='.py':compile(s,str(path),'exec')
def assemble(name):
    state=json.loads((HERE/'parts'/valid(name)/'state.json').read_text('utf8'))
    production=state['render']
    index={};replaced=[]
    for group in ('code','records'):
        for file,expected in production[group].items():
            budget(HERE)
            path=HERE/file
            if file_hash(path)!=expected:raise ValueError(f'Source differs from approval {file}')
            raw=path.read_bytes()
            data=adapt(file,raw)
            if raw!=data:replaced.append(file)
            index[SUBDIR/file]=data
    for file in EXTRAS:index[SUBDIR/file]=adapt(file,(HERE/file).read_bytes())
    for file in ['ink.py','guard.py','queue_run.py','limit.py']:
        index[Path('projects')/file]=(PROJECTS/file).read_bytes()
    validator=Path('cinetic-studio/scripts/review.py')
    index[validator]=(PROJECTS.parent/validator).read_bytes()
    index[SUBDIR/'reference.json']=text(dict(render=production['hash'],assets=production['assets'],
                 settings=production['settings'],schedule=production['schedule'],
                 movie=state.get('output',{}).get('sha256'),offline_adaptations=replaced))
    overview=(HERE/'README.md').read_text('utf8').split('## Working layout')[0]
    index[SUBDIR/'README.md']=(overview+(HERE/'edition_readme.md').read_text('utf8')).encode('utf8')
    index[Path('README.md')]=index[SUBDIR/'README.md']
    index[Path('credits.md')]=index[SUBDIR/'credits.md']
    hashes={}
    for path,content in index.items():
        safe_member(path,content)
        hashes[path.as_posix()]=hashlib.sha256(content).hexdigest()
    index[Path('manifest.json')]=text(hashes)
    for path,content in index.items():
        out=DEST/path
        out.parent.mkdir(exist_ok=True,parents=True)
        if not out.exists() or out.read_bytes()!=content:out.write_bytes(content)
    archive=HERE/'After-Hours-Editable.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path,content in sorted(index.items()):
            item=zipfile.ZipInfo(path.as_posix(),(2026,12,12,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(item,content)
    with zipfile.ZipFile(archive,'r') as z:
        assert set(z.namelist())=={p.as_posix() for p in index}
        for path,value in index.items():assert z.read(path.as_posix())==value
    print('Offline archive',len(index),'files',archive.stat().st_size,file_hash(archive))
    print('Local-only references',len(replaced),replaced)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='master-a')
    a=p.parse_args()
    assemble(a.name)
