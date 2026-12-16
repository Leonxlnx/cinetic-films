"""Cache only publicly released, downloadable artist tracks for local audition."""
from desk import *
import re,html as h
CAND={'nudisco':[7,15],'house':[0,10],'drum-n-bass':[1,12]}
def entries():
    release={}
    for section,idx in CAND.items():
        page='https://www.nihilore.com/'+section
        doc=get(page,R/(section+'.html')).read_text(encoding='utf-8')
        players=re.findall(r'<div\b[^>]*?class="sqs-audio-embed"[^>]+>',doc)
        for i in idx:
            attrs=dict(re.findall(r'(?:data-)([\w-]+)="(.*?)"',players[i]))
            title=h.unescape(attrs['title'])
            assert title not in ('Monolithic','This Time is Precious','This Time Is Precious')
            name=section[0]+str(i)
            release[name]=dict(song=title,source=h.unescape(attrs['url']),page=page)
    return release
if __name__=='__main__':
    all=entries()
    save(N/'songs.json',all)
    for name,row in all.items():
        try:
            fn=get(row['source'],M/(name+'.mp3'))
            print(name,row['song'],fn.stat().st_size,flush=True)
        except Exception as e: print('Could not fetch',row,e,flush=True)
