"""Recreate the active assets offline, then render native checkpoints in an
empty tree. This never updates or removes the production caches or sources.
"""
from finish import ROOT, V, guard, utc, digest, write_json
from pathlib import Path
import tempfile, os, sys, json, shutil, subprocess, argparse, hashlib
SUPPORT=('summit.py','trace.py','pilot_audit.py')
AUX=('rehearsal.py','signalcheck.py','inspection.py','seams.py','cover_detail.py')
POSES=(14,94,154,275,309,393,461,557,706,716,982,988,1129,1445,1595,1756,1908,1909,2180,2232,2242,2367,2564,2671,2672)
def load(file):
    return json.loads(file.read_text('utf8'))

def layers():
    import source
    inputs=load(ROOT/'sources.json')['picture_inputs']
    seen=set()
    def offline(path,url):
        key=path.relative_to(ROOT).as_posix()
        if key not in inputs:raise ValueError('Unlisted input '+key)
        if digest(path)!=inputs[key]['sha256']:raise ValueError(key)
        if url!=inputs[key]['url']:raise ValueError((key,'source URL differs'))
        seen.add(key)
        return path
    source.fetch=offline
    for part in (source.marks,source.typefaces,source.ss38,source.map_data,source.terrain,source.photography,source.backdrop):
        guard.budget(ROOT)
        part()
    if seen!=set(inputs):raise ValueError(('Not read',set(inputs)-seen))
    write_json(V/'layers.json',dict(verified_inputs=sorted(seen)))
    print('Offline input count',len(seen),flush=True)

def picture(movie):
    from seams import exposure,draw,Fast,cv,np
    from signalcheck import native,limited_y
    from inspection import bar,save
    scene=Fast(1920,quality=2,variant=7)
    rows=[];stills=[];previous=None
    def measure(ideal,actual):
        delta=actual.astype('float32')-ideal
        mse=float(np.mean(delta**2,dtype='float64'))
        return round(float(10.*np.log10(219.**2/max(.000001,mse))),4)
    for k in POSES:
        guard.budget(ROOT)
        chapter,n=exposure(k)
        rgb=draw(scene,None,k,n,152.,60)
        ideal=limited_y(rgb)
        actual=list(native(movie,k,k+1))[0][1][0]
        record=dict(frame=k,section=chapter,shutter_samples=n,reference_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(),
                    psnr_y_db=measure(ideal,actual))
        if previous is not None and k==previous[0]+1:
            record['neighbor_psnr_y_db']=measure(previous[1],actual)
            rows[-1]['neighbor_psnr_y_db']=measure(ideal,previous[2])
        previous=(k,ideal,actual)
        rows.append(record)
        print(k,chapter,record['psnr_y_db'],'dB',flush=True)
        if k in (14,154,393,461,716,988,1129,1445,1908,1909,2232,2367):
            stills.append(np.vstack([bar(360,f'Fresh render   {k}'),cv.resize(rgb,(360,202),interpolation=cv.INTER_AREA)]))
    board=np.vstack([np.hstack(stills[i:i+3]) for i in range(0,len(stills),3)])
    save(board,V/'fresh.jpg')
    write_json(V/'poses.json',dict(method='New RGB render with the production shutter, compared with coded 8-bit luma using Y=16+219(0.2126R+0.7152G+0.0722B)/255.',
                                  poses=rows,min_psnr_y_db=min(r['psnr_y_db']for r in rows),
                                  renderer=scene.alps.ctx.info.get('GL_RENDERER')))

def run_child(tree,program,*args):
    guard.budget(ROOT)
    env=dict(os.environ,PYTHONPATH=str(ROOT/'vendor'),PYTHONDONTWRITEBYTECODE='1')
    cmd=[sys.executable,'-u',str(tree/program),*[str(v) for v in args]]
    print(program,' '.join(str(v) for v in args),flush=True)
    subprocess.run(cmd,cwd=tree,env=env,check=True)

