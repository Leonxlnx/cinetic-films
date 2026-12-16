"""Download an AudioObject's own free CC0 rendition. Fallback only to other
renditions explicitly listed in the same source metadata.
"""
from pickbank import *
def recording(key):
    url=site+MAP[key]+'.html'
    item=fetch(url,'effects-'+key+'.html')
    doc=soup(item)
    title=doc.find('h1').get_text(' ',strip=True)
    visible=' '.join(doc.get_text(' ',strip=True).split())
    if not ('CC0' in visible and 'Joseph SARDIN' in visible):
        raise ValueError('No verified rights for '+title)
    media=[json.loads(tag.string.strip())for tag in doc.find_all('script',type='application/ld+json') if tag.string and 'AudioObject' in tag.string]
    candidates=[q for q in media if q.get('@type')=='AudioObject']
    assert len(candidates)==1
    obj=candidates[0]
    assert obj['isAccessibleForFree']
    versions={v['encodingFormat']:v for v in obj['encoding']}
    errors=[]
    for fmt in ('audio/wav','audio/flac','audio/mpeg'):
        if fmt not in versions:continue
        row=versions[fmt]
        direct=row['contentUrl']
        name='source-'+key+Path(direct).suffix
        try:
            asset=fetch(direct,name,url,AUDIO,cap=14)
            expected=int(row.get('contentSize','0'))
            actual=asset.stat().st_size
            if expected and abs(expected-actual)>max(4096,expected*.05):raise ValueError((expected,actual))
            report=dict(key=key,title=title,source=url,canonical=obj['url'],asset=here(asset),
                        declared=expected,bytes=actual,sha256=sign(asset),encoding=fmt,
                        duration=obj['duration'],license='CC0 1.0',author='Joseph SARDIN',
                        terms='https://bigsoundbank.com/licenses.html',direct=direct)
            save(AUDIO/(key+'.json'),report)
            print(key,title,fmt,actual,len(errors),flush=True)
            return
        except Exception as e:
            errors.append(str(e))
    raise RuntimeError([key,errors])
if __name__=='__main__':
    for k in sys.argv[1:]or MAP:
        room()
        try:recording(k)
        except Exception as e:print(type(e).__name__,e,flush=True)
