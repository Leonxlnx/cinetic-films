"""Static registration tests against two documented controls."""
from controls import *
from expose import Exposure,cv
from cost import money
def compare():
 img=cv.imread(str(ROOT/'ref/formal-shot'))
 src=img[438:798,2090:2520]
 s=sk.Surface(430,360);c=s.getCanvas();c.clear(WHITE);c.translate(0,-28)
 form_menu(c,682,657,704,2,0,227,250,1)
 v=pixels(s)[:,:,:3]
 pad=np.full((360,7,3),205,np.uint8)
 cv.imwrite(str(ROOT/'review/menu-fit.png'),np.hstack([src,pad,v]))
 img=cv.imread(str(ROOT/'ref/alternatives-deepl-translator.png'))
 src=img[652:838,482:1418]
 s=sk.Surface(936,186);c=s.getCanvas();c.clear(0xfff8f8f8);c.translate(45,28)
 alternative_window(c,1644,x=424,y=181.5,scale=1)
 v=pixels(s)[:,:,:3]
 pad=np.full((8,936,3),205,np.uint8)
 cv.imwrite(str(ROOT/'review/tab-fit.png'),np.vstack([src,pad,v]))
 for title,p in [('ref',src),('reconstruction',v)]:
  print(title,'upper feather',p[1:28:3,830,0].tolist(),'left edge',p[93,7:45:3,0].tolist())
def ui():
 s,c=canvas(1280)
 frame=__import__('assembly').frame
 frame(c,1670)
 save(s,'review/proof-act.png')
if __name__=='__main__':
 compare()
 ui()
 if 'timing' in sys.argv:money([225,685,686,704,727,1008,1045,1617,1658,1659,1685,1693,2238,2321,2484,2547])

