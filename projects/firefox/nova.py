from pathlib import Path
import re,zipfile,sys
ROOT=Path(__file__).resolve().parent
def read_archive(pattern,idx=None):
    with zipfile.ZipFile(ROOT/'refs'/'nova.zip') as archive:
        files=[f for f in archive.namelist() if f.endswith(pattern)]
        if len(files)!=1 and idx is None:raise ValueError((pattern,files))
        return archive.read(files[idx or 0])
def css(pattern):
    return read_archive(pattern).decode('utf-8')
def inspect(pattern,keywords='',limit=24,spread=0):
    txt=css(pattern)
    lines=txt.splitlines()
    matched={i+j for i,line in enumerate(lines) if re.search(keywords,line,re.I) for j in range(-spread,spread+1)}
    print(pattern,len(lines),'lines')
    for i in sorted(matched)[:limit]:
        if i>=0 and i<len(lines):print(i+1,lines[i].strip()[:134])
if __name__=='__main__':
    inspect(*sys.argv[1:3],*(int(v) for v in sys.argv[3:]))

