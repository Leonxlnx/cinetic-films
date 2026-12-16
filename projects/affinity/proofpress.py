"""A printable RGB proof from the same geometry, glyphs and HSL look.

The output is a single facing-page sheet. Vector paths, embedded type subsets
with Unicode maps, 3 mm bleed and the same crop marks seen on the outgoing page.
No external assets, forms, scripts, extensions or printer-specific ink conversion.
"""
import bench as b
from stock import *
import journal
import plate
from banks import active
import io, re, hashlib, subprocess, struct, os, sys, zlib
from PIL import Image, ImageCms
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont

S=.15*72/25.4                 # 0.15 mm per master coordinate
BLEED=20
MARGIN=43
PAPER_W=W+MARGIN*2
PAPER_H=H+MARGIN*2
BANK=active(1.)
RES=2                         # 338.667 pixels per inch
TITLE='Meander'
STAND='Where the water used to go'
PLATE='Landsat    /    USGS EROS'

def f(x):
 if abs(x)<.0000001:return '0'
 return f'{x:.7f}'.rstrip('0').rstrip('.')
def pt(*coords):return ' '.join(map(f,coords))
def tagged(text):return '<feff'+text.encode('utf-16be').hex()+'>'
def rgb(value):return pt(*[((value>>shift)&255)/255 for shift in (16,8,0)])

class Objects:
 def __init__(self):self.items=[None]
 def blank(self):
  self.items.append(None)
  return len(self.items)-1
 def set(self,index,obj):
  assert self.items[index] is None
  self.items[index]=obj.encode('ascii')if isinstance(obj,str) else obj
  return str(index)+' 0 R'
 def add(self,obj):
  return self.set(self.blank(),obj)
 def stream(self,data,opts='',compress=True):
  if compress:data=zlib.compress(data,8);opts+=' /Filter /FlateDecode'
  msg=f'<< /Length {len(data)} {opts} >>\nstream\n'.encode('ascii')+data+b'\nendstream'
  return self.add(msg)
 def produce(self,root,meta):
  data=io.BytesIO()
  data.write(b'%PDF-1.7\n%\xe7\xe3\xcf\xd3\n')
  offsets=[]
  for i,q in enumerate(self.items[1:],1):
   assert q is not None
   offsets.append(data.tell())
   data.write(f'{i} 0 obj\n'.encode('ascii'))
   data.write(q)
   data.write(b'\nendobj\n')
  offset=data.tell()
  count=len(self.items)
  data.write(f'xref\n0 {count}\n'.encode('ascii')+b'0000000000 65535 f \n')
  for address in offsets:data.write(f'{address:010d} 00000 n \n'.encode('ascii'))
  fid=hashlib.sha256(data.getbuffer()).hexdigest()[:32]
  data.write(f'trailer\n<< /Size {count} /Root {root} /Info {meta} /ID [<{fid}><{fid}>] >>\nstartxref\n{offset}\n%%EOF\n'.encode('ascii'))
  return data.getvalue()

def font_file(face):
 return b.path('assets/'+FACES[face][0]+'.ttf')
def axis(face):
 return FACES[face][1]

