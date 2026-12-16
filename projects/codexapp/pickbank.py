"""Receipts for Joseph Sardin's CC0 productions from the original site."""
from collect import *
MAP={
    'mouse':'apple-magic-mouse-simple-clic-s1742',
    'keys':'slow-macbook-pro-keyboard-1-s1728',
    'silk':'manteau-synthetique-frotte-s1104',
    'palm':'impatient-finger-tapping-1-s1427',
    'paper':'paper-s0785',
    'chime':'chimes-dream-8-s2086'
}
site='https://bigsoundbank.com/'
def visit(k):
    link=site+MAP[k]+'.html'
    item=fetch(link,'effects-'+k+'.html')
    doc=soup(item)
    title=doc.find('h1')
    print(k,link,title.get_text(' ',strip=True)if title else '')
    for elt in doc.find_all(['source','audio','form','option','input']):
        href=elt.get('href') or elt.get('src') or elt.get('action')or elt.get('value') or ''
        if href and re.search(r'wav|mp3|flac|download|zip',href):print(elt.name,href)
    for t in doc.find_all(['a']):
        href=t.get('href','')
        if re.search(r'\.(wav|mp3|flac|zip)$',href):print('direct',href)
if __name__=='__main__':
    fetch(site+'licenses.html','bank-terms.html')
    for k in sys.argv[1:]or ['mouse']:
        try:visit(k)
        except Exception as e:print(type(e).__name__,e)
