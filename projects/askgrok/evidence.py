"""Private reference gathering for an independent concept. No user accounts or files."""
from pathlib import Path
import sys
import json
import hashlib
from urllib.parse import urljoin
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import requests
from bs4 import BeautifulSoup
REF=P/'references'

SOURCES={
    'bot':'https://x.ai/bot',
    'chat':'https://grok.com/product/grok',
    'brand':'https://spacexsi.com/brand',
    'guides':'https://grok.com/guides/bot',
    'best':'https://learn.grok.com/learn/article/grok-bot-best-practices',
    'rules':'https://docs.grok.com/grok-bot/approvals-security-and-privacy',
    'team':'https://docs.grok.com/grok-bot/create-a-team-bot',
    'usage':'https://spacexsi.com/legal/brand-guidelines',
    'mail':'https://grok.com/guides/bot/ai-marketing-bot-ads-outbound',
    'start':'https://grok.com/guides/bot/grok-bot-101',
    'account':'https://docs.grok.com/grok-bot/computer-and-apps',
    'thread':'https://slack.com/help/articles/115000769927-Use-threads-to-organize-discussions',
    'buttons':'https://docs.slack.dev/reference/block-kit/block-elements/button-element/',
    'action':'https://docs.slack.dev/reference/block-kit/blocks/actions-block/',
    'support':'https://help.x.com/en/using-x/about-grok',
}
def source(url,key=None):
    if key is None:
        key,url=url,SOURCES[url]
    REF.mkdir(parents=True,exist_ok=True)
    file=REF/f'{key}.html'
    actual=url
    if not file.exists():
        r=requests.get(url,timeout=12)
        print(key,r.status_code,r.url,len(r.content),flush=True)
        if not r.ok:return None
        file.write_bytes(r.content)
        actual=r.url
    html=file.read_bytes()
    doc=BeautifulSoup(html,'html.parser')
    links=[{'label':a.get_text(' ',strip=True)[:100],'url':urljoin(actual,a['href'])}
            for a in doc.select('a[href]')]
    media=[{'label':a.get('alt',''),'url':urljoin(actual,a['src'])}
            for a in doc.select('img[src],video[src],source[src]')]
    (REF/f'{key}.json').write_text(json.dumps(dict(page=url,actual=actual,
         sha256=hashlib.sha256(html).hexdigest(),links=links,media=media),
         indent=2,ensure_ascii=False),encoding='utf-8')
    return doc
def review(key):
    s=source(key)
    if s is None:return
    print(key,'title',s.title.get_text() if s.title else 'untitled','graphics',len(s.find_all('svg')))
    rows=json.loads((REF/f'{key}.json').read_text(encoding='utf-8'))
    print('links',[(a['label'],a['url']) for a in rows['links'] if any(w in a['url'] for w in
                   ('.zip','.svg','docs.','/brand','/bot/','guide','help.'))][:20])
    print('media',[(a['label'],a['url']) for a in rows['media']][:5])
if __name__=='__main__':
    guard.budget(P,10)
    for k in sys.argv[1:] or SOURCES:
        try:review(k)
        except Exception as e:print(k,str(e)[:200],flush=True)
