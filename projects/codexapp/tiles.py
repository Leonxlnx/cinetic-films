"""Shape rasterisation for the UI, tiny buttons and licensed lettering.

No screenshot surfaces. The browser icons come from OpenAI's own illustration.
The two signature marks are straight alpha mattes from their press art.
"""
from base import *
from math import *
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
import skia,string,re

FACES={
    'text':(H.parent/'assets/Text.ttf',188),
    'display':(H.parent/'assets/Display.ttf',245),
    'semi':(H.parent/'assets/Semibold.ttf',154),
    'mono':(RAW/'mono.ttf',213)
}
ALPHABET=string.ascii_letters+string.digits+string.punctuation+'…—–‘’“”→←↑↓−×✓⌘↵○≤≥·'
def alpha(x):return np.clip(np.round(x*255),0,255).astype('u1')
def icon():
    # The 400-pixel tile starts precisely at 1000,430.
    src=np.array(Image.open(RAW/'launch-opengraph.png').convert('RGB')).astype('f4')/255.
    y,x=np.mgrid[0:400,0:400]
    crop=src[430:830,1000:1400,:]
    corners=(abs(x-199.5)+abs(y-199.5)>298.) | (np.maximum(abs(x-199.5),abs(y-199.5))>189.)
    # Fit the color of press art outside each rounded corner.
    # Work in sRGB because the press art itself uses an sRGB edge composite.
    floor=np.min(crop,axis=2)
    inner=(floor>.85)&corners
    dist=nd.distance_transform_edt(~inner)
    far=(dist>3.)&corners&(floor<.71)
    bg=nd.gaussian_filter(np.where(far,floor,0.),2.6)/(nd.gaussian_filter(far.astype('f4'),2.6)+1.e-6)
    far_bg=nd.distance_transform_edt(~far,return_distances=False,return_indices=True)
    bg=bg[tuple(far_bg)]
    white=1.-.068*y/400.
    a=np.where(corners,np.clip((floor-bg)/np.maximum(.16,white-bg),0.,1.),1.)
    a=np.clip((a-.06)/.92,0.,1.)
    a[dist>=3.]=0.
    a[~corners]=1.
    unknown=(floor<.85)&(a>.001)&corners
    rgb=crop.copy()
    rgb[unknown]=white[unknown,None]
    tile=alpha(np.concatenate([rgb,a[:,:,None]],axis=-1))
    padded=np.zeros((416,416,4),'u1')
    padded[8:408,8:408,:]=tile
    # Continue the white edge underneath zero alpha. At small sizes otherwise the
    # bilinear footprint includes blue from the press art outside the tile.
    hues=padded[:,:,:3]
    opacity=padded[:,:,3]
    y0,x0=np.mgrid[:416,:416]
    edge=(abs(x0-207.5)>189.)|(abs(y0-207.5)>189.)|(abs(x0-207.5)+abs(y0-207.5)>298.)
    clean=(opacity>250)&(hues.min(axis=-1)>224)&(np.ptp(hues,axis=-1)<9)
    fringe=(opacity<255)|(edge&(np.ptp(hues,axis=-1)>11))
    nearest=nd.distance_transform_edt(~clean,return_distances=False,return_indices=True)
    hues[fringe]=hues[tuple(nearest)][fringe]
    Image.fromarray(padded).save(CACHE/'app.png')
    return padded

def word():
    src=np.array(Image.open(RAW/'product-opengraph.png').convert('RGB'))/255.
    crop=src[261:369,415:777].min(axis=-1)
    bg=nd.minimum_filter(crop,size=(7,7))
    strong=bg>.82
    near=nd.distance_transform_edt(strong,return_indices=True,return_distances=False)
    bg=bg[tuple(near)]
    matte=np.clip((crop-bg)/np.maximum(.12,1.-bg),0.,1.)
    matte=np.clip((matte-.057)/.943,0.,1.)
    matte=matte.astype('f4')
    np.place(matte,nd.maximum_filter(crop,size=5)<.97,0.)
    np.place(matte,matte<.015,0.)
    np.place(matte,matte>.99,1.)
    y,x=np.where(matte>.03)
    bb=(x.min()-11,y.min()-11,x.max()+12,y.max()+12)
    return alpha(matte[bb[1]:bb[3],bb[0]:bb[2]])

