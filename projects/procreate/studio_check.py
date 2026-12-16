"""Windward | small selection of opening and foam exposures, including full scale crops."""
import design as art
from flight import *
import optics,strain
import export
def main():
 assert_budget()
 import paint_check
 paint_check.main()
 for name in ['spraywhite','spraymint']:bake(name)
 strain.run()
 print('Current plate signature',export.snapshot(),flush=True)
 samples=[0,125,146,153,163,520,536,563,592,614,638,772,787,810,1800,1921,2008,2056]
 art.sheet('emulsion',samples,432,3,[153,563,592,787,1800,1921])
 sheets=[]
 for f in [1759,1776,1798,1818]:
  s=Frame(1920);art.draw(s,f)
  s.save('stills/dryjet-%04d.jpg'%f)
  sheets.append(s.pix[240:850,670:1400,:3].copy())
  score=export.colorcheck(s.pix)
  print('illuminance',f,score,flush=True)
  assert_budget()
 board=np.concatenate([np.concatenate(sheets[:2],axis=1),np.concatenate(sheets[2:],axis=1)],axis=0)
 cv.imwrite(str(D/'stills/dryjet.jpg'),board,[cv.IMWRITE_JPEG_QUALITY,97])
if __name__=='__main__':main()
