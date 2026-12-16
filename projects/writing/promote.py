"""Publish only a measured, hash-checked candidate to this film's local release names."""
from inputs import *
from master import CUES,picture
from receipt import probe,jsonread,save
from shutil import copyfile
from PIL import Image
import argparse

def promote(o):
    name='master-'+o.key
    movie=V/(name+'.mp4')
    cues=V/(name+'-cues.json')
    poster=V/(o.art+'.jpg')
    data=jsonread(movie.with_suffix('.json'))
    checked=jsonread(V/(name+'-verification.json'))
    report=jsonread(V/(name+'-proof')/'report.json')
    cover=jsonread(V/(o.art+'-receipt.json'))
    assert checked['movie_sha256']==checked['streams']['movie']==digest(movie)==data['movie']['sha256']
    assert checked['review_exit']==0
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
                 proof='review/'+name+'-proof/report.json')
    save(V/(name+'-release.json'),receipt)
    print(receipt['files'],report['audio'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='a')
    p.add_argument('--art',default='cover-d')
    promote(p.parse_args())

