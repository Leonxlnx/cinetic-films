"""A few design stills for decisions about material, spacing and scale."""
from paper import *
from board import board
import finish,ironwork,vent
import subprocess as sp
def first():
 board('finish',[309,344,409,434,477,517,558,613,738,838,984,1097],3,432,saveto='selected-2.jpg')
def compare():
 board('finish',[2068,2170,2253,2312,2351,2381,2420,2539,2571,2600],2,480,saveto='common-finish.jpg',variant=1)
def second_route():
 board('ironwork',[1668,1687,1704,1715,1728,1742],3,368,saveto='iron-alternative.jpg',seed=1)
def still():
 s,c,img=canvas()
 for f,nm in ((907,'close-native'),(2221,'hero-native')):
  guard.budget(R,10)
  c.save()
  finish.paint(c,f,1920,full=False);c.restore()
  print(store(nm+'.jpg',img,99))
def crop():
 boxes=[
  (58,700,140,520,184,0),
  (241,700,448,520,184,0),
  (467,700,433,520,184,0),
  (1441,700,35,520,184,0),
  (1574,700,446,520,184,0),
  (2424,700,446,520,184,0),
  (2628,700,448,520,184,0),
  (2628,700,448,520,184,1)]
 cells=np.empty((4*188,1048,3),np.uint8);cells[:]=55
 s,c,img=canvas()
 for i,(f,x,y,w,h,variant) in enumerate(boxes):
  c.save()
  finish.paint(c,f,1920,variant,False)
  c.restore()
  tile=img[y:y+h,x:x+w,:3]
  l=2+524*(i%2);t=2+188*(i//2);cells[t:t+h,l:l+w]=tile
  if f>=2600:
   yy,xx=np.nonzero(np.any(np.abs(img[:,:,:3].astype(np.int16)-img[0,0,:3])>10,axis=2))
   print('Identity',variant,'ink',xx.min(),yy.min(),xx.max(),yy.max(),
         'center offset',.5*(int(xx.min()+xx.max())+1)-960,.5*(int(yy.min()+yy.max())+1)-540)
 print(store('letters-native.jpg',cells,99))

def browser(compact=False):
 # Only the local, self-contained artifact is opened. Capture one still with a
 # new project-only profile, the network disabled and no desktop/browser UI.
 chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
 if not chrome.exists():print('No local headless browser');return
 import os
 profile=R/'data'/'local-figure'
 profile.mkdir(exist_ok=True)
 url=(R/'How-High.html').as_uri()
 import html
 # Desktop Chromium can clamp an outer window to a minimum CSS width. An
 # explicit embedded viewport tests the real mobile media queries.
 if compact:
  shapes=[(730,846,'reader-phones')]
  src=(R/'How-High.html').read_text('utf-8')
  a=html.escape(src,quote=True)
  b=html.escape(src.replace('</body>',"""<script>document.getElementById('profile').children[1].click()</script></body>"""),quote=True)
  wrapper=R/'review'/'phone-test.html'
  wrapper.write_text('<!doctype html><meta charset="utf-8"><style>body{display:flex;gap:12px;margin:0;background:#292d2e}iframe{border:0}</style>'+
   '<iframe width="390" height="846" srcdoc="'+a+'"></iframe><iframe width="320" height="800" srcdoc="'+b+'"></iframe>','utf-8')
  url=wrapper.as_uri()
 else:shapes=[(1320,905,'reader-wide')]
 for width,height,key in shapes:
  cap=R/'review'/(key+'.png')
  args=[str(chrome),'--headless=new','--disable-gpu','--disable-background-networking',
        '--host-resolver-rules=MAP * ~NOTFOUND','--disable-sync','--disable-extensions',
        '--disable-component-update','--disable-default-apps','--no-default-browser-check',
        '--no-first-run','--disable-breakpad','--disable-background-mode','--force-prefers-reduced-motion',
        '--hide-scrollbars','--metrics-recording-only','--user-data-dir='+str(profile),
        '--virtual-time-budget=580','--window-size=%d,%d'%(width,height),'--screenshot='+str(cap),url]
  try:
   p=sp.run(args,stdout=sp.PIPE,stderr=sp.PIPE,timeout=110,creationflags=sp.CREATE_NO_WINDOW,cwd=R)
   if p.returncode!=0 or not cap.exists():print(p.returncode,p.stderr[-320:]);return
   im=cv.imread(str(cap))
   print(cap.name,im.shape)
   if im.shape[1]>960:im=cv.resize(im,(900,round(im.shape[0]*900/im.shape[1])),interpolation=cv.INTER_AREA)
   store(key+'.jpg',im,98)
  except sp.TimeoutExpired:print('Headless capture timed out.');return
if __name__=='__main__':
 for arg in sys.argv[1:]:
  guard.budget(R,10)
  print('Still study',arg,flush=True)
  {'first':first,'compare':compare,'other':second_route,'crop':crop,'still':still,'web':browser,'mobile':lambda:browser(True)}[arg]()


