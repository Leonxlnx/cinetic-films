"""A small contact sheet of chosen still poses from the working source."""
from typecase import *
import importlib
def sheet(fn,frames,n=3,w=420,tag='check',ticks=True):
 h=round(w*9/16)
 rows=ceil(len(frames)/n)
 slot=h+(19 if ticks else 0)
 image=Plate(n*w,rows*slot)
 c=image.c
 canvas(c,NIGHT)
 with local(c,scale=1/image.k):
  for i,f in enumerate(frames):
   x=i%n*w;y=i//n*slot
   with clip(c,(x,y,x+w,y+h),aa=False):
    with local(c,x,y,w/1920):fn(c,f)
   if ticks:write(c,f'f{f}    {f/60:.2f} s',12,x+8,y+h+9,PINK,450,.04,0,num=True)
 image.save('boards/'+tag+'.jpg',quality=95)
def main():
 method=sys.argv[1]
 mod,fun=method.split('.')
 fn=getattr(importlib.import_module(mod),fun)
 name=sys.argv[2];frames=sys.argv[3].split(',')
 sheet(fn,list(map(int,frames)),int(sys.argv[4]) if len(sys.argv)>4 else 3,int(sys.argv[5]) if len(sys.argv)>5 else 400,name)
if __name__=='__main__':main()
