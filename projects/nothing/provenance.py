"""Verify the licensed production inputs retained with this local project."""
from common import *
import hashlib,json,re
from html import unescape
import importlib.metadata as md

MUSIC='https://freemusicarchive.org/music/grumplefunk/single/baryon/'
BY='https://creativecommons.org/licenses/by/4.0/'
ZERO='https://creativecommons.org/publicdomain/zero/1.0/'
FOLEY=['655322','696760','553077','696755','271010','352875','413838','696763']
deps=('moderngl','glcontext','numpy','scipy','skia-python','Pillow','fonttools',
      'uharfbuzz','opencv-python-headless','soundfile','pyloudnorm')
def sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def describe(path,source,licence,use):
    return {'path':path.relative_to(D).as_posix(),'bytes':path.stat().st_size,
            'sha256':sha(path),'source':source,'licence':licence,'use':use}
def collect():
    records=json.loads((R/'recordings.json').read_text(encoding='utf8'))
    page=(R/'fmt0.html').read_text(encoding='utf8')
    data=json.loads(unescape(re.search(r"data-track-info='([^']+)'",page).group(1)))
    assert data['url']==MUSIC and data['title']=='Baryon' and data['id']==244640
    assert BY.rstrip('/') in page and 'Grumplefunk' in page
    assert sha(M/'fmt0-CC.mp3')=='fdfbc60d12b5ceffe6eef7d51a9062c2004a8eed5af6284053614c601f8e6844'
    urls={path:url for _,path,url in (row.split('\t') for row in (R/'urls.tsv').read_text(encoding='utf8').splitlines() if row.count('\t')==2)}
    files=[
        describe(A/'InstrumentSans.ttf',urls['assets/InstrumentSans.ttf'],
                 'https://github.com/google/fonts/blob/main/ofl/instrumentsans/OFL.txt','Shaped Instrument Sans outlines'),
        describe(M/'fmt0-CC.mp3',MUSIC,BY,'Baryon by Grumplefunk, four passages synchronized and mixed')
    ]
    text=(D/'mix.py').read_text(encoding='utf8')
    assert set(re.findall(r'p\.cut\([^,]*,(\d{6}),',text))==set(FOLEY)
    for num in FOLEY:
        row=records[num]
        assert row['license']==ZERO and row['source'].endswith('/sounds/'+num+'/')
        files.append(describe(M/row['file'],row['source'],row['license'],row['title']+' by '+row['creator']))
    versions={k:md.version(k) for k in deps}
    return {'title':'Kiprill','python':sys.version.split()[0],'environment':versions,'production_inputs':files}
def audit():
    path=D/'inputs.json'
    if 'record' in sys.argv:
        path.write_text(json.dumps(collect(),ensure_ascii=False,indent=2),encoding='utf8')
    archive=json.loads(path.read_text(encoding='utf8'))
    for item in archive['production_inputs']:
        source=D/item['path']
        if not source.exists() or sha(source)!=item['sha256']:
            raise ValueError(f'Check {source.name} against {item["source"]}')
    print('Checked original inputs',len(archive['production_inputs']))
    for name in ['details','edit','cues','matches']:
        file=D/(name+'.json')
        if not file.exists():continue
        rows=json.loads(file.read_text(encoding='utf8'))
        if name=='details':
            assert 10<=len(rows)<=15
            assert all(0<=f<2700 and 0<=x<1920 and 0<=y<1080 for f,x,y in rows)
            continue
        f=[k['frame'] for k in rows]
        assert f==sorted(set(f)) and 0<=min(f)<=max(f)<2700
        if name=='edit':
            assert f[0]==0 and rows[-1]['kind']=='brand' and rows[-1]['readable']==2588
            for i,r in enumerate(rows):
                assert r['kind'] in {'action','result','product','effect','copy','brand'}
                if 'readable' in r:assert f[i]<=r['readable']<(f[i+1] if i+1<len(f) else 2700)
        elif name=='matches':
            cues=json.loads((D/'cues.json').read_text(encoding='utf8'))
            assert len(cues)==len(rows)
            for a,b in zip(rows,cues):
                assert a['evidence'] in {'match','weak','ambiguous'}
                assert a['frame']==b['frame'] and a['action']==b['action']
        print('Checked',name,len(rows))
if __name__=='__main__':audit()