# Original cursor geometry, with hotspot at the stated origin in a 30-unit grid.
ARROW='M 4.1 3.6 Q 4.1 2.44 5.13 3.27 L 23.32 19.07 Q 24.26 19.9 23 19.92 L 14.98 20.09 L 19.5 29.73 Q 19.78 30.32 19.14 30.6 L 15.35 32.3 Q 14.73 32.57 14.48 31.99 L 9.85 22.37 L 4.99 28.23 Q 4.1 29.6 4.1 27.8 Z'
HAND='M 11.6 20.3 L 11.6 5.7 C 11.6 2 16.9 2 16.9 5.7 L 16.9 13.5 C 17.45 10.1 21.9 10.3 22 13.2 L 22 14 C 23.1 11.4 26.4 12.15 26.7 14.4 L 26.7 15.8 C 28.3 14.1 31.7 14.9 31.5 18.5 L 31.1 22.7 Q 30.7 26.8 28.4 30.7 L 28.4 33 L 14.7 33 L 14.6 30.8 Q 10.3 25.9 6.75 21.8 C 3.46 17.1 6.7 15.4 9.1 17.8 Z'

def gesture(key,line):
    path=HAND if key=='hand'else ARROW
    linepaint=f'stroke="white" stroke-width="{2.7 if key=="hand"else 3.5}" stroke-linejoin="round"' if line else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36"><path fill="white" {linepaint} d="{path}"/></svg>'
def glyph(typeface,size,index):
    f=skia.Font(typeface,size)
    f.setHinting(skia.FontHinting.kNone)
    f.setSubpixel(True)
    p=f.getPath(index)
    if p is None:return
    q=p.computeTightBounds()
    l,t=floor(q.left()),floor(q.top())
    r,b=ceil(q.right()),ceil(q.bottom())
    pad=10
    size2=r-l+2*pad,b-t+2*pad
    surf=skia.Surface(*size2)
    c=surf.getCanvas()
    c.clear(0)
    c.translate(-l+pad,-t+pad)
    c.drawPath(p,skia.Paint(Color=0xffffffff,AntiAlias=True))
    a=surf.makeImageSnapshot().toarray()[:,:,3].copy()
    return a,dict(dx=(l-pad)/size,dy=(t-pad)/size,cell=size,ink=[v/size for v in (q.left(),q.top(),q.right(),q.bottom())])
def tile_svg(txt,size=190,pad=12):
    txt=txt.replace('viewbox=','viewBox=').replace('currentColor','#ffffff')
    txt=re.sub('class="[^"]+"','',txt)
    txt=re.sub(' (width|height)="[0-9.]+(em|px)?"','',txt,count=2)
    if 'xmlns=' not in txt:txt=txt.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ',1)
    svg=skia.SVGDOM.MakeFromStream(skia.MemoryStream(txt.encode('utf8')))
    assert svg is not None,txt[:93]
    svg.setContainerSize(skia.Size(size,size))
    surf=skia.Surface(size+2*pad,size+2*pad)
    c=surf.getCanvas()
    c.clear(0)
    c.translate(pad,pad)
    svg.render(c)
    a=surf.makeImageSnapshot().toarray()[:,:,3].copy()
    return a,dict(dx=-pad/size,dy=-pad/size,cell=size)
def navbits():
    # Optical mattes for the smaller side rail, from the official desktop still.
    p=np.asarray(Image.open(RAW/'designed.webp').convert('RGB')).astype('f4').mean(axis=2)
    for k,x,y,side in (
        ('codex',236,228,32),('pin',236,295,32),('folder',236,429,32),
        ('new',312,291,28),('sort',642,228,28),('search',685,228,28),
        ('panel',727,228,28),('branch',711,553,28),('apps',236,576,32),
        ('filearrow',675,554,28),('pin-folder',312,411,28)):
        d=side//2
        crop=p[y-d:y+d,x-d:x+d]
        lo,hi=np.percentile(crop,(.4,87))
        a=np.clip((hi-crop)/max(1.,hi-lo),0.,1.)
        # Keep the contour, increase the texture sampling resolution.
        mask=nd.zoom(a,6,order=3)
        mask=np.clip((mask-.082)/.877,0.,1.)
        a=alpha(np.pad(mask,12))
        yield 'nav-'+k,a,dict(dx=-12/(side*6),dy=-12/(side*6),cell=side*6)
    marker=load(SEE/'guide2-icons.json')[3]['txt']
    glyph,info=tile_svg(marker,size=448,pad=20)
    n=nd.label(glyph>25)[0]
    areas=np.bincount(n.flat)
    # The cursor is the largest connected contour. Retain all four corner shapes separately.
    order=np.argsort(areas[1:])[::-1]+1
    print('annotate contours',areas.tolist(),flush=True)
    for index,key in enumerate(order):
        y,x=np.where(n==key)
        if len(y)<2:continue
        tile=nd.binary_dilation(n==key,iterations=1)
        if index==0:name='pointer'
        else:name=('t' if y.mean()<244 else 'b')+('l' if x.mean()<244 else 'r')
        print(name,x.min(),x.max(),y.min(),y.max())
        yield 'corner-'+name,np.where(tile,glyph,0).astype('u1'),info

