"""Audit the local source-to-credit chain. This report stays in private refs."""
from media import *
import re,zipfile,collections
ARCHIVE='refs/downloads.jsonl'
PRIMARY=('refs/brand.html','refs/brand.zip','refs/design.html','refs/tab.html',
         'refs/agent.html','refs/confirm-demo.html','refs/confirm-demo.png')
def sources():
    files={x['path']:x for x in map(json.loads,read(ARCHIVE).splitlines())}
    records=[]
    def checked(p):
        key=files[p]
        assert Path(p).stat().st_size==key['bytes'],p
        assert hashfile(p)==key['sha256'],p
        records.append(key)
        return key
    credits=read('credits.md')
    short=read('public.txt')
    for s in (credits,short):
        assert 'Make It Jump' in s and 'June 2026' in s
        assert 'https://forum.cursor.com/t/cursor-is-now-grok-build/179623' in s
        assert 'November 30, 2026' in s and 'Grok Build' in s
        assert 'mixkit.co' not in s and 'assets.mixkit' not in s
        assert not re.search(r'[A-Za-z]:[\\/]',s.replace('https://',''))
    for p in PRIMARY:
        checked(p)
    with zipfile.ZipFile('refs/brand.zip') as z:
        mark=Path('assets/LOCKUP_HORIZONTAL_2D_LIGHT.svg')
        exact=[k for k in z.namelist() if k.startswith('General Logos/') and Path(k).name==mark.name]
        assert len(exact)==1,exact
        assert z.read(exact[0])==mark.read_bytes()
    item=load('refs/all-out-1.json')
    page=checked('refs/all-out-1.html')
    mp3=checked('sound/all-out-1.mp3')
    assert item['url']==page['source'] and item['fileUrl']==mp3['source']
    license='https://creativecommons.org/licenses/by/4.0'
    assert license in read(page['path'])
    for s in (credits,short):
        for value in (license,item['title'],item['artistName'],item['url']):
            assert value in s,value
    checked('refs/fx-terms.html')
    effects=read('refs/available-fx.txt')
    selection=collections.defaultdict(list)
    for event in load('refs/mix-log.json')['events']:
        for layer in event['layers']:
            take=layer['index']
            selection[take].append({k:layer[k] for k in ('source_in','source_out','contact',
                'speed','reverse','shift')}|{'frame':event['frame']})
    titles={}
    for i in sorted(selection):
        source=checked(f'refs/take-{i}.html')
        wav=checked(f'sound/take-{i}.wav')
        assert wav['source'] in read(source['path'])
        matches=set(re.findall(r"^([^\r\n]+?) \['"+str(i)+r"'\]\s*$",effects,re.M))
        assert len(matches)==1,(i,matches)
        title=matches.pop()
        assert title+' ('+str(i)+')' in credits and title+' '+str(i) in short,title
        titles[i]=title
    assert len(titles)==11
    for name in ('onest','ibm','inter'):
        checked(f'assets/{name}.ttf')
        checked(f'assets/{name}-OFL.txt')
    result=dict(checked=now(),note='Private working records. See credits.md for public attribution.',
        files=records,mark_origin=exact[0],mark=digest(mark),music=item,license=license,
        effect_titles=titles,effect_cuts=selection,public=[digest('public.txt'),digest('credits.md')])
    save('refs/source-check.json',result)
    print(pulse(),len(records),'source hashes',len(titles),'licensed effects',
          sum(map(len,selection.values())),'layers','exact logo',mark.name)
    return result
if __name__=='__main__':sources()
