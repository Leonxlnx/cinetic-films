"""Confirm local files, make the physical font instances, and rebuild the score."""
import argparse,sys
from sources import ROOT,SRC,ARCHIVE,digest,source_files,write,verify
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
import json,shutil

def fonts():
    from letter import instance_path,EDITOR,LABEL,MENU,HEADER,TITLE
    from signet import SIGN,SUB
    settings=(EDITOR,LABEL,MENU,HEADER,TITLE,SIGN,SUB)
    paths=[]
    for row in settings:
        budget(ROOT)
        paths.append(instance_path(*row))
    return paths

def print_score():
    from needle import record
    record('monitor')
    path=ROOT/'monitor-cues.json'
    new=json.loads(path.read_text('utf8'))
    cues=ROOT/'cues.json'
    if cues.exists() and cues.read_bytes()!=path.read_bytes():
        raise ValueError('The compiled score differs from cues.json. Compare with monitor-cues.json before replacing the cue list.')
    if not cues.exists():shutil.copyfile(path,cues)
    if not ARCHIVE.exists():write(new)
    return new
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true',help='Only verify the original assets.')
    args=parser.parse_args()
    if args.check or ARCHIVE.exists():print(verify(),'verified source files',flush=True)
    if args.check:return
    print(len(fonts()),'font instances',flush=True)
    cues=print_score()
    print(len(cues),'timed sounds',verify(),'sources',flush=True)
    print('monitor.wav',digest(ROOT/'monitor.wav'),flush=True)
if __name__=='__main__':main()