def marks():
    yield from navbits()
    for face,(p,z)in FACES.items():
        f=skia.Typeface.MakeFromFile(str(p))
        assert f,p
        had=set()
        for char in ALPHABET:
            g=f.unicharToGlyph(ord(char))
            if not g or g in had:continue
            had.add(g)
            pair=glyph(f,z,g)
            if pair:yield (face+':'+str(g),*pair)
        room()
    for n in (1,2):
        paths=load(SEE/f'guide{n}-icons.json')
        for i,rec in enumerate(paths):yield(f'{n}/{i}',*tile_svg(rec['txt']))
    for k in ('app-settings-slider','app-drag','app-mic','arrow-up','navigation-home-filled','navigation-library'):
        yield (k,*tile_svg((RAW/(k+'.svg')).read_text('utf8')))
    for k in ('arrow','hand'):
        yield (k,*tile_svg(gesture(k,False),340))
        yield (k+'-rim',*tile_svg(gesture(k,True),340))
    # No redrawing of the original lettering.
    a=word()
    yield('word',a,dict(dx=-11/(a.shape[0]-22),dy=-11/(a.shape[0]-22),cell=a.shape[0]-22))
def build():
    icon()
    entries=sorted(marks(),key=lambda z:-z[1].shape[0])
    size=4096
    frame=np.zeros((size,size),'u1')
    table={}
    x=y=0
    bottom=0
    svg_keys=[]
    for key,a,meta in entries:
        h,w=a.shape
        if x+w>=size:x=0;y=bottom+2
        if y+h>=size:raise ValueError((y,h,key))
        frame[y:y+h,x:x+w]=a
        table[key]=dict(**meta,x=x,y=y,w=w,h=h)
        x+=w+2
        bottom=max(bottom,y+h)
        if ':' not in key:svg_keys.append(key)
    frame=frame[:ceil(bottom/64)*64]
    a=Image.fromarray(frame)
    a.save(CACHE/'type.png',compress_level=2)
    save(CACHE/'type.json',dict(records=table,shape=list(frame.shape)))
    print('atlas',frame.shape,len(table),'tiles',round(frame.nbytes*1.33333/2**20,2),'MiB',flush=True)
    out=Image.new('RGB',(998,1010),'#edf1f9')
    brush=ImageDraw.Draw(out)
    face=Image.new('RGB',(460,236),'#313235')
    out.paste(face,(15,12))
    ico=Image.open(CACHE/'app.png')
    thumb=ico.resize((211,211),Image.Resampling.LANCZOS)
    out.paste(thumb,(31,25),thumb)
    thumb=ico.resize((156,156),Image.Resampling.LANCZOS)
    out.paste(thumb,(240,52),thumb)
    letters=Image.fromarray(word())
    out.paste('black',(551,91,551+letters.width,91+letters.height),letters)
    for i,k in enumerate(sorted(set(svg_keys)-{'word'},key=lambda k:(int(k.split('/')[0]),int(k.split('/')[1]))if '/' in k else (3,k))):
        q=table[k];x,y=q['x'],q['y']
        tile=a.crop((x,y,x+q['w'],y+q['h'])).resize((73,73),Image.Resampling.LANCZOS)
        x2,y2=17+98*(i%10),270+(i//10)*116
        out.paste('#1b1b1e',(x2,y2,x2+73,y2+73),tile)
        brush.text((x2+25,y2+75),k,fill='black')
    out.save(V/'typestudy.png')
if __name__=='__main__':build()
