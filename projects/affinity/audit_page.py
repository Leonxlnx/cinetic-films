"""Read the actual exported sheet independently of its writing code.

This reader deliberately accepts only the simple one-section PDF layout
written for this project. It checks every object, every stream and the letters
of all the visible lines. The cubic comparison uses the on-screen finish.
"""
import bench as b
from pathlib import Path
import math,struct,zlib,io,re,json,hashlib,subprocess
from PIL import Image,ImageCms
from fontTools.ttLib import TTFont
import coda,journal,plate,edits

def objects(raw):
 offsets_at=int(re.search(rb'startxref\s+(\d+)\s+%%EOF\s*$',raw)[1])
 trail=raw[offsets_at:]
 lines=trail.splitlines()
 assert lines[0]==b'xref'
 first,size=map(int,lines[1].split())
 assert first==0 and lines[2]==b'0000000000 65535 f '
 addresses=[int(q.split()[0])for q in lines[3:2+size]]
 assert addresses==sorted(addresses)
 ids=re.findall(rb'/ID \[<([0-9a-f]{32})><([0-9a-f]{32})>\]',trail)
 digest=hashlib.sha256(raw[:raw.index(b'trailer\n',offsets_at)]).hexdigest()[:32].encode('ascii')
 assert ids==[(digest,digest)]
 addresses.append(offsets_at)
 obj={}
 for i,(a,z)in enumerate(zip(addresses,addresses[1:]),1):
  block=raw[a:z]
  start=f'{i} 0 obj\n'.encode('ascii')
  assert block.startswith(start)and block.endswith(b'\nendobj\n')
  payload=block[len(start):-8]
  header,sep,tail=payload.partition(b'\nstream\n')
  stream=b''
  if sep:
   assert tail.endswith(b'\nendstream')
   stream=tail[:-10]
   assert len(stream)==int(re.search(rb'/Length\s+(\d+)',header)[1])
   if b'/FlateDecode'in header:stream=zlib.decompress(stream)
   elif b'/DCTDecode'not in header:raise ValueError(('Unexpected stream',i))
  obj[i]=(header,stream)
 return obj,trail

def text_field(a,k):
 q=re.search(rb'/'+k.encode('ascii')+rb'\s+(?:<feff([a-f0-9]+)>|\(([^)]+)\))',a)
 if q[1]:return bytes.fromhex(q[1].decode('ascii')).decode('utf-16be')
 return q[2].decode('ascii')
def pointer(header,key):
 return int(re.search(rb'/'+key.encode('ascii')+rb'\s+(\d+) 0 R',header)[1])
def check_text(strings):
 for q in strings:
  if re.search(r'(?i)file://|(?<![A-Z])[A-Z]:[\\/]|\\Users\\|AppData|/Users/|/home/|\.codex|\.venv|[a-z]\d+\.\d+tests',q):
   raise ValueError('Personal or local path found')

