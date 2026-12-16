"""Write the two self-contained, matched Open Court SVG frames."""
from common import *
from poster import *
from render import Stage
from argparse import ArgumentParser
import base64,zlib,struct,hashlib
import xml.etree.ElementTree as ET

SVG='http://www.w3.org/2000/svg'
LINK='http://www.w3.org/1999/xlink'
ET.register_namespace('',SVG)
ET.register_namespace('xlink',LINK)
def val(x):
    return f'{x:.6g}' if isinstance(x,(int,float)) else x

def put(parent,element,**attrs):
    return ET.SubElement(parent,'{'+SVG+'}'+element,{k:val(v) for k,v in attrs.items()})

def outline(group,paint_fn,*args):
    """Reuse the shaped paths. The files need no external fonts."""
    stream=sk.DynamicMemoryWStream()
    c=sk.SVGCanvas.Make(sk.Rect.MakeWH(1920,1080),stream)
    paint_fn(c,*args)
    del c
    picture=ET.fromstring(bytes(stream.detachAsData()))
    if len(picture)==0:raise ValueError('Missing vector art.')
    group.extend(picture)

def data_url(png):
    return 'data:image/png;base64,'+base64.b64encode(png).decode('ascii')

def photo(parent,name,uri,x,y,w,h,ang=0.):
    pic=put(parent,'image',id=name,x=x,y=y,width=w,height=h,preserveAspectRatio='none')
    if ang:pic.set('transform',f'rotate({ang:g} {x+w/2:g} {y+h/2:g})')
    pic.set('{'+LINK+'}href',uri)

def chunk(code,content):
    return struct.pack('>I',len(content))+code+content+struct.pack('>I',zlib.crc32(code+content))

def paper_map():
    """Compact palette PNG matching the physical print shader's grain."""
    tile=textures()[:,:,1].astype(np.int16)-127
    levels=np.clip(np.rint(tile*.055)+8.,0,15).astype(np.uint8)
    indices=np.tile(levels,(2,2))[:1080,:1920]
    packed=(indices[:,0::2]<<4)|indices[:,1::2]
    packed=np.pad(packed,((0,0),(1,0)),constant_values=0)
    colors=b''.join(bytes([255 if i>8 else 0])*3 for i in range(16))
    alpha=bytes([min(255,round(abs(i-8)*3.04)) for i in range(16)])
    payload=(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',1920,1080,4,3,0,0,0))
              +chunk(b'PLTE',colors)+chunk(b'tRNS',alpha)
              +chunk(b'IDAT',zlib.compress(packed.tobytes(),7))+chunk(b'IEND',b''))
    return data_url(payload)

def ball_map(g,j):
    """Store the second ball in local image coordinates, preserving key light.

    The SVG rotates the actual layer by 130 degrees. This keeps its seam
    continuous in a rotation tween while the image fill can change with light.
    """
    def sphere(studio,b):
        x,y,z=[FIRST,LAST][j]
        studio.ball(960.,540.,506.,ax=x,ay=y,az=z,pitch=-130.*j,blue=1.-j)
    g.center=0.
    g.sub(sphere,0.,1.)
    source=g.fb.read(viewport=(448,28,1024,1024),components=4,alignment=1)
    raw=np.frombuffer(source,np.uint8).reshape((1024,1024,4)).copy()
    a=raw[:,:,3:4]
    # OpenGL works in premultiplied RGBA. PNG stores unassociated RGB.
    rgb=raw[:,:,:3].astype('f')*(255./np.maximum(a.astype('f'),1.))
    raw[:,:,:3]=np.clip(np.rint(rgb),0.,255.).astype('uint8')
    img=cv.cvtColor(raw,cv.COLOR_RGBA2BGRA)
    success,data=cv.imencode('.png',img,[cv.IMWRITE_PNG_COMPRESSION,6])
    if not success:raise IOError('Transparent ball could not be encoded')
    return data_url(data.tobytes())

def css(value):
    return f'#{value:06X}'

