from hardware import *
from rig import *
from glass import *
from quicklook import preview
def assemble(images,name,w=624):
 h=round(w*9/16)
 m=Image.new('RGB',(2*w+12,ceil(len(images)/2)*(h+5)+4),'#E8E9EB')
 for i,im in enumerate(images):
  m.paste(Image.fromarray(im).resize((w,h),Image.Resampling.LANCZOS),(4+(i%2)*(w+4),4+(i//2)*(h+5)))
 m.save(proof/(name+'.jpg'),quality=94,subsampling=0)
def board():
 guard.budget(proj)
 imgs=[]
 def add(im):
  save(im,proof/f'study{len(imgs)}.png');imgs.append(im)
 rt=Product(1280,4)
 wi=Wings(1640,1066,rt.ctx,1)
 poses=[
 Pose(lid=101.,az=-20.,el=12.8,width=539.,target=(0.,83.,-35.),roll=-.8),
 Pose(lid=104.,az=-29,el=40.,width=89.,target=(-41.4,0.,-80.),roll=-3.,focus=1.,aperture=39.,key='F4',press=.31),
 Pose(lid=0.,az=155.,el=37.,width=211.,target=(0,0.,0.),roll=-16.,light=-1.52,aperture=19.),
 Pose(lid=13.,az=-75.,el=4.,width=145.,target=(-145.,1.,-61.),roll=-14.,aperture=17.),
 Pose(lid=104.,az=24.,el=8.,width=496.,target=(0.,92.,-44.),roll=-1.),
 Pose(lid=98.,az=0.,el=9.,width=509.,target=(0.,88.,-42.))]
 hero=wi.draw((Fly(.5,.53,.694,angle=10.,roll=0.,drive=.32),),time=.9,base='E4ECF3')
 add(rt.draw(poses[0],hero));add(rt.draw(poses[1]))
 paper=wi.draw((Fly(x=-.093,y=1.129,span=1.946,angle=4.,roll=-7.,drive=.56),),time=1.6,top='D7EDFF',base='FBE5D9',shadow=False)
 paper=cv.GaussianBlur(paper,(0,0),2.85)
 save(paper,proof/'paper.png')
 p=Paper(paper)
 s,c=View(735.,357.,912.).start(1280,720)
 p.backdrop(c);p.spot(c)
 add(pixels(s))
 s,c=View(735.,433.,930.).start(1280,720)
 p.backdrop(c);p.spot(c,query='Morpho',results=1.)
 pointer(c,801.,467.,26.)
 add(pixels(s))
 r=Wings(1440,810,rt.ctx,1)
 ql=r.draw((Fly(.434,.561,.65,angle=24.,pitch=-11,roll=21,yaw=-15),Fly(.77,.37,.31,angle=33.,roll=-31.,color=3)),base='E4F2FE',time=.17)
 thumbnails=[]
 for i in range(7):
  v=i*.805
  im=r.draw((Fly(.355+.295*i/6,.53-.08*sin(v),.57,angle=31+26*sin(v),pitch=15,roll=13-5*i,drive=cos(v)*.65),),base='C3E4FE',time=v*.37)
  thumbnails.append(skimage(cv.resize(im,(176,99),interpolation=cv.INTER_AREA)))
 s,c=View(740.,478.,1112.).start(1280,720)
 p.backdrop(c)
 preview(c,skimage(ql),thumbnails,paper=p.fog)
 pointer(c,527.,678.)
 add(pixels(s))
 pack=wi.draw((Fly(.461,.546,.542,angle=20.,roll=15.,drive=.44),Fly(.229,.284,.22,angle=23,roll=33,color=3,depth=-.192),Fly(.795,.459,.278,angle=32,roll=-27,color=1)),time=.55,top='FFFEFC',base='F4E7DC')
 add(rt.draw(poses[4],pack))
 assemble(imgs,'boardA',720)
 add(rt.draw(poses[2]))
 add(rt.draw(poses[3],hero))
 add(rt.draw(poses[5],hero))
 add(r.draw((Fly(.536,.593,.59,angle=31.,roll=14.,drive=.44),Fly(.191,.341,.216,angle=19,roll=27,color=3,depth=-.19),Fly(.808,.472,.281,angle=31,roll=-27,color=1)),time=.34,top='FFFEFD',base='F6EDE7'))
 assemble(imgs[6:],'boardB',720)
 print('Saved',len(imgs),guard.report(proj))
if __name__=='__main__':board()
