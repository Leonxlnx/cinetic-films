"""Measure continuity to the approved timings and the device-size correction tests."""
from film import *
from masterplan import file_hash,inputs
import gc,zipfile,hashlib
from pathlib import Path
from prepare import fonts,print_score,verify,ARCHIVE
from fontTools.ttLib import TTFont
from guard import report

def save(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')

def check_source(folder):
    old=ROOT/'research/draft-a'
    decision=json.loads((old/'study.json').read_text('utf8'))
    assert decision['frames']==END and decision['fps']==60
    assert decision['boundaries']==[list(s) for s in PARTS]
    checks={}
    for name,expected in decision['sha256'].items():
        found=(old if name=='design.zip' else ROOT)/name
        actual=file_hash(found)
        if actual!=expected:raise ValueError((name,expected,actual))
        checks[name]=actual
    # Compare outlines and advance tables in the fresh local instances
    # against the fonts used for the 960 x 540 screening.
    matches={}
    for file in fonts():
        reference=TEX/('mona-'+'-'.join(file.name.split('-')[-3:]))
        if not reference.exists():continue
        with TTFont(file) as a,TTFont(reference) as b:
            tables=['glyf','hmtx','GPOS','GSUB','cmap','GDEF','hhea','vhea']
            unchanged={key:a.getTableData(key)==b.getTableData(key) for key in tables if key in a or key in b}
            if not all(unchanged.values()):raise ValueError((reference,unchanged))
            matches[reference.name]=unchanged
    if ARCHIVE.exists():verify()
    cues=print_score()
    assert (ROOT/'draft-a-cues.json').read_bytes()==(ROOT/'cues.json').read_bytes()
    checks['monitor.wav']=file_hash(ROOT/'monitor.wav')
    if checks['monitor.wav']!=checks['draft-a.wav']:raise ValueError('Compare the two PCM edits.')
    new=inputs()[0]
    with zipfile.ZipFile(old/'design.zip') as archive:
        changes={name:'changed' if name in archive.namelist() else 'added'
            for name,digest in new['code'].items() if name not in ('guard.py','ink.py')
            if name not in archive.namelist() or hashlib.sha256(archive.read(name)).hexdigest()!=digest}
    record=dict(timeline=decision['boundaries'],frames=END,fps=60,code_changes=changes,
                cue_count=len(cues),source_count=verify(),render_identity=new['hash'],
                score_and_preview=checks,font_checks=matches)
    save(folder/'inputs.json',record)
    print('Unchanged timing and monitor',len(cues),len(matches),checks['monitor.wav'],flush=True)
    return decision

def compare_first(folder,decision):
    lens=Film(decision['width'],decision['scale'],decision['edition'])
    # Frames selected in the public proof, including both ends of all chapters.
    rows=[]
    for f,expected in decision['reference'].items():
        budget(ROOT)
        k=int(f)
        pic=lens.frame(k,decision['samples'])
        digest=hashlib.sha256(pic).hexdigest()
        rows.append(dict(frame=k,expected=expected,actual=digest,same=expected==digest))
    counts=dict(compared=len(rows),same=sum(r['same'] for r in rows),
                changed=[r['frame'] for r in rows if not r['same']])
    print('First comparison',counts,flush=True)
    save(folder/'screening.json',dict(**counts,samples=rows))

def compare_corrections(folder,version='selection-b'):
    studies=ROOT/'research'/version
    requested=json.loads((studies/'results.json').read_text('utf8'))
    settings=requested['options']
    frames=studies/'frames'
    samples={}
    for f in sorted(frames.glob('*.json')):
        samples.update({int(k):v for k,v in json.loads(f.read_text('utf8')).items()})
    if not samples:raise ValueError(frames)
    lens=Film(settings['width'],1.5)
    rows=[]
    for k,target in sorted(samples.items()):
        budget(ROOT)
        pic=lens.frame(k,settings['temporal'])
        digest=hashlib.sha256(pic).hexdigest()
        row=dict(frame=k,expected=target,actual=digest,same=target==digest)
        if digest!=target:
            prior=np.asarray(Image.open(frames/(str(k)+'.png')).convert('RGB'))
            diff=cv.absdiff(prior,pic)
            row.update(delta=float(diff.mean()),maximum=int(diff.max()),count=int((diff.max(2)>3).sum()))
            Image.fromarray(pic).save(folder/(f'difference-{k}.png'))
        rows.append(row)
    counts=dict(compared=len(rows),same=sum(r['same'] for r in rows),
                max_delta=max(q.get('delta',0.) for q in rows),changed=[r['frame'] for r in rows if not r['same']])
    print('Correction comparison',counts,flush=True)
    save(folder/'correction.json',dict(**counts,samples=rows))
    if counts['max_delta']>.08:raise ValueError('Check correction differences.')

def seek(folder):
    cam=Film(384,1.5)
    sequence=[0,397,923,1080,1393,1558,1599,1611,1851,1885,2047,2311,2376,2477,2606]
    records={}
    for count,frames in enumerate((sequence,sequence[::-1])):
        for index in frames:
            budget(ROOT)
            pic=cam.frame(index,1)
            digest=hashlib.sha256(pic).hexdigest()
            records.setdefault(index,[]).append(digest)
    save(folder/'random-access.json',records)
    if any(a!=b for a,b in records.values()):
        raise ValueError([k for k,(a,b) in records.items() if a!=b])
    print('Forward and reverse samples match',len(records),flush=True)

def run(folder,version):
    data=check_source(folder)
    for check,opts in [(compare_first,(data,)),(compare_corrections,(version,)),(seek,())]:
        budget(ROOT)
        print(check.__name__,report(ROOT),flush=True)
        check(folder,*opts)
        gc.collect()
if __name__=='__main__':
    folder=ROOT/'research/preflight'
    folder.mkdir(exist_ok=True,parents=True)
    run(folder,'selection-b')
