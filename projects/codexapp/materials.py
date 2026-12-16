from collect import *
import html
if __name__=="__main__":
    for key in ('announcement','product','launch','brand','browser'):
        page=RAW/(key+'.html')
        body=page.read_text('utf8')
        images=load(SEE/(key+'-assets.json'))
        print(key,images['extra'][:1])
        print([(i,q[1].split('/')[-1][:16])for i,q in enumerate(images['media'])if q[0]!='img'][:18])
        matches=[html.unescape(s).replace('\\u0026','&')for s in re.findall(r'https://[^ \\\\"]+',body)]
        watch=sorted(set(x.split('?')[0] for x in matches if re.search('codex|annotat|browser|front.end|comment|m3u8|.mp4|.webm|mux.com',x,re.I)))
        print([x[-84:]for x in watch if re.search(r'\.[a-z0-9]{2,5}$|mux.com',x)][:12])
        save(SEE/(key+'-urls.json'),dict(all=sorted(set(matches)),watch=watch))
    for k,url in [('nihilore','https://www.nihilore.com/glitch'),('nlicense','https://www.nihilore.com/license'),('nhouse','https://www.nihilore.com/house'),('nelect','https://www.nihilore.com/electronic')]:
        try:
            doc=soup(fetch(url,k+'.html'))
            body=str(doc)
            links=list(dict.fromkeys(re.findall(r'https://[^ \\\\\"<>]+?\.mp3',body)))
            save(SEE/(k+'-list.json'),links)
            print(k,len(links),[x.split('/')[-1][:28] for x in links[:14]])
            if 'license' in k:print(' '.join(doc.stripped_strings)[:450])
        except Exception as e:print(str(e)[:75])
