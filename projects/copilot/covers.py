"""Playlist compositions from the film's open print, two turns and finished reverse."""
from letter import *
from signet import SIGN,SUB,SHEET,GRAPHITE
from PIL import ImageStat
from shutil import copyfile
import argparse

# The first option is a straight presentation frame. All other options
# use an intact printed shape on its original dark field.
OPTIONS={
    'a':(2477,'frame'),
    'b':(2047,'side'),
    'c':(1880,'side'),
    'd':(2141,'side'),
    'e':(2047,'base'),
    'f':(1880,'base'),
}

def label(c,words,x,y,z,settings=SIGN,tracking=-.008,center=False,color=SHEET):
    shape_,w,em=shape(words,settings,tracking)
    b=shape_.computeTightBounds()
    dx=x-z/em*(b.centerX() if center else b.left())
    dy=y-z/em*b.centerY()
    c.save()
    c.translate(dx,dy)
    c.scale(z/em,z/em)
    c.drawPath(shape_,paint(color))
    c.restore()
    return [dx+z/em*b.left(),dy+z/em*b.top(),dx+z/em*b.right(),dy+z/em*b.bottom()]

def geometry(c,style):
    if style=='side':
        return [
            label(c,'GitHub',128.,364.,188.),
            label(c,'Copilot',128.,565.,188.),
            label(c,'Next edit suggestions',134.,739.,61.,SUB,-.007),
        ]
    if style=='base':
        return [
            label(c,'GitHub Copilot',960.,828.,163.,center=True),
            label(c,'Next edit suggestions',960.,983.,65.,SUB,-.007,True),
        ]
    return []

def graphite(base):
    # Decode and RGB conversion can put the graphite black one or two
    # levels off the intended value. Extend the actual background tone.
    # Only use the very outside of the existing dark print image.
    w,h=base.size
    ink=tuple((GRAPHITE>>b)&255 for b in (16,8,0))
    border=Image.new('RGB',(w,8))
    border.paste(base.crop((0,0,w,4)),(0,0))
    border.paste(base.crop((0,h-4,w,h)),(0,4))
    value=tuple(ImageStat.Stat(border).median)
    if max(abs(x-y) for x,y in zip(ink,value))>6:
        raise ValueError(('This print is no longer on the intended graphite field.',value))
    return value

def option(base,key,width=1920):
    frame,style=OPTIONS[key]
    scale=width/1920.
    height=round(1080*scale)
    if style=='frame':return base.resize((width,height),Image.Resampling.LANCZOS),[]
    ink=graphite(base)
    image=Image.new('RGB',(width,height),ink)
    if style=='side':
        x,y,z=1351.,540.,.656
    else:
        x,y,z=960.,393.,.719
    plate=base.resize((round(width*z),round(height*z)),Image.Resampling.LANCZOS)
    image.paste(plate,(round(x*scale-plate.width*.5),round(y*scale-plate.height*.5)))
    surf=sk.Surface(width,height)
    c=surf.getCanvas()
    c.clear(0);c.scale(scale,scale)
    boxes=geometry(c,style)
    rgba=surf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType)
    overlay=Image.fromarray(rgba)
    image.paste(overlay,(0,0),overlay)
    return image,boxes

def summary(folder,slate,width=480,suffix='jpg'):
    half=round(width*.54)
    height=width*9//16
    blank=Image.new('RGB',(2*(width+6),3*(height+half*9//16+28)),(27,31,37))
    pen=ImageDraw.Draw(blank)
    dimensions={}
    for i,(key,(frame,style)) in enumerate(OPTIONS.items()):
        budget(ROOT)
        base=Image.open(folder/(str(frame)+'.'+suffix)).convert('RGB')
        test,boxes=option(base,key,width)
        x=i%2*(width+6)
        y=i//2*(height+half*9//16+28)
        blank.paste(test,(x,y))
        phone=test.resize((half,half*9//16),Image.Resampling.LANCZOS)
        blank.paste(phone,(x,y+height+6))
        pen.text((x+half+12,y+height+8),key+'   '+str(frame),(201,210,220))
        dimensions[key]=dict(type=boxes,frame=frame,layout=style)
    blank.save(slate.with_suffix('.png'),compress_level=2)
    slate.with_suffix('.json').write_text(json.dumps(dimensions,indent=2),'utf8')
    return dimensions

def promote(folder,key):
    frame,style=OPTIONS[key]
    file=folder/(str(frame)+'.jpg')
    if style!='frame' and file.with_suffix('.png').exists():
        file=file.with_suffix('.png')
    base=Image.open(file).convert('RGB')
    if base.size!=(1920,1080):raise ValueError('Use native resolution.')
    target=ROOT/'poster.jpg'
    if style=='frame':
        copyfile(file,target)
        print('Original frame',frame,target,flush=True)
        return
    selected,boxes=option(base,key)
    for x,y,r,b in boxes:
        assert min(x,y,1920.-r,1080.-b)>46.
    selected.save(target,quality=98,subsampling=0)
    print(key,frame,target,boxes,flush=True)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--folder',default='audit-a')
    args.add_argument('--draft',action='store_true')
    args.add_argument('--select',choices=list(OPTIONS))
    a=args.parse_args()
    if a.draft:summary(ROOT/'research/selection-b/frames',ROOT/'research/cover-b',384,'png')
    elif a.select:promote(ROOT/a.folder/'posters',a.select)
    else:summary(ROOT/a.folder/'posters',ROOT/a.folder/'cover-options')