class Face:
 def __init__(self,alias,face):
  self.alias=alias
  self.face=face
  self.data=font_file(face).read_bytes()
  self.base=hb.Face(self.data)
  self.hb=hb.Font(self.base)
  self.hb.set_variations(axis(face))
  self.em=self.base.upem
  self.static=TTFont(io.BytesIO(self.data),recalcTimestamp=False)
  self.static.recalcTimestamp=False
  state={a.axisTag:a.defaultValue for a in self.static['fvar'].axes}
  state.update(axis(face))
  instantiateVariableFont(self.static,state,inplace=True)
  self.static.recalcTimestamp=False
  self.labels={}
  self.widths=[]
  self.codes=[]
 def encode(self,gid,letters):
  # Separate CIDs avoid an ambiguous Unicode value when two clusters
  # legitimately share a glyph. The input material here is simple Latin.
  key=(gid,letters)
  if key not in self.labels:
   self.labels[key]=len(self.labels)+1
   name=self.static.getGlyphName(gid)
   advance=self.static['hmtx'][name][0]
   self.codes.append(name)
   self.widths.append(advance*1000/self.em)
  return self.labels[key]
 def line(self,text,size,x,y,align=0,center=True,track=None):
  opt=FACES[self.face][2] if track is None else track
  original=letters(text,size,x,y,self.face,align,center,track)
  gbuf=hb.Buffer()
  gbuf.add_str(text);gbuf.guess_segment_properties()
  hb.shape(self.hb,gbuf,{'kern':True,'liga':True})
  info=gbuf.glyph_infos
  locations=gbuf.glyph_positions
  codes=[z.cluster for z in info]+[len(text)]
  assert len(codes)==len(set(codes)) and codes==sorted(codes)
  ids=[]
  x0=0.;last=0.
  for j,(iv,pv)in enumerate(zip(info,locations)):
   assert pv.y_offset==0 and pv.y_advance==0
   code=self.encode(iv.codepoint,text[codes[j]:codes[j+1]])
   at=(x0+pv.x_offset)*1000/self.em
   delta=last-at
   if abs(delta)>.0000001:ids.append(f(delta))
   ids.append(f'<{code:04X}>')
   last=at+self.widths[code-1]
   x0+=pv.x_advance
   if j<len(info)-1:x0+=opt*self.em
  assert abs(x0*size/self.em-original.advance)<.00003,(text,x0,original.advance)
  run=' '.join(ids)
  return f'BT /{self.alias} {f(size)} Tf 1 0 0 -1 {pt(original.left,original.baseline)} Tm [{run}] TJ ET'
 def unicode(self):
  labels=[]
  for (gid,chars),ix in self.labels.items():
   labels.append(f'<{ix:04X}> <'+chars.encode('utf-16be').hex().upper()+'>')
  rows=['/CIDInit /ProcSet findresource begin','12 dict begin','begincmap',
        '/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def',
        '/CMapName /Adobe-Identity-UCS def','/CMapType 2 def',
        '1 begincodespacerange','<0000> <FFFF>','endcodespacerange']
  for j in range(0,len(labels),90):
   q=labels[j:j+90]
   rows.extend([f'{len(q)} beginbfchar',*q,'endbfchar'])
  rows.extend(['endcmap','CMapName currentdict /CMap defineresource pop','end','end',''])
  return '\n'.join(rows).encode('ascii')
 def embed(self,pdf):
  face=self.static
  # Embed only those outlines that appear on this page. The subset includes
  # composite components and the original family, license and credit strings.
  choices=subset.Options()
  choices.name_IDs=['*']
  choices.layout_features=[]
  choices.glyph_names=True
  choices.recalc_timestamp=False
  choices.name_legacy=True
  choices.hinting=False
  sub=subset.Subsetter(options=choices)
  sub.populate(glyphs=self.codes)
  sub.subset(face)
  assert 'fvar' not in face
  ps=face['name'].getDebugName(6)or 'Journal'
  ps=re.sub('[^A-Za-z0-9-]','',ps)
  identity=hashlib.sha256((str(self.codes)+self.face).encode()).digest()[:6]
  prefix=''.join(chr(65+n%26)for n in identity)
  title=prefix+'+'+ps
  order=[0]+[face.getGlyphID(name)for name in self.codes]
  # Embedded font maps original order to subset positions.
  buffer=io.BytesIO()
  face.save(buffer)
  raw=buffer.getvalue()
  data=pdf.stream(raw,f'/Length1 {len(raw)}')
  k=1000/self.em
  head=face['head'];hhea=face['hhea'];os2=face['OS/2']
  bbox=pt(*[getattr(head,v)*k for v in ['xMin','yMin','xMax','yMax']])
  cap=getattr(os2,'sCapHeight',hhea.ascent)*k
  descriptor=pdf.add(f'<< /Type /FontDescriptor /FontName /{title} /Flags 4 /FontBBox [{bbox}] /ItalicAngle 0 '
                     +f'/Ascent {f(hhea.ascent*k)} /Descent {f(hhea.descent*k)} /CapHeight {f(cap)} /StemV 82 /FontFile2 {data} >>')
  mapping=pdf.stream(struct.pack('>'+str(len(order))+'H',*order))
  main=pdf.add('<< /Type /Font /Subtype /CIDFontType2 /BaseFont /'+title+
               ' /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> '
               +f'/FontDescriptor {descriptor} /CIDToGIDMap {mapping} /DW 1000 /W [1 [{pt(*self.widths)}]] >>')
  unicode=pdf.stream(self.unicode())
  vector=pdf.add(f'<< /Type /Font /Subtype /Type0 /BaseFont /{title} /Encoding /Identity-H /DescendantFonts [{main}] /ToUnicode {unicode} >>')
  return f'/{self.alias} {vector}'

