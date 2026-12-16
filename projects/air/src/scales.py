"""Original wing etchings, analytic scale rows and pigment maps for the Morpho rig.
The color channels are material parameters. The live shader supplies the color."""
from common import *
fore_contour='''
M18 769
C48 619 173 405 347 261
C497 136 703 38 879 33
C989 29 1013 98 983 167
C967 204 938 228 926 272
Q920 294 905 315
Q907 340 896 367
Q891 382 878 397
Q885 424 872 458
Q887 488 869 538
Q876 573 853 612
Q861 645 837 663
Q827 700 795 706
Q760 734 695 734
C535 747 242 709 52 768
Q33 775 18 769Z'''
hind_contour='''
M14 54
C261 -15 597 68 720 228
Q752 273 740 310
Q770 344 736 388
Q746 423 717 462
Q724 501 675 537
Q678 574 637 608
Q631 655 571 675
Q557 718 487 725
Q466 753 414 746
Q381 769 329 737
Q283 728 263 697
Q200 670 151 557
C109 469 65 212 14 54Z'''
fore_veins=[
 ('M21 758 C106 418 497 122 888 48',5),
 ('M38 751 C126 480 338 250 617 178 C778 138 919 141 988 155',4),
 ('M379 291 C439 332 537 234 678 230 Q837 217 924 270',3.3),
 ('M54 727 C120 603 314 363 512 271 Q542 260 667 248 Q739 242 897 333',3.3),
 ('M504 279 L529 316 C671 292 805 306 883 385',3.9),
 ('M43 748 C186 639 369 466 529 316',5.2),
 ('M361 476 C494 445 699 412 868 499',4.6),
 ('M205 612 C386 562 666 541 857 604',3.1),
 ('M24 756 C281 681 561 662 798 703',4.8),
 ('M206 612 Q488 497 560 452',2.2),
 ('M18 768 C53 606 198 380 342 278',4.5)]
hind_veins=[
 ('M41 78 Q298 59 466 144 Q566 176 751 277',4.1),
 ('M44 76 Q193 112 304 152 Q539 205 756 371',4.0),
 ('M304 152 Q406 216 450 250 Q626 339 728 446',3.4),
 ('M310 152 Q421 264 538 344 Q618 411 690 525',4.2),
 ('M69 94 Q186 209 278 306 Q534 416 641 602',3.9),
 ('M278 306 C393 414 488 526 593 677',4.6),
 ('M56 96 Q171 267 234 489 Q292 664 360 746',3.7),
 ('M98 155 C194 316 449 578 472 735',3.0),
 ('M98 155 Q222 312 278 306',3.1),
 ('M74 178 C142 514 233 635 323 721',2.9)]
apex=[
 (922,113,12.,7.,-17),(862,111,8.,6.,13),(788,126,5.,4.,8),
 (970,156,3.,4.,12),(907,279,3.,4.,2),(836,620,6.,5.,12),
 (814,655,4.,5.,46),(777,690,3.,4.,51)]
