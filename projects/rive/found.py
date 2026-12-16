"""Obtain publicly supplied CC0 web audio only. Retain the source pages."""
from desk import *
import re
sources={'button':'DSAron/sounds/796610','flick':'alienistcog/sounds/125306','flutter':'Aquafeniz/sounds/468113','elastic':'craigsmith/sounds/481898','breeze':'gerainsan/sounds/638318'}
def found():
    records={}
    for k,s in sources.items():
        try:
            url='https://freesound.org/people/'+s+'/'
            p=get(url,R/f'{k}.html').read_text(encoding="utf-8")
            def meta(tag):return re.search(f'property="og:audio:{tag}" content="([^"]+)"',p)[1]
            rights=re.search(r'''(https?://creativecommons.org/[^"'\s]+)''',p)[1]
            print(k,meta('artist'),meta('title'),rights,flush=True)
            if 'publicdomain/zero/1.0' not in rights:continue
            track=re.search(r'data-static-file-url="(https://cdn.freesound.org/previews/[^"]+-hq.mp3)"',p)[1]
            get(track,M/f'{k}.mp3')
            records[k]=dict(page=url,title=meta('title'),recordist=meta('artist'),license=rights,source=track)
        except Exception as e:print(k,str(e)[:175])
    save(N/'foley.json',records)
if __name__=='__main__':found()
