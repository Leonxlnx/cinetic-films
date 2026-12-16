"""Publish only a measured, hash-checked candidate to this film's local release names."""
from inputs import *
from master import CUES,picture
from receipt import probe,jsonread,save
from shutil import copyfile
from PIL import Image
import argparse
import os

def external_proof(folder,movie,cues):
    root=Path(folder).resolve()
    record=root/'proof.json'
    p=jsonread(record)
    assert p['slug']=='stellarium' and p['cues']==len(jsonread(cues))
    path=root/p['file']
    assert path.is_relative_to(root) and path.stat().st_size==p['bytes']==movie.stat().st_size
    assert digest(path)==p['sha256']==digest(movie)
    src=(root/p['review']).with_name('report.json')
    assert src.is_relative_to(root)
    r=jsonread(src)
    assert not r['errors'] and r['file']==path.name
    assert r['frames']==p['frames']==CUES[-1] and r['fps']==p['fps']==60.
    assert r['dimensions']==p['size']==[1920,1080]
    assert r['signal']==p['signal'] and r['audio']==p['mix']
    assert not r['inspect']['irregular_timestamps'] and not r['inspect']['possible_doubled_frames']
    local=V/(movie.stem+'-proof')
    local.mkdir(exist_ok=True)
    for file in (record,src,src.with_name('delta.csv')):
        copyfile(file,local/file.name)
        assert digest(file)==digest(local/file.name)
    return r,dict(master_sha256=p['sha256'],report=os.path.relpath(src,ROOT).replace('\\','/'),
                  review_sha256=digest(src),evidence_sha256=digest(record))

def promote(o):
    name='master-'+o.key
    movie=V/(name+'.mp4')
    cues=V/(name+'-cues.json')
    poster=V/(o.art+'.jpg')
    data=jsonread(movie.with_suffix('.json'))
    checked=jsonread(V/(name+'-verification.json'))
    evidence={}
    if o.proof:
        report,evidence=external_proof(o.proof,movie,cues)
    else:
        report=jsonread(V/(name+'-proof')/'report.json')
        assert checked['review_exit']==0
    cover=jsonread(V/(o.art+'-receipt.json'))
    assert checked['movie_sha256']==checked['streams']['movie']==digest(movie)==data['movie']['sha256']
    assert -15.0<=report['audio']['integrated_lufs']<=-14.0,report['audio']
    assert report['audio']['true_peak_dbtp']<=-1.2
    assert len(checked['joins'])==2*len(CUES)
    assert all(r['exact'] for r in checked['joins'])
    assert checked['streams']['decoded_order_access_units']==CUES[-1]
    assert data['sources']==picture()
    assert data['cues']==digest(cues)
    assert sum(checked['cue_counts'].values())==len(jsonread(cues))
    assert cover['sha256']==digest(poster)
    with Image.open(poster) as frame:
        assert frame.size==(1920,1080)and frame.format=='JPEG'
    for group in (cover['art'],data['score']):
        for filename,sha in group.items():
            assert digest(ROOT/filename)==sha,filename
    files=[(movie,'final.mp4'),(cues,'cues.json'),(poster,'poster.jpg')]
    for src,dst in files:
        dest=ROOT/dst
        if dest.exists()and digest(dest)!=digest(src):
            current=digest(dest)
            archive=V/('retired-'+current[:12]+'-'+dst)
            if not archive.exists():copyfile(dest,archive)
            assert digest(archive)==current
        temp=ROOT/('validated-'+dst)
        copyfile(src,temp)
        assert digest(temp)==digest(src)
        temp.replace(dest)
    final=probe(ROOT/'final.mp4',CUES[-1],True)
    assert final==data['movie']
    receipt=dict(candidate=movie.name,art=poster.name,files={dst:digest(ROOT/dst)for _,dst in files},
                 technical=final,decoded_audio=report['audio'],cue_counts=checked['cue_counts'],
                 proof='review/'+name+'-proof/report.json',conform=evidence)
    save(V/(name+'-release.json'),receipt)
    print(receipt['files'],report['audio'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='a')
    p.add_argument('--art',default='cover-a')
    p.add_argument('--proof',help='Use a verified matching release.py review folder')
    promote(p.parse_args())

