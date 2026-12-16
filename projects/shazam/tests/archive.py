"""Record the dated pre-render copy of the opening curtain choreography.

The original part receipts and their picture digests stay byte-for-byte intact.
Fresh renders include this module directly. This check is archival, specific
to the dated first batch, and unnecessary for fresh renders.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import master as m
from datetime import datetime,timezone

PRIOR='de024257a3c328b88537d15a36541850c3b389fc1a3d266282ae9c2d72e6f61b'
CURTAIN='8e223065f51549f2f31450b2fcfc44248cc9805258990c3b99774e1cae3e375d'
def clock(t):return datetime.fromtimestamp(t,tz=timezone.utc).isoformat()
def certify():
    folder=m.C/'master'
    original=m.ROOT/'concert.py'
    archive=m.C/'native-a.src'/'concert.py'
    dated=folder/f'inputs-{PRIOR[:16]}.json'
    if m.sha(archive)!=CURTAIN or m.sha(original)!=CURTAIN:
        raise ValueError('Opening camera choreography changed')
    if not original.stat().st_mtime<archive.stat().st_mtime<dated.stat().st_mtime:
        raise ValueError('Unable to verify that this is a pre-render copy')
    old=m.json.loads(dated.read_text('utf8'))
    if m.recipe_digest(old)!=PRIOR:raise ValueError('Stored picture recipe changed')
    current=m.manifest()
    old['files']['shazam/concert.py']=CURTAIN
    if old!=current:raise ValueError('Other picture input changes detected')
    current_stamp=m.recipe_digest(current)
    receipts={}
    for i in [1,2,3]:
        path,receipt=m.names(folder,i)
        item=m.json.loads(receipt.read_text('utf8'))
        if item['signature']!=PRIOR or item['sha256']!=m.sha(path):
            raise ValueError('Prior receipt changed')
        if not dated.stat().st_mtime<=path.stat().st_mtime<receipt.stat().st_mtime:
            raise ValueError('Dates do not verify')
        receipts[receipt.name]=m.sha(receipt)
    report=dict(prior_recipe=PRIOR,current_recipe=current_stamp,curtain_sha256=CURTAIN,
                receipts=receipts,archive='cache/native-a.src/concert.py',
                edited=clock(original.stat().st_mtime),copied=clock(archive.stat().st_mtime),
                first_manifest=clock(dated.stat().st_mtime))
    (folder/'first-pass-archive.json').write_text(m.json.dumps(report,indent=2),encoding='utf8')
    for i in [1,2,3]:m.checked_piece(folder,i,current_stamp)
    print(report)
if __name__=='__main__':certify()

