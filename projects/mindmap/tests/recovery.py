"""Read-only rehearsal of coverage, receipt validation and review recovery.

Invalid records exist only in this test's memory. The signed MP4 pieces
and JSON receipts are never edited.
"""
from pathlib import Path
import copy,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import master
from space import *

def replay():
    seen=0;rejected=0
    for i in master.PANELS:
        l,r=master.bounds(i)
        assert l==seen and r>l and l%3==0 and r%3==0
        current=master.picture_recipe(i)
        names=set(current['inputs'])
        for f in range(l,r):
            for at in (f-.5,f,f+.5-1.e-5):
                stages=[assets for a,b,assets in master.LOOKS if a<=beat(at)<b]
                assert len(stages)==1
                for item in stages[0]:
                    assert 'mindmap/source/'+item in names,(i,at,item)
        # Placeholder hashes exercise the same recovery path as a real
        # encoder. Production recomputes the digest from the MP4 bytes.
        mock=master.digest(['test',i])
        ok=dict(piece=i,recipe=current,sha256=mock,signature=master.digest(current))
        master.validate_piece(ok,i,mock,current)
        wrong=copy.deepcopy(current)
        wrong['settings']['crf']+=1
        for key,bad in (('piece',i+1),('sha256',master.digest('altered')),
                        ('signature',master.digest('wrong')),('recipe',wrong)):
            try:master.validate_piece({**ok,key:bad},i,mock,current)
            except ValueError:rejected+=1
            else:raise AssertionError(f'Wrong {key} accepted')
        seen=r
    assert seen==master.TOTAL and rejected==len(master.PANELS)*4
    return dict(covered=seen,rejected=rejected)
def review():
    folder=C/'release'
    if not (folder/'review.json').is_file():return
    old=master.read(folder/'review.json')
    mix=master.read(folder/'mix.json')
    mapped={}
    for path,sig in (old['inputs']|mix['recipe']['inputs']).items():
        source=PROJECTS/path
        if not source.exists() or master.sha(source)!=sig:
            source=folder/(source.stem+'-'+sig[:16]+source.suffix)
            mapped[path]=source.name
        assert master.sha(source)==sig,path
    credit=ROOT/'credits.md'
    if old.get('credits') and master.sha(credit)!=old['credits']:
        credit=folder/('credits-'+old['credits'][:16]+'.md')
        assert master.sha(credit)==old['credits']
        mapped['mindmap/credits.md']=credit.name
    assert master.sha(C/'preview.mp4')==old['sha256']
    assert master.sha(folder/'score.wav')==old['mix']==mix['sha256']
    return mapped
if __name__=='__main__':
    print(replay())
    print('Earlier approved files in cache/release',review())
