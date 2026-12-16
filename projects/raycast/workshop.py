"""Miso • editable specimen from the actual launch drawing.

Build one small offline HTML document. The application redraws the jersey
curves and translates two rigid ends of a standing pose. All controls operate
on the same vector formula. Export is local and initiates only on a user click.
"""
from project import *
from paint import *
import character as dog
import puppetry
import brand
from relay import FAN
import controls
import sweater
import re, json,base64,html
import xml.etree.ElementTree as ET

HERE=D/'specimen'
OUT=D/'collateral'/'Miso.html'
G=puppetry.rest(369,tip=2,lift=18)
ACT=dog.Acting(tongue=.7,pitch=-10,alert=.69,gaze=.89,gaze_y=-.34,
    tail=.26,curl=.41,ear=.02,tip=.12,scarf=.04,bell=-.21,breeze=.25,smile=.46)
Q=dog.motion(G,ACT)
PRIMARY=FAN[0]
ANCHOR=(284,422)
STYLE=0xfff3db

def case(ink):
    # Use the exact chips, cuff lighting and collar tints from the film.
    palette=ink.cloth
    d={k:getattr(palette,k)for k in ('base','stripe','deep','edge','accent')}
    d['collar']=ink.collar
    d['scarf']=tint(ink.collar,0x561833,.46)
    d['shadow']=tint(ink.collar,0x45182d,.5)
    d['light']=tint(ink.collar,0xffddb5,.42)
    d['chip']=ink.chip
    return dict({k:'#%06X'%v for k,v in d.items()},twins=palette.twins,name=ink.name)

def encode_art(c,front):
    # The rear and front halves are independent at rest. The two fixed
    # sets of paws receive the same gradients, shadows and toe support as
    # in the moving drawing. The long grounding ellipse lives in JS.
    limbs=[(f,n,r,sole)for f,n,r,sole in G.legs()if f==front]
    for f,n,r,sole in limbs:
        dist=max(0,-sole.y)
        weight=exp(-dist/37)
        y=1-(0 if n else 3.4)
        dog.shade(c,sole.x+8,y,48+dist*.17,6.6+dist*.097,dog.SHADE,weight*(.18 if n else .14))
        if dist<9:
            x=lerp(7.5,puppetry.toe_profile(sole.roll)[1],smooth(abs(sole.roll),0,18))
            dog.shade(c,sole.x+x,y-1,31,2.9,dog.SHADE,.2*weight*(1-dist/9))
    if not front:dog.soft_tail(c,G,Q)
    for f,n,r,s in limbs:
        j=dog.joint(r,s,f,n)
        dog.arm(c,f,n,j)
        if not n:dog.paw(c,j,n)
    if front:dog.chest(c,G,Q)
    else:dog.pelvis(c,G)
    f,n,r,s=limbs[-1]
    j=dog.joint(r,s,f,n)
    dog.arm(c,f,n,j,True)
    dog.paw(c,j,n)
def face(c):
    dog.collar(c,G,Q)
    with move(c,*dog.head_anchor(G,Q),1,Q.pitch):dog.face(c,Q)
def cuff(c,i):
    b,e=20.,G.length-26.
    _,a,d=sweater.main_shape(b,e,0.)
    sweater.rib(c,(a,d)[i],PRIMARY.cloth)

def vector(fn,w,h,placement=None):
    stage=sk.DynamicMemoryWStream()
    canvas=sk.SVGCanvas.Make(R(0,0,w,h),stage)
    if placement:canvas.translate(*placement)
    fn(canvas)
    del canvas
    stage.flush()
    return bytes(stage.detachAsData()).decode('utf-8')
def body(text):
    return text.split('<svg',1)[1].split('>',1)[1].rsplit('</svg>',1)[0].strip()
def piece(name,fn,dynamic=False):
    v=body(vector(fn,1010,570,ANCHOR))
    assert '<image' not in v and 'href' not in v
    names=re.findall(r'\bid="([^"]+)"',v)
    key={old:'miso-'+name+'-'+str(i)for i,old in enumerate(names)}
    v=re.sub(r'\bid="([^"]+)"',lambda m:'id="'+key[m[1]]+'"',v)
    v=re.sub(r'url\(#([^)]+)\)',lambda m:'url(#'+key[m[1]]+')',v)
    if dynamic:
        for k,r in case(PRIMARY).items():
            if k not in ('chip','name','twins'):v=v.replace(r,'@'+k+'@')
    return '<g transform="translate(-284 -422)">'+v+'</g>'
def art_data():
    return dict(
        rear=piece('rear',lambda c:encode_art(c,False)),
        front=piece('front',lambda c:encode_art(c,True)),
        face=piece('face',face,True),
        backCuff=piece('left',lambda c:cuff(c,0),True),
        foreCuff=piece('right',lambda c:cuff(c,1),True),
        palette=[case(k)for k in FAN])
def brand_graphic():
    v=body(vector(lambda c:brand.SIGN.draw(c,206,51,100),412,102))
    return '<svg viewBox="0 0 412 102" role="img" aria-label="Wefto">'+v+'</svg>'
def icon(k):
    v=body(vector(lambda c:controls.emblem(c,k,12,12,24,WHITE),24,24))
    v=v.replace('#FFFFFF','currentColor').replace('#FFF"','currentColor"')
    return '<svg viewBox="0 0 24 24" aria-hidden="true">'+v+'</svg>'
def font():
    file=D/'font'/'plusjakartasans.ttf'
    return 'data:font/ttf;base64,'+base64.b64encode(file.read_bytes()).decode('ascii')
def license_text():
    return html.escape((D/'font'/'plusjakartasans-OFL.txt').read_text('utf-8'))
def js_data():
    return json.dumps(art_data(),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')

def controls_html():
    result=[]
    for i,k in enumerate(FAN):
        selected=' checked' if i==0 else ''
        result.append(f'<label class="dye" title="{k.name}"><input type="radio" name="dye" value="{i}" aria-label="{k.name}"{selected}><span style="--dye:#{k.chip:06x}"></span></label>')
    return '\n'.join(result)
def publish_local():
    source=(HERE/'workshop.html').read_text('utf-8')
    bits=dict(
        TYPE=font(),LICENSE=license_text(),LOGO=brand_graphic(),
        EXPORT=icon('export'),LINK=icon('link'),WIDTH=icon('width'),REPEAT=icon('repeat'),
        CHIPS=controls_html(),ART=js_data(),
        STYLE=(HERE/'atelier.css').read_text('utf-8'),
        TOOL=(HERE/'drawing.js').read_text('utf-8'),
        RUN=(HERE/'interface.js').read_text('utf-8'))
    for k,item in bits.items():source=source.replace('%%'+k+'%%',item)
    assert '%%' not in source
    assert not re.search(r'(fetch\(|localStorage|<iframe|sessionStorage|XMLHttpRequest|<link\b)',source)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(source.encode('utf-8'))
    print(OUT.name,len(source),'characters, self-contained')
    return source

def art_report():
    payload=art_data()
    print(case(PRIMARY))
    for k,v in payload.items():
        if isinstance(v,str):print(k,len(v),len(re.findall('id="',v)),set(re.findall(r'@\w+@',v)))
    print('logo',len(brand_graphic()))

if __name__=='__main__':
    if '--build' in sys.argv:publish_local()
    else:art_report()
