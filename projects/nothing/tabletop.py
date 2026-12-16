"""Independent single stills and small design sheets. No moving image output."""
from opening import *

class Desk:
    def __init__(self,width=960,study=True,samples=4):
        self.c=c=gl.create_standalone_context(require=330)
        self.r=Rig(c);self.b=Kingfisher(c)
        self.archive=Contact(c,self.b,width=(1376 if width>=1440 else 1168) if study else (1520 if width>=1440 else 1088),study=study)
        self.words=Slats(c)
        self.src=Target(c,width,samples=samples)
        self.flat=Target(c,width,samples=0,depth=False)
        self.opening=CameraStory(c,self.src,self.flat,self.r,self.b,self.archive,self.words)
        self.pieces=[]
        print(guard.report(D))
    def sample(self,t):return self.opening.sample(t)
    def rgb(self,texture):
        w,h=texture.size
        return np.frombuffer(texture.read(),np.uint8).reshape((h,w,4))[::-1,:,:3].copy()
    def release(self):
        for x in self.pieces+[self.opening,self.words,self.r,self.b,self.src,self.flat,self.archive,self.c]:x.release()
    def paper(self,frames,name='study',cols=3,cell=432):
        w,h=cell,round(cell*9/16)
        page=Image.new('RGB',(cols*w,((len(frames)+cols-1)//cols)*(h+21)),(21,24,31))
        ctx=ImageDraw.Draw(page)
        for i,k in enumerate(frames):
            start=time.monotonic()
            arr=self.rgb(self.sample(k))
            write_jpg(arr,f'{name}-{k}.jpg')
            row,col=divmod(i,cols)
            page.paste(Image.fromarray(arr).resize((w,h),Image.Resampling.LANCZOS),(w*col,row*(h+21)))
            ctx.text((w*col+5,row*(h+21)+h+3),f'{k:04}   {k/60:06.3f}s',fill=(199,211,228))
            print(name,k,round(time.monotonic()-start,3),flush=True)
        page.save(P/f'{name}-board.jpg',quality=95,subsampling=0)
        print(guard.report(D))
if __name__=='__main__':
    d=Desk(int(sys.argv[1]) if len(sys.argv)>1 else 960)
    d.paper([0,47,58,112,162,183,289,358,435],name='eye')
    d.paper([457,486,505,547,595,622,662,727,895],name='twelve')
    d.release()
