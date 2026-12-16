"""Bundle the independent visual as one offline HTML file.

The package includes the unmodified Figtree variable font and OFL license.
No proprietary mark, product code, audio track, camera image or video is embedded.
"""
from paper import *
from fountain import terrain
from iron import export_geometry
from sheet import date_range
import base64,subprocess as sp
DST=R/'How-High.html'

def encode(data):return base64.b64encode(data).decode('ascii')
def symbol():
 parts=['<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 126 111">']
 for path,k in MASK_ONE:parts.append(f'<path fill="#{k:06x}" d="{path}"/>')
 parts.append('</svg>')
 return ''.join(parts)
def web_terrain():
 out=[]
 for path,k,d,opacity in terrain():
  points=path.getPoints(path.countPoints())
  coords=[[round(p.x(),3),round(p.y(),3)] for p in points]
  if len(coords)<2:continue
  out.append([f'#{k:06x}',round(d,2),coords,opacity])
 return out
def source_tables():
 rows=[];values=[]
 for i,a,b,h in episodes():
  dates=date_range(a,b,True,True)
  short=date_range(a,b,True)
  values.append(dict(episode=i,dates=dates,height=h))
  rows.append(f'<tr id="ep{i}"><td>{i}</td><td>{short}</td><td>{h} m</td></tr>')
 return rows,values
def textfile(name):return (R/name).read_text('utf-8-sig')
def bundle():
 guard.budget(R,10)
 src=textfile('reading.html')
 rows,values=source_tables()
 archive=dict(episodes=values,iron=export_geometry(),ledge=web_terrain())
 data=dict(icon=encode(symbol().encode()),font=encode((R/'ref/Figtree.ttf').read_bytes()),
           symbol=symbol(),csv=encode((R/'Kilauea-2025.csv').read_bytes()),
           rows='\n'.join(rows),archive=json.dumps(archive,ensure_ascii=False,separators=(',',':')),
           program=textfile('reading.js'),license=textfile('ref/Figtree-OFL.txt'))
 for k,v in data.items():
  key='@'+k+'@'
  assert key in src
  src=src.replace(key,v)
 assert not re.search(r'@\w+@',src)
 assert 'window.open(' not in src and 'fetch(' not in src and '<script src' not in src
 assert src.count('<tr id="ep')==36 and len(archive['iron'])==len(export_geometry())
 assert 'D97757' not in src and 'claude.svg' not in src
 DST.write_text(src,'utf-8')
 print(DST.name,DST.stat().st_size,'bytes',len(archive['iron']),'iron shapes,',len(archive['ledge']),'ground traces')
def tests():
 sp.run(['node','--check',str(R/'reading.js')],check=True)
 sp.run(['node',str(R/'reader-test.js')],check=True)
if __name__=='__main__':bundle();tests()


