"""Set the film identification on the actual pavement under the rebuilt sign."""
from lettering import *
import hashlib,json
import reels as r

def frame(seed=1463):
    for receipt in sorted((D/'out/reels').glob('wire-*.json')):
        chapter=r.read(receipt);spec=chapter['sequence']
        if spec['width']!=1920 or not spec['first']<=seed<spec['end']:continue
        capture=receipt.with_suffix(f'.{seed:04}.png')
        if not capture.is_file():continue
        art=Image.open(capture).convert('RGB')
        if hashlib.sha256(art.tobytes()).hexdigest()!=chapter['rgb'][seed-spec['first']]:
            raise RuntimeError('Altered source frame.')
        return art,capture.name
    raise FileNotFoundError('The completed native wire chapter is required.')
def cover():
    art,name=frame()
    page,c=sheet(1920.,1080.)
    icon=sk.Image.open(str(D/'source/play-icon.png'))
    text='Google Lens';size=83.5;advance=width(text,size,504,-.018)
    edge=134.;gap=26.;y=953.
    left=960.-.5*(advance+edge+gap)
    blit(c,icon,left,y-.5*edge,edge)
    type_on(c,text,left+edge+gap,y+4.,size,504,0xF9FBFF,align=.0)
    layer=Image.fromarray(pixels(page))
    result=Image.alpha_composite(art.convert('RGBA'),layer).convert('RGB')
    result.save(D/'poster.jpg',quality=96,subsampling=0)
    sample=Image.new('RGB',(800,221),(19,24,31))
    for j,item in enumerate((art,result)):
        sample.paste(item.resize((390,219),Image.Resampling.LANCZOS),(410*j,1))
    sample.save(D/'cache/cover-phone.png')
    print(name,r.digest(D/'poster.jpg'))
if __name__=='__main__':cover()
