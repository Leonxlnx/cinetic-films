"""Nibsail. Art direction, measured type, and identity geometry."""
from atelier import *
sys.path.insert(0,str(D.parents[1]/'cinetic-studio/scripts'))
import lettering as lt
FONT='Figtree'
SALMON=0xf74728
CARBON=0x092538
SALT=0xfff9ec
WARM=0xfff1d5
SPRAY=0x05a299
TURQUOISE=0x007e80
BRICK=0xb13621
NIGHT=0x081f31
WHITE=0xffffff
@lru_cache(maxsize=480)
def shape(text,weight=450,tracking=-.021,font=FONT):
 return lt.shape(D/'src'/(font+'.ttf'),text,tracking=tracking,axes={'wght':weight})
@lru_cache(maxsize=640)
def textink(text,size,weight=450,tracking=-.021,font=FONT):
 return shape(text,weight,tracking,font).place(size,0,0,align=.5,center_ink=True)
def copy(c,text,x,y,size=68,col=CARBON,weight=450,tracking=-.021,alpha=1,font=FONT,align=.5):
 s=textink(text,size,weight,tracking,font)
 if alpha>0:
  with saved(c,x-s.anchor(align)[0],y):fill(c,s.path,col,alpha)
 return s
def width(text,size,weight=450,tracking=-.021,font=FONT):
 x,y,r,b=textink(text,size,weight,tracking,font).ink
 return r-x
def offshape(p,dx,dy):
 q=sk.Path()
 p.offset(dx,dy,q)
 return q
def shapeat(p,x,y,s=1,deg=0):
 rad=math.radians(deg);d,e=cos(rad)*s,sin(rad)*s
 m=sk.Matrix.MakeAll(d,-e,x,e,d,y,0,0,1)
 out=sk.Path()
 p.transform(m,out)
 return out
DRAFTS=[
 ('M-5 -43 Q-5 -46 -3 -46 C-3 -19 -3 -13 -3 -3 L3 -3 L3 -46 Q4 -47 7 -44 Q41 -6 44 20 C22 15 18 13 4 14 Q-11 13 -42 24 Q-7 -16 -5 -43Z',
 'M-48 30 C-8 22 17 20 47 26 Q43 36 27 41 Q0 49 -48 30Z',(0,-3,8.2)),
 ('M-40 24C-21 6 -13 -12 -13 -42Q-13 -44 -11 -42 L-1 -5 L5 -6 L-6 -44Q29 -26 45 12Q18 7 -40 24Z',
 'M-47 32 C-22 26 -6 19 11 18 Q32 16 48 22 Q36 36 15 37 Q-8 39 -47 32Z',(2,-4,8.2)),
 ('M-45 18Q-9 -4 -1 -43Q0 -46 1 -42L-1 -1L4 0L6 -46Q30 -31 39 15Q16 10 -2 17Q-30 24 -45 18Z',
 'M-49 24 C-21 34 8 10 46 25 C28 25 0 52 -49 24Z',(2,-2,7)),
 ('M-40 15Q-10 -25 17 -43Q21 -45 18 -39L4 -6L10 -5L24 -38 Q37 -8 34 24 Q3 7 -40 15Z',
 'M-48 22 C9 15 15 39 48 22 C18 60 -10 26 -48 22Z',(6,-3,8)),
 ('M-47 18Q-32 6 -20 -10Q-9 -20 1 -44 Q3 -49 4 -39L-3 -7L2 -6L10 -46Q26 -25 39 8C27 7 11 7 -2 13Q-28 25 -47 18Z',
 'M-45 25Q-22 30 -1 20Q25 9 44 16Q17 22 8 34Q-12 48 -45 25Z',(0,-6,8)),
 ('M-42 23Q-12 -1 -13 -43Q-13 -45 -11 -44L-2 -5L4 -6L-6 -45Q28 -26 43 12C14 6 -10 18 -42 23Z',
 'M-48 30C-13 30 12 11 47 20C18 22 10 54 -48 30Z',(1,-4,8.35)),
]
@lru_cache
def nibparts(variant=5):
 body,brush,eye=DRAFTS[variant]
 negative=sk.Path()
 negative.addCircle(*eye)
 main=sk.Op(path(body),negative,sk.PathOp.kDifference_PathOp)
 current=path(brush)
 union=sk.Path()
 union.addPath(main);union.addPath(current)
 bounds=union.computeTightBounds()
 return main,current,bounds
def mark(c,x,y,width=80,col=SALMON,variant=5,alpha=1):
 head,tail,b=nibparts(variant)
 with saved(c,x,y,width/b.width()):
  c.translate(-b.centerX(),-b.centerY())
  fill(c,head,col,alpha);fill(c,tail,col,alpha)
SIGN_SIZE=76.75
# The dry brush reaches a point on the left. Its first half pixel never gets
# as dark as the baseline on the right. Align the measured visible ink.
SIGN_X=959.5
def geometry(size=SIGN_SIZE,weight=510,font=FONT,variant=5):
 word=textink('Nibsail',size,weight,-.038,font)
 left,top,right,bottom=word.ink
 gap=size*.245;sym=size*1.065
 width=right-left+gap+sym
 word_x=width*.5-right
 sym_x=(sym-width)*.5
 head,tail,b=nibparts(variant)
 h=sym*b.height()/b.width()
 assert abs(right+word_x+(sym_x-sym/2))<.001
 return word,word_x,sym_x,sym,width,h
def brand(c,x=SIGN_X,y=540,size=SIGN_SIZE,col=SALMON,ink=CARBON,font=FONT,variant=5,weight=510):
 word,tx,mx,w,_,_=geometry(size,weight,font,variant)
 mark(c,x+mx,y,w,col,variant)
 with saved(c,x+tx,y):fill(c,word.path,ink)
def sheet():
 s=sk.Surface(1920,1080);c=s.getCanvas();c.clear(tint(SALT))
 for i,k in enumerate(['Figtree','Geist','Manrope','PlusJakartaSans','Outfit']):
  y=110+i*211
  if i%2:box(c,0,y-104,1920,209,0,WARM)
  mark(c,112,y,146,SALMON,i)
  brand(c,460,y,76,font=k,variant=i)
  copy(c,'Draw the wind',962,y,65,CARBON,450,font=k)
  copy(c,'Ride the line',1490,y,62,CARBON,450,font=k)
  copy(c,k,1904,y,23,TURQUOISE,480,font=k,align=1)
  print(k,lt.font_report(D/'src'/(k+'.ttf')).axes)
 save(s,'stills/faces.png')
if __name__=='__main__':sheet()

