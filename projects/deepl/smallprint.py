"""Give the adjective little a real measure.

At its narrowest the two highlighted words span the precise width of the
revised German article below. All tracking changes share a baseline.
"""
from crease import *

def explanation():
 return T('Even the little words agree.',113,X,380)
def quiet(c,A,t):
 flit(c,A,t,[1846,1850,1853,1861,1871],19,[NAVY,NAVY,BLUE,BLUE,NAVY],60,BLUE)
def narrow(t):
 return gentle(t,1886,1915)*(1-gentle(t,1921,1958))
def registration(t,mode):
 if mode not in (6,7):return 0.
 head=explanation().part('little words')
 phrase=T('Hast du einen Moment?',142,X,652).part('einen')
 return (head.x-phrase.x)*narrow(t)*(.5 if mode==6 else .31)
def forms(c,t,mode=1):
 head=explanation()
 proof=T('Hast du einen Moment?',142,X,652)
 if mode==0:
  quiet(c,head,t);return
 if t<1846:return
 blues=head.part('little words')
 article=proof.part('einen')
 n=proof.part(12)
 scale=article.w/blues.w
 shift=article.x-blues.x
 # The first impression is a small one. The second version waits
 # until the complete message is readable, then pulls down to size.
 if mode in (1,4):
  s=1-gentle(t,1860,1910)
  pivot=blues
 elif mode in (2,6,7):
  s=narrow(t)
  pivot=blues
 elif mode in (3,5):
  s=gentle(t,1878,1909)*(1-gentle(t,1924,1956))
  scale=.694
  pivot=head.part('little')
  shift=0.
 else:raise ValueError(mode)
 amount=lerp(1,scale,s)
 pivot_x=pivot.x+shift*s
 lost=pivot.w*(1-amount)*.5
 base=410.0
 # Both edges of the sentence remain kerned to the moving centre.
 # Offset the blue impression optically, as it has no descenders.
 l=pivot_x-pivot.x+lost
 r=pivot_x-pivot.x-lost
 flash=pulse(t,1853,1882) if mode in (1,4) else pulse(t,1893,1920)
 centershift=-7*(1-amount)
 for j,(m,k,ink0) in enumerate(zip(head.words,[1846,1851,1856,1861,1869],[NAVY,NAVY,BLUE,BLUE,NAVY])):
  if mode==1 and j==3:k=1858
  if t<=k:continue
  # The friction line runs from the foot of the little word to the
  # re-edited article. It is confined to the ink on both surfaces.
  original=mix(BLUE,ink0,e(t,k+2,k+15))
  ink=original
  c.save()
  compact=pivot.box[0]-.01 <= m.x <= pivot.box[2]+.01
  if compact:
   if mode in (4,5):
    stamp=14*flash
    lift=34*(1-roll(t,1854,1883))
    x0=lerp(pivot.box[0]-140,pivot.box[2]+136,e(t,1858,1887))
    if mode==5:x0=lerp(pivot.box[0]-128,pivot.box[2]+126,e(t,1890,1925))
    ink=rake(x0,m.y,148,BLUE,BLUE,mix(BLUE,0xff51a8e7,flash),.15)
   else:lift=stamp=0.
   c.translate(pivot_x,base+centershift+lift-stamp)
   c.scale(amount,amount)
   c.translate(-pivot.x,-base)
  else:
   dx=l if m.x<pivot.x else r
   if mode in (1,4):
    # Distribute a little of the closing pressure into the initial tracking.
    factor=1-.054*s
    c.translate(dx,0);anchor=pivot.box[0] if m.x<pivot.x else pivot.box[2]
    scale_at(c,anchor,base,factor)
   else:c.translate(dx,0)
  reveal(c,m,t,k,k+18,ink,65,.4)
  c.restore()

if __name__=='__main__':
 from studies import board
 import gift
 def sample(c,pose):
  f,k=pose
  gift.settle(c,f,showline=False,mode=0)
  forms(c,f,k)
 starts=[1856,1864,1876,1888]
 board('little-in',[(t,m) for m in [0,1,4] for t in starts],sample,4,392)
 board('little-reads',[(t,m) for m in [0,1,2,3,4,5] for t in (1878,1896,1919)],sample,3,438)
 from layout_checks import window
 window('little-widths',[(t,m) for m in [1,2,3,4] for t in [1870,1890,1914]],sample,
        (260,299,1656,751),3,.383)
