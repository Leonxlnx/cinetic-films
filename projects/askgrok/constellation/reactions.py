"""Cache the four attributed reaction glyphs used within the Slack message examples."""
import os,sys,hashlib,json
from pathlib import Path
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C.parents[1]))
import guard
guard.gentle()
import requests

BASE='https://raw.githubusercontent.com/twitter/twemoji/v14.0.2/'
FILES=['LICENSE-GRAPHICS']+[f'assets/svg/{name}.svg' for name in ['1f44d','2705','2764','1f44f']]
def main():
    folder=C/'reactions'
    folder.mkdir(exist_ok=True)
    records=[]
    for resource in FILES:
        file=folder/resource.split('/')[-1]
        url=BASE+resource
        if not file.exists():
            r=requests.get(url,timeout=8)
            r.raise_for_status()
            file.write_bytes(r.content)
        records.append(dict(path=file.name,url=url,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
        print(file.name,file.stat().st_size)
    (folder/'sources.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
if __name__=='__main__':main()