def restore(key,full=True):
    movie=V/f'strava-{key}.mp4'
    cover=V/f'cover-{key}.jpg'
    manifest=load(ROOT/'sources.json')
    receipt=load(V/(movie.stem+'-receipt.json'))
    if digest(movie)!=receipt['picture_sha256']:raise ValueError('Different movie')
    sources=receipt['chapters']['activity']['inputs']
    restored={'key':key,'time':utc(),'video_sha256':digest(movie),'offline':True}
    out=V/(movie.stem+('-fresh.json' if full else '-layers.json'))
    with tempfile.TemporaryDirectory(prefix='rehearsal-',dir=ROOT/'cache') as td:
        tree=Path(td)/'projects'/'strava'
        for name in ['assets','cache','review','../assets']:
            (tree/name).mkdir(parents=True,exist_ok=True)
        support={n:digest(ROOT/n) for n in SUPPORT}
        for n,d in support.items():
            for previous in ['release-a-ready','release-b']:
                f=ROOT/'snapshots'/previous/n
                if f.exists() and digest(f)!=d:raise ValueError(('Different historical import',n))
        restored['additional_imports']=support
        copies={**sources['picture_code'],**sources['assembly'],**support}
        copies.update({n:digest(ROOT/n) for n in (*AUX,'../guard.py','sources.json')})
        copies.update({n:v['sha256'] for n,v in manifest['picture_inputs'].items()})
        copies.update({'../assets/'+n:hash_ for n,hash_ in manifest['shared_typefaces'].items()})
        for rel,want in copies.items():
            src=ROOT/rel
            dst=tree/rel
            if not dst.resolve().is_relative_to(tree.parent):raise ValueError(rel)
            shutil.copyfile(src,dst)
            if digest(dst)!=want:raise ValueError(('Input changed',rel))
        restored['verified_starting_files']=len(copies)
        run_child(tree,'rehearsal.py','--inside','layers')
        restored.update(load(tree/'review'/'layers.json'))
        for fn in ('prep.py','alignment.py','lodges.py','mechanics.py'):
            run_child(tree,fn)
        if full:
            run_child(tree,'rehearsal.py','--inside','picture','--movie',movie)
            restored.update(load(tree/'review'/'poses.json'))
            shutil.copyfile(tree/'review'/'fresh.jpg',out.with_suffix('.jpg'))
            run_child(tree,'cover_detail.py','--offset','2','--file','review/poster.jpg')
            restored['fresh_poster_sha256']=digest(tree/'review'/'poster.jpg')
            restored['poster_matches']=restored['fresh_poster_sha256']==digest(cover)
        expected={**sources['assets'],**sources['baked']}
        updated={p.relative_to(tree).as_posix():digest(p) for d in ['assets','cache'] for p in (tree/d).rglob('*')
                 if p.is_file() and p.relative_to(tree).as_posix() not in copies}
        changes=[r for r in updated if r in expected and updated[r]!=expected[r]]
        restored.update(derived=updated,unexpected_differences=changes,
                        newly_discovered=[r for r in updated if r not in expected],
                        generated_count=len(updated))
        write_json(out,restored)
        print(len(updated),'derived files, changed',changes,'unknown',restored['newly_discovered'],flush=True)
        if full:print('Poster matches',restored['poster_matches'],'minimum luma PSNR',restored['min_psnr_y_db'],flush=True)
        if changes or restored['newly_discovered'] or (full and not restored['poster_matches']):
            raise RuntimeError('Review fresh inputs at '+out.name)
    print('Offline recovery',out.name,flush=True)

def jobs(o):
    failed=[]
    movie=V/f'strava-{o.key}.mp4'
    for name in o.checks:
        guard.budget(ROOT)
        try:
            if name=='sound':run_child(ROOT,'soundcheck.py',movie,'--rebuild')
            elif name=='signal':run_child(ROOT,'signalcheck.py',movie)
            elif name=='layers':restore(o.key,False)
            elif name=='picture':restore(o.key)
        except Exception as exc:
            failed.append((name,str(exc)))
            import traceback
            traceback.print_exc()
    if failed:raise RuntimeError(failed)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='release-b')
    p.add_argument('--checks',nargs='+',choices=['signal','sound','layers','picture'],default=['signal','sound','picture'])
    p.add_argument('--inside',choices=['layers','picture'])
    p.add_argument('--movie',type=Path)
    o=p.parse_args()
    if o.inside=='layers':layers()
    elif o.inside=='picture':picture(o.movie)
    else:jobs(o)

