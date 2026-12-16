"""Keep licensed editorial sounds private, with their individual source records."""
from gather import *
records={'paper':('Squidocto',493667),'sand':('martinimeniscus',199332),'wind':('craigsmith',675710),'grind':('NahuelMartinez',844329),
    'metal':('tomwilkinson',568786),'stamp':('kermite607',362622),
    'key':('StavSounds',766633),'space':('Capt.Jack',813210),
    'splash':('Fission9',583348),'stream':('hinchinbrook',509547)}
def licensed(k,a,i):
    url=f'https://freesound.org/people/{a}/sounds/{i}/'
    p=get(k+'.html',url)
    doc=p.read_text(encoding='utf-8')
    if 'creativecommons.org/publicdomain/zero/' not in doc:raise ValueError(f'Check the license for {i}')
    clip=re.search(r'https://[^" <>\\]+?'+str(i)+r'_\d+-hq\.mp3',doc)
    if not clip:
        print([i[:170] for i in doc.splitlines() if 'hq.mp3' in i][:2]);return
    file=get(k+'.mp3',clip[0])
    title=re.search(r'<title>(.*?)</title>',doc,re.S)[1]
    title=' '.join(html.unescape(title).strip().split())
    return dict(name=k,author=a,id=i,page=url,title=title,preview=clip[0],file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),license='CC0')
if __name__=='__main__':
    data=[]
    for k,(a,i) in records.items():
        try:
            row=licensed(k,a,i)
            if row:data.append(row)
        except Exception as e:print(e)
    print([x['title'] for x in data])
    (D/'field.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
