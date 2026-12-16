from fetch import *
def items(theme):
    p=grab('https://mixkit.co/free-sound-effects/'+theme+'/',f'refs/fx-{theme}.html')
    text=read(p)
    found=re.findall(r'[\s\S]{1,660}<h2[^>]*>([\s\S]{1,190}?)</h2>[\s\S]{1,2400}?(?:\/|sfx[- ]?)([0-9]{2,6})(?:\/|[.])',text)
    h=BeautifulSoup(text,'html.parser')
    for el in h.select('h2')[:31]:
        branch=str(el.parent.parent.parent)
        ids=list(dict.fromkeys(re.findall(r'(?:\/|sfx[- ]?)([0-9]{2,6})(?:\/|[.])',branch)))
        print(el.get_text(strip=True),ids[:2])
    if theme=='paper':
        ix=text.find('Paper slide')
        Path('refs/sound-data.txt').write_text(text[max(ix-850,0):ix+2100],encoding='utf-8')
if __name__=="__main__":
    grab('https://mixkit.co/license/modal/sfxFree/','refs/fx-terms.html')
    for theme in sys.argv[1:]:
        try:items(theme)
        except Exception as e:print(e)