def inspect_sheet(name='Meander.pdf'):
 source=b.path(name)
 data=source.read_bytes()
 table,trailer=objects(data)
 root=pointer(trailer,'Root')
 assert b'/Type /Catalog'in table[root][0]
 info=table[pointer(trailer,'Info')][0]
 publication={key:text_field(info,key)for key in ('Title','Subject','Creator','Keywords','CreationDate')}
 assert publication['Creator']=='Independent editorial study'
 assert publication['CreationDate']=='D:20261213194157Z'
 dictionaries=[v[0].decode('ascii')for v in table.values()]
 check_text(list(publication.values())+dictionaries)
 all_headers=' '.join(dictionaries)
 for word in ('Author','ModDate','LastModified','Metadata','UserProperties','OpenAction','Actions','AA',
              'JavaScript','JS','Names','AF','Annots','EmbeddedFiles','EmbeddedFile','Filespec',
              'FileSpec','Launch','SubmitForm','AcroForm','XFA','Sound','Movie','RichMedia','PieceInfo','URI','Encrypt'):
  assert not re.search(r'/'+word+r'(?![a-zA-Z])',all_headers),word

 # Follow the full reference graph. Every object must be part of the one page or its info.
 active={root,pointer(trailer,'Info')}
 previous=set()
 while previous!=active:
  previous=active.copy()
  for i in previous:active.update(int(k)for k in re.findall(rb'(\d+) 0 R',table[i][0]))
 assert active==set(table)
 pages=[h for h,s in table.values()if b'/Type /Page 'in h]
 assert len(pages)==1
 page=pages[0]
 content=table[pointer(page,'Contents')][1].decode('ascii')
 check_text([content])

 font_names=[]
 maps={}
 for alias,fid in re.findall(rb'/(F\d+)\s+(\d+) 0 R',page):
  face=table[int(fid)][0]
  code=table[pointer(face,'ToUnicode')][1].decode('ascii')
  values={}
  for block in re.findall(r'beginbfchar(.*?)endbfchar',code,re.S):
   for k,v in re.findall(r'<([0-9A-F]+)> <([0-9A-F]+)>',block):
    values[k]=bytes.fromhex(v).decode('utf-16-be')
  maps[alias.decode('ascii')]=values
 for h,s in table.values():
  if b'/Length1 'in h:
   ft=TTFont(io.BytesIO(s),recalcTimestamp=False)
   names=[f.toUnicode()for f in ft['name'].names]
   check_text(names)
   font_names.append(ft['name'].getDebugName(1))
   ft.close()
 assert len(font_names)==5 and len(maps)==5

 lines=[]
 for alias,items in re.findall(r'BT /(F\d+) [^\n]*? Tm \[(.*?)\] TJ ET',content):
  lines.append(''.join(maps[alias][k]for k in re.findall(r'<([0-9A-F]{4})>',items)))
 check_text(lines)
 accepted=['River forms','Lower Mississippi','Meander','Where the water used to go']
 body=[r.text for r in journal.layout(coda.BANK)]
 accepted+=body+['28','Landsat    /    USGS EROS']
 assert lines==accepted
 # The crop is re-encoded as plain JFIF. No embedded source metadata.
 photo=table[pointer(page,'Photograph')][1]
 with Image.open(io.BytesIO(photo))as q:
  tags=[key for key,v in q.applist]
  assert tags==['APP0'] and not q.getexif()
  dimensions=q.size
  assert q.mode=='RGB'
 icc=[s for h,s in table.values()if b'/Alternate /DeviceRGB'in h]
 assert len(icc)==1
 profile=ImageCms.ImageCmsProfile(io.BytesIO(icc[0]))
 profile_name=ImageCms.getProfileDescription(profile).strip()
 assert 'srgb'in profile_name.lower()
 assert struct.unpack('>6H',icc[0][24:36])==(2026,12,13,19,41,57)

 # The matrix immediately preceding the XObject is the placement, with y
 # increasing down the magazine. Only the six coordinates of the cubic change
 # between bank segments in the output path.
 matrix,photo_matrix=[list(map(float,row.split()))for row in re.findall(r'^([\d. \-]+) cm$',content,re.M)]
 scale=.15*72/25.4
 assert max(abs(p-q)for p,q in zip(matrix,[scale,0,0,-scale,scale*43,scale*1123]))<1e-6
 w,_,_,dy,x,y=photo_matrix
 assert dy<0 and (2*w,-2*dy)==dimensions
 assert (x,y+dy,w+x,y)==(math.floor(coda.BANK.min_x)-3,-20,1940,1100)
 src=content.split('\nh W n\n')[0].rsplit('\nq\n',1)[1]
 operators=[(row.split()[-1],list(map(float,row.split()[:-1])))for row in src.splitlines()]
 assert ''.join(q[0]for q in operators)=='mlcccclll'
 origin=tuple(operators[1][1])
 actual=[]
 for op,params in operators[2:6]:
  path=origin,tuple(params[0:2]),tuple(params[2:4]),tuple(params[4:6])
  actual.append(path);origin=path[-1]
 k=coda.BANK
 assert k.v==edits.active(edits.drag(1704)).v==coda.last.BANK.v
 delta=max(abs(a-b)for v,t in zip(actual,k.cubics)for q,r in zip(v,t)for a,b in zip(q,r))
 assert delta<1e-6
 residual=[]
 for cubic in actual:
  for i in range(1081):
   t=i/1080
   weights=((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3)
   px,py=[sum(z*v[axis]for z,v in zip(weights,cubic))for axis in (0,1)]
   residual.append(abs(px-k.x(py)))
 assert max(residual)<1e-6
 assert actual[1][-1]==(610.,604.) and k.x(604.)==610.

 # Poppler validates that a different reader sees the same privacy flags.
 p=b.pipe(['pdfinfo','-box',source]).decode('utf8','replace')
 labels=('Custom Metadata','Metadata Stream','UserProperties','Form','JavaScript','Encrypted','Pages')
 attrs={k:re.search('^'+k+r':\s+(.+)$',p,re.M)[1].strip()for k in labels}
 assert [attrs[x]for x in labels]==['no','no','no','none','no','no','1']
 report=dict(sha256=b.sha(source),bytes=len(data),objects=len(table),publication=publication,
             checks=attrs,fonts=font_names,body_lines=len(body),photograph_px=dimensions,
             photograph_headers=tags,profile=profile_name,print_dpi=round(2*25.4/.15,4),
             cubics=actual,max_control_deviation=delta,edge_samples=len(residual),
             max_edge_deviation=max(residual),central_point=actual[1][-1],
             approved='One self-contained proof. Identity values are the editorial title, stock credits and project timestamp.')
 b.write('tests/page-audit.json',report)
 print('Sheet',report['sha256'],report['bytes'],'bytes',len(table),'objects',len(lines),'runs')
 print(attrs)
 print('Fonts',font_names)
 print('Photo',dimensions,tags,profile_name)
 print('Control point',actual[1][-1],'edge samples',len(residual),'max deviation',max(residual))
 return report

if __name__=='__main__':inspect_sheet()
