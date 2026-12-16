from gather import *
AUDIO={'count':('davidbain',135648),'keyboard':('grcekh',546166),'paper':('SecureSubset',783784),'audience':('BeeProductive',379280),'catch':('elonen',15477)}
FONT={'dmsans':'DMSans[opsz,wght]','instrumentsans':'InstrumentSans[wdth,wght]'}

def take_sfx(key,who,num):
    filename=f'fs{num}'
    p=page(f'https://freesound.org/people/{who}/sounds/{num}/',filename)
    lic=next(a['href'] for a in p.select('a[href]') if 'creativecommons.org/' in a['href'])
    print(p.title.text, lic)
    if 'creativecommons.org/publicdomain/zero/1.0' in lic:
        urls=re.findall(r'https://cdn.freesound.org/previews/[^"\s<>]+?hq\.mp3',str(p))
        url=next(u for u in urls if f'/{num}_' in u)
        fetch(url,S/(key+'.mp3'))

def font(alias,name):
    base='https://raw.githubusercontent.com/google/fonts/main/ofl/'+alias+'/'
    fetch(base+'OFL.txt',ROOT/'fonts'/(alias+'-OFL.txt'))
    fetch(base+name+'.ttf',ROOT/'fonts'/(alias+'.ttf'))

if __name__=='__main__':
    for alias,name in FONT.items():
        try:font(alias,name)
        except Exception as e:print(e)
    for k,data in AUDIO.items():
        try:take_sfx(k,*data)
        except Exception as e:print(e)
    for name,url in [('captions','https://www.descript.com/captions'),('tutorial','https://www.descript.com/blog/article/how-to-use-descript')]:
        try:
            p=page(url,name)
            for x in p.select('img[alt]'):
                a=x.get('src','')
                if 'svg' not in a and 'logo' not in a and 'sanity' in a:print(x['alt'][:65],a[:115])
        except Exception as e:print(e)
