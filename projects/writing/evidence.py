from inputs import *
base='https://support.apple.com'
guides={
'guide':base+'/guide/mac-help/writing-tools-write-improve-summarize-mchldcd6c260/mac',
'guide26':base+'/guide/mac-help/mchldcd6c260/26/mac/26',
'notes':base+'/guide/notes/not9474646a9/mac',
'press':'https://www.apple.com/newsroom/2024/10/apple-intelligence-is-available-today-on-iphone-ipad-and-mac/',
}
for slug in sys.argv[1:]:
    url=guides[slug]
    h=html(slug,url)
    for n,im in enumerate(h.select('img')):
        if not (im.get('alt','').startswith('The') or 'Writing Tools' in im.get('alt','')):continue
        print(n,im.get('alt','')[:68],str(im.get('src'))[:100])
        u=urljoin(url,im['src'])
        if 'Writing Tools' in im['alt']:get(A/(slug+str(n)+Path(u).suffix),u,url)
    print([a.get('href') for a in h.select('a[href]') if 'Writing Tools' in a.get_text(' ',strip=True)])

