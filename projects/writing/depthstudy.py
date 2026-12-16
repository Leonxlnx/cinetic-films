"""An optical variant. Compare the same projected line before and after each lift."""
from movie import *
from PIL import Image,ImageDraw

def shift(t,style):
    # The tilt follows the height of the raised sidewall. Every motion rejoins
    # the identical printed page before and after the punctuation changes.
    if not style or not 17.25<=t<=26.25:return None
    age=t-17.25
    state=viewtime(age)
    k=state['k']
    d=state['force']
    if k==0 or d<=.00001:return None
    u=state['u0']
    amount=d*d
    h=pulse(u,.007,.337)
    drift=ramp(u,-.064,[1.,1.24,1.88][k])
    if style==1:
        if k==1:
            turn=(18.-9.*drift-1.6*h,-13.+5.*drift,-1.+4.*h-1.2*drift)
            push=(25.+3.*h,18.-6.*drift,-54.+13.*drift)
        else:
            turn=(-7.+2.*drift,6.-2.*drift,.65+1.1*h)
            push=(-9.,-21.,-26.)
    else:
        if k==1:
            turn=(-8.+14.*drift,-18.+5.*drift,7.3-6.*drift)
            push=(9.+20.*h,-32.+53.*drift,-83.+16.*drift)
        else:
            turn=(10.9-11.*drift,8.5-6.*drift,2.+1.78*h)
            push=(-21.,16.,-51.)
    if style==3 or style>=5 and k==1:amount*=.76 if k==1 else .82
    elif style==4 or style>=5 and k==2:
        if k==1:
            turn=(-5.+21.*drift,-15.+4.*drift,5.6-5.22*drift)
            push=(7.+14.*h,-19.+34.*drift,-62.+16.*drift)
        else:
            turn=(8.-16.*drift,5.5-2.*drift,2.+1.78*h)
            push=(-18.,9.-26.*drift,-44.)
            if style==6:
                turn=(8.-12.1*drift,5.-3.*drift,1.3+1.15*h)
                push=(-6.,7.-15.*drift,-26.)
    pivot=g.mat(*(amount*np.array(turn)))
    return pivot,amount*np.array(push)
@lru_cache(None)
def stop_geometry(i):
    contour=outline(HEADS[i])[1][-1]
    center=.5*(contour.min(axis=0)+contour.max(axis=0))
    radius=np.linalg.norm(contour-center,axis=1).max()+.003
    return (*tuple(center+np.array([4./512.,.302])),radius)
class Study(Film):
    mobile_ink=False
    def compile(self,key,file,*args,**kwargs):
        if key in ('press1','press2'):kwargs['vertex']='depthstudy.vs'
        return super().compile(key,file,*args,**kwargs)
    def frame(self,t):
        self.test=shift(t,self.take)
        return super().frame(t)
    def draw(self,key,dst,textures=(),n=3,**fields):
        if getattr(self,'test',None)and 'spin'in fields:
            m,push=self.test
            fields['spin']=m@fields['spin']
            if 'relief'in fields:fields['relief']=np.array(fields['relief'])+push
        if key in ('press1','press2'):
            i=int(key[-1])
            scale=(.48 if i==1 else .36) if self.take==3 else (.35 if i==1 else .26) if self.take==4 else 1.
            if self.take==5:scale=-.053 if i==1 else -.028
            if self.take==6:scale=-.036 if i==1 else -.019
            fields['dotDisk']=(*stop_geometry(i),scale)
        return super().draw(key,dst,textures,n,**fields)
def compare(o):
    scene=Study(o.width,2)
    h=o.width*9//16
    grid=Image.new('RGB',(o.width*len(o.take),(h+16)*len(o.frames)),(27,30,39))
    pen=ImageDraw.Draw(grid)
    for r,f in enumerate(o.frames):
        for j,k in enumerate(o.take):
            budget(ROOT)
            scene.take=k
            data=scene.expose(shutter(f,.36))
            xy=(j*o.width,r*(h+16))
            grid.paste(Image.frombytes('RGB',scene.sz,data),xy)
            pen.text((xy[0]+5,xy[1]+h+1),f'{f}    Take {k}',fill=(240,240,240))
    out=V/(o.key+'.png')
    grid.save(out)
    print(out)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=448)
    p.add_argument('--key',default='depth1')
    p.add_argument('--frames',type=int,nargs='+',default=[1250,1260,1283,1316,1391,1401,1440,1488])
    p.add_argument('--take',type=int,nargs='+',default=[0,1,2])
    compare(p.parse_args())

