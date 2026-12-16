from collect import *
from urllib.parse import unquote
pages['nihilore']='https://www.nihilore.com/glitch'
pages['nhouse']='https://www.nihilore.com/house'
def sample(k,n):
    links=load(SEE/(k+'-list.json'))
    link=links[n]
    stem=k[1]+str(n)
    try:
        p=fetch(link,stem+'.mp3',pages[k],AUDIO,cap=20)
        print(stem,p.stat().st_size,unquote(link).split('/')[-1],flush=True)
    except Exception as e:print(str(e)[:90])
def findimg():
    for k in ('product','launch','browser','announcement'):
        doc=soup(RAW/(k+'.html'))
        cards=[]
        for tag in doc.find_all('svg'):
            name=str(tag.parent.get('class',''))[:92]
            text=tag.parent.get_text(strip=True)
            data=str(tag)
            if 'codex' in (name+text+data).lower()or 'cloud' in data.lower() or ('path' in data and len(data)>1300):
                num=len(cards)
                (SEE/f'{k}-vector-{num}.svg').write_text(data,'utf8')
                cards.append([num,text[:30],name[:42],tag.get('viewbox'),len(data)])
        save(SEE/(k+'-vectors.json'),cards)
        print(k,len(cards),[q[:2]for q in cards if 'codex'in str(q).lower()][:6])
    for key in ('browser','announcement'):
        s=(RAW/(key+'.html')).read_text('utf8').replace('\\"','"')
        path=list(dict.fromkeys(re.findall(r'[/.][-\w./:]+?\.(?:png|webp|svg|jpe?g|mp4|webm|m3u8)',s)))
        print(key,[q[-70:]for q in path if re.search('codex|annotat|browser|front.end|comment',q,re.I)][:12])
        save(SEE/(key+'-files.json'),path)
        if key=='browser':
            for j,q in enumerate(path):
                if not re.search('annotat|comment|browser',q,re.I) or not re.search('webp|png|jpg',q,re.I):continue
                try:fetch(urljoin(pages[key],q),f'guide{j}.'+q.split('.')[-1],pages[key])
                except Exception as e:print(str(e)[:60])
    for key in ('product','launch','announcement'):
        thumb=load(SEE/(key+'-assets.json'))['extra'][0]
        try:fetch(thumb,key+'-opengraph.png',pages[key])
        except Exception as e:print(str(e)[:80])
    for tag in ('Built','Designed'):
        pic=next(q[1] for q in load(SEE/'product-assets.json')['media']if '/'+tag+'.png' in q[1])
        try:fetch(pic,tag.lower()+'.webp',pages['product'])
        except Exception as e:print(str(e)[:90])
if __name__=='__main__':
    findimg()
    for k,n in [('nihilore',1),('nihilore',2),('nihilore',3),('nihilore',6),('nihilore',9),('nhouse',3),('nhouse',5),('nhouse',8),('nhouse',12)]:sample(k,n)
