"""Recheck the live example, campaign phrases and source ledger as one small ticket."""
from base import *
import subprocess
def run(*a):
    room()
    subprocess.run([sys.executable,'-B',str(H/a[0]),*a[1:]],check=True)
if __name__=='__main__':
    run('recipe.py','site')
    run('read_audit.py','--key','reads-hd','--target','final')
    root=H.parent.parent
    cli=root/'cinetic-studio'/'scripts'/'review.py'
    result=subprocess.run([sys.executable,'-B',str(cli),'--plan',str(H/'edit.json'),
           '--fps','60','--seconds','45'],stdout=subprocess.PIPE,check=True)
    data=json.loads(result.stdout)
    print('editorial',data.get('product_frames'),data.get('questions'),flush=True)
    save(SEE/'campaign.json',data)
    from screen import captions
    from media import validate_stems
    pair,fs=captions()
    assert len(fs)==39 and pair[0].size[0]==1170
    print('reader',len(fs),pair[0].size,'stems',validate_stems()['samples'])
