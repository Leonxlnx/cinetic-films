"""Nibsail | portable outlines for the final identity. Reuses all active film geometry."""
from nibsail import *
import xml.etree.ElementTree as ET
def point(p):
 return f'{p.x():.5f} {p.y():.5f}'
def commands(p):
 itr=sk.Path.RawIter(p)
 parts=[]
 while True:
  verb,pts=itr.next()
  if verb==sk.Path.kDone_Verb:break
  if verb==sk.Path.kMove_Verb:parts.append('M'+point(pts[0]))
  elif verb==sk.Path.kLine_Verb:parts.append('L'+point(pts[-1]))
  elif verb==sk.Path.kQuad_Verb:parts.append('Q'+point(pts[1])+' '+point(pts[2]))
  elif verb==sk.Path.kCubic_Verb:parts.append('C'+' '.join(point(v) for v in pts[1:]))
  elif verb==sk.Path.kConic_Verb:
   q=sk.Path.ConvertConicToQuads(*pts,itr.conicWeight(),3)
   for i in range(1,len(q),2):parts.append('Q'+point(q[i])+' '+point(q[i+1]))
  elif verb==sk.Path.kClose_Verb:parts.append('Z')
  else:raise ValueError(verb)
 return ''.join(parts)
def element(name,p,color):
 fill='evenodd' if p.getFillType()==sk.PathFillType.kEvenOdd else 'nonzero'
 return f'  <path id="{name}" fill="#{color:06x}" fill-rule="{fill}" d="{commands(p)}"/>'
def write(icon=False):
 dest=D/'identity'
 dest.mkdir(exist_ok=True)
 w,h=(116,106) if icon else (354,116)
 tx0=w*.5;ty=h*.5
 glyphs,x,mx,width,total,high=geometry()
 head,tail,b=nibparts()
 if icon:mx=0;width=95
 def placed(p):
  return shapeat(offshape(p,-b.centerX(),-b.centerY()),tx0+mx,ty,width/b.width())
 elems=[element('Nib',placed(head),SALMON),element('Wake',placed(tail),SALMON)]
 if not icon:
  for i,g in enumerate(glyphs.clusters):
   elems.append(element('Word-'+str(i+1),offshape(g.path,tx0+x,ty),CARBON))
 title='Nibsail' if not icon else 'Nibsail mark'
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="name">',
      f'  <title id="name">{title}</title>',*elems,'</svg>']
 data='\n'.join(svg)+'\n'
 ET.fromstring(data)
 out=dest/('mark.svg' if icon else 'nibsail.svg')
 out.write_text(data,encoding='utf-8')
 # Check the final outlines at 2x and at native size, independently of text support.
 source=sk.MemoryStream(data.encode('utf-8'))
 st=sk.SVGDOM.MakeFromStream(source)
 assert st is not None
 for k in (1,2):
  def pixels(real):
   img=sk.Surface(w*k,h*k);c=img.getCanvas()
   c.clear(tint(SALT));c.scale(k,k)
   if real:st.render(c)
   elif icon:mark(c,tx0,ty,width)
   else:brand(c,tx0,ty)
   return img.makeImageSnapshot().toarray()
  errors=cv.absdiff(pixels(True),pixels(False))
  print(out.name,k,'mean',round(float(np.mean(errors)),5),'channels over 24',int((errors>24).sum()))
  assert np.mean(errors)<.20
 return out
if __name__=='__main__':write();write(True)