hind_spots=[(696,421,5.,4.,-29),(662,499,4.,3.,-4),(610,577,4.,5.,-12),(546,647,4.,4.,-10),(472,697,4.,4.,-10)]
def tissue(upper,scale=2.0):
 w,h=round(1000*scale),round(800*scale)
 s,c=surf(w,h);c.scale(scale,scale)
 c.drawPath(path(fore_contour if upper else hind_contour),paint('fffFFF'))
 mask=pixels(s)[:,:,3].copy()
 edges=cv.distanceTransform(np.float32(mask>127).astype(np.uint8),cv.DIST_L2,5)/scale
 c.clear(0)
 for d,width in (fore_veins if upper else hind_veins):
  c.drawPath(path(d),paint('FFFFFF',1,width*.75))
 veins=cv.distanceTransform(np.uint8(pixels(s)[:,:,3]<152),cv.DIST_L2,5)/scale
 c.clear(0)
 for x,y,a,b,r in (apex if upper else hind_spots):
  c.save();c.translate(x,y);c.rotate(r)
  c.drawOval(sk.Rect.MakeXYWH(-a,-b,a*2,b*2),paint('FFFFFF'));c.restore()
 freckles=pixels(s)[:,:,3].copy()*(1/255.)
 rng=np.random.default_rng(219 if upper else 818)
 l=V(35,760 if upper else 48)
 ys,xs=np.ogrid[:h,:w];ys=ys.astype('f4')/scale;xs=xs.astype('f4')/scale
 x=xs-l[0];y=ys-l[1]
 a=np.arctan2(y,x)
 r=np.hypot(x,y)
 def fbm(s,d=1):
  return cv.resize(rng.standard_normal((max(2,round(800/s)),max(2,round(1000/s/d))),dtype='f4'),(w,h),interpolation=cv.INTER_CUBIC)
 # Arrays of minute, irregular shingle silhouettes oriented from root to tip.
 broad=fbm(105)*.56+fbm(55)*.32+fbm(19)*.12
 middle=fbm(5.,1.72)
 fine=fbm(1.64,.77)
 pct=fbm(.6,.65)
 radial=.59*np.sin(r*.091+broad)+.44*np.sin(r*.358+2.*a)+.43*np.sin(780*a+.0073*r)+.39*np.sin(284*a-1.6*broad)
 ruffled=np.cos((.91+.091*broad)*a*88.+.15*np.sin(r*.058+1.6*middle)+.051*r)
 strand=np.sin((a+.000292*r)*448.+.12*fine+.31*broad)
 uv=(r-9.*a+1.15*fine+1.9*middle+4.4*broad)/3.
 vv=(a+.00011*r)*499.+.04*middle+.17*broad
 proj=np.cos((vv+np.floor(uv)*.5)*tau)
 band=np.cos((uv+.116*proj)*tau)
 sparkle=(.52*pct+.43*fine+.27*band+.17*proj+.23*strand+.15*ruffled)
 # tapered perimeter, dusty scale loss, brighter marginal spots.
 if upper:
  rim=16.+72.*np.clip((xs-720)/200.,0.,1.)*np.clip((553.-ys)/334.,0.,1.)+6.*np.clip((ys-540)/120,0,1)
  rim=rim+11*np.clip((xs-807)/125,0,1)
  pool=np.float32(.96)
  luma=.49+.21*np.sin(a*2.7+.44)+.15*np.cos(r*.0121-.18)+(ys/800)*.31
 else:
  rim=15.+23.*np.clip((ys-310)/255.,0.,1.)+9.*np.clip((xs-416)/228.,0.,1.)
  luma=.57+.21*np.sin(a*3.1+.44)+.16*np.cos(r*.011)+.053*np.cos(a*12.)
  pool=.97
 border=np.clip((edges-rim+7.*middle+8.*broad+8.*sparkle+.24*radial)/20.+.5,0,1)
 margin=1.-.6*np.exp(-np.maximum(0.,edges)/14.)
 ridge=np.exp(-(veins+.29*middle)/3.12)
 feather=np.clip((r-12.)/322.,0,1)**.29
 blue=np.clip(pool*border*(1.-.75*np.clip(ridge,0,1))*margin*feather+.042*sparkle+.021*broad,0.,1.)
 hd=np.clip(.139*broad+.035*middle+.031*radial+.064*sparkle+.055*ruffled+.028*strand+luma+.064*np.exp(-((veins-4.)/4.2)**2)-.078*ridge,0.,1.)
 detail=np.clip(.425+.17*sparkle+.038*radial+.013*ruffled+.019*middle+.015*strand,.015,.819)
 detail=np.maximum(detail,freckles*.992)
 alpha=np.clip((mask/255.+np.clip(.26*middle+.069*pct,-1.,1.)*np.maximum(0.,1-edges*.35)),0.,1.)
 alpha*=np.uint8(mask>0)
 return np.uint8(np.clip(np.stack([blue,hd,detail,alpha],-1),0,1)*255)
def build():
 for i in [1,0]:
  guard.budget(proj)
  im=tissue(i,1.72)
  save(im,assets/f'wing{i}.png');print('Wrote',im.shape,flush=True)
if __name__=='__main__':build()
