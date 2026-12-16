"""The actual four Sunday Fetch layouts from the exported state."""
from linked import *
import xml.etree.ElementTree as ET
import re,hashlib,json
OUTPUT_FRAME=1973
ROOT=D/'collateral'
BASE='Sunday-Fetch'
def panel(c,q,t=OUTPUT_FRAME):
 slot=Rect(0,0,q.width,q.height,q.width/2 if q==AVATAR else 0)
 assembly(c,q,t,slot,Cobalt,0)
def markup(q):
 stage=sk.DynamicMemoryWStream()
 canvas=sk.SVGCanvas.Make(R(0,0,q.width,q.height),stage)
 panel(canvas,q)
 del canvas
 stage.flush()
 content=bytes(stage.detachAsData()).decode('utf-8')
 return content
def sketch(q):
 m=markup(q)
 doc=ET.fromstring(m)
 print(doc.tag,doc.attrib)
 print('length',len(m),'tags',sorted(set(p.tag.split('}')[-1]for p in doc.iter())))
 print('references',len(re.findall('href',m)),'url',len(re.findall('url',m)))
 print(m[:900])
 (D/'proof/test-output.svg').write_text(m,encoding='utf8')
def vector(q):
 # Use explicit view boxes and authored metadata. Prefix and renumber
 # references for safe inline composition in this or another document.
 text=markup(q)
 tag=re.search(r'<svg\b.*?>',text,re.S)
 assert tag
 pre=tag.group()[:-1]+f' viewBox="0 0 {q.width} {q.height}" role="img">'
 desc=('Miso looks up at the red ball.' if q==AVATAR else
       'A striped dachshund invites you to North Park at 10 am.')
 title='Sunday Fetch — '+q.id
 head=pre+'\n\t<title>'+title+'</title>\n\t<desc>'+desc+'</desc>'
 text=text[:tag.start()]+head+text[tag.end():]
 keys=re.findall(r'\bid="([^"]+)"',text)
 assert len(keys)==len(set(keys))
 ids={k:'sf-'+q.id.lower()+'-'+str(i+1)for i,k in enumerate(keys)}
 text=re.sub(r'\bid="([^"]+)"',lambda m:'id="'+ids[m[1]]+'"',text)
 text=re.sub(r'url\(#([^)]+)\)',lambda m:'url(#'+ids[m[1]]+')',text)
 parsed=ET.fromstring(text)
 assert all(p.tag.split('}')[-1]not in ('image','script','text','foreignObject') for p in parsed.iter())
 assert not re.search(r'href|asset:|[A-Za-z]:[\\]|data:|<font',text)
 return text

VIEWER="""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <title>Sunday Fetch • Wefto</title>
  <style>
    body { margin: 0; height: 100vh; height: 100svh; background: #f9f8f6; }
    picture { display: grid; width: 100%; height: 100%; place-items: center; }
    img { display: block; width: 100%; height: 100vh; height: 100svh; object-fit: contain; }
  </style>
</head>
<body>
  <picture>
    <source media="(min-width: 1260px)" srcset="banner.svg">
    <source media="(min-width: 780px)" srcset="post.svg">
    <source media="(min-width: 390px)" srcset="story.svg">
    <img width="240" height="240" src="profile.svg" alt="Miso the dachshund at Sunday Fetch, North Park at 10 am.">
  </picture>
</body>
</html>
"""
def verify(q,text):
 # Compare the editable vector export after decoding with the original
 # artwork on its neutral paper. A small rasterizer AA difference is normal.
 file=ROOT/(q.id.lower()+'.svg')
 stream=sk.MemoryStream.MakeCopy(text.encode('utf8'))
 doc=sk.SVGDOM.MakeFromStream(stream)
 assert doc and abs(doc.containerSize().width()-q.width)<.01,(file.name,doc)
 a,c=dest(q.width,q.height,bp.BACKGROUND)
 panel(c,q)
 b,c=dest(q.width,q.height,bp.BACKGROUND)
 doc.render(c)
 data=a.makeImageSnapshot().toarray()
 read=b.makeImageSnapshot().toarray()
 diff=cv2.absdiff(data,read)[:,:,:3]
 mae=float(np.mean(diff))
 frac=float(np.mean(diff.max(axis=2)>28))
 result={'size':[q.width,q.height],'mae':round(mae,4),'over_28':round(frac,6),
    'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
 print(q.id,result,flush=True)
 if mae>2. or frac>.035:
  pair=np.hstack((data,read))
  cv2.imwrite(str(D/'proof'/('review-svg-'+q.id+'.png')),pair)
 return result
def export_outputs(sample=False):
 # Local outputs only. No account, website, network or browser session.
 ROOT.mkdir(exist_ok=True)
 out={}
 for q in ([SQUARE]if sample else (STORY,SQUARE,WIDE,AVATAR)):
  check()
  raw=vector(q)
  file=ROOT/(q.id.lower()+'.svg')
  file.write_bytes(raw.encode('utf8'))
  out[q.id]=verify(q,raw)
 if sample:return
 (D/'proof/svg-audit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
 assert all(r['mae']<2 and r['over_28']<.035 for r in out.values()),'Review the decoded vectors.'
 (ROOT/'index.html').write_bytes(VIEWER.encode('utf8'))
if __name__=='__main__':
 if '--build' in sys.argv:export_outputs()
 elif '--sample' in sys.argv:export_outputs(True)
 else:sketch(SQUARE)
