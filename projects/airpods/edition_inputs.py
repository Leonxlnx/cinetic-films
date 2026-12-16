"""Resolve read-only film inputs on the local workstation. Entirely offline."""
from pathlib import Path
import argparse,hashlib,json,sys,os
HERE=Path(__file__).resolve().parent
PROJECTS=HERE.parent
sys.path.insert(0,str(PROJECTS))
from guard import gentle,budget
gentle()
WORKSPACE=os.environ.get('AFTER_HOURS_WORKSPACE')
REFERENCE=Path(WORKSPACE).resolve()/'projects' if WORKSPACE else None
LOCAL=(HERE/'source',HERE,PROJECTS/'assets')
REFERENCE_FILES=() if REFERENCE is None else (REFERENCE/'airpods'/'source',REFERENCE/'airpods',REFERENCE/'assets')

def existing(name):
    if Path(name).name!=name:raise ValueError('Specify a local filename only')
    candidates=LOCAL+REFERENCE_FILES
    return next((folder/name for folder in candidates if (folder/name).is_file()),HERE/'source'/name)
def fonts():
    group=('apple-white.svg','Book.ttf','Text.ttf','Semibold.ttf')
    return next((p for p in LOCAL+REFERENCE_FILES if all((p/f).exists() for f in group)),HERE/'source')
def resource(name):
    item=existing(name)
    if not item.is_file():raise FileNotFoundError(f'{name} is missing. See the input preparation section of README.md.')
    return item
def verify():
    receipt=json.loads((HERE/'reference.json').read_text('utf8'))
    wrong=[];missing=[]
    for name,digest in receipt['assets'].items():
        budget(HERE)
        f=PROJECTS/name if name=='ink.py' else existing(name)
        if name in ('apple-white.svg','Book.ttf','Text.ttf','Semibold.ttf'):f=fonts()/name
        if not f.is_file():
            missing.append(name);continue
        with f.open('rb') as stream:actual=hashlib.file_digest(stream,'sha256').hexdigest()
        if actual!=digest:wrong.append(name)
        print(name,actual,flush=True)
    if missing:print('Missing',', '.join(missing))
    if wrong:print('Different from the production reference',', '.join(wrong))
    if missing or wrong:return 1
    print(len(receipt['assets']),'verified production inputs')
    return 0
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--offline',action='store_true',help='Check the local production files')
    parser.parse_args()
    sys.exit(verify())
