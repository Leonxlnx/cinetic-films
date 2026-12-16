from fetch import *
import zipfile
slugs=('electron','all-out-1','persona-non-grata','cosmotronic','prelude-4')
if __name__=="__main__":
    for key in slugs:
        d=load('refs/'+key+'.json')
        try:grab(d['fileUrl'],f'sound/{key}.mp3')
        except Exception as e: print(key,str(e)[:160])
    url=next(i['href'] for i in page('brand').select('a[href]') if i['href'].endswith('.zip'))
    z=zipfile.ZipFile(grab(url,'refs/brand.zip',45000000))
    print(len(z.namelist()))
    print('\n'.join(x for x in z.namelist() if x.endswith('.svg') and not x.startswith('__MACOSX'))[:1300])