def create(j,raw_ball,paper):
    name=['Serve','Ace'][j]
    doc=ET.Element('{'+SVG+'}svg',id=name,width='1920',height='1080',viewBox='0 0 1920 1080',overflow='hidden')
    put(doc,'title').text='Open Court / '+name
    put(doc,'desc').text='Original Open Court poster. Separate Ball, Headline and Court layers. Text converted to paths.'
    defs=put(doc,'defs')
    mask=put(defs,'clipPath',id='FrameMask',clipPathUnits='userSpaceOnUse')
    put(mask,'rect',width=1920,height=1080)
    base,stops,rules=court_layers(float(j))
    light=put(defs,'linearGradient',id='Daylight',x1=300,y1=-120,x2=1450,y2=1250,gradientUnits='userSpaceOnUse')
    for index,(rgb,opacity) in enumerate(stops):
        put(light,'stop',offset=index/(len(stops)-1),**{'stop-color':css(rgb),'stop-opacity':opacity})
    design=put(doc,'g',id='Artwork',**{'clip-path':'url(#FrameMask)'})
    court=put(design,'g',id='Court')
    put(court,'rect',id='Surface',width=1920,height=1080,fill=css(base))
    put(court,'rect',id='Light',width=1920,height=1080,fill='url(#Daylight)')
    for label,x,y,w,h,o in rules:
        put(court,'rect',id=label,x=x,y=y,width=w,height=h,fill=css(CHALK),opacity=o)
    headline=put(design,'g',id='Headline')
    for title,x,y,w,h,*formatting in headings(float(j)):
        grp=put(headline,'g',id=title,transform=f'translate({x:g} {y:g})')
        outline(grp,stamp,title,0.,0.,w,h,*formatting)
    outline(put(headline,'g',id='Club'),imprint)
    for k in (0,1):
        outline(put(headline,'g',id='Edition0'+str(k+1),opacity=int(k==j)),score,k)
    x,y,r=[ORB,DROP][j]
    for label,cx,cy,rx,ry,rgb,opacity,angle,levels in halos(x,y,r,1.-j):
        grad=put(defs,'radialGradient',id=label+'Ink',cx='.5',cy='.5',r='.5')
        for offset,a in levels:
            put(grad,'stop',offset=offset,**{'stop-color':css(rgb),'stop-opacity':a*opacity})
        put(headline,'ellipse',id=label,cx=cx,cy=cy,rx=rx,ry=ry,
            transform=f'rotate({angle:g} {cx:g} {cy:g})',fill=f'url(#{label}Ink)')
    photo(headline,'Grain',paper,0.,0.,1920.,1080.)
    photo(design,'Ball',raw_ball,x-r,y-r,2*r,2*r,130.*j)
    ET.indent(doc,space='  ')
    return ET.tostring(doc,encoding='utf-8',xml_declaration=True)

def list_layers(doc):
    return [(e.tag.split('}')[-1],e.get('id')) for e in doc.iter() if e.get('id')][1:]

def verify(data,j):
    doc=ET.fromstring(data)
    if doc.get('viewBox')!='0 0 1920 1080':raise ValueError('Wrong poster dimensions')
    nodes={e.get('id'):e for e in doc.iter() if e.get('id')}
    if len(nodes)!=len(list_layers(doc))+1:raise ValueError('Duplicate SVG IDs')
    if len(list(doc.iter('{'+SVG+'}text'))):raise ValueError('An external font dependency remains.')
    for name in ('SERVE','ACE','Club','Edition01','Edition02'):
        if not len(nodes[name]):raise ValueError('Missing text outlines')
    if nodes['Artwork'].get('clip-path')!='url(#FrameMask)':raise ValueError('Missing frame mask')
    if nodes['Ball'].get('width')!=str(int(2.*[ORB,DROP][j][2])):raise ValueError('Ball geometry changed.')
    for who in ('Ball','Grain'):
        uri=nodes[who].get('{'+LINK+'}href')
        if not uri.startswith('data:image/png;base64,'):raise ValueError('External file reference')
        img=cv.imdecode(np.frombuffer(base64.b64decode(uri.partition(',')[2]),np.uint8),cv.IMREAD_UNCHANGED)
        if img is None or img.shape[2]!=4:raise ValueError('Missing alpha channel')
        if who=='Ball' and (img[0,0,3]>0 or img[512,512,3]<252):raise ValueError('Invalid ball transparency')
    return list_layers(doc)

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'posters')
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    names=[args.out/(x+'.svg') for x in ('Serve','Ace')]
    if any(n.exists() for n in names):raise FileExistsError('Choose a new directory for the new pair.')
    guard.budget(ROOT)
    stage=Stage(1920,1)
    try:
        paper=paper_map()
        a=create(0,ball_map(stage,0),paper)
        guard.budget(ROOT)
        b=create(1,ball_map(stage,1),paper)
        if verify(a,0)!=verify(b,1):raise ValueError('Layer names or order do not agree.')
        for name,data in zip(names,(a,b)):
            name.write_bytes(data)
            print(name,len(data),hashlib.sha256(data).hexdigest(),flush=True)
    finally:stage.close()
if __name__=='__main__':main()
