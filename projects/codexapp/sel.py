from contact import *
import desktop
def boundary_test(target):
    origin=[346,355,358,366,389,412,466]
    cam=Camera(FORMATS[target])
    width=390
    height=width*9//16
    dst=Image.new('RGB',(3*width,(height+19)*len(origin)),'#202229')
    p=ImageDraw.Draw(dst)
    for i,f in enumerate(origin):
        room()
        for k in range(3):
            desktop.BOUNDARY=k
            pic=cam.picture(f).resize((width,height),Image.Resampling.LANCZOS)
            x,y=width*k,(height+19)*i
            dst.paste(pic,(x,y))
            p.text((x+8,y+height+2),f'{f}   {k}',fill='white',font=font(11))
    dst.save(V/('boundary-'+target+'.jpg'),quality=94,subsampling=0)
    cam.finish()
if __name__=='__main__':
    study('preview',390,(0,3,4),'repress')
    boundary_test('preview')
