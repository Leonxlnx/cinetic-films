"""Gather cleared stills, fonts and a small true-frame cache from the local movie."""
from source import *
from PIL import Image,ImageDraw
from urllib.parse import quote
import subprocess as sp
NOAA={
 "poralia":"okeanos-explorations-seascape-alaska-ex2304-features-still-camera-media-jelly",
 "red":"jellyfish-3",
 "dusky":"daily-image-media-20211103",
 "gulf":"daily-image-media-20201217",
 "siphon":"okeanos-explorations-seascape-alaska-ex2304-gallery-media-dive01-siphonophore",
}
def stills():
    board=Image.new('RGB',(960,672),'#dedde1')
    pen=ImageDraw.Draw(board)
    for i,(k,slug) in enumerate(NOAA.items()):
        try:
            src=page(noaa+slug+'/',k)
            text=' '.join(src.get_text(' ',strip=True).split())
            print(text[text.find('Credit')-90:text.find('Credit')+156],flush=True)
            hrefs=[e['href'] for e in src.find_all('a',href=True) if '.jpg' in e['href'].lower()]
            if len(hrefs)==0:continue
            if 'noaa ocean exploration' not in text.lower():continue
            im=Image.open(grab(hrefs[0],'files/'+k+'.jpg'))
            print('size',im.size,flush=True)
            im.thumbnail((320,300))
            x=(i%3)*320;y=(i//3)*336
            board.paste(im,(x,y))
            pen.text((x+10,y+305),k,fill='#232128')
        except Exception as e: print(e)
    board.save(ROOT/'refs'/'stills.jpg',quality=91)
def fonts():
    for k in ['instrumentsans','mozillatext','inter']:
        url='https://raw.githubusercontent.com/google/fonts/main/ofl/'+k+'/'
        p=grab(url+'METADATA.pb','refs/'+k+'.pb')
        name=re.findall(r'filename: "(.*)"',p.read_text(encoding='utf-8'))[0]
        grab(url+'OFL.txt','files/'+k+'-OFL.txt')
        grab(url+quote(name),'files/'+k+'.ttf')
def pip():
    url='https://www.firefox.com/en-US/firefox/160.0/releasenotes/'
    src=page(url,'later')
    for i,elm in enumerate(src.find_all('img')):
        if any(s in str(elm).lower() for s in ['pip','playback','picture-in-picture']):
            grab(urljoin(url,elm['src']),'refs/pip-'+str(i)+'.png')
def cross(frames=[327,388,635,668,765,809,915]):
    import numpy as np
    # ffmpeg's input seeking is exact here. The first decoded timestamp is zero.
    for f in frames:
        p=ROOT/'files'/('f'+str(f)+'.png')
        if p.exists():continue
        sp.run(['ffmpeg','-nostdin','-loglevel','error','-threads','2','-ss',str((f-.25)*1001/30000),'-i',str(ROOT/'files'/'cross.mp4'),'-frames:v','1','-pix_fmt','rgb24','-compression_level','2','-threads','1',str(p)],check=True)
        im=Image.open(p)
        arr=np.array(im)
        y,x=np.where((arr[:,:,0]>160)&(arr[:,:,1]>55)&(arr[:,:,2]<160))
        print(f,round(float(x.mean()),1),round(float(y.mean()),1),len(x),flush=True)
        im.thumbnail((600,338))
        im.save(ROOT/'refs'/(p.stem+'.jpg'),quality=92)
def refs():
    for k in ['23','24','26','34','36','37','39']:
        src=Image.open(ROOT.parent.parent/'work'/'vfx-read'/(k+'.jpg'))
        src.thumbnail((760,1024))
        src.save(ROOT/'refs'/('scale-'+k+'.jpg'),quality=91)
if __name__=='__main__':
    for action in sys.argv[1:]:
        guard.budget(ROOT,10)
        globals()[action]()

