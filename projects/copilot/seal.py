"""Verify the single technical pickup from independent camera and audio receipts."""
from pathlib import Path
import ast,zipfile,hashlib,sys,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
def read(path):
    return json.loads((ROOT/path).read_text('utf8'))
def save(path,data):
    (ROOT/path).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
def run():
    budget(ROOT)
    a=read('parts/master-a/state.json')
    b=read('parts/master-b/state.json')
    assert b['previous']==a['name'] and b['changed']==['press.frag'] and b['pickups']==[['name',2365,2616]]
    assert a['chunks'][:-1]==b['chunks'][:-1]
    assert b['chunks'][-1]['first']==2365 and b['chunks'][-1]['stop']==2616
    assert all(a['render'][k]==b['render'][k] for k in ('assets','records','settings','schedule'))
    pattern={}
    for node in ast.parse((ROOT/'wall.py').read_text('utf8')).body:
        if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ('PATTERN','CORRECTION'):
            pattern[node.targets[0].id]=ast.literal_eval(node.value)
    key='copilot/press.frag'
    with zipfile.ZipFile(ROOT/'parts/master-a/source.zip') as pre,zipfile.ZipFile(ROOT/'parts/master-b/source.zip') as post:
        assert [x for x in pre.namelist() if pre.read(x)!=post.read(x)]==[key]
        text=pre.read(key).decode('utf8').replace('\r\n','\n')
        assert text.replace(pattern['PATTERN'],pattern['CORRECTION'])==post.read(key).decode('utf8').replace('\r\n','\n')
    results={q['frame']:q for q in read('research/closed-stock/coverage.json')}
    assert set(range(2365,2616))<=results.keys()
    for tag in ('before','after'):
        record=a if tag=='before' else b
        for label,target in record['chunks'][-1]['frame_hashes'].items():
            assert results[int(label)][tag+'_sha256']==target
    ident=read('research/lock/identity.json')
    stamp=read('research/lock/printing.json')
    assert ident['source']==stamp['camera']==a['render']['hash']
    changed=[]
    for label,stored in ident['frame_hashes'].items():
        if int(label) not in results:continue
        row=results[int(label)]
        assert stored==row['before_sha256']
        if stored!=row['after_sha256']:changed.append(int(label))
        ident['frame_hashes'][label]=row['after_sha256']
    final_id=b['render']['hash']
    changes=dict(prior_camera=ident['source'],corrected_camera=final_id,
         correction='Continue the print over adjoining closed edges after the last page turn.',
         first=2365,last=2615,changed_file=key,reused_first_chapters=16,
         before_outliers=sum(r['before']['over40'] for r in results.values() if 'before' in r),
         after_outliers=sum(r['after']['over40'] for r in results.values() if 'after' in r),
         comparison='Unprinted center, local difference greater than 40 code values against a five-by-five median, 251 frames.',
         changed_independent_samples=changed)
    ident=dict(source=final_id,frame_hashes=ident['frame_hashes'],contact_test=changes)
    stamp['name_correction']=changes
    stamp['camera']=final_id
    for target in ('audit-a','audit-b'):
        assert hashlib.sha256((ROOT/target/'source-matches.json').read_bytes()).hexdigest()=='d5ce1af65f1adc35d9b8296e0ef4c491f9ef08dd23f605516450f86c73b52b09'
    save('research/lock/closed.json',ident)
    save('research/lock/closed-print.json',stamp)
    print(changes)
if __name__=='__main__':run()
