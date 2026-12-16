"""Pick the original assets relevant to the staged interface."""
from fetch import *
from urllib.parse import unquote
def direct_asset(site,src,key):
    parsed=unquote(src).split('?url=')[-1].split('&w=')[0]
    return grab(urljoin(site,parsed),key)
def old(id,url):
    urls[id]=url
    doc=page(id)
    h=read('refs/'+id+'.html')
    for i,img in enumerate(doc.select('img')):
        src=img.get('src','')
        alt=img.get('alt','')
        if not src or 'avatar' in src or 'logo' in src:continue
        print(i,alt[:64],unquote(src).split('/')[-1][:60])
        if any(s in alt.lower() for s in ('chat','model','tab','edit','review','diff')):
            try:direct_asset(url,src,f'refs/{id}-source-{i}.jpg')
            except Exception as e:print(e)
    print(re.findall(r'.{0,7}?(?:playbackId).{0,125}',h)[:7])
if __name__=="__main__":
    for id,url in [('agent',urls['agent']),('tabupdate','https://cursor.com/blog/tab-update'),('tabdemo','https://cursor.com/changelog/0-50'),('changes','https://cursor.com/changelog/2-0')]:
        try:old(id,url)
        except Exception as e:print(e)
    for id,url in [('review','https://docs.grok.com/build/agents-window/agent/agent-review.md'),('next','https://docs.grok.com/build/agents-window/help/ai-features/tab.md')]:
        try:grab(url,f'refs/{id}.md')
        except Exception as e:print(e)
