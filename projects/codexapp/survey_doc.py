from base import *
from bs4 import BeautifulSoup
import re
for n in (1,2,3):
    doc=BeautifulSoup((SEE/f'fig{n}.html').read_text('utf8'),'html.parser')
    places=[]
    for i,element in enumerate(doc.find_all('svg')):
        paths=[p.get('d','')for p in element.find_all('path')]
        bb=element.get('viewbox','')
        places.append(dict(box=bb,paths=paths,txt=str(element)))
        element.replace_with('icon'+str(i))
    save(SEE/f'guide{n}-icons.json',places)
    lines=[]
    for el in doc.find_all(True):
        parent=el.parent
        label=' '.join(s.strip()for s in el.find_all(string=True,recursive=False)if s.strip())
        attrs={k:v for k,v in el.attrs.items()if k in ('style','class') or k.startswith('data-documentation')}
        line=(' '*len(list(el.parents))+ el.name+' '+(' '.join(el.get('class',[])))+' '+str(el.get('style',''))+'  '+label)
        lines.append(line)
    (SEE/f'anatomy{n}.txt').write_text('\n'.join(lines),'utf8')
    print(n,doc.figure.attrs.get('data-documentation-canonical-frame'),len(lines),len(places))
    print(" ".join(doc.stripped_strings)[(1310 if n==1 else 0):][:590].encode('ascii','replace').decode())
for n in ['glitch','house']:
    name='nihilore' if n=='glitch' else 'nhouse'
    q=BeautifulSoup((RAW/(name+'.html')).read_text('utf8'),'html.parser')
    for el in q.select('a[href*="Semantic-Satiation"]'):
        print(el.parent.parent.parent.parent.get_text(' ',strip=True)[:330].encode('ascii','replace').decode())
