"""One chosen hue. Three cuts in total register. One invitation."""
from single import *
def prove(c,f):
 g=claim(3)
 if f>=2294:return g.ink(c,960,Y_TITLE,BERRY)
 left=g.piece('All three')
 right=g.piece('stay readable.')
 u=move(f,2271,2294,1.42)
 p=1+(.34*(1-u))
 x=960-(1-u)*left.anchor()[0]*p
 with local(c,x,Y_TITLE,p):
  colorpath(c,left.path,BERRY)
  l,y,r,v=right.ink
  with clip(c,(l-5,y-5,l-5+(10+r-l)*u,v+8)):
   with local(c,55*(1-u),0):colorpath(c,right.path,BERRY,blur=5*(1-u))
def entered(c,f):
 # At the pointer's landing, the selected hue rises from the shoulder cut,
 # taking over all three uses. Keep the date fixed right through the cuts.
 u=move(f,2242,2268,1.46)
 pair=OTHER
 canvas(c,BLANC)
 if u<1:toolbar(c,f,-112*u,'Date')
 if f<2271:new_phrase(c,f,pair)
 block(c,0,460-15*move(f,2252,2270),1920,1081,pair.field)
 join_spectrum(c,f,pair)
 x=1920*edit_pos(f)
 h=move(f,2241,2267,1.55)
 spread=1650*h
 tip=path((x-76-spread,795),(x-76-spread,861),(x-spread,937+152*h),
          (x+spread,937+152*h),(x+76+spread,861),(x+76+spread,795))
 colorpath(c,tip,pair.field)
 if h>0:
  with clip(c,(0,795,1920,1081)):
   colorpath(c,coved(x-1774*h,796,x+1774*h,1085,114,213),pair.field)
 if h<1:
  with local(c,0,284*h):angle(c,f)
 if u<1:tags(c,pair,2132+(1-u)*22)
 date_title().ink(c,960,Y_DATE,pair.ink)
def second_site(c,f):
 canvas(c,BOOK)
 menu(c,move(f,2266,2335,1.38))
 block(c,0,445,1920,1081,OTHER.field)
 menu_print(c,f,OTHER,True)
 prove(c,f)
 date_title().ink(c,960,Y_DATE,OTHER.ink)
def second_sign(c,f):
 signproof(c,f,OTHER,late=True,variant=1)
def argument(c,f):
 if f<2113:contexts(c,f)
 elif f<2241:painted(c,f)
 elif f<2271:entered(c,f)
 elif f<2320:second_site(c,f)
 elif f<2369:stock(c,f,OTHER,True)
 else:second_sign(c,f)