def profile(pdf):
 data=bytearray(ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
 assert data[36:40]==b'acsp' and data[84:100]==b'\0'*16
 data[24:36]=struct.pack('>6H',2026,12,13,19,41,57)
 icc=pdf.stream(bytes(data),'/N 3 /Alternate /DeviceRGB')
 return f'[/ICCBased {icc}]'
def photo_bytes():
 # Save only the printable rectangle of the placed photo at its true scale.
 left=floor(BANK.min_x)-3
 top=-BLEED
 right=W+BLEED
 bottom=H+BLEED
 rect=(left,top,right-left,bottom-top)
 n=plate.SIDE*RES
 coords=((left-plate.PX)*RES,(top-plate.PY)*RES,(right-plate.PX)*RES,(bottom-plate.PY)*RES)
 with Image.open(b.path('assets/mississippi.jpg'))as src:
  a,l,r,z=plate.CROP
  crop=src.crop((a,l,r,z))
  size=((right-left)*RES,(bottom-top)*RES)
  data=np.asarray(crop.resize(size,Image.Resampling.LANCZOS,box=tuple(x*crop.width/n for x in coords)))
  crop.close()
 out=np.empty_like(data)
 for y in range(0,len(data),180):
  out[y:y+180]=plate.transform(data[y:y+180],*plate.look(3))
 dest=io.BytesIO()
 Image.fromarray(out).save(dest,'JPEG',quality=96,subsampling=0,dpi=(339,339))
 return dest.getvalue(),size,rect
def placed_photo(pdf,colors):
 data,(w,h),rect=photo_bytes()
 image=pdf.stream(data,f'/Type /XObject /Subtype /Image /ColorSpace {colors} /Width {w} /Height {h} /BitsPerComponent 8 '
                     +'/Interpolate true /Filter /DCTDecode',False)
 return image,rect
def clip():
 k=BANK
 a=-BLEED;b=H+BLEED
 ops=[pt(k.x(a),a)+' m',pt(*k.node(0))+' l']
 for _,b1,b2,p in k.cubics:ops.append(pt(*b1,*b2,*p)+' c')
 ops.extend([pt(k.x(b),b)+' l',pt(W+BLEED,b)+' l',pt(W+BLEED,a)+' l','h W n'])
 return '\n'.join(ops)
def marks():
 out=[]
 for x,d in ((0,-1),(W,1)):
  for y,k in ((0,-1),(H,1)):
   out.extend([pt(x+22*d,y)+' m '+pt(x+40*d,y)+' l S',
               pt(x,y+22*k)+' m '+pt(x,y+40*k)+' l S'])
 return out
def render():
 pdf=Objects()
 pages=pdf.blank()
 colors=profile(pdf)
 image,(x,y,w,h)=placed_photo(pdf,colors)
 # The page-space transform puts the PDF origin at the top-left trim corner.
 command=['q',pt(S,0,0,-S,S*MARGIN,(MARGIN+H)*S)+' cm',
          rgb(journal.NEWS)+' rg',
          pt(-BLEED,-BLEED,W+2*BLEED,H+2*BLEED)+' re f',
          rgb(journal.ARTICLE)+' RG','1.71 w',*marks(),
          'q',clip(),pt(w,0,0,-h,x,y+h)+' cm','/Photograph Do','Q',
          '1.8 w','65 88 m 907 88 l S','65 991 m 909 991 l S',rgb(journal.ARTICLE)+' rg']
 fonts={}
 def line(face,*args,**kw):
  if face not in fonts:fonts[face]=Face('F'+str(len(fonts)+1),face)
  command.append(fonts[face].line(*args,**kw))
 line('caption','River forms',24,65,54)
 line('caption','Lower Mississippi',24,908,54,1)
 line('fold',TITLE,fit(TITLE,693,181,'fold'),62,201)
 line('display',STAND,39,65,326,track=-.026)
 for r in journal.layout(BANK):line('book',r.text,journal.SIZE,r.x,r.y,center=False)
 line('caption','28',25,65,1030)
 line('ui',PLATE,18.5,909,1030,1)
 command.append('Q')
 content=pdf.stream(('\n'.join(command)+'\n').encode('ascii'))
 font_map=' '.join(v.embed(pdf)for v in fonts.values())
 trim=pt(MARGIN*S,MARGIN*S,(W+MARGIN)*S,(H+MARGIN)*S)
 bleed=pt((MARGIN-BLEED)*S,(MARGIN-BLEED)*S,(W+MARGIN+BLEED)*S,(H+MARGIN+BLEED)*S)
 media=pt(0,0,PAPER_W*S,PAPER_H*S)
 resources=f'<< /Font << {font_map} >> /XObject << /Photograph {image} >> /ColorSpace << /DefaultRGB {colors} >> >>'
 page=pdf.add(f'<< /Type /Page /Parent {pages} 0 R /Resources {resources} /Contents {content} '
              +f'/MediaBox [{media}] /CropBox [{media}] /TrimBox [{trim}] /BleedBox [{bleed}] >>')
 parent=pdf.set(pages,f'<< /Type /Pages /Count 1 /Kids [{page}] >>')
 root=pdf.add(f'<< /Type /Catalog /Lang (en-US) /Pages {parent} /ViewerPreferences << /DisplayDocTitle true /PrintScaling /None >> >>')
 subject='Meandering Mississippi courtesy of the U.S. Geological Survey. Crop and cyan adjustment. Independent editorial design study.'
 keywords='Landsat, USGS EROS, Lower Mississippi, oxbow lake, https://eros.usgs.gov/media-gallery/earth-as-art/3/meandering-mississippi'
 meta=pdf.add('<< /Title '+tagged(TITLE+' — '+STAND)+' /Subject '+tagged(subject)+
              ' /Keywords '+tagged(keywords)+' /Creator (Independent editorial study) /CreationDate (D:20261213194157Z) >>')
 result=pdf.produce(root,meta)
 assert b'Users/' not in result and b'AppData' not in result
 b.path('Meander.pdf').write_bytes(result)
 return dict(size=len(result),sha256=b.sha('Meander.pdf'),paper_mm=[PAPER_W*.15,PAPER_H*.15],
             trim_mm=[W*.15,H*.15],bleed_mm=BLEED*.15,ppi=round(RES*25.4/.15,4),
             photo_pixels=[w*RES,h*RES],outlines={k:len(v.codes)for k,v in fonts.items()},
             embedded_instances=len(fonts),rows=len(journal.layout(BANK)))
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 info=render()
 print(info,flush=True)
 b.write('tests/proof-layout.json',info)
