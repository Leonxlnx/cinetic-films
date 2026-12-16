from states import *
import touch
def study(name,width,looks=(0,1,2),key='contact'):
    coords=[1918,1925,1928,1936,1943,2190,2203,2210,2218]
    optics=Camera(FORMATS[name])
    h=width*9//16
    crop=h*.53 if width<=400 else h*.37
    w=round(crop*1.935)
    h=round(crop)
    dst=Image.new('RGB',(3*w,(h+20)*len(coords)),'#202229')
    pen=ImageDraw.Draw(dst)
    for j,f in enumerate(coords):
        room()
        for i,k in enumerate(looks):
            touch.TOUCH_LOOK=k
            orig=optics.picture(f)
            img=orig.resize((width,width*9//16),Image.Resampling.LANCZOS)
            l=(img.width-w)//2
            t=round((img.height-h)*.56)
            pos=(w*i,(h+20)*j)
            dst.paste(img.crop((l,t,l+w,t+h)),pos)
            pen.text((pos[0]+8,pos[1]+h+2),f'{f}   {k}',fill='white',font=font(11))
    dst.save(V/(key+'-'+name+'.png'))
    optics.finish()
if __name__=='__main__':study('preview',390)
